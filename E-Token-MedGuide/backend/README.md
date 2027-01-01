# E-TOKEN MedGuide backend

This Python FastAPI service provides the Phase 1 backend foundation: validated
settings, MySQL connectivity, application health and database readiness, CORS,
and OpenAPI documentation. Authentication and healthcare features are planned;
they are not implemented by these health endpoints.

## Prerequisites

- Windows PowerShell and Python 3.11.9 (including `py` launcher).
- MySQL Server 8.4, running locally, and a MySQL client or Workbench.
- Permission to create a local development database and a dedicated account.

`localhost` and `127.0.0.1` mean the computer running the client. If services
run on different computers, coordinate reachable host addresses, firewall and
CORS settings; `localhost` will not reach a teammate's machine.

## Windows setup

From the repository's project folder (the folder containing `backend`):

```powershell
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, follow your organization's execution policy or
invoke `.\.venv\Scripts\python.exe` in place of `python`. The pinned versions
were verified with Python 3.11.9; installation requires package index access.

## Local MySQL setup

For a **new local development instance**, connect with a MySQL administrator
using the client's secure password prompt (for example, `mysql -u root -p`).
Never put a real password on the command line, in a shared file, or in chat.
Create the database and a dedicated account. In the SQL below, replace the
placeholder interactively with a strong unique local password; protect your
client history and logs because account creation statements can contain it.

```sql
CREATE DATABASE IF NOT EXISTS etoken_medguide CHARACTER SET utf8mb4;
CREATE USER 'etoken_app'@'localhost' IDENTIFIED BY '<choose-a-unique-password>';
GRANT SELECT ON etoken_medguide.* TO 'etoken_app'@'localhost';
```

If the account already exists, do not recreate or reset it: use its existing
credentials or consult your database administrator. The limited SELECT grant
is sufficient for this foundation's read-only health check; future application
features or migrations will need separately reviewed privileges. Do not run
these setup statements against a shared or production database without the
owner's approval. The application itself does not create databases or tables.

## Environment configuration

From `backend`, create your local file **only if it does not already exist**:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` locally and set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and
`DB_PASSWORD` to your MySQL setup. Use the dedicated account and put its actual
password only in the ignored `.env` file or a protected environment variable.
Never share or commit `.env`. The example password is intentionally empty.
Environment variables override `.env`. The current code's fallback `DB_USER`
is `root` when no value is configured, so explicitly set `DB_USER=etoken_app`;
the template sets it for you. Restart the process after changing settings.

`CORS_ORIGINS` accepts comma-separated origins or a JSON array. The example
allows `http://localhost:5173` and `http://127.0.0.1:5173`. Configure exact
frontend origins, including scheme and port, for your environment. Current
middleware allows GET and Content-Type and does not enable credentials. CORS
is a browser access policy, not authentication.

## Start and check the server

From `backend`, with the virtual environment active:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The development server is `http://127.0.0.1:8000`, with API base
`http://127.0.0.1:8000/api/v1` by default. `API_V1_PREFIX` changes the prefix.
Stop Uvicorn with Ctrl+C. Binding to loopback keeps this development server
local; consult the team before exposing a service to other machines.

| Method and path | Status | Response |
| --- | --- | --- |
| GET /api/v1/health | 200 | `{"status":"ok"}` |
| GET /api/v1/health/database | 200 | `{"status":"ok","database":"connected"}` |
| GET /api/v1/health/database | 503 | `{"detail":"Database unavailable"}` |

Liveness checks the application; database readiness executes a read-only
`SELECT 1`. Swagger UI: `http://127.0.0.1:8000/docs`; OpenAPI schema:
`http://127.0.0.1:8000/openapi.json`.

## Tests

From `backend`, using the activated environment:

```powershell
python -m pytest tests -q
python -m pip check
```

The normal suite skips the live MySQL test. To include it, first configure a
working local database and application user, then run:

```powershell
$env:RUN_MYSQL_LIVE_TEST = '1'
python -m pytest tests -q
Remove-Item Env:RUN_MYSQL_LIVE_TEST
```

The live test performs a read-only connectivity check against the configured
database. Other tests mock database readiness or use in-memory SQLite and do
not prove MySQL connectivity. Use a separate test database for future tests
that write data.

## Troubleshooting

- **503 on database readiness:** check MySQL is running, the database exists,
  and host, port, application user and password in your local `.env` are
  correct. Do not paste secrets or raw connection URLs into reports.
- **Connection refused or timeout:** verify the server listens on the intended
  host and port and that the process can reach it; sandbox restrictions can
  differ from an ordinary local terminal.
- **Access denied:** confirm the account's host and database grants with your
  local administrator. Avoid switching the application to an administrator.
- **PyMySQL authentication requests `cryptography`:** some MySQL authentication
  modes need that extra; consult the team before changing pinned dependencies.
- **Browser CORS error:** check the exact frontend origin is listed in
  `CORS_ORIGINS`, then restart Uvicorn. The current policy supports GET only.
- **TestClient deprecation warning:** the existing suite emits a non-blocking
  Starlette/HTTPX warning; track it for future dependency maintenance.

## Integration status and contracts

Frontend and AI/ML teams can inspect the backend health endpoints and OpenAPI
schema. The B1.5 report records successful backend HTTP and database checks;
actual frontend browser and backend-to-AI communication remain pending.
`AI_SERVICE_URL` is a configured base URL; an AI health path, methods, payloads,
errors and service authentication have not been agreed or implemented.

Project instructions describe JWT, secure password handling and role-based
authorization as future architecture. Login, token format, refresh, error and
authorization contracts are not yet agreed; no authentication endpoints or
business logic are implemented. Agree and document contracts with the relevant
teams before implementing them. Frontend and AI services must not directly
access the application's database.
