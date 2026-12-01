# HBntory — Minimum Viable Product (MVP) Definition (Task 0)

> **Status:** Approved by Team (Ali Alhussaini, Saud Alhaqbani, Saud Alhammadi)  
> **Deadline:** 2026-12-12  
> **Guiding Principle:** Deliver a fully integrated, tested, and demo-ready system covering 100% of mandatory requirements before attempting any optional enhancements.

---

## 1. Phase 1 — Build First (Core MVP / Mandatory Scope)

Everything required to pass all 13 critical test scenarios (Task 7) and the live presentation (Task 8):

- **Infrastructure & Integration (Walking Skeleton):**
  - `docker-compose.yml` running External Product API, Database, Backoffice, Product MCP Server, AI Query Service, and Web Interfaces together.
- **Database & Seed (Task 1):**
  - 3 tables only: `branches`, `users`, `stock` (zero product details stored locally).
  - Reliable seed script creating 1 `admin` (hashed password), at least 2 branches, and sample stock.
  - Validation preventing negative stock, non-positive quantities, invalid branches, and nonexistent `product_id`s.
- **Backoffice Auth & RBAC (Task 2):**
  - Login rejecting invalid credentials and soft-deleted users.
  - Secure password hashing (`bcrypt` / `Argon2`).
  - Backend-enforced RBAC: `admin` manages users only (cannot touch stock); `common` manages stock for their single assigned branch only (cannot manage users or other branches).
- **Backoffice Operations & UI (Task 3):**
  - Common user: add stock, remove stock, consult stock, list in-stock products for assigned branch (with product details fetched live from External Product API).
  - Admin user: list users, create common user, assign/change branch, change password, soft-delete user (preserving existing stock records).
  - Simple, functional HTML/CSS/JS interface.
- **Product MCP Server (Task 4):**
  - Tools: `list_products` and `get_product_details` (+ controlled read-only stock tools if confirmed).
  - Clear error handling for 404 and Product API connection errors.
  - Documented manual test verification before AI integration.
- **AI Query Service (Task 5):**
  - Independent backend service with `POST /query` REST endpoint.
  - Supports the 4 core question types: product details, product availability across branches, products in a branch, and shopping-list branch recommendation.
  - Grounded answers only (no hallucination; clear message when unavailable or out of scope) + observable tool-call logs.
- **Client Web Interface (Task 6):**
  - Public page (no login) with text input, submit button, loading state, response area, and clear error message on failure.
- **Testing, README & Presentation (Tasks 7–8):**
  - Automated backend tests + verification evidence for all 13 critical scenarios.
  - Complete `README.md` sufficient for a mentor to run and evaluate the project.
  - 10-minute live demo + 5-minute Q&A with all 3 team members participating.

---

## 2. Phase 2 — Build Later (Only After End-to-End Integration Works)

Improvements to attempt only once all Phase 1 items and the 13 critical scenarios pass:

- Automated end-to-end integration test script covering the full Client → AI → MCP → DB/Product API pipeline.
- Cleaner UI styling and usability polish (tables, search/filter on Backoffice product list, example question buttons on Client Web).
- Structured JSON logging across all services for easier debugging during live demo.

---

## 3. Phase 3 — Optional Features (Only If Time Allows)

Explicitly out of MVP scope; will **not** be started unless Phase 1 & Phase 2 are complete before Dec 10:

- WebSocket streaming responses for Client Web Interface.
- Multi-turn conversation history in the Client Web Interface.
- Stock movement audit log table (history of who added/removed stock and when).
- Automated pagination/caching layer for the External Product API.

---

## 4. Explicit Non-Goals (Out of Scope)

- Creating multiple admin users.
- Storing product names, prices, descriptions, or images in the local database.
- SSL/TLS setup (explicitly not required by specification).
- Advanced visual design or heavy frontend frameworks if they slow delivery.
