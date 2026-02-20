"""Tests for goals and intent endpoints."""

from unittest.mock import MagicMock, patch


def _setup_intent_mock(mock_engine):
    """Configure intent translator mocks on the engine."""
    translation = MagicMock()
    translation.objective = "Test objective"
    translation.ontology.domain_hint = "cognitive_science"
    translation.transition.formalism = "state_machine"
    translation.transition.transition_mode = "exploration"
    translation.uncertainty_score = 0.3
    translation.notes = ["note1"]
    mock_engine.intent_translator.translate.return_value = translation
    mock_engine.intent_translator.to_wwwwhs.return_value = MagicMock()


def _setup_goal_mocks(mock_engine):
    """Configure goal execution mocks."""
    mock_engine.create_goal_entity.return_value = 1
    mock_engine.tick.return_value = {"entity": 1, "Goal": {"text": "test"}}
    mock_engine.run.return_value = {"entity": 1, "Goal": {"text": "test"}}
    mock_engine.orchestrate.return_value = {
        "run_id": "run_test_001",
        "seed": "consciousness",
        "max_depth": 2,
        "visited_count": 3,
        "cycles": [
            {
                "concept": "CONSCIOUSNESS",
                "depth": 0,
                "entity": 1,
                "status": "SUCCESS",
                "neighbors": ["AWARENESS"],
                "snapshot": {},
            }
        ],
    }


# ── Tick ────────────────────────────────────────────────────


def test_tick_success(client, mock_engine):
    _setup_goal_mocks(mock_engine)
    resp = client.post("/api/goals/tick", json={"goal": "Build knowledge graph"})
    assert resp.status_code == 200
    mock_engine.create_goal_entity.assert_called_once()
    mock_engine.tick.assert_called_once()


def test_tick_gate_blocks(client, mock_engine):
    mock_engine.create_goal_entity.side_effect = ValueError("Uncertainty too high")
    resp = client.post("/api/goals/tick", json={"goal": "vague"})
    assert resp.status_code == 422
    assert "Uncertainty" in resp.json()["detail"]


def test_tick_validation_empty_goal(client):
    resp = client.post("/api/goals/tick", json={"goal": ""})
    assert resp.status_code == 422


# ── Run ─────────────────────────────────────────────────────


def test_run_success(client, mock_engine):
    _setup_goal_mocks(mock_engine)
    resp = client.post("/api/goals/run", json={"goal": "ontology test", "depth": 2})
    assert resp.status_code == 200
    mock_engine.run.assert_called_once_with("ontology test", 2)


def test_run_depth_too_high(client):
    resp = client.post("/api/goals/run", json={"goal": "test", "depth": 99})
    assert resp.status_code == 422


# ── Orchestrate ─────────────────────────────────────────────


def test_orchestrate_success(client, mock_engine):
    _setup_goal_mocks(mock_engine)
    resp = client.post(
        "/api/goals/orchestrate",
        json={"seed": "consciousness", "depth": 2, "breadth": 4},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["run_id"] == "run_test_001"
    assert body["visited_count"] == 3
    assert len(body["cycles"]) == 1


def test_orchestrate_engine_error(client, mock_engine):
    mock_engine.orchestrate.side_effect = RuntimeError("Neo4j down")
    resp = client.post("/api/goals/orchestrate", json={"seed": "test"})
    assert resp.status_code == 500


# ── Intent ──────────────────────────────────────────────────


def test_intent_translate(client, mock_engine):
    _setup_intent_mock(mock_engine)
    with patch("ecs_simulacre.api.routers.intent.asdict", return_value={"who": "agent"}):
        resp = client.post("/api/intent/translate", json={"text": "Build an AI system"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["objective"] == "Test objective"
    assert body["domain_hint"] == "cognitive_science"
