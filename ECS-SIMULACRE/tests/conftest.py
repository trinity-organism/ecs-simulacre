"""Shared test fixtures for API tests."""

from contextlib import asynccontextmanager
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.routers import goals, graph, health, intent, runs


def _build_test_app() -> FastAPI:
    """Build a FastAPI app without lifespan (no real Neo4j/Qdrant connections)."""

    @asynccontextmanager
    async def _noop_lifespan(app):
        yield

    application = FastAPI(lifespan=_noop_lifespan)
    application.include_router(health.router)
    application.include_router(intent.router)
    application.include_router(goals.router)
    application.include_router(graph.router)
    application.include_router(runs.router)
    return application


@pytest.fixture()
def mock_engine():
    engine = MagicMock()
    engine.ping.return_value = {"neo4j": True, "qdrant": True}
    return engine


@pytest.fixture()
def app(mock_engine):
    application = _build_test_app()
    application.dependency_overrides[get_engine] = lambda: mock_engine
    yield application
    application.dependency_overrides.clear()


@pytest.fixture()
def client(app):
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
