from ecs_simulacre.ecs.components import IntentSpec
from ecs_simulacre.pipeline.systems import _intent_prompt_context


def test_intent_prompt_context_fallback() -> None:
    ctx = _intent_prompt_context(None)
    assert "Who: EGO" in ctx["wwwwhs"]
    assert "Use available skills" in ctx["collaboration_hints"]
    assert ctx["formalism"] == "hybrid_state_space"


def test_intent_prompt_context_with_spec() -> None:
    spec = IntentSpec(
        objective="Build simulacre",
        domain_hint="social_system",
        formalism="markov_chain",
        transition_mode="stochastic",
        uncertainty_score=0.42,
        ontology_state_vars=["state_a", "state_b"],
        ontology_params=["alpha", "beta"],
        feedback_loops=["positive"],
        wwwwwhs={
            "who": "EGO",
            "what": "Build",
            "why": "Test",
            "where": "/repo",
            "when": "now",
            "how": "flow",
            "safety": "safe",
        },
        collaboration_hints=["Use skills", "Use teammate agents"],
        notes=["note one"],
    )
    ctx = _intent_prompt_context(spec)
    assert ctx["objective"] == "Build simulacre"
    assert ctx["formalism"] == "markov_chain"
    assert "Who: EGO" in ctx["wwwwhs"]
    assert "Use skills" in ctx["collaboration_hints"]

