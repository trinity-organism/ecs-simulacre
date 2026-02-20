from collections.abc import Callable
from dataclasses import asdict
from datetime import datetime
from typing import Any
from uuid import uuid4

from ecs_simulacre.cmf import FundamentalIntentTranslator
from ecs_simulacre.config import Settings
from ecs_simulacre.ecs.components import Goal, IntentSpec, ProviderRoute, RunMeta, StructuredKnowledge, TraceLog
from ecs_simulacre.ecs.world import World
from ecs_simulacre.llm.providers import (
    AnthropicProvider,
    CLIProvider,
    GeminiProvider,
    OpenAIProvider,
    ProviderRegistry,
)
from ecs_simulacre.memory import Neo4jGraphStore, QdrantMemory
from ecs_simulacre.pipeline import PersistenceSystem, ResearchSystem, StructuringSystem
from ecs_simulacre.pipeline.parser import normalize_concept_id


class SimulacreEngine:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.world = World()
        self.intent_translator = FundamentalIntentTranslator()

        self.graph = Neo4jGraphStore(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
        )
        self.vector = QdrantMemory(
            url=settings.qdrant_url,
            collection=settings.qdrant_collection,
            embedding_size=settings.embedding_size,
        )
        self.providers = self._build_providers(settings)

        self.systems = [
            ResearchSystem(providers=self.providers),
            StructuringSystem(providers=self.providers),
            PersistenceSystem(graph=self.graph, vector=self.vector),
        ]

    @staticmethod
    def _build_providers(settings: Settings) -> ProviderRegistry:
        registry = ProviderRegistry()
        registry.register("gemini_cli", CLIProvider(name="gemini_cli", template=settings.gemini_cli_template))
        registry.register("claude_code_cli", CLIProvider(name="claude_code_cli", template=settings.claude_cli_template))
        registry.register("openai_api", OpenAIProvider(api_key=settings.openai_api_key))
        registry.register("anthropic_api", AnthropicProvider(api_key=settings.anthropic_api_key))
        registry.register("gemini_api", GeminiProvider(api_key=settings.google_api_key))
        return registry

    def close(self) -> None:
        self.graph.close()

    def ping(self) -> dict[str, bool]:
        return {
            "neo4j": self.graph.ping(),
            "qdrant": self.vector.ping(),
        }

    def create_goal_entity(self, goal_text: str, *, enforce_gate: bool = True) -> int:
        translation = self.intent_translator.translate(goal_text)
        frame = self.intent_translator.to_wwwwhs(translation)
        collaboration_hints = [
            "Use relevant skills before broad exploration.",
            "Delegate specialized tasks to teammate agents when domain-specific.",
            "Spawn contextual subagents for retrieval, validation, and execution separation.",
            "Return self-improvement notes for next cycle.",
        ]
        if enforce_gate and self.settings.enforce_intent_translation:
            if translation.uncertainty_score > self.settings.intent_uncertainty_threshold:
                raise ValueError(
                    "Intent translation uncertainty is too high. "
                    f"score={translation.uncertainty_score:.2f} threshold={self.settings.intent_uncertainty_threshold:.2f}. "
                    "Clarify ontology (state variables/parameters), formalism, and desired transitions."
                )

        entity = self.world.create_entity()
        self.world.add_component(entity, Goal(text=goal_text))
        self.world.add_component(
            entity,
            IntentSpec(
                objective=translation.objective,
                domain_hint=translation.ontology.domain_hint,
                formalism=translation.transition.formalism,
                transition_mode=translation.transition.transition_mode,
                uncertainty_score=translation.uncertainty_score,
                ontology_state_vars=list(translation.ontology.state_variables),
                ontology_params=list(translation.ontology.parameters),
                feedback_loops=list(translation.transition.feedback_loops),
                wwwwwhs=asdict(frame),
                collaboration_hints=collaboration_hints,
                notes=list(translation.notes),
            ),
        )
        self.world.add_component(
            entity,
            ProviderRoute(
                researcher=self.settings.research_provider,
                structurer=self.settings.structure_provider,
            ),
        )
        self.world.add_component(entity, TraceLog())
        return entity

    def create_run_entity(
        self,
        goal_text: str,
        *,
        run_id: str,
        seed: str,
        depth: int,
        parent: str | None,
        enforce_gate: bool = False,
    ) -> int:
        entity = self.create_goal_entity(goal_text, enforce_gate=enforce_gate)
        self.world.add_component(
            entity,
            RunMeta(
                run_id=run_id,
                depth=depth,
                seed=seed,
                parent=parent,
            ),
        )
        return entity

    def tick(self, entity: int) -> dict:
        for system in self.systems:
            system.run(self.world)
        return self.snapshot(entity)

    def run(self, goal: str, depth: int = 1) -> dict:
        entity = self.create_goal_entity(goal, enforce_gate=True)
        depth = max(depth, 1)
        for _ in range(depth):
            self.tick(entity)
        return self.snapshot(entity)

    def orchestrate(
        self,
        seed: str,
        depth: int = 2,
        breadth: int = 6,
        on_cycle: Callable[[dict[str, Any]], None] | None = None,
    ) -> dict:
        run_id = f"run_{datetime.utcnow().strftime('%Y%m%dT%H%M%S')}_{uuid4().hex[:8]}"
        queue: list[tuple[str, int, str | None]] = [(seed, 0, None)]
        visited: set[str] = set()
        cycles: list[dict] = []

        if on_cycle:
            on_cycle({"type": "started", "run_id": run_id})

        while queue:
            concept, level, parent = queue.pop(0)
            concept_id = normalize_concept_id(concept)
            if not concept_id or concept_id in visited:
                continue
            visited.add(concept_id)

            if on_cycle:
                on_cycle({"type": "cycle_start", "concept": concept_id, "depth": level})

            entity = self.create_run_entity(
                goal_text=concept,
                run_id=run_id,
                seed=seed,
                depth=level,
                parent=parent,
                enforce_gate=(level == 0),
            )

            try:
                snapshot = self.tick(entity)
                knowledge = self.world.get_component(entity, StructuredKnowledge)
                neighbors = self._derive_neighbors(knowledge, concept_id, breadth)
                if level < depth:
                    for neighbor in neighbors:
                        nid = normalize_concept_id(neighbor)
                        if nid and nid not in visited:
                            queue.append((neighbor, level + 1, concept))

                self.graph.record_episode(
                    run_id=run_id,
                    concept=concept,
                    depth=level,
                    status="SUCCESS",
                    message=f"learned_nodes={len(knowledge.nodes)} learned_edges={len(knowledge.edges)}",
                    parent=parent,
                )
                cycles.append(
                    {
                        "concept": concept_id,
                        "depth": level,
                        "entity": entity,
                        "status": "SUCCESS",
                        "neighbors": neighbors,
                        "snapshot": snapshot,
                    }
                )
                if on_cycle:
                    on_cycle({
                        "type": "cycle_complete",
                        "concept": concept_id,
                        "depth": level,
                        "status": "SUCCESS",
                        "nodes_count": len(knowledge.nodes),
                    })
            except Exception as exc:
                error_msg = str(exc)
                self.graph.record_episode(
                    run_id=run_id,
                    concept=concept,
                    depth=level,
                    status="FAILURE",
                    message=error_msg,
                    parent=parent,
                )
                cycles.append(
                    {
                        "concept": concept_id,
                        "depth": level,
                        "entity": entity,
                        "status": "FAILURE",
                        "error": error_msg,
                    }
                )
                if on_cycle:
                    on_cycle({
                        "type": "cycle_complete",
                        "concept": concept_id,
                        "depth": level,
                        "status": "FAILURE",
                        "error": error_msg,
                    })

        return {
            "run_id": run_id,
            "seed": seed,
            "max_depth": depth,
            "visited_count": len(visited),
            "cycles": cycles,
        }

    @staticmethod
    def _derive_neighbors(knowledge: StructuredKnowledge | None, current_id: str, breadth: int) -> list[str]:
        if not knowledge:
            return []
        out: list[str] = []
        for node in knowledge.nodes:
            node_id = normalize_concept_id(str(node.get("id", "")))
            if not node_id or node_id == current_id:
                continue
            out.append(node_id)
            if len(out) >= max(1, breadth):
                break
        return out

    def snapshot(self, entity: int) -> dict:
        raw = self.world.snapshot(entity)
        serializable = {"entity": entity}
        for key, value in raw.items():
            if key == "entity":
                continue
            if hasattr(value, "__dataclass_fields__"):
                serializable[key] = asdict(value)
            else:
                serializable[key] = value
        return serializable
