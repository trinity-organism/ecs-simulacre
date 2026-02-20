"""Graph exploration endpoints."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.schemas import (
    ConceptDetailResponse,
    ConceptListResponse,
    ConceptSummary,
    FullGraphResponse,
    GraphEdge,
    GraphNode,
    PathResponse,
    PathStep,
)

router = APIRouter(prefix="/api/graph", tags=["graph"])


@router.get("/concepts", response_model=ConceptListResponse)
async def list_concepts(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    engine=Depends(get_engine),
) -> ConceptListResponse:
    try:
        data = await asyncio.to_thread(engine.graph.list_concepts, limit, offset)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    return ConceptListResponse(
        concepts=[ConceptSummary(**c) for c in data["concepts"]],
        total=data["total"],
    )


@router.get("/concept/{concept_id}", response_model=ConceptDetailResponse)
async def get_concept(concept_id: str, engine=Depends(get_engine)) -> ConceptDetailResponse:
    try:
        data = await asyncio.to_thread(engine.graph.explain_concept, concept_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    if not data.get("exists"):
        raise HTTPException(status_code=404, detail=f"Concept '{concept_id}' not found")
    return ConceptDetailResponse(**data)


@router.get("/path", response_model=PathResponse)
async def find_path(
    source: str = Query(...),
    target: str = Query(...),
    max_hops: int = Query(4, ge=1, le=8),
    engine=Depends(get_engine),
) -> PathResponse:
    try:
        data = await asyncio.to_thread(engine.graph.explain_path, source, target, max_hops)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    return PathResponse(
        source=data["source"],
        target=data["target"],
        found=data["found"],
        steps=[PathStep(**s) for s in data["steps"]],
    )


@router.get("/full", response_model=FullGraphResponse)
async def full_graph(
    limit: int = Query(200, ge=1, le=1000),
    engine=Depends(get_engine),
) -> FullGraphResponse:
    try:
        data = await asyncio.to_thread(engine.graph.export_subgraph, limit)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Neo4j unavailable: {exc}") from exc
    return FullGraphResponse(
        nodes=[GraphNode(**n) for n in data["nodes"]],
        edges=[GraphEdge(**e) for e in data["edges"]],
    )
