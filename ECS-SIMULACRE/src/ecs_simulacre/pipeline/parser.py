import json
import re
from typing import Any


def normalize_concept_id(value: str) -> str:
    token = value.strip().upper().replace(" ", "_")
    token = re.sub(r"[^A-Z0-9_]", "", token)
    token = re.sub(r"_+", "_", token)
    return token.strip("_")


def extract_json_block(text: str) -> dict[str, Any]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        return {"nodes": [], "edges": []}
    block = text[start : end + 1]
    try:
        payload = json.loads(block)
    except json.JSONDecodeError:
        return {"nodes": [], "edges": []}

    nodes = payload.get("nodes") or []
    edges = payload.get("edges") or []

    clean_nodes = []
    for node in nodes:
        node_id = normalize_concept_id(str(node.get("id", "")))
        if not node_id:
            continue
        clean_nodes.append(
            {
                "id": node_id,
                "label": str(node.get("label", "Concept")).strip() or "Concept",
                "desc": str(node.get("desc", "")).strip(),
            }
        )

    clean_edges = []
    for edge in edges:
        source = normalize_concept_id(str(edge.get("source", "")))
        target = normalize_concept_id(str(edge.get("target", "")))
        relation = str(edge.get("relation", "ASSOCIATED_WITH")).strip()
        if not source or not target:
            continue
        clean_edges.append(
            {
                "source": source,
                "target": target,
                "relation": normalize_concept_id(relation) or "ASSOCIATED_WITH",
            }
        )

    return {"nodes": clean_nodes, "edges": clean_edges}


def enrich_structured_payload(
    payload: dict[str, Any],
    *,
    source_provider: str,
    structurer_provider: str,
    observed_at: str,
    run_id: str | None = None,
    source_excerpt: str = "",
) -> dict[str, Any]:
    safe_excerpt = source_excerpt[:400]
    nodes = []
    for node in payload.get("nodes", []):
        nodes.append(
            {
                **node,
                "source_provider": source_provider,
                "structurer_provider": structurer_provider,
                "observed_at": observed_at,
                "run_id": run_id or "",
                "source_excerpt": safe_excerpt,
            }
        )

    edges = []
    for edge in payload.get("edges", []):
        edges.append(
            {
                **edge,
                "source_provider": source_provider,
                "structurer_provider": structurer_provider,
                "observed_at": observed_at,
                "run_id": run_id or "",
                "source_excerpt": safe_excerpt,
            }
        )

    return {"nodes": nodes, "edges": edges}


def fallback_structuring(text: str) -> dict[str, Any]:
    words = re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9_-]{3,}", text)
    uniq = []
    for word in words:
        token = normalize_concept_id(word)
        if token not in uniq:
            uniq.append(token)
        if len(uniq) >= 6:
            break

    nodes = [{"id": token, "label": "Concept", "desc": ""} for token in uniq]
    edges = []
    for i in range(len(nodes) - 1):
        edges.append(
            {
                "source": nodes[i]["id"],
                "target": nodes[i + 1]["id"],
                "relation": "ASSOCIATED_WITH",
            }
        )
    return {"nodes": nodes, "edges": edges}
