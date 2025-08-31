import asyncio
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(
        "sqlite+pysqlite:///:memory:",
        future=True,
        connect_args={"check_same_thread": False},
    )
    return eng


@pytest.fixture(scope="function")
def connection(engine):
    conn = engine.connect()
    Base.metadata.create_all(bind=conn)
    yield conn
    conn.close()


@pytest.fixture()
def db_session(connection):
    TestingSessionLocal = sessionmaker(
        bind=connection, autoflush=False, autocommit=False
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session, monkeypatch):
    # Create a test app with mocked lifespan to avoid real DB connections
    from fastapi import FastAPI
    from app.main import (
        parse_single,
        parse_batch,
        list_all,
        parse_single_download,
        parse_batch_download,
        list_all_download,
    )

    async def mock_lifespan(app):
        yield

    test_app = FastAPI(title="Test Wikipedia Parser API", lifespan=mock_lifespan)
    test_app.add_api_route("/parse", parse_single, methods=["GET"])
    test_app.add_api_route("/parse-batch", parse_batch, methods=["POST"])
    test_app.add_api_route("/articles", list_all, methods=["GET"])
    test_app.add_api_route("/parse/download", parse_single_download, methods=["GET"])
    test_app.add_api_route(
        "/parse-batch/download", parse_batch_download, methods=["POST"]
    )
    test_app.add_api_route("/articles/download", list_all_download, methods=["GET"])

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    test_app.dependency_overrides[get_db] = override_get_db
    with TestClient(test_app) as c:
        yield c
    test_app.dependency_overrides.clear()
