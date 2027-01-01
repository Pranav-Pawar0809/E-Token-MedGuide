# AGENTS.md — Backend (E-TOKEN MedGuide)

Backend-specific instructions for **E-TOKEN MedGuide**. Follow the shared rules in the root `AGENTS.md` alongside this file.

---

## 1. Technology Stack

- **Language & Framework:** Python, FastAPI
- **Database & Migrations:** MySQL, SQLAlchemy, Alembic
- **Validation & Real-Time:** Pydantic, WebSockets
- **Authentication:** JWT authentication
- **Testing:** Pytest

---

## 2. Backend Responsibilities

- Backend architecture and configuration.
- Database design, connections, and migrations.
- User authentication and role-based authorization.
- Hospital, department, and doctor management.
- Digital token generation and queue management.
- Real-time queue updates through WebSockets.
- Frontend API integration.
- Backend–AI service integration.
- Medicine verification result management.
- Prescription and medication schedule management.
- Medication reminders and notifications.
- API security, validation, and testing.

---

## 3. Development Rules

- Work on the `backend` branch and modify only the `backend/` directory.
- Preserve existing working code and folder structure.
- Maintain an isolated Python virtual environment and `requirements.txt`.
- Use environment variables for application configuration and credentials.
- Use SQLAlchemy for database operations and Alembic for migrations.
- Separate API routes, models, schemas, services, and database logic.
- Use Pydantic for request and response validation.
- Follow agreed frontend–backend and backend–AI API contracts.
- Use `/api/v1` for versioned application endpoints.
- Use appropriate HTTP status codes and consistent error handling.
- Configure CORS with explicitly permitted origins.
- Implement secure password hashing, JWT validation, and role-based access when authentication is in scope.
- Enforce authorization and patient data ownership on the server.
- Never expose database credentials, secret keys, or patient data.
- Never commit `.env` files or virtual environments.
- Do not perform destructive database operations without approval.
- Use synthetic test data and separate test databases.
- Divide each phase into 5–6 focused milestones; implement, test, and review one milestone at a time.
- Never commit, push, or merge without explicit permission.
- Keep AI responses focused and report actual test results.

---

## 4. Phase 1 — Project Foundation

- **B1.1:** Audit existing backend, configure Python virtual environment, and verify dependencies.
- **B1.2:** Configure environment variables and application settings.
- **B1.3:** Establish MySQL connection and SQLAlchemy foundation.
- **B1.4:** Verify FastAPI startup, create health check endpoints, and configure CORS.
- **B1.5:** Implement foundation tests and verify frontend–backend and backend–AI communication.
- **B1.6:** Complete documentation, final audit, and merge readiness review.

**Phase 1 completion criteria:** FastAPI starts successfully, MySQL connectivity is verified, health endpoints respond correctly, permitted frontend requests work, basic backend–AI communication is tested, and relevant tests pass.

Authentication, hospital management, token booking, and other application features are reserved for subsequent phases.
