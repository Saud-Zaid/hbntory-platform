# Product MCP Server — Manual Test

Tested with MCP Inspector CLI against `http://localhost:8001/mcp`, all services running with `docker compose up`.

| # | Call | Input | Result | Expected |
|---|------|-------|--------|----------|
| 1 | `tools/list` | — | 5 tools with name, description and input schema | ✔ |
| 2 | `get_product_details` | `"HB-XXX-0000"` | `{"error": "not_found", ...}`, `isError: false` | ✔ |
| 3 | `get_product_stock` | `4` | Riyadh 5, Jeddah 0, Qassim 0, total 5 | ✔ |
| 4 | `get_product_details` with Product API stopped | `"4"` | `{"error": "product_api_unavailable", ...}`, server keeps running | ✔ |
| 5 | `SELECT * FROM users` as `mcp_reader` | — | `permission denied for table users` | ✔ |
| 6 | `list_products` | `{"query":"monitor"}` | `total_matching: 2`, `returned: 2`, no `note` (without a query: 39 total, 20 returned, `note` present) | ✔ |

## End-to-end

`POST /api/v1/query` with `{"question": "وين ألقى المنتج رقم 4؟"}` answered:
"24 inch Compact Monitor is available in Riyadh (5 units), 0 in Jeddah and Qassim."

AI service log for that request:

    tool_call turn=0 name=get_product_details args={"product_id": "4"}
    tool_call turn=0 name=get_product_stock args={"product_id": 4}

## Notes

- Tool errors are returned as data (`isError: false`) so the agent can read them and tell the customer; the documented tool errors are included in the result for the caller.
- The MCP server connects to Postgres as `mcp_reader`, which only has `SELECT` on `branches` and `stock`. Read-only is enforced by the database, not only by the code.
