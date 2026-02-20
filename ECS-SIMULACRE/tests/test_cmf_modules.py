from ecs_simulacre.cmf import (
    ContextCompilerXMLMarkdown,
    ContextualRetrievalEnricher,
    EvidenceValidator,
    IngestionTokenizer,
    ReasoningRouter,
    ScientificLogger,
    SemanticCompressor,
    WWWWWHSFrame,
    format_wwwwhs,
)


def test_ingestion_and_token_count() -> None:
    module = IngestionTokenizer()
    blocks = module.ingest_documents(
        [
            {"source": "intent", "content": "Build robust context engineering runtime"},
            "Second document",
        ]
    )

    assert len(blocks) == 2
    report = module.count_tokens("alpha beta gamma")
    assert report.tokens >= 1


def test_context_enrichment_and_rerank() -> None:
    ingestor = IngestionTokenizer()
    blocks = ingestor.ingest_documents(
        [
            {"source": "a", "content": "Amygdala regulates fear and salience.\n\nPrefrontal cortex modulates response."},
            {"source": "b", "content": "Unrelated infrastructure notes."},
        ]
    )
    enricher = ContextualRetrievalEnricher()
    prepared = enricher.prepare_blocks(blocks, max_chunks_per_block=2)
    ranked = enricher.rerank("amygdala fear", prepared, top_k=2)
    assert len(prepared) >= 2
    assert len(ranked) == 2
    assert ranked[0].rank >= ranked[1].rank


def test_non_linear_semantic_compression() -> None:
    ingestor = IngestionTokenizer()
    blocks = ingestor.ingest_documents(
        [{"source": "doc", "content": "One. Two. Three. Four. Five. Six. Seven. Eight. Nine."}]
    )
    compressor = SemanticCompressor()
    compressed = compressor.apply_non_linear_decay(recent=blocks[:1], episodic=[], historical=[], recent_ratio=0.5)

    assert len(compressed) == 1
    assert len(compressed[0].content) <= len(blocks[0].content)


def test_xml_markdown_compiler_with_wwwwhs() -> None:
    frame = WWWWWHSFrame(
        who="EGO",
        what="Build a plan",
        why="Mission progress",
        where="repo",
        when="now",
        how="module chain",
        safety="no unsafe action",
    )
    directives = "## WWWWWHS\n" + format_wwwwhs(frame)
    ingestor = IngestionTokenizer()
    blocks = ingestor.ingest_documents([{"source": "intent", "content": "Goal details"}])
    compiler = ContextCompilerXMLMarkdown()
    payload = compiler.compile(
        system_directives=directives,
        working_context=blocks,
        operational_constraints=["Keep traceability"],
        task_objective="Produce a deterministic plan",
    )

    assert "<system_directives>" in payload
    assert "<task_objective>" in payload
    assert payload.rfind("<task_objective>") > payload.find("<working_context>")
    assert "Who: EGO" in payload


def test_router_and_evidence_validator() -> None:
    router = ReasoningRouter()
    decision = router.route(complexity=9, risk_level="high")
    assert decision.reasoning_effort == "high"

    validator = EvidenceValidator()
    result = validator.validate_claims(
        [
            {"text": "Claim A", "sources": ["doc_1"]},
            {"text": "Claim B", "sources": []},
        ]
    )
    assert result.total_claims == 2
    assert result.grounded_claims == 1
    assert result.grounded_claim_rate == 0.5


def test_scientific_logger(tmp_path) -> None:
    logger = ScientificLogger(base_path=tmp_path)
    path = logger.log(run_id="run_1", stage="test", payload={"ok": True})

    assert path.exists()
    content = path.read_text(encoding="utf-8")
    assert "run_1" in content
