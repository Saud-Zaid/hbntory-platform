# AI Query Service — Supported Questions (Task 5)

## Endpoint

`POST http://localhost:8002/api/v1/query`

Request body: `{"question": "<text>"}`
Response body: `{"answer": "<text>"}`

Transport is REST, as decided in `docs/decisions.md` (Decision 2). Each request is independent; no conversation history is kept.

| Status | Meaning |
|--------|---------|
| 200 | Answer returned |
| 400 | Empty question |
| 503 | The model provider or a dependency failed; the client should retry |

## Supported question types

| # | Type | Example | Tool used |
|---|------|---------|-----------|
| 1 | Product details | "Give me the details of HB-LAP-1001" | `get_product_details` |
| 2 | Where a product is available | "Which branches have product 4?" | `get_product_stock` |
| 3 | Products available in a branch | "What is available in the Jeddah branch?" | `get_branch_stock` |
| 4 | Shopping list: which branch can satisfy it | "I want 3 of product 4 and 2 of product 37, which branch?" | `check_shopping_list` |

Browsing and searching the catalog uses `list_products`.

## Out of scope

Anything not about products or branch stock (for example the weather) gets a polite refusal, and no tool is called.

## Grounding

- The system prompt restricts the model to tool results.
- Unknown products and tool failures are returned to the model as data (`not_found`, `product_api_unavailable`, `stock_db_unavailable`), and the answer states that the information is unavailable.
- At most 8 model turns per question.
- Every tool call is logged as `tool_call turn=N name=... args=...` and can be read with `docker compose logs ai-service`.

## Stock access

Stock is read through tools on the MCP server, connected to Postgres as the `mcp_reader` role. That role has `SELECT` only on `branches` and `stock`, so read-only is enforced by the database. See `docs/decisions.md` (Decision 4).

## Manual test evidence

Five questions run against the full stack: product details, branch products, shopping list, unknown product (answer: not found, no invented price), out-of-scope question (polite refusal).