from ecs_simulacre.oracle_narrator import build_analysis, build_narration


def test_build_analysis_extracts_core_fields() -> None:
    chat = """
    Mission: Stabiliser l'orchestration.
    Decision: GO si healthcheck vert.
    Risque: timeout sur MORPHEUS.
    Next step: relancer wakeup puis verifier.
    Run command: wakeup --no-attach trinity
    """
    bundle = build_analysis(chat)
    assert "Mission" in bundle.objective
    assert any("wakeup" in item.lower() for item in bundle.actions)
    assert any("timeout" in item.lower() for item in bundle.risks)
    assert any("next" in item.lower() or "prochaine" in item.lower() for item in bundle.next_steps)


def test_build_narration_contains_objective() -> None:
    bundle = build_analysis("Objective: Build a deterministic pipeline.\n")
    narration = build_narration(bundle)
    assert "Resume pour Neo" in narration
    assert "Objective:" in narration

