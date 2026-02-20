from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class WWWWWHSFrame:
    who: str
    what: str
    why: str
    where: str
    when: str
    how: str
    safety: str


@dataclass
class ContextBlock:
    block_id: str
    source: str
    content: str
    rank: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TokenReport:
    tokens: int
    encoding: str
    estimated: bool


@dataclass(frozen=True)
class RouteDecision:
    planner_provider: str
    executor_provider: str
    reasoning_effort: str
    rationale: str


@dataclass(frozen=True)
class EvidenceValidation:
    total_claims: int
    grounded_claims: int
    grounded_claim_rate: float
    missing_sources: list[int]

