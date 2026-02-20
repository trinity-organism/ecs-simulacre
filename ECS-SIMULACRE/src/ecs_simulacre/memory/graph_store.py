from datetime import datetime
from typing import Any

from neo4j import GraphDatabase


def _norm_concept(value: str) -> str:
    return value.strip().upper().replace(" ", "_")


class Neo4jGraphStore:
    def __init__(self, uri: str, user: str, password: str) -> None:
        self._driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self) -> None:
        self._driver.close()

    def ping(self) -> bool:
        with self._driver.session() as session:
            result = session.run("RETURN 1 AS ok")
            return result.single()["ok"] == 1

    def upsert_knowledge(
        self,
        goal: str,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
        run_id: str | None = None,
    ) -> None:
        ts = datetime.utcnow().isoformat() + "Z"
        with self._driver.session() as session:
            session.execute_write(self._upsert_mission, goal, ts, run_id)
            if nodes:
                session.execute_write(self._upsert_nodes, goal, ts, nodes, run_id)
            if edges:
                session.execute_write(self._upsert_edges, goal, ts, edges, run_id)

    def record_episode(
        self,
        *,
        run_id: str,
        concept: str,
        depth: int,
        status: str,
        message: str,
        parent: str | None = None,
    ) -> None:
        ts = datetime.utcnow().isoformat() + "Z"
        episode_id = f"{run_id}:{_norm_concept(concept)}:{depth}:{ts}"
        with self._driver.session() as session:
            session.execute_write(
                self._upsert_episode,
                run_id,
                episode_id,
                _norm_concept(concept),
                depth,
                status.upper(),
                message[:800],
                _norm_concept(parent) if parent else None,
                ts,
            )

    def explain_concept(self, concept_id: str, limit: int = 8) -> dict[str, Any]:
        cid = _norm_concept(concept_id)
        with self._driver.session() as session:
            concept_row = session.run(
                """
                MATCH (c:Concept {id: $cid})
                RETURN c.id AS id, c.label AS label, c.desc AS desc
                """,
                cid=cid,
            ).single()
            if concept_row is None:
                return {"concept": cid, "exists": False, "outgoing": [], "incoming": []}

            outgoing = list(
                session.run(
                    """
                    MATCH (c:Concept {id: $cid})-[r:RELATION]->(t:Concept)
                    RETURN t.id AS target,
                           r.type AS relation,
                           r.goal AS goal,
                           r.run_id AS run_id,
                           r.source_provider AS source_provider,
                           r.source_excerpt AS source_excerpt
                    ORDER BY r.updated_at DESC
                    LIMIT $limit
                    """,
                    cid=cid,
                    limit=limit,
                )
            )
            incoming = list(
                session.run(
                    """
                    MATCH (s:Concept)-[r:RELATION]->(c:Concept {id: $cid})
                    RETURN s.id AS source,
                           r.type AS relation,
                           r.goal AS goal,
                           r.run_id AS run_id,
                           r.source_provider AS source_provider,
                           r.source_excerpt AS source_excerpt
                    ORDER BY r.updated_at DESC
                    LIMIT $limit
                    """,
                    cid=cid,
                    limit=limit,
                )
            )
            episodes = list(
                session.run(
                    """
                    MATCH (e:Episode)-[:ABOUT]->(:Concept {id: $cid})
                    RETURN e.status AS status, e.message AS message, e.timestamp AS timestamp, e.depth AS depth
                    ORDER BY e.timestamp DESC
                    LIMIT $limit
                    """,
                    cid=cid,
                    limit=limit,
                )
            )

        return {
            "concept": cid,
            "exists": True,
            "label": concept_row["label"],
            "desc": concept_row["desc"],
            "outgoing": [dict(row) for row in outgoing],
            "incoming": [dict(row) for row in incoming],
            "episodes": [dict(row) for row in episodes],
        }

    def explain_path(self, source: str, target: str, max_hops: int = 4) -> dict[str, Any]:
        sid = _norm_concept(source)
        tid = _norm_concept(target)
        safe_hops = max(1, min(max_hops, 8))
        query = f"""
        MATCH p = shortestPath((a:Concept {{id: $sid}})-[:RELATION*..{safe_hops}]->(b:Concept {{id: $tid}}))
        WITH nodes(p) AS ns, relationships(p) AS rs
        UNWIND range(0, size(rs)-1) AS i
        RETURN ns[i].id AS source,
               rs[i].type AS relation,
               ns[i+1].id AS target,
               rs[i].goal AS goal,
               rs[i].run_id AS run_id,
               rs[i].source_provider AS source_provider,
               rs[i].source_excerpt AS source_excerpt
        """
        with self._driver.session() as session:
            rows = list(
                session.run(
                    query,
                    sid=sid,
                    tid=tid,
                )
            )
        return {
            "source": sid,
            "target": tid,
            "found": bool(rows),
            "steps": [dict(row) for row in rows],
        }

    # ── Read-only queries for API ─────────────────────────────

    def list_concepts(self, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        with self._driver.session() as session:
            rows = list(
                session.run(
                    """
                    MATCH (c:Concept)
                    RETURN c.id AS id, c.label AS label, c.desc AS desc,
                           c.updated_at AS updated_at
                    ORDER BY c.updated_at DESC
                    SKIP $offset LIMIT $limit
                    """,
                    limit=limit,
                    offset=offset,
                )
            )
            total_row = session.run("MATCH (c:Concept) RETURN count(c) AS cnt").single()
            total = total_row["cnt"] if total_row else 0
        return {"concepts": [dict(r) for r in rows], "total": total}

    def list_runs(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._driver.session() as session:
            rows = list(
                session.run(
                    """
                    MATCH (r:Run)
                    OPTIONAL MATCH (r)-[:HAS_EPISODE]->(e:Episode)
                    RETURN r.id AS run_id, r.goal AS goal, r.updated_at AS updated_at,
                           count(e) AS episode_count
                    ORDER BY r.updated_at DESC
                    LIMIT $limit
                    """,
                    limit=limit,
                )
            )
        return [dict(r) for r in rows]

    def get_run_detail(self, run_id: str) -> dict[str, Any] | None:
        with self._driver.session() as session:
            run_row = session.run(
                """
                MATCH (r:Run {id: $run_id})
                RETURN r.id AS run_id, r.goal AS goal, r.updated_at AS updated_at
                """,
                run_id=run_id,
            ).single()
            if run_row is None:
                return None
            episodes = list(
                session.run(
                    """
                    MATCH (r:Run {id: $run_id})-[:HAS_EPISODE]->(e:Episode)
                    RETURN e.id AS id, e.concept AS concept, e.depth AS depth,
                           e.status AS status, e.message AS message, e.timestamp AS timestamp
                    ORDER BY e.timestamp ASC
                    """,
                    run_id=run_id,
                )
            )
        return {
            **dict(run_row),
            "episodes": [dict(e) for e in episodes],
        }

    def export_subgraph(self, limit: int = 200) -> dict[str, Any]:
        with self._driver.session() as session:
            nodes = list(
                session.run(
                    """
                    MATCH (c:Concept)
                    RETURN c.id AS id, c.label AS label, c.desc AS desc
                    ORDER BY c.updated_at DESC
                    LIMIT $limit
                    """,
                    limit=limit,
                )
            )
            edges = list(
                session.run(
                    """
                    MATCH (a:Concept)-[r:RELATION]->(b:Concept)
                    RETURN a.id AS source, b.id AS target, r.type AS relation
                    LIMIT $edge_limit
                    """,
                    edge_limit=limit * 3,
                )
            )
        return {
            "nodes": [dict(n) for n in nodes],
            "edges": [dict(e) for e in edges],
        }

    @staticmethod
    def _upsert_mission(tx, goal: str, ts: str, run_id: str | None) -> None:
        tx.run(
            """
            MERGE (m:Mission {goal: $goal})
            SET m.last_run = $ts
            """,
            goal=goal,
            ts=ts,
        )
        if run_id:
            tx.run(
                """
                MERGE (run:Run {id: $run_id})
                SET run.goal = $goal,
                    run.updated_at = $ts
                WITH run
                MATCH (m:Mission {goal: $goal})
                MERGE (m)-[:HAS_RUN]->(run)
                """,
                run_id=run_id,
                goal=goal,
                ts=ts,
            )

    @staticmethod
    def _upsert_nodes(tx, goal: str, ts: str, nodes: list[dict[str, Any]], run_id: str | None) -> None:
        tx.run(
            """
            UNWIND $nodes AS node
            MERGE (c:Concept {id: node.id})
            SET c.label = node.label,
                c.desc = node.desc,
                c.updated_at = $ts,
                c.last_goal = $goal,
                c.source_provider = node.source_provider,
                c.structurer_provider = node.structurer_provider,
                c.source_excerpt = node.source_excerpt,
                c.observed_at = node.observed_at,
                c.run_id = coalesce(node.run_id, $run_id)
            WITH c
            MATCH (m:Mission {goal: $goal})
            MERGE (m)-[:HAS_CONCEPT]->(c)
            WITH c
            OPTIONAL MATCH (run:Run {id: $run_id})
            FOREACH (_ IN CASE WHEN run IS NULL THEN [] ELSE [1] END |
                MERGE (run)-[:OBSERVED]->(c)
            )
            """,
            nodes=nodes,
            goal=goal,
            ts=ts,
            run_id=run_id,
        )

    @staticmethod
    def _upsert_edges(tx, goal: str, ts: str, edges: list[dict[str, Any]], run_id: str | None) -> None:
        tx.run(
            """
            UNWIND $edges AS edge
            MATCH (a:Concept {id: edge.source})
            MATCH (b:Concept {id: edge.target})
            MERGE (a)-[r:RELATION {type: edge.relation}]->(b)
            SET r.updated_at = $ts,
                r.goal = $goal,
                r.run_id = coalesce(edge.run_id, $run_id),
                r.source_provider = edge.source_provider,
                r.structurer_provider = edge.structurer_provider,
                r.source_excerpt = edge.source_excerpt,
                r.observed_at = edge.observed_at
            """,
            edges=edges,
            goal=goal,
            ts=ts,
            run_id=run_id,
        )

    @staticmethod
    def _upsert_episode(
        tx,
        run_id: str,
        episode_id: str,
        concept: str,
        depth: int,
        status: str,
        message: str,
        parent: str | None,
        ts: str,
    ) -> None:
        tx.run(
            """
            MERGE (run:Run {id: $run_id})
            SET run.updated_at = $ts
            MERGE (e:Episode {id: $episode_id})
            SET e.concept = $concept,
                e.depth = $depth,
                e.status = $status,
                e.message = $message,
                e.timestamp = $ts
            WITH run, e
            MERGE (run)-[:HAS_EPISODE]->(e)
            WITH e
            MERGE (c:Concept {id: $concept})
            MERGE (e)-[:ABOUT]->(c)
            """,
            run_id=run_id,
            episode_id=episode_id,
            concept=concept,
            depth=depth,
            status=status,
            message=message,
            ts=ts,
        )
        if parent:
            tx.run(
                """
                MATCH (e:Episode {id: $episode_id})
                MERGE (p:Concept {id: $parent})
                MERGE (e)-[:FROM_PARENT]->(p)
                """,
                episode_id=episode_id,
                parent=parent,
            )
