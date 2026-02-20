"""Goal execution endpoints: tick, run, orchestrate."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.schemas import (
    CycleInfo,
    OrchestrateRequest,
    OrchestrateResponse,
    RunRequest,
    TickRequest,
)

router = APIRouter(prefix="/api/goals", tags=["goals"])


@router.post("/tick")
async def goal_tick(body: TickRequest, engine=Depends(get_engine)) -> dict:
    try:
        entity = await asyncio.to_thread(
            engine.create_goal_entity, body.goal, enforce_gate=body.enforce_gate
        )
        snapshot = await asyncio.to_thread(engine.tick, entity)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return snapshot


@router.post("/run")
async def goal_run(body: RunRequest, engine=Depends(get_engine)) -> dict:
    try:
        snapshot = await asyncio.to_thread(engine.run, body.goal, body.depth)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return snapshot


@router.post("/orchestrate", response_model=OrchestrateResponse)
async def goal_orchestrate(
    body: OrchestrateRequest, engine=Depends(get_engine)
) -> OrchestrateResponse:
    try:
        result = await asyncio.to_thread(
            engine.orchestrate, body.seed, body.depth, body.breadth
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    cycles = []
    for c in result.get("cycles", []):
        cycles.append(
            CycleInfo(
                concept=c.get("concept", ""),
                depth=c.get("depth", 0),
                entity=c.get("entity", 0),
                status=c.get("status", "UNKNOWN"),
                neighbors=c.get("neighbors", []),
                error=c.get("error"),
            )
        )

    return OrchestrateResponse(
        run_id=result["run_id"],
        seed=result["seed"],
        max_depth=result["max_depth"],
        visited_count=result["visited_count"],
        cycles=cycles,
    )
