# Technical decisions

| Decision | Selection and reason | Trade-off |
| --- | --- | --- |
| Backoffice UI | Static HTML, CSS, and JavaScript with a FastAPI REST backend. The JSON contract supports separate UI and backend work, and Swagger supports local API testing | Separate browser and API origins require CORS and agreement on response fields |
| Public client transport | REST via `POST /api/v1/query`. Each question is independent, so a single HTTP request and response fits the interaction | The page shows a loading state until the full answer arrives |
| AI-to-MCP transport | Streamable HTTP via `/mcp`. The AI service and MCP server run independently and the tools can be inspected directly | Tool calls depend on the container network and service availability |
| AI stock access | Purpose-built MCP stock tools using a read-only PostgreSQL role. The model receives structured inventory results through the same tool interface as product details | Stock tool queries must stay aligned with the database schema |
| Database | PostgreSQL with SQLAlchemy. Foreign keys, the composite stock key, and check constraints enforce the core data relationships | Local setup requires PostgreSQL, schema initialization, and the MCP reader role |
| Backoffice authentication | Signed JWT bearer tokens. Each REST request carries its credential, giving the API a verification path without a session store. The backend rereads the user for status, role, and branch | The system needs a secret signing key. A valid token for an active account can be replayed until it expires |
| Password storage | Argon2id via `pwdlib`. Unique salts and the memory cost make large-scale password guessing more expensive than plain SHA-256 | Hashing and verification deliberately use more CPU time and memory |
| Public query implementation | Separate FastAPI service using Gemini and MCP tools, with a simple chat-style UI | Answers depend on model and tool availability, and each question needs its own context |
| Repository layout | Separate directories for the Backoffice, public client, AI service, and MCP server. `compose.yaml` starts the containerized dependencies | Local development also starts the host-run Backoffice and static UI servers |

See [Backoffice authentication and hashing](backoffice.md), [architecture](architecture.md), and [setup](../README.md#local-setup).
