"""Offline foundation tests plus an explicitly enabled, read-only MySQL test."""

import os
from unittest.mock import MagicMock

import pytest
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase, Session

from app.core import database
from app.core.config import Settings


def test_url_preserves_special_characters():
    config = Settings(
        _env_file=None, DB_HOST="test.invalid", DB_PORT=3307,
        DB_USER="synthetic-user", DB_NAME="synthetic_db",
        DB_PASSWORD=SecretStr("synthetic@:/?#%password"),
    )
    url = database.build_database_url(config)
    assert url.drivername == "mysql+pymysql"
    assert url.host == "test.invalid"
    assert url.port == 3307
    assert url.database == "synthetic_db"
    assert url.username == "synthetic-user"
    assert url.password == config.DB_PASSWORD.get_secret_value()
    assert url.query["charset"] == "utf8mb4"
    assert url.password not in str(url)
    assert url.password not in repr(config)


def test_engine_and_session_factory():
    assert database.engine.dialect.name == "mysql"
    assert database.engine.dialect.driver == "pymysql"
    assert database.engine.pool._pre_ping is True
    assert database.engine.echo is False
    assert database.engine.hide_parameters is True
    with database.SessionLocal() as session:
        assert isinstance(session, Session)
        assert session.bind is database.engine
        assert session.autoflush is False


def test_base_has_no_tables():
    assert issubclass(database.Base, DeclarativeBase)
    assert len(database.Base.metadata.tables) == 0


@pytest.mark.parametrize("failure", [False, True])
def test_dependency_closes_session(monkeypatch, failure):
    session = MagicMock()
    session.__enter__.return_value = session
    factory = MagicMock(return_value=session)
    monkeypatch.setattr(database, "SessionLocal", factory)
    dependency = database.get_db()
    assert next(dependency) is session
    if failure:
        with pytest.raises(ValueError, match="synthetic failure"):
            dependency.throw(ValueError("synthetic failure"))
    else:
        with pytest.raises(StopIteration):
            next(dependency)
    session.__exit__.assert_called_once()
    session.commit.assert_not_called()


def test_dependency_returns_connection_to_pool(monkeypatch):
    # Actual SQLAlchemy session lifecycle, using in-memory SQLite, not MySQL.
    from sqlalchemy import text
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import QueuePool

    local_engine = create_engine("sqlite://", poolclass=QueuePool)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=local_engine))
    try:
        dependency = database.get_db()
        session = next(dependency)
        assert session.execute(text("SELECT 1")).scalar_one() == 1
        assert local_engine.pool.checkedout() == 1
        dependency.close()
        assert local_engine.pool.checkedout() == 0
    finally:
        local_engine.dispose()


@pytest.mark.parametrize("result, expected", [(1, True), (0, False)])
def test_connectivity_probe_mocked(monkeypatch, result, expected):
    engine = MagicMock()
    connection = engine.connect.return_value.__enter__.return_value
    connection.execute.return_value.scalar_one.return_value = result
    monkeypatch.setattr(database, "engine", engine)
    assert database.check_database_connection() is expected
    statement = connection.execute.call_args.args[0]
    assert str(statement) == "SELECT 1"
    engine.connect.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize("during_query", [False, True])
def test_connection_failure_is_safe(monkeypatch, during_query, caplog):
    engine = MagicMock()
    error = OperationalError("SELECT 1", {}, Exception("synthetic-secret"))
    if during_query:
        engine.connect.return_value.__enter__.return_value.execute.side_effect = error
    else:
        engine.connect.side_effect = error
    monkeypatch.setattr(database, "engine", engine)
    assert database.check_database_connection() is False
    assert "synthetic-secret" not in caplog.text
    if during_query:
        engine.connect.return_value.__exit__.assert_called_once()


def test_missing_authentication_extra_is_safe(monkeypatch):
    engine = MagicMock()
    engine.connect.side_effect = RuntimeError("authentication extra required")
    monkeypatch.setattr(database, "engine", engine)
    assert database.check_database_connection() is False


@pytest.mark.skipif(
    os.environ.get("RUN_MYSQL_LIVE_TEST") != "1",
    reason="Live MySQL requires configured local credentials and explicit opt-in",
)
def test_live_mysql_select_one():
    # No mocks or SQLite: this uses the configured MySQL engine and SELECT 1.
    assert database.check_database_connection(), "MySQL SELECT 1 failed (details hidden)"
