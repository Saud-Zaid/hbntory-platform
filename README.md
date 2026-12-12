# HBntory

HBntory manages inventory across retail branches. Employees manage stock for their assigned branch, the administrator manages user accounts, and public visitors can ask inventory and product questions in natural language.

## Local setup

Install Docker with Compose v2 and Python 3 with virtual environment support. You also need a Gemini API key for the public query service.

### 1. Configure the environment

From the repository root, copy the example on first setup.

~~~sh
cp .env.example .env
python3 -c 'import secrets; print(secrets.token_hex(32))'
~~~

Set the following in the root `.env`.

| Variable | Purpose |
| --- | --- |
| `POSTGRES_PASSWORD` | Password for the local Backoffice database user |
| `MCP_DB_PASSWORD` | Password for the read-only `mcp_reader` role. Use URL-safe characters because Compose embeds it in a PostgreSQL URL |
| `JWT_SECRET_KEY` | Add this variable and paste the generated signing key |
| `GEMINI_API_KEY` | Key for the public query service |
| `GEMINI_MODEL` | Gemini model available to your key |

Keep `.env` and credentials local. The seed script prompts for the administrator password.

### 2. Initialize PostgreSQL

~~~sh
docker compose up -d db
docker compose exec db pg_isready -U hbintory -d hbintory_dev
~~~

When PostgreSQL reports that it is accepting connections, install the Backoffice dependencies and initialize the tables and sample records.

~~~sh
cd backoffice
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi 'uvicorn[standard]' SQLAlchemy 'psycopg[binary]' python-dotenv 'pwdlib[argon2]' PyJWT requests
python init_db.py
python seed.py
cd ..
~~~

On a fresh database volume, create the MCP role after creating the tables. Enter the same value as `MCP_DB_PASSWORD` at the prompt.

~~~bash
read -rsp 'MCP_DB_PASSWORD: ' mcp_setup_password
echo
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U hbintory -d hbintory_dev -v reader_pw="$mcp_setup_password" < db/mcp_reader.sql
unset mcp_setup_password
~~~

### 3. Start the services

From the repository root, start the containerized services.

~~~sh
docker compose up -d --build external-products-api product-mcp-server ai-service
docker compose ps
~~~

From the repository root, run each of the following in a separate terminal.

~~~sh
cd backoffice
source .venv/bin/activate
python -m uvicorn main:app --host 127.0.0.1 --port 8000
~~~

~~~sh
python3 -m http.server 8080 --directory backoffice/frontend
~~~

~~~sh
python3 -m http.server 3000 --directory client_web
~~~

| Service | Local address |
| --- | --- |
| Backoffice login | [localhost:8080/login.html](http://localhost:8080/login.html) |
| Backoffice API / Swagger UI | [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |
| External Product API | [localhost:5001/api/v1/products](http://localhost:5001/api/v1/products) |
| Product and Stock MCP | `http://localhost:8001/mcp` |
| AI Query API | `http://localhost:8002/api/v1/query` |
| Public client | [localhost:3000/chat.html](http://localhost:3000/chat.html) |

Use the exact `http://localhost:8080` origin for the Backoffice UI. Log in as `admin` with the password entered at seed time, create an employee assigned to a branch, then log in as that employee to use the stock page. The public client accepts questions without an account.

## Tests and demo evidence

From `backoffice/` with the virtual environment active, install the test dependencies and run the suite.

~~~sh
python -m pip install pytest httpx
python -m pytest
~~~

See [Backoffice and end-to-end test evidence](docs/test.md) and [MCP manual verification](docs/mcp-manual-test.md).

## Documentation

| Topic | Document |
| --- | --- |
| Services, data flow, and ports | [Architecture](docs/architecture.md) |
| Schema, ERD, seed data, and stock validation | [Database](docs/database.md) |
| JWT, Argon2id, permissions, and UI | [Backoffice](docs/backoffice.md) |
| Endpoints and response formats | [API contracts](docs/contracts.md) |
| Design choices and trade-offs | [Decisions](docs/decisions.md) |
| Public questions and tool behavior | [AI Query Service](docs/ai-service.md) |
| Original project scope | [MVP plan](docs/mvp.md) |

## Team

- **Ali Abdulkarim Alhussaini** — Database schema, SQLAlchemy, authentication, authorization, and Backoffice REST API
- **Saud Sultan Alhaqbani** — Backoffice and public frontend, documentation, and end-to-end testing
- **Saud Zaid Alhammadi** — System architecture, Docker Compose, MCP server, and AI Query Service
