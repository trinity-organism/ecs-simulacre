import logging
from dataclasses import dataclass

from ecs_simulacre.ecs.components import (
    Goal,
    IntentSpec,
    PersistenceState,
    ProviderRoute,
    RawResearch,
    ResearchEvidence,
    RunMeta,
    StructuredKnowledge,
    TraceLog,
    utc_now,
)
from ecs_simulacre.ecs.world import World
from ecs_simulacre.llm.providers import ProviderRegistry
from ecs_simulacre.memory import Neo4jGraphStore, QdrantMemory
from ecs_simulacre.pipeline.parser import enrich_structured_payload, extract_json_block, fallback_structuring
from ecs_simulacre.pipeline.prompts import load_prompt

logger = logging.getLogger(__name__)


class System:
    def run(self, world: World) -> None:
        raise NotImplementedError


@dataclass
class ResearchSystem(System):
    providers: ProviderRegistry

    def run(self, world: World) -> None:
        template = load_prompt("research_prompt.txt")
        for entity in world.entities_with(Goal, ProviderRoute, TraceLog):
            if world.has_component(entity, RawResearch):
                continue

            goal = world.get_component(entity, Goal)
            route = world.get_component(entity, ProviderRoute)
            trace = world.get_component(entity, TraceLog)
            intent = world.get_component(entity, IntentSpec)

            prompt = template.format(goal=goal.text, **_intent_prompt_context(intent))
            raw = self.providers.generate(route.researcher, prompt)
            observed_at = utc_now()
            world.add_component(entity, RawResearch(content=raw))
            world.add_component(
                entity,
                ResearchEvidence(
                    source_provider=route.researcher,
                    structurer_provider=route.structurer,
                    prompt=prompt,
                    source_excerpt=raw[:400],
                    observed_at=observed_at,
                ),
            )
            trace.add(f"research via {route.researcher}")
            logger.info("[research] entity=%s provider=%s", entity, route.researcher)


@dataclass
class StructuringSystem(System):
    providers: ProviderRegistry

    def run(self, world: World) -> None:
        template = load_prompt("structure_prompt.txt")
        for entity in world.entities_with(RawResearch, ProviderRoute, TraceLog, ResearchEvidence):
            if world.has_component(entity, StructuredKnowledge):
                continue

            raw = world.get_component(entity, RawResearch)
            route = world.get_component(entity, ProviderRoute)
            evidence = world.get_component(entity, ResearchEvidence)
            trace = world.get_component(entity, TraceLog)
            run_meta = world.get_component(entity, RunMeta)
            intent = world.get_component(entity, IntentSpec)

            prompt = template.format(raw_text=raw.content, **_intent_prompt_context(intent))
            response = self.providers.generate(route.structurer, prompt)
            structured = extract_json_block(response)
            if not structured["nodes"]:
                structured = fallback_structuring(raw.content)
            structured = enrich_structured_payload(
                structured,
                source_provider=evidence.source_provider,
                structurer_provider=evidence.structurer_provider,
                observed_at=evidence.observed_at,
                run_id=run_meta.run_id if run_meta else None,
                source_excerpt=evidence.source_excerpt,
            )

            world.add_component(
                entity,
                StructuredKnowledge(nodes=structured["nodes"], edges=structured["edges"]),
            )
            trace.add(f"structured via {route.structurer}")
            logger.info("[structure] entity=%s provider=%s nodes=%s edges=%s", entity, route.structurer, len(structured["nodes"]), len(structured["edges"]))


@dataclass
class PersistenceSystem(System):
    graph: Neo4jGraphStore
    vector: QdrantMemory

    def run(self, world: World) -> None:
        for entity in world.entities_with(Goal, StructuredKnowledge, TraceLog):
            state = world.get_component(entity, PersistenceState)
            if state and state.graph_written and state.vector_written:
                continue

            goal = world.get_component(entity, Goal)
            knowledge = world.get_component(entity, StructuredKnowledge)
            trace = world.get_component(entity, TraceLog)
            run_meta = world.get_component(entity, RunMeta)

            self.graph.upsert_knowledge(
                goal.text,
                knowledge.nodes,
                knowledge.edges,
                run_id=run_meta.run_id if run_meta else None,
            )
            text_payloads = [f"{node['id']} {node.get('desc', '')}" for node in knowledge.nodes]
            self.vector.upsert_texts(goal.text, text_payloads)

            next_state = PersistenceState(graph_written=True, vector_written=True, timestamp=utc_now())
            world.add_component(entity, next_state)
            trace.add("persisted graph+vector")
            logger.info("[persist] entity=%s complete", entity)


def _intent_prompt_context(intent: IntentSpec | None) -> dict[str, str]:
    if intent is None:
        return {
            "objective": "Not specified",
            "domain_hint": "general_simulacre",
            "formalism": "hybrid_state_space",
            "transition_mode": "hybrid",
            "uncertainty_score": "1.00",
            "ontology_state_vars": "state_primary, state_secondary",
            "ontology_params": "alpha, beta",
            "feedback_loops": "negative",
            "wwwwhs": "- Who: EGO\n- What: undefined\n- Why: undefined\n- Where: local\n- When: now\n- How: fallback\n- Safety: no unsafe action",
            "collaboration_hints": "- Use available skills\n- Ask teammate agents for specialized tasks\n- Use contextual subagents where useful",
            "notes": "- No translator context available.",
        }

    wwwwwhs_lines = []
    for key in ("who", "what", "why", "where", "when", "how", "safety"):
        value = intent.wwwwwhs.get(key, "")
        wwwwwhs_lines.append(f"- {key.capitalize()}: {value}")

    return {
        "objective": intent.objective,
        "domain_hint": intent.domain_hint,
        "formalism": intent.formalism,
        "transition_mode": intent.transition_mode,
        "uncertainty_score": f"{intent.uncertainty_score:.2f}",
        "ontology_state_vars": ", ".join(intent.ontology_state_vars) or "none",
        "ontology_params": ", ".join(intent.ontology_params) or "none",
        "feedback_loops": ", ".join(intent.feedback_loops) or "negative",
        "wwwwhs": "\n".join(wwwwwhs_lines),
        "collaboration_hints": "\n".join(f"- {line}" for line in intent.collaboration_hints),
        "notes": "\n".join(f"- {line}" for line in intent.notes),
    }
