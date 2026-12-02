# HBntory — Technical & Communication Decision Record (Task 0)

> **Status:** Approved by Team (Ali Alhussaini, Saud Alhaqbani, Saud Alhammadi)  
> Each required decision documents the **selected option**, **main benefit**, and **main trade-off/limitation**.

---

## Decision 1: Backoffice Architecture — REST + HTML/CSS/JS vs Server-Side Rendering (SSR)

- **Selected Option:** **REST API (FastAPI) + Separate Lightweight HTML/CSS/JS Frontend**
- **Main Benefit:** Enables clean parallel development between the backend owner (Ali — DB, Auth/RBAC, REST API) and frontend owner (Saud Alhaqbani — Backoffice UI + Client Web UI) with zero merge conflicts once the JSON API contract is agreed. FastAPI also auto-generates OpenAPI/Swagger documentation that serves as a live contract for the frontend and simplifies automated backend testing.
- **Main Trade-off / Limitation:** Requires configuring CORS headers, handling auth tokens on the client side, and keeping the frontend aligned with the REST API contract (slightly more setup than single-app Server-Side Rendering).

---

## Decision 2: Client Web ↔ AI Query Service — REST API vs WebSockets

- **Selected Option:** **REST API (`POST /query`)**
- **Main Benefit:** Each client question is independent with no conversation history required. REST is simpler to build, debug, and test (`curl` / Swagger), maps failures cleanly to HTTP status codes, and avoids WebSocket connection lifecycle management.
- **Main Trade-off / Limitation:** Does not support token-by-token streaming; users see a loading indicator until the complete answer is returned.

---

## Decision 3: AI Query Service ↔ MCP Tools Communication

- **Selected Option:** **MCP over Streamable HTTP** (single `/mcp` endpoint, spec revision 2026-07-28), using the official Python SDK `mcp>=2.3,<3` (`MCPServer` + `mcp.Client`).
- **Main Benefit:** Keeps `product_mcp_server` as a truly independent service inside Docker Compose, allows manual testing of MCP tools before integrating with the AI agent (Task 4.3), and cleanly decouples the AI Query Service from External Product API details.
- **Main Trade-off / Limitation:** Network boundary inside Docker Compose (timeouts, health checks, Host allowlist); most online examples target SDK v1 and must not be copied as-is.

---

## Decision 4: How the AI System Accesses Stock Information

- **Options Considered:**
  1. **Extend our own MCP server with controlled read-only stock query tools** *(Selected)*
  2. Use a third-party database MCP tool (e.g., MCP Toolbox for Databases)
- **Selected Option:** **Option 1 — Extend our own `product_mcp_server` with controlled read-only stock tools**
- **Main Benefit:** Provides one uniform MCP tool interface for the AI agent, enforces strict read-only boundaries without exposing arbitrary SQL execution, and lets us expose purpose-built tools matching the exact supported queries (product availability across branches, branch inventory, and shopping-list evaluation).
- **Main Trade-off / Limitation:** Our MCP server must maintain a read-only database connection and stay aligned with the SQLAlchemy schema owned in Task 1.

---

## Decision 5: Repository Structure

- **Selected Option:** **Adopt the suggested modular repository structure directly** (`backoffice/`, `ai_service/`, `product_mcp_server/`, `client_web/`, `docs/`, `docker-compose.yml`, `README.md`).
- **Main Benefit:** Clear, standard separation of services that matches team ownership and is immediately familiar to mentors during Manual QA review.
- **Main Trade-off / Limitation:** Each service manages its own dependencies/Dockerfile, requiring discipline in `docker-compose.yml` to keep local setup single-command.

---

## Deferred Implementation Decisions (To Finalize in Tasks 1, 2, 5, 6)

| Topic | Status | Target Task |
| :--- | :--- | :--- |
| **Backend Framework** | **Confirmed: FastAPI** | Tasks 1–3, 5 |
| **Database Engine** | **Confirmed: PostgreSQL (Docker)** | Task 1 |
| **Auth & Password Hashing** | Recommended: JWT + `bcrypt`/`Argon2`; confirm with Ali in Task 2 | Task 2 |
| **LLM Provider & Agent SDK** | To confirm before Task 5 implementation | Task 5 |
| **Client Web UI Style** | Chat-style vs Search-box (deferred; both work identically over REST) | Task 6 |
