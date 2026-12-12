# System architecture

HBntory has two workflows. The Backoffice manages employee accounts and branch stock. The public client sends standalone questions to a separate AI Query Service with read-only access to product and inventory data.

~~~mermaid
flowchart TD
    BU["Backoffice browser"] -->|REST and JWT| BO["Backoffice API"]
    PUB["Public browser"] -->|REST| AI["AI Query Service"]
    AI -->|Streamable HTTP| MCP["Product and Stock MCP"]
    AI -->|Model requests| GEM["Gemini"]
    BO -->|Read and write| DB["PostgreSQL"]
    BO -->|Read catalog| PA["External Product API"]
    MCP -->|Read inventory| DB
    MCP -->|Read catalog| PA
~~~

| Component | Runtime | Local port | Responsibility |
| --- | --- | --- | --- |
| Backoffice UI | Static host server | 8080 | Login, employee stock page, and admin account page |
| Backoffice API | FastAPI on the host | 8000 | Authentication, role enforcement, and SQLAlchemy-backed writes |
| PostgreSQL | Docker Compose | 5432 | Users, branches, and stock counts |
| External Product API | Docker Compose | 5001 | Product catalog, including names and prices |
| Product and Stock MCP | Docker Compose | 8001 | Read-only product and inventory tools |
| AI Query Service | FastAPI in Docker Compose | 8002 | Processes each question with Gemini and MCP tools |
| Public client | Static host server | 3000 | Collects questions and renders answers |

The host Backoffice reads the Product API at `localhost:5001` and reaches PostgreSQL at `127.0.0.1:5432`. On the Compose network, MCP reaches the Product API at `external-products-api:5000` and PostgreSQL at `db:5432`. The AI service connects to `product-mcp-server:8001/mcp`.

## Data ownership

The Product API owns product details. The Backoffice database stores a product ID and quantity per branch. The Backoffice joins catalog details to inventory for display at request time. The MCP database role `mcp_reader` has read access to `branches` and `stock`. The AI service uses those tools for stock questions and the Product API tools for product questions.

See [local setup](../README.md#local-setup), [API contracts](contracts.md), and [decisions](decisions.md).
