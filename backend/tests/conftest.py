import os
from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import (
    TestClient,
)
from sqlalchemy import delete
from sqlalchemy.orm import Session

os.environ["APP_ENV"] = "test"
os.environ["APP_DEBUG"] = "false"


from app.core.config import settings
from app.db.session import (
    SessionLocal,
    engine,
)
from app.main import app
from app.models import (
    KnowledgeArticle,
    RetrievedArticle,
    Ticket,
    TicketAnalysis,
)

BACKEND_DIRECTORY = Path(__file__).resolve().parents[1]


def clean_test_data() -> None:
    with SessionLocal() as database:
        database.execute(delete(RetrievedArticle))

        database.execute(delete(TicketAnalysis))

        database.execute(delete(KnowledgeArticle))

        database.execute(delete(Ticket))

        database.commit()


@pytest.fixture(
    scope="session",
    autouse=True,
)
def migrate_test_database() -> Generator[
    None,
    None,
    None,
]:
    expected_database = settings.mysql_test_database

    actual_database = engine.url.database

    if actual_database != expected_database:
        raise RuntimeError(
            "Tests refused to start because "
            f"the active database is "
            f"'{actual_database}', not "
            f"'{expected_database}'."
        )

    alembic_configuration = Config(str(BACKEND_DIRECTORY / "alembic.ini"))

    alembic_configuration.set_main_option(
        "script_location",
        str(BACKEND_DIRECTORY / "migrations"),
    )

    command.upgrade(
        alembic_configuration,
        "head",
    )

    yield


@pytest.fixture(
    autouse=True,
)
def reset_database(
    migrate_test_database: None,
) -> Generator[
    None,
    None,
    None,
]:
    clean_test_data()

    yield

    clean_test_data()


@pytest.fixture
def client() -> Generator[
    TestClient,
    None,
    None,
]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db_session() -> Generator[
    Session,
    None,
    None,
]:
    database = SessionLocal()

    try:
        yield database

    finally:
        database.rollback()
        database.close()
