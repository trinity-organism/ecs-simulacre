"""Run history endpoints."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.schemas import (
    RunDetailResponse,
    RunEpisode,
    RunListResponse,
    RunSummary,
)

router = APIRouter(prefix="/api/runs", tags=["runs"])


@router.get("", response_model=RunListResponse)
async def list_runs(
    limit: int = Query(20, ge=1, le=100),
    engine=Depends(get_engine),
) -> RunListResponse:
    try:
        data = await asyncio.to_thread(engine.graph.list_runs, limit)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    return RunListResponse(runs=[RunSummary(**r) for r in data])


@router.get("/{run_id}", response_model=RunDetailResponse)
async def get_run(run_id: str, engine=Depends(get_engine)) -> RunDetailResponse:
    try:
        data = await asyncio.to_thread(engine.graph.get_run_detail, run_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    if data is None:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    return RunDetailResponse(
        run_id=data["run_id"],
        goal=data.get("goal"),
        updated_at=data.get("updated_at"),
        episodes=[RunEpisode(**e) for e in data.get("episodes", [])],
    )
