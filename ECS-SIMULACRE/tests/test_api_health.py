"""Tests for the health endpoint."""


def test_health_ok(client, mock_engine):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["neo4j"] is True
    assert body["qdrant"] is True


def test_health_neo4j_down(client, mock_engine):
    mock_engine.ping.return_value = {"neo4j": False, "qdrant": True}
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["neo4j"] is False
    assert body["qdrant"] is True


def test_health_both_down(client, mock_engine):
    mock_engine.ping.return_value = {"neo4j": False, "qdrant": False}
    resp = client.get("/api/health")
    body = resp.json()
    assert body["neo4j"] is False
    assert body["qdrant"] is False
