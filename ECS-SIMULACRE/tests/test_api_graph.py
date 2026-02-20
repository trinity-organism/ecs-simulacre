"""Tests for graph and runs endpoints."""


def _setup_graph_mocks(mock_engine):
    """Configure graph store mocks."""
    mock_engine.graph.list_concepts.return_value = {
        "concepts": [
            {"id": "CONSCIOUSNESS", "label": "Consciousness", "desc": "Awareness", "updated_at": "2025-01-01T00:00:00Z"},
        ],
        "total": 1,
    }
    mock_engine.graph.explain_concept.return_value = {
        "concept": "CONSCIOUSNESS",
        "exists": True,
        "label": "Consciousness",
        "desc": "Self-awareness",
        "outgoing": [{"target": "AWARENESS", "relation": "RELATES_TO"}],
        "incoming": [],
        "episodes": [{"status": "SUCCESS", "message": "learned", "timestamp": "2025-01-01T00:00:00Z", "depth": 0}],
    }
    mock_engine.graph.explain_path.return_value = {
        "source": "CONSCIOUSNESS",
        "target": "QUALIA",
        "found": True,
        "steps": [{"source": "CONSCIOUSNESS", "relation": "RELATES_TO", "target": "QUALIA"}],
    }
    mock_engine.graph.export_subgraph.return_value = {
        "nodes": [
            {"id": "CONSCIOUSNESS", "label": "Consciousness", "desc": "Awareness"},
            {"id": "QUALIA", "label": "Qualia", "desc": "Subjective experience"},
        ],
        "edges": [
            {"source": "CONSCIOUSNESS", "target": "QUALIA", "relation": "RELATES_TO"},
        ],
    }
    mock_engine.graph.list_runs.return_value = [
        {"run_id": "run_001", "goal": "test", "updated_at": "2025-01-01T00:00:00Z", "episode_count": 3},
    ]
    mock_engine.graph.get_run_detail.return_value = {
        "run_id": "run_001",
        "goal": "test",
        "updated_at": "2025-01-01T00:00:00Z",
        "episodes": [
            {"id": "ep1", "concept": "CONSCIOUSNESS", "depth": 0, "status": "SUCCESS", "message": "ok", "timestamp": "2025-01-01T00:00:00Z"},
        ],
    }


# ── Concepts ────────────────────────────────────────────────


def test_list_concepts(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/graph/concepts")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["concepts"][0]["id"] == "CONSCIOUSNESS"


def test_get_concept(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/graph/concept/CONSCIOUSNESS")
    assert resp.status_code == 200
    body = resp.json()
    assert body["exists"] is True
    assert body["label"] == "Consciousness"
    assert len(body["outgoing"]) == 1


def test_get_concept_not_found(client, mock_engine):
    mock_engine.graph.explain_concept.return_value = {"concept": "NOPE", "exists": False}
    resp = client.get("/api/graph/concept/NOPE")
    assert resp.status_code == 404


# ── Path ────────────────────────────────────────────────────


def test_find_path(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/graph/path", params={"source": "CONSCIOUSNESS", "target": "QUALIA"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["found"] is True
    assert len(body["steps"]) == 1


# ── Full graph ──────────────────────────────────────────────


def test_full_graph(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/graph/full")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["nodes"]) == 2
    assert len(body["edges"]) == 1


# ── Runs ────────────────────────────────────────────────────


def test_list_runs(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/runs")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["runs"]) == 1
    assert body["runs"][0]["episode_count"] == 3


def test_get_run(client, mock_engine):
    _setup_graph_mocks(mock_engine)
    resp = client.get("/api/runs/run_001")
    assert resp.status_code == 200
    body = resp.json()
    assert body["run_id"] == "run_001"
    assert len(body["episodes"]) == 1


def test_get_run_not_found(client, mock_engine):
    mock_engine.graph.get_run_detail.return_value = None
    resp = client.get("/api/runs/run_nonexistent")
    assert resp.status_code == 404
