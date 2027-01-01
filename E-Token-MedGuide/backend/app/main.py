"""FastAPI application and service health checks."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import check_database_connection

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, debug=settings.DEBUG)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


@app.get(f"{settings.API_V1_PREFIX.rstrip('/')}/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    f"{settings.API_V1_PREFIX.rstrip('/')}/health/database",
    tags=["health"],
    responses={503: {"description": "Database unavailable"}},
)
def database_readiness() -> dict[str, str]:
    if not check_database_connection():
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ok", "database": "connected"}
