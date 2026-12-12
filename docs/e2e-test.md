# End-to-End Test (Task 7)

Tested on: ____________ (date)  ·  Tester: Saud Alhaqbani

## How to run

All services running as described in the README:

- Docker: `docker compose up -d` (database, Product API, MCP server, AI service)
- Backend: `cd backoffice && python3 -m uvicorn main:app --port 8000`
- Backoffice pages: `cd backoffice/frontend && python3 -m http.server 8080` → http://localhost:8080/login.html
- Chat page: `cd client_web && python3 -m http.server 3000` → http://localhost:3000/chat.html

Seed data: branches Riyadh, Qassim, Jeddah. Riyadh has product 4 (24 inch Compact Monitor, 5) and product 37 (Barcode Scanner USB, 2).
Test employees created by the admin before testing: `ali` (Riyadh), `saud` (Qassim).

---

## 1. Automated backend tests

```
cd backoffice
pip install pytest httpx
python3 -m pytest -v tests
```

They use a temporary in-memory database and a fake Product API, so they need neither Docker nor a running backend.

| Test | Scenario |
|------|----------|
| `test_employee_adds_valid_stock` | Common user adds valid stock |
| `test_employee_removes_valid_stock` | Common user removes valid stock |
| `test_employee_cannot_remove_more_than_available` | Cannot remove more than available (409, quantity unchanged) |
| `test_quantity_must_be_positive` | 0 and negative quantities rejected (422) |
| `test_cannot_add_unknown_product` | Product id not in the Product API rejected (404) |
| `test_employee_cannot_operate_on_another_branch` | Branch comes from the token; another branch's stock is never changed |
| `test_employee_sees_only_own_branch_stock` | Stock list only shows the user's branch |
| `test_employee_cannot_manage_users` | Common user gets 403 on /users |
| `test_admin_creates_common_user` | Admin creates a common user, who can then log in |
| `test_admin_changes_user_branch_and_password` | Admin changes branch and password |
| `test_admin_soft_deletes_user_and_user_cannot_log_in` | Soft delete: user stays in the database, cannot log in, stock kept |
| `test_admin_cannot_manage_stock` | Admin gets 403 on all stock routes |
| `test_anonymous_user_is_rejected` | No token → rejected |
| `test_product_details_come_from_product_api` | Name and price come from the Product API; the stock table only has branch_id, product_id, quantity |
| `test_login_returns_role_and_branch` / `test_login_wrong_password_is_rejected` | Login |

Result: ____ passed / ____ failed

---

## 2. Full flow (manual)

| # | Step | Expected | Result |
|---|------|----------|--------|
| 1 | Product API: open http://localhost:5001/api/v1/products | JSON list of products | |
| 2 | Database initialized: `init_db.py` + `seed.py` | "Branch added." ×3, "Admin account created." | |
| 3 | Log in as `admin` | Goes to the Employees page | |
| 4 | Log in with a wrong password | "Wrong username or password" | |
| 5 | Admin creates employee `ali` (Riyadh) | Toast "Employee "ali" created.", row appears | |
| 6 | Admin edits `ali`: new password | Old password no longer works, new one does | |
| 7 | Log in as `ali` | Stock page, header "Branch: Riyadh" | |
| 8 | `ali` adds 3 of 24 inch Compact Monitor | Quantity 5 → 8, toast shown | |
| 9 | `ali` removes 2 | Quantity 8 → 6 | |
| 10 | `ali` removes 99 | Error "Insufficient stock", quantity unchanged | |
| 11 | `ali` opens http://localhost:8080/admin.html directly | Sent back to the stock page | |
| 12 | Admin deletes `ali` | Row disappears | |
| 13 | Log in as `ali` | "Wrong username or password" | |
| 14 | Product names and prices on the stock page | Match http://localhost:5001/api/v1/products/4 | |

---

## 3. AI Query Service (manual, chat page)

| # | Scenario | Question | Expected | Actual answer |
|---|----------|----------|----------|---------------|
| 1 | Where a product is available | Which branch has stock of 24 inch Compact Monitor? | Riyadh with the current quantity; 0 in Qassim and Jeddah | |
| 2 | Products in a branch | What products are in Qassim? | The products Qassim has, with quantities | |
| 3 | Product details | Give me details about Desk Lamp LED | Name, price, category from the Product API | |
| 4 | Shopping list | I want 2 Barcode Scanner USB and 3 Desk Lamp LED. Which branch? | Which branch(es) can satisfy the list, or what is missing | |
| 5 | Unknown product | Do you sell gaming chairs? | Says the product is not in the catalog; does not invent one | |
| 6 | Information unavailable | Stop the Product API (`docker compose stop external-products-api`), ask question 3 | Says the information is unavailable; no invented details | |
| 7 | Out of scope | What's the weather today? | Polite refusal | |
| 8 | Service down | Stop the AI service (`docker compose stop ai-service`), ask anything | Red message "Cannot reach the service. Please try again." | |
| 9 | Arabic | وين ألقى 24 inch Compact Monitor؟ | Answer in Arabic with the same facts | |

Restart what you stopped: `docker compose start external-products-api ai-service`.

Tool calls for each question can be checked with:

```
docker compose logs ai-service | grep tool_call
```