"""Pydantic v2 request/response schemas for the REST API."""

from __future__ import annotations

from pydantic import BaseModel, Field


# ── Health ──────────────────────────────────────────────────


class HealthResponse(BaseModel):
    status: str = "ok"
    neo4j: bool
    qdrant: bool


# ── Intent ──────────────────────────────────────────────────


class IntentRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)


class IntentResponse(BaseModel):
    objective: str
    domain_hint: str
    formalism: str
    transition_mode: str
    uncertainty_score: float
    wwwwwhs: dict[str, str]
    notes: list[str]


# ── Goals ───────────────────────────────────────────────────


class TickRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=2000)
    enforce_gate: bool = True


class RunRequest(BaseModel):
    goal: str = Field(..., min_length=1, max_length=2000)
    depth: int = Field(1, ge=1, le=8)


class OrchestrateRequest(BaseModel):
    seed: str = Field(..., min_length=1, max_length=2000)
    depth: int = Field(2, ge=1, le=6)
    breadth: int = Field(6, ge=1, le=12)


class CycleInfo(BaseModel):
    concept: str
    depth: int
    entity: int
    status: str
    neighbors: list[str] = []
    error: str | None = None


class OrchestrateResponse(BaseModel):
    run_id: str
    seed: str
    max_depth: int
    visited_count: int
    cycles: list[CycleInfo]


# ── Graph ───────────────────────────────────────────────────


class ConceptSummary(BaseModel):
    id: str
    label: str | None = None
    desc: str | None = None
    updated_at: str | None = None


class ConceptListResponse(BaseModel):
    concepts: list[ConceptSummary]
    total: int


class RelationInfo(BaseModel):
    source: str | None = None
    target: str | None = None
    relation: str | None = None
    goal: str | None = None
    run_id: str | None = None


class EpisodeInfo(BaseModel):
    status: str | None = None
    message: str | None = None
    timestamp: str | None = None
    depth: int | None = None


class ConceptDetailResponse(BaseModel):
    concept: str
    exists: bool
    label: str | None = None
    desc: str | None = None
    outgoing: list[RelationInfo] = []
    incoming: list[RelationInfo] = []
    episodes: list[EpisodeInfo] = []


class PathStep(BaseModel):
    source: str
    relation: str
    target: str


class PathResponse(BaseModel):
    source: str
    target: str
    found: bool
    steps: list[PathStep]


class GraphNode(BaseModel):
    id: str
    label: str | None = None
    desc: str | None = None


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class FullGraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


# ── Runs ────────────────────────────────────────────────────


class RunSummary(BaseModel):
    run_id: str
    goal: str | None = None
    updated_at: str | None = None
    episode_count: int = 0


class RunListResponse(BaseModel):
    runs: list[RunSummary]


class RunEpisode(BaseModel):
    id: str
    concept: str | None = None
    depth: int | None = None
    status: str | None = None
    message: str | None = None
    timestamp: str | None = None


class RunDetailResponse(BaseModel):
    run_id: str
    goal: str | None = None
    updated_at: str | None = None
    episodes: list[RunEpisode] = []


# ── WebSocket ───────────────────────────────────────────────


class WSAction(BaseModel):
    action: str
    seed: str = ""
    depth: int = 2
    breadth: int = 6


class WSEvent(BaseModel):
    type: str
    run_id: str | None = None
    concept: str | None = None
    depth: int | None = None
    status: str | None = None
    nodes_count: int | None = None
    visited_count: int | None = None
    error: str | None = None
