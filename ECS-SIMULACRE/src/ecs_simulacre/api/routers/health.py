"""Health-check endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(engine=Depends(get_engine)) -> HealthResponse:
    status = engine.ping()
    return HealthResponse(neo4j=status["neo4j"], qdrant=status["qdrant"])
