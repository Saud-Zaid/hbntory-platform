# Service contracts

## Git workflow

Changes enter `main` through a pull request. The team standard calls for a teammate's approval before merging. Feature, fix, documentation, and maintenance branches use the prefixes `feat/`, `fix/`, `docs/`, and `chore/`.

## Backoffice REST API

Base URL `http://127.0.0.1:8000`. Send JSON bodies with `Content-Type: application/json`. Protected routes require `Authorization: Bearer <access_token>`. The backend enforces permissions using the current database user.

| Method and path | Access | Input and success response |
| --- | --- | --- |
| `GET /health` | Public | Service health |
| `POST /login` | Public | `username`, `password` → `access_token`, `token_type`, `role`, `branch_name` |
| `GET /users` | Admin | Array of user summaries, including inactive accounts |
| `POST /users` | Admin | `username`, `password`, `branch_id` → `username`, `branch_id`, `role` |
| `PATCH /users/{user_id}` | Admin | Any combination of `password`, `branch_id`, and `is_active` → updated user summary |
| `GET /branches` | Admin | Array of objects containing `id` and `name` |
| `GET /stock` | Employee | Array of `product_id`, `product_name`, `quantity`, and `price` for the employee's branch, filtered to positive quantities |
| `POST /stock/add` | Employee | `product_id`, `quantity` → `product_id` and resulting `quantity` |
| `POST /stock/remove` | Employee | `product_id`, `quantity` → `product_id` and resulting `quantity` |

A user summary contains `id`, `username`, `role`, `branch_id`, and `is_active`. The role is `admin` or `employee`. The admin has a null `branch_id` and receives `branch_name: null` at login. Send `{"is_active":false}` to soft-delete an employee. Send `true` to reactivate the employee. Omitted or null update values leave the corresponding field unchanged.

Both stock write routes accept a body such as `{"product_id":4,"quantity":5}`. Quantity must be a positive JSON integer. The authenticated employee supplies the branch through their database account. Stock IDs are the numeric IDs from the Product API. The list endpoint maps `unit_price` to `price`. When an ID is absent from the fetched catalog results, its product name and price are null. The stock page reads the displayed quantity and can filter its list by product name.

| Condition | HTTP status |
| --- | --- |
| Invalid login, invalid or expired token, or inactive account using a token | 401 |
| Account lacks the required role | 403 |
| Requested user, branch, or newly added catalog product does not exist | 404 |
| Duplicate username or insufficient stock | 409 |
| Invalid request body | 422 |
| Product API fails during validation of a new stock row | 502 |

## External Product API

The read-only Product API is exposed locally at `http://localhost:5001`. The Backoffice uses `GET /api/v1/products` for the catalog and `GET /api/v1/products/{product_id}` to verify a product before inserting its first stock row in a branch.

## Public AI API

### POST /api/v1/query

Base URL `http://localhost:8002`. No login is required. Each request is processed independently.

~~~json
{"question":"Which branch has product 4?"}
~~~

A 200 response contains `{"answer":"..."}`. Empty questions return 400. Service failures can return 503. See [supported questions](ai-service.md).

## MCP

The AI service reaches the MCP server at `http://product-mcp-server:8001/mcp` within Compose. Use `http://localhost:8001/mcp` from a local MCP client. See [architecture](architecture.md) for the service layout and [manual test evidence](mcp-manual-test.md) for tool calls.
