from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


def utc_now() -> str:
    return datetime.utcnow().isoformat() + "Z"


@dataclass
class Goal:
    text: str


@dataclass
class IntentSpec:
    objective: str
    domain_hint: str
    formalism: str
    transition_mode: str
    uncertainty_score: float
    ontology_state_vars: list[str] = field(default_factory=list)
    ontology_params: list[str] = field(default_factory=list)
    feedback_loops: list[str] = field(default_factory=list)
    wwwwwhs: dict[str, str] = field(default_factory=dict)
    collaboration_hints: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class ProviderRoute:
    researcher: str = "gemini_cli"
    structurer: str = "claude_code_cli"


@dataclass
class RawResearch:
    content: str


@dataclass
class ResearchEvidence:
    source_provider: str
    structurer_provider: str
    prompt: str
    source_excerpt: str
    observed_at: str


@dataclass
class StructuredKnowledge:
    nodes: list[dict[str, Any]] = field(default_factory=list)
    edges: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class RunMeta:
    run_id: str
    depth: int
    seed: str
    parent: str | None = None


@dataclass
class PersistenceState:
    graph_written: bool = False
    vector_written: bool = False
    timestamp: str | None = None


@dataclass
class TraceLog:
    events: list[str] = field(default_factory=list)

    def add(self, msg: str) -> None:
        self.events.append(f"{utc_now()} | {msg}")
