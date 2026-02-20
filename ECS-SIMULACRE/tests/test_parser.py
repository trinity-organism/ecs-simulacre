from ecs_simulacre.pipeline.parser import (
    enrich_structured_payload,
    extract_json_block,
    fallback_structuring,
    normalize_concept_id,
)


def test_extract_json_block_valid() -> None:
    text = '{"nodes":[{"id":"amygdale","label":"Concept","desc":"x"}],"edges":[{"source":"amygdale","target":"peur","relation":"regule"}]}'
    data = extract_json_block(text)

    assert data["nodes"][0]["id"] == "AMYGDALE"
    assert data["edges"][0]["relation"] == "REGULE"


def test_extract_json_block_invalid() -> None:
    data = extract_json_block("pas de json")
    assert data == {"nodes": [], "edges": []}


def test_fallback_structuring() -> None:
    data = fallback_structuring("Amygdale hippocampe cortex cingulaire système limbique")
    assert len(data["nodes"]) >= 2


def test_normalize_concept_id() -> None:
    assert normalize_concept_id("  Cortex pré-frontal  ") == "CORTEX_PRFRONTAL"
    assert normalize_concept_id("amygdale") == "AMYGDALE"


def test_enrich_structured_payload() -> None:
    payload = {
        "nodes": [{"id": "AMYGDALE", "label": "Concept", "desc": "x"}],
        "edges": [{"source": "AMYGDALE", "target": "PEUR", "relation": "REGULE"}],
    }
    enriched = enrich_structured_payload(
        payload,
        source_provider="gemini_cli",
        structurer_provider="claude_code_cli",
        observed_at="2026-02-16T00:00:00Z",
        run_id="run_x",
        source_excerpt="texte source",
    )

    assert enriched["nodes"][0]["source_provider"] == "gemini_cli"
    assert enriched["nodes"][0]["run_id"] == "run_x"
    assert enriched["edges"][0]["structurer_provider"] == "claude_code_cli"
