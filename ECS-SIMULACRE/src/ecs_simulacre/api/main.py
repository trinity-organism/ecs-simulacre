"""FastAPI application factory with lifespan management."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ecs_simulacre.api.deps import close_engine, init_engine
from ecs_simulacre.api.routers import graph, goals, health, intent, runs, ws
from ecs_simulacre.app import SimulacreEngine
from ecs_simulacre.config import get_settings


@asynccontextmanager
async def lifespan(application: FastAPI):
    settings = get_settings()
    engine = SimulacreEngine(settings)
    init_engine(engine)
    yield
    close_engine()


def create_app() -> FastAPI:
    application = FastAPI(
        title="ECS-SIMULACRE API",
        version="0.1.0",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router)
    application.include_router(intent.router)
    application.include_router(goals.router)
    application.include_router(graph.router)
    application.include_router(runs.router)
    application.include_router(ws.router)

    return application


app = create_app()
