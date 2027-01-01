# Backend Phase 1 learning summary

E-TOKEN MedGuide is a healthcare project that plans to manage hospital queues and support medicine and prescription workflows. Backend Phase 1 built a small service that starts locally, loads validated settings, connects to MySQL and answers health requests. The backend foundation is ready for review. Full system integration remains pending.

## What each milestone delivered

| Milestone | Work and why it mattered |
| --- | --- |
| B1.1 | Audited the backend and prepared an isolated Python environment with pinned dependencies. Teammates can install the same versions without affecting other projects. |
| B1.2 | Added validated settings and a shareable template. Developers can use their own local database and frontend addresses without editing Python code. |
| B1.3 | Built a SQLAlchemy engine, pool and session dependency. A real SELECT 1 proved Python could connect to MySQL through the driver with the application account. |
| B1.4 | Created the FastAPI application, liveness and database readiness routes, API docs and CORS policy. These give developers a small interface to check before building features. |
| B1.5 | Started Uvicorn and verified real HTTP, live MySQL readiness and CORS headers. The backend checks passed. Real frontend browser and AI communication remain open. |
| B1.6 | Reviewed implementation and documentation, reran the live checks and recorded findings, integration owners and Phase 2 prerequisites. |

## How the foundation works

```mermaid
flowchart LR
    A[HTTP client] --> B[Uvicorn]
    B --> C[FastAPI and CORS]
    C --> D[Health route]
    C --> E[Database readiness route]
    E --> F[SQLAlchemy engine and pool]
    F --> G[PyMySQL]
    G --> H[MySQL]
    I[Pydantic Settings] --> C
    I --> F
```

Uvicorn listens for HTTP requests. FastAPI selects a route and builds an HTTP response with a status, headers and a body. The liveness route confirms the application responds. Database readiness borrows a connection and runs SELECT 1. A successful query returns HTTP 200. A failed check returns HTTP 503 with a generic message. The full paths and responses are listed in the [B1.6 report](B1.6-report.md).

MySQL stores data and authenticates users. PyMySQL speaks MySQL's protocol. SQLAlchemy manages the engine and pool, and provides tools for SQL and future database models. Pre-ping checks pooled connections before reuse. A session has a limited lifetime and manages a unit of work. Closing it releases resources and rolls back unfinished work. A transaction groups changes that can be committed together or rolled back. Alembic is pinned for future schema migration work.

An origin contains a scheme, host and port. Browser requests across origins may trigger an OPTIONS preflight. The backend returns CORS headers based on its configured allowlist. OpenAPI is the machine-readable route description. Swagger UI gives developers a page for exploring that description. HTTPX and FastAPI's TestClient let pytest make app requests without starting Uvicorn.

## Files and security

| File | Purpose |
| --- | --- |
| app/main.py | FastAPI metadata, routes and CORS middleware |
| app/core/config.py | Pydantic Settings, defaults and validation |
| app/core/database.py | SQLAlchemy engine, pool, sessions and database probe |
| requirements.txt | Pinned Python packages |
| .env.example and .gitignore | Shareable settings template and rules that keep the real environment out of Git |
| tests/test_config.py | Settings defaults, overrides, validation and masking |
| tests/test_database.py | Pool and session behavior, mocked failures and optional live MySQL |
| tests/test_health.py | Routes, mocked readiness and failure, docs and CORS |
| README.md, AGENTS.md and B1.3–B1.6 reports | Setup, working rules, decisions and verification evidence |

Copy the example for a new local setup and configure the dedicated database account. Settings read the ignored backend-local file, and process environment variables take precedence. A password stored as SecretStr is masked in normal representations. Keep it out of source control and logs. The root fallback is existing development debt, and the application account should be set explicitly. The README's local read grant covers readiness. Review permissions before introducing writes. Disable debug and review CORS before exposing a deployment. See [setup instructions](README.md).

## Testing and collaboration

The B1.6 run passed **32 tests, 0 failed, 0 skipped**, with live MySQL enabled. A direct connectivity call returned True. Live Uvicorn requests returned HTTP 200 for both health routes, OpenAPI and Swagger HTML. The temporary server was shut down. Pip check found no broken dependencies.

Mocked tests make failures predictable, including the 503 response. An in-memory SQLite test checks connection cleanup. The live test verifies the actual MySQL connection. Live HTTP adds evidence that the application works over a network socket. Neither check substitutes for running the real frontend or AI service.

Early MySQL checks failed when sandbox access prevented the Python process from reaching the local server. Running the same read-only checks in an approved context succeeded. The existing TestClient warning is tracked for dependency maintenance. The combined B1.6 runner also emitted a pytest warning because Uvicorn had imported anyio before pytest could rewrite its assertions.

The approved checkpoint `c594da4d16cb4224ce051ac623c2e561b2957c5c` was published on `origin/backend`. A branch isolates development, a commit records a reviewed snapshot and a push shares it. Teammates can fetch the branch and configure their own ignored environment file. Stage only reviewed files and check the staged diff before future commits. Combine Phase 1 and Phase 2 only after integration testing and approval.

## What remains

The [deferred integration register](B1.6-report.md#deferred-b15-integration-register) lists owners and completion evidence for React/Axios, browser CORS, AI startup, the AI health contract and backend-to-AI HTTP. These checks remain open. The remaining design work includes authentication lifecycle, role permissions and data ownership, model relationships, migrations, frontend and AI contracts, queue events, OCR and verification responses, and reminder behavior.

Independent backend Phase 2 work can begin after review and scope agreement. Select tasks with settled dependencies. Before feature implementation, map roles and ownership, agree schema and migration plans for affected data, use synthetic test data and set the necessary database grants. Confirm the team contract before implementing endpoints that other services will use.

## Viva questions and answers

1. **What did Phase 1 build?** A backend that starts, loads settings, connects to MySQL and exposes health checks.
2. **What does FastAPI do?** It maps requests to Python handlers, produces responses and generates an API schema.
3. **What does Uvicorn do?** It listens for HTTP connections and runs the ASGI application.
4. **Why create a virtual environment?** It isolates project packages from other Python installations.
5. **Why pin dependencies?** Team members can install the same versions and investigate differences more easily.
6. **What does pip check verify?** It checks installed package requirements for missing or incompatible dependencies.
7. **Why use Pydantic Settings?** It reads and validates values before the application uses them.
8. **Why keep an example environment file?** It shows which settings are needed while each developer supplies their own values locally.
9. **What is SecretStr?** It holds a secret and masks it in ordinary string representations.
10. **Why use a dedicated database account?** Its permissions can be limited to the work the application needs.
11. **What does PyMySQL do?** It communicates with the MySQL server from Python.
12. **What is the SQLAlchemy engine?** It manages access to a database through a driver and connection pool.
13. **Why use a connection pool?** Reusing connections avoids opening a new one for every operation.
14. **What does pool pre-ping check?** It tests whether a pooled connection is still usable before handing it out.
15. **What does a session manage?** It manages a unit of database work and its transaction lifecycle.
16. **What does SELECT 1 verify?** The server accepted a connection and executed a small query without requiring application tables.
17. **How do liveness and readiness differ?** Liveness checks the running application, and database readiness also checks the database.
18. **What does HTTP 503 mean here?** The API responded, but its database dependency is unavailable.
19. **What is an origin?** The scheme, host and port that identify the source of a browser request.
20. **What is a CORS preflight?** A browser OPTIONS request asking whether a proposed request is allowed.
21. **How do OpenAPI and Swagger UI relate?** OpenAPI describes the API, and Swagger UI displays the description interactively.
22. **Why mock database failures?** Mocks let us verify failure responses without taking a real database offline.
23. **Why run live tests as well?** They verify that real settings, network access, the driver and the database work together.
24. **What is a migration?** A versioned database schema change. Alembic is the planned tool for applying such changes.
25. **What is the difference between commit and push?** Commit saves a snapshot locally. Push transfers the commit to the shared remote.
26. **What still blocks combined merge readiness?** The open cross-service checks, combined integration testing and team approval.
