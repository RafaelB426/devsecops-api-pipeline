import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import delete, make_url
from sqlalchemy.orm import Session

from app.database import get_engine
from app.main import app
from app.models import TelemetryEvent

TEST_API_KEY = "test-only-key-" + "x" * 32


@pytest.fixture(scope="session")
def alembic_config():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.exit("Set TEST_DATABASE_URL to run the tests", returncode=1)
    # The tests delete rows, so refuse to touch anything but a test database.
    if not (make_url(url).database or "").endswith("_test"):
        pytest.exit("TEST_DATABASE_URL must name a database ending in _test", returncode=1)
    os.environ["DATABASE_URL"] = url
    get_engine.cache_clear()
    config = Config("alembic.ini")
    command.upgrade(config, "head")
    return config


@pytest.fixture
def session(alembic_config):
    with Session(get_engine()) as session:
        session.execute(delete(TelemetryEvent))
        session.commit()
        yield session


@pytest.fixture
def anonymous_client(session, monkeypatch):
    monkeypatch.setenv("API_KEY", TEST_API_KEY)
    return TestClient(app)


@pytest.fixture
def client(anonymous_client):
    anonymous_client.headers["X-API-Key"] = TEST_API_KEY
    return anonymous_client
