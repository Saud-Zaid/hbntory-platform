# HBntory — System Architecture (Task 0)

> **Status:** Approved by Team (Ali Alhussaini, Saud Alhaqbani, Saud Alhammadi)  
> **Target Delivery:** 2026-12-12  
> **Scope:** Architecture & Planning only — no implementation code.

---

## 1. System Overview

**HBntory** is a multi-branch retail inventory management platform composed of two distinct operational areas:

1. **Internal Backoffice Area:** Authenticated web application for internal staff (`admin` and branch-assigned `common` users) to manage user accounts and branch-level product stock.
2. **Public Client Query Area:** Unauthenticated web interface backed by an independent AI Query Service that answers natural-language questions about products and stock availability using live, grounded data.

---

## 2. Initial Service Diagram

```mermaid
flowchart TB
    subgraph Internal["Internal Users (Authenticated)"]
        Admin["Admin User\n(User Management Only)"]
        Staff["Common User\n(Single-Branch Stock Only)"]
    end

    subgraph Public["External Users (Anonymous)"]
        Client["Public Customer"]
    end

    subgraph HBntory["HBntory Platform (Docker Compose Network)"]
        BO_UI["Backoffice Web UI\n(HTML/CSS/JS)"]
        BO_API["Backoffice Service\n(FastAPI REST + SQLAlchemy + Auth/RBAC)"]
        DB[("Relational Database\n(Users, Branches, Stock)")]

        CW["Client Web Interface\n(HTML/CSS/JS)"]
        AI["AI Query Service\n(Independent FastAPI Backend + AI Agent)"]
        MCP["Product & Stock MCP Server\n(Read-Only Tool Bridge)"]
    end

    subgraph External["Provided External Container"]
        PAPI["External Product API\n(Docker — Read-Only)"]
    end

    Admin --> BO_UI
    Staff --> BO_UI
    BO_UI -- "HTTP / REST + Auth Token" --> BO_API
    BO_API -- "SQLAlchemy ORM (Read/Write)" --> DB
    BO_API -- "HTTP / REST (Read-Only)" --> PAPI

    Client --> CW
    CW -- "HTTP / REST (POST /query)" --> AI
    AI -- "MCP Protocol (Streamable HTTP /mcp)" --> MCP
    MCP -- "HTTP / REST (Read-Only)" --> PAPI
    MCP -- "Controlled Read-Only Queries" --> DB
```

---

## 3. System Components & Responsibilities

| # | Component | Owner (Proposed) | Core Responsibility |
| :- | :--- | :--- | :--- |
| 1 | **External Product API** | Provided (Docker) | Read-only single source of truth for product catalog data (list products, get product details). |
| 2 | **Relational Database** | Ali Alhussaini | Persists local operational data only: `branches`, `users`, and `stock` quantities per `(branch_id, product_id)`. Enforces non-negative stock and soft-delete flags. |
| 3 | **Backoffice Service (Backend)** | Ali Alhussaini | Authenticates internal users (rejects soft-deleted users), enforces backend RBAC (`admin` vs `common`), validates stock mutations, persists data via SQLAlchemy, and queries the External Product API for product display/validation. |
| 4 | **Backoffice Web UI** | Saud Alhaqbani | Simple, functional internal interface for login, branch stock operations (`common`), and user administration (`admin`), consuming the Backoffice REST API. |
| 5 | **Product MCP Server** | Saud Alhammadi | Exposes clean, schema-defined MCP tools for listing products and fetching product details from the External Product API (plus optional controlled read-only stock tools; see `docs/decisions.md`). Translates API errors (404, connection failures) into structured responses. |
| 6 | **AI Query Service** | Saud Alhammadi | Independent backend service hosting the AI agent. Receives stateless natural-language questions, invokes MCP/stock tools, logs tool calls for debugging, and returns grounded answers without hallucinating missing data. |
| 7 | **Client Web Interface** | Saud Alhaqbani | Simple public web page (no login) with a text input, submit button, loading indicator, answer display, and clear error states, communicating with the AI Query Service via REST. |

---

## 4. Service Communication Flows

1. **Backoffice UI ↔ Backoffice API:** HTTP/JSON REST requests carrying authentication credentials/tokens. All authorization checks (role + assigned branch) are enforced strictly on the backend.
2. **Backoffice API ↔ Relational Database:** SQLAlchemy ORM over TCP (PostgreSQL) or local file (SQLite — *to be finalized in Kickoff; PostgreSQL recommended for multi-service Docker access*).
3. **Backoffice API → External Product API:** Synchronous HTTP GET requests to list available products or validate/display product metadata when managing stock.
4. **Client Web Interface ↔ AI Query Service:** Stateless HTTP REST (`POST /query`) returning JSON answers.
5. **AI Query Service ↔ Product & Stock MCP Server:** MCP protocol over **Streamable HTTP (`/mcp`)** inside the Docker network so both services remain decoupled and independently testable.
6. **Product & Stock MCP Server → External Product API:** HTTP GET requests with explicit timeouts and structured error handling for 404 and upstream downtime.
7. **Product & Stock MCP Server → Relational Database:** Controlled **read-only** stock queries exposed as MCP tools (see `docs/decisions.md` Decision 4).

---

## 5. Data Ownership Boundary (Local vs External)

| Data Domain | Stored Locally (HBntory DB)? | Source of Truth | Notes |
| :--- | :---: | :--- | :--- |
| Users (`username`, `password_hash`, `role`, `branch_id`, `is_deleted`) | **Yes** | HBntory DB | Passwords stored hashed only (`bcrypt` / `Argon2`). Soft-deleted users never physically removed. |
| Branches (`id`, `name`, `location`) | **Yes** | HBntory DB | Seeded with at least 2 branches. |
| Stock (`branch_id`, `product_id`, `quantity`) | **Yes** | HBntory DB | `quantity >= 0` enforced. Stores **only** external `product_id`. |
| Product Names, Descriptions, Prices, Images, Metadata | **No (Strictly Forbidden)** | External Product API | Always fetched dynamically from the External Product API (directly in Backoffice, via MCP in AI Service). |

---

## 6. How the AI Agent Accesses Product & Stock Data

1. **Product Information:** Obtained exclusively through the **Product MCP Server** tools (`list_products`, `get_product_details`).
2. **Stock Information:** Obtained through controlled **read-only stock query tools** (checking stock of a product across branches, listing products in stock for a branch, and evaluating a multi-item shopping list against branch stock).
3. **Grounding & Safety Rule:** The agent's system prompt restricts answers strictly to tool outputs. If a product is unknown, stock is unavailable, or an upstream service fails, the agent explicitly states that the information is unavailable instead of guessing. Every tool call is logged for observability.

---

## 7. Agreed Repository Structure

We adopt the suggested repository layout for clear service separation:

```text
hbntory-platform/
├── backoffice/           # Backoffice FastAPI REST backend + SQLAlchemy models + Seed + Backoffice HTML/CSS/JS UI
├── ai_service/           # Independent AI Query Service (FastAPI + AI Agent + MCP Client)
├── product_mcp_server/   # MCP server over Streamable HTTP (/mcp) bridging External Product API + read-only stock tools
├── client_web/           # Public Client Web Interface (HTML/CSS/JS — style finalized in Task 6)
├── docs/                 # Architecture, decision records, MVP, and test evidence
├── docker-compose.yml    # Orchestrates all services + DB + External Product API
└── README.md             # Setup, run instructions, decisions, and limitations
```
