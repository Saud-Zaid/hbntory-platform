# HBntory — Inventory Management Platform

Multi-branch retail inventory management platform combining an authenticated Backoffice service, a relational database (SQLAlchemy), an external Product API, a Product & Stock MCP server, an independent AI Query Service, and a public Client Web Interface.

## Team

- **Ali Abdulkarim Alhussaini** — Database Schema, SQLAlchemy, Auth/RBAC, Backoffice REST API
- **Saud Sultan Alhaqbani** — Backoffice & Client Web Interfaces (Frontend), Documentation & E2E Testing
- **Saud Zaid Alhammadi** — System Architecture, Docker Compose, Product & Stock MCP Server, AI Query Service

## Task 0 — Architecture & Planning Deliverables

- [System Architecture & Service Diagram](docs/architecture.md)
- [Communication & Technical Decision Record](docs/decisions.md)
- [Minimum Viable Product (MVP) Definition](docs/mvp.md)

## Repository Structure

```text
hbntory-platform/
├── backoffice/           # Backoffice FastAPI REST backend + SQLAlchemy + Backoffice UI
├── ai_service/           # Independent AI Query Service (FastAPI + AI Agent + MCP Client)
├── product_mcp_server/   # MCP server over Streamable HTTP (/mcp) (External Product API + read-only stock tools)
├── client_web/           # Public Client Web Interface (HTML/CSS/JS)
├── docs/                 # Architecture, decisions, MVP, and test evidence
└── README.md             # Project documentation (full setup instructions added in Task 7)
```
