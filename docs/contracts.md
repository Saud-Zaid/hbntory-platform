# HBntory — Team Standards & Service Contracts (Proposal)

> **Status:** Proposed Standard for Team Review (Approve or Edit)  
> **Team:** Ali Alhussaini · Saud Alhaqbani · Saud Alhammadi  
> **Repo:** `git@github.com:Saud-Zaid/hbntory-platform.git`  
> **Deadline:** `2026-12-12`

This file defines the shared rules and technical contracts so all three members can build in parallel with minimal integration friction.

---

## 1. Git & Pull Request Rules (Mandatory)

- **No direct pushes to `main`.** All changes enter `main` through a Pull Request.
- **Short-lived feature branches:** Create one branch per task/feature, merge it, then start the next.
- **Branch naming convention:**
  - `feat/<short-name>` — new features (e.g., `feat/db-schema-and-seed`, `feat/product-mcp-server`, `feat/client-web-ui`)
  - `fix/<short-name>` — bug fixes
  - `docs/<short-name>` — documentation updates
  - `chore/<short-name>` — Docker, config, CI, tooling
- **PR Review:** Every PR requires **at least 1 approval from another teammate** before merging (keeps code clean and ensures all 3 understand the full system for Task 8 Q&A).

---

## 2. Services, Ports & Shared Environment Variables

| Service | Folder | Host Port | Docker Internal URL | Owner |
| :--- | :--- | :---: | :--- | :--- |
| External Product API | *(external container)* | `5001` | `http://external-products-api:5000` | Provided |
| PostgreSQL | *(postgres image)* | `5432` | `postgresql://hbntory:hbntory@postgres:5432/hbntory` | Ali |
| Backoffice REST API | `backoffice/` | `8000` | `http://backoffice:8000` | Ali |
| Product & Stock MCP | `product_mcp_server/` | `8001` | `http://product-mcp-server:8001` | Saud Alhammadi |
| AI Query Service | `ai_service/` | `8002` | `http://ai-service:8002` | Saud Alhammadi |
| Web UIs (Backoffice + Client) | `client_web/` & `backoffice/` | `3000` / `8080` | *(static / nginx)* | Saud Alhaqbani |

### Standard `.env` Keys (shared across services)
- `DATABASE_URL` — PostgreSQL connection string
- `PRODUCT_API_URL` — default `http://external-products-api:5000` (local dev: `http://localhost:5001`)
- `MCP_SERVER_URL` — default `http://product-mcp-server:8001` (local dev: `http://localhost:8001`)
- `JWT_SECRET` — secret key for Backoffice auth tokens
- `LLM_API_KEY` — API key for AI Query Service

---

## 3. Database Schema Contract (PostgreSQL + SQLAlchemy)

- **Database Engine:** **PostgreSQL** (confirmed).
- **Access Boundary:**
  - `backoffice` has **Read/Write** access to all 3 tables.
  - `product_mcp_server` has **Read-Only** access to `branches` and `stock` only (never touches `users`).
- **Canonical Product Identifier:** `stock.product_id` stores the external **`sku`** string (e.g., `"HB-LAP-1001"`). **Zero product names, prices, descriptions, or images are stored locally.**

### Table 1: `branches`
| Column | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `SERIAL` (`Integer`) | `PRIMARY KEY` |
| `name` | `VARCHAR(100)` | `NOT NULL`, `UNIQUE` |
| `location` | `VARCHAR(255)` | `NULL` (optional address/city) |
| `created_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |
| `updated_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |

### Table 2: `users`
| Column | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `SERIAL` (`Integer`) | `PRIMARY KEY` |
| `username` | `VARCHAR(50)` | `NOT NULL`, `UNIQUE` |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` (`bcrypt` or `Argon2`, never plain text) |
| `role` | `VARCHAR(20)` | `NOT NULL`, `CHECK (role IN ('admin', 'common'))` |
| `branch_id` | `INTEGER` | `FK -> branches.id`, `NULL` for `admin`, **required (`NOT NULL`) for `common`** |
| `is_deleted` | `BOOLEAN` | `NOT NULL`, default `false` (soft-delete) |
| `created_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |
| `updated_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |

### Table 3: `stock`
| Column | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `SERIAL` (`Integer`) | `PRIMARY KEY` |
| `branch_id` | `INTEGER` | `NOT NULL`, `FK -> branches.id` |
| `product_id` | `VARCHAR(64)` | `NOT NULL` (External Product API `sku`, e.g., `"HB-LAP-1001"`) |
| `quantity` | `INTEGER` | `NOT NULL`, `CHECK (quantity >= 0)` |
| `created_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |
| `updated_at` | `TIMESTAMP` | `NOT NULL`, default `now()` |
| *Table Constraint* | `UNIQUE (branch_id, product_id)` | Prevents duplicate product rows in the same branch |

### Initial Seed Data (Minimum)
- 1 `admin` user (`username: "admin"`, `role: "admin"`, `branch_id: NULL`, hashed password).
- At least 2 branches (e.g., `Riyadh Branch`, `Jeddah Branch`) + 1–2 test `common` users.
- Sample stock rows referencing valid SKUs from `hbntory-products-api` (e.g., `HB-LAP-1001`).

---

## 4. External Product API Contract (Provided)

- **Repo:** `https://github.com/hbtn-edu/hbntory-products-api`
- **Key Endpoints:**
  - `GET /health`
  - `GET /api/v1/products` (supports `q`, `category`, `limit`, `offset`, `sort`)
  - `GET /api/v1/products/search?q=<term>`
  - `GET /api/v1/products/{id_or_sku}` (returns `404` with `{"error": "not_found", "message": "Product not found."}`)
- **Resilience Testing Params:** `?simulate_delay_ms=750` and `?force_error=true`.

---

## 5. REST API Contracts (For Frontend Parallel Work)

> Both `backoffice` and `ai_service` must enable **CORS** for the frontend origin during local/Docker runs.

### A. AI Query Service Contract (`ai_service` — Port `8002`)
- **Health:** `GET /health` → `200 {"status": "ok"}`
- **Ask Question:** `POST /api/v1/query`
  - **Request:**
    ```json
    {"question": "Which branch has HB-LAP-1001 in stock?"}
    ```
  - **Success (`200`):**
    ```json
    {"answer": "Riyadh Branch currently has 5 units of Holberton Student Laptop 14 (HB-LAP-1001)."}
    ```
  - **Error (`400` / `503`):**
    ```json
    {"detail": "Service temporarily unavailable. Please try again."}
    ```

### B. Backoffice REST API Contract (`backoffice` — Port `8000`, Proposed for Ali to Confirm)
- **Auth Header:** `Authorization: Bearer <access_token>`
- **Auth Endpoints:**
  - `POST /api/v1/auth/login` → `{"username", "password"}` → `{"access_token", "token_type": "bearer", "user": {"id", "username", "role", "branch_id", "branch_name"}}`
  - `GET /api/v1/auth/me` → current user profile
- **Branches & Products (Authenticated):**
  - `GET /api/v1/branches` → list branches (for admin user assignment dropdown)
  - `GET /api/v1/products` → proxy/list from External Product API (for stock product selector)
- **Common User Stock Endpoints (`role == "common"` only; `branch_id` taken from token, never request body):**
  - `GET /api/v1/stock` → list products in stock for user's branch (enriched with product name/SKU from Product API)
  - `GET /api/v1/stock/{product_id}` → check quantity for one product in user's branch
  - `POST /api/v1/stock/add` → `{"product_id": "HB-LAP-1001", "quantity": 5}` (validates positive int + product exists)
  - `POST /api/v1/stock/remove` → `{"product_id": "HB-LAP-1001", "quantity": 2}` (validates positive int + sufficient stock)
- **Admin User Endpoints (`role == "admin"` only):**
  - `GET /api/v1/users` → list all users (including active/deleted status and branch)
  - `POST /api/v1/users` → `{"username", "password", "branch_id"}` (creates `common` user)
  - `PATCH /api/v1/users/{user_id}` → update `branch_id` and/or `password`
  - `DELETE /api/v1/users/{user_id}` → soft-delete (`is_deleted = true`, preserves stock records)

---

## 6. MCP Tools Contract (`product_mcp_server` — Port `8001`, Streamable HTTP `/mcp`)

Read-only tools exposed to the AI agent:

1. `list_products(q: str | None = None, category: str | None = None, limit: int = 20)` — lists/searches products from External Product API.
2. `get_product_details(product_id: str)` — retrieves details for one product by SKU/ID; returns structured error on 404 or API failure.
3. `get_product_stock(product_id: str)` — returns available quantity of `product_id` across all branches (read-only DB query).
4. `get_branch_stock(branch_name: str)` — returns all in-stock products (`quantity > 0`) for a given branch.
5. `check_shopping_list(items: list[{product_id: str, quantity: int}])` — evaluates whether one branch or a combination of branches can fulfill the requested shopping list.

---

## 7. Integration Checkpoint

- **Target Milestone (Dec 5):** Each member merges their first working PR to `main` so we run full `docker compose up` integration early (6+ days before the Dec 12 deadline).
