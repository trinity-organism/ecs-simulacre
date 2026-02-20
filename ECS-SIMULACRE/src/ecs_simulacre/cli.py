import json
from dataclasses import asdict
from uuid import uuid4

import typer
from rich import print

from ecs_simulacre.app import SimulacreEngine
from ecs_simulacre.cmf import (
    FundamentalIntentTranslator,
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
from ecs_simulacre.config import get_settings
from ecs_simulacre.infra.logging import setup_logging
from ecs_simulacre.memory import Neo4jGraphStore
from ecs_simulacre.pipeline import render_ego_contract

app = typer.Typer(help="ECS-SIMULACRE runtime")


def _preflight_intent_gate(goal: str, settings) -> None:
    if not settings.enforce_intent_translation:
        return
    translator = FundamentalIntentTranslator()
    translation = translator.translate(goal)
    if translation.uncertainty_score > settings.intent_uncertainty_threshold:
        raise ValueError(
            "Intent gate blocked before execution. "
            f"score={translation.uncertainty_score:.2f} threshold={settings.intent_uncertainty_threshold:.2f}. "
            "Use `ecs-simulacre intent-translate --text \"...\"` and clarify ontology/formalism."
        )


@app.command("init")
def init_stack() -> None:
    """Vérifie la connectivité Neo4j + Qdrant."""
    settings = get_settings()
    setup_logging(settings.log_level)
    engine = SimulacreEngine(settings)
    try:
        health = engine.ping()
    finally:
        engine.close()

    print("[bold]Stack health[/bold]")
    for name, ok in health.items():
        mark = "✅" if ok else "❌"
        print(f"- {name}: {mark}")


@app.command("tick")
def tick(goal: str = typer.Option(..., help="Mission/goal à injecter")) -> None:
    """Exécute un cycle unique research->structure->persist."""
    settings = get_settings()
    setup_logging(settings.log_level)
    try:
        _preflight_intent_gate(goal, settings)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc

    engine = None
    try:
        engine = SimulacreEngine(settings)
        entity = engine.create_goal_entity(goal, enforce_gate=True)
        snapshot = engine.tick(entity)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc
    except Exception as exc:
        print(json.dumps({"error": "runtime_unavailable", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=1) from exc
    finally:
        if engine is not None:
            engine.close()

    print(json.dumps(snapshot, indent=2, ensure_ascii=False))


@app.command("run")
def run(
    goal: str = typer.Option(..., help="Mission/goal à injecter"),
    depth: int = typer.Option(1, min=1, max=8, help="Nombre de cycles ECS"),
) -> None:
    """Exécute plusieurs cycles ECS sur une même mission."""
    settings = get_settings()
    setup_logging(settings.log_level)
    try:
        _preflight_intent_gate(goal, settings)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc

    engine = None
    try:
        engine = SimulacreEngine(settings)
        snapshot = engine.run(goal=goal, depth=depth)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc
    except Exception as exc:
        print(json.dumps({"error": "runtime_unavailable", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=1) from exc
    finally:
        if engine is not None:
            engine.close()

    print(json.dumps(snapshot, indent=2, ensure_ascii=False))


@app.command("orchestrate")
def orchestrate(
    seed: str = typer.Option(..., help="Concept racine"),
    depth: int = typer.Option(2, min=1, max=6, help="Profondeur BFS"),
    breadth: int = typer.Option(6, min=1, max=12, help="Voisins max par concept"),
) -> None:
    """Orchestrateur composite: Gemini CLI -> Claude CLI -> Neo4j/Qdrant."""
    settings = get_settings()
    setup_logging(settings.log_level)
    try:
        _preflight_intent_gate(seed, settings)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc

    engine = None
    try:
        engine = SimulacreEngine(settings)
        result = engine.orchestrate(seed=seed, depth=depth, breadth=breadth)
    except ValueError as exc:
        print(json.dumps({"error": "intent_gate_blocked", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=2) from exc
    except Exception as exc:
        print(json.dumps({"error": "runtime_unavailable", "detail": str(exc)}, indent=2, ensure_ascii=False))
        raise typer.Exit(code=1) from exc
    finally:
        if engine is not None:
            engine.close()

    print(json.dumps(result, indent=2, ensure_ascii=False))


@app.command("why")
def why(
    concept: str = typer.Option(..., help="Concept principal"),
    target: str | None = typer.Option(None, help="Concept cible optionnel pour chercher un chemin causal"),
    max_hops: int = typer.Option(4, min=1, max=8, help="Profondeur max du chemin"),
    limit: int = typer.Option(8, min=1, max=20, help="Nombre de relations/episodes à retourner"),
) -> None:
    """Boîte de verre: explique d'où viennent les réponses dans le graphe."""
    settings = get_settings()
    setup_logging(settings.log_level)

    graph = Neo4jGraphStore(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
    )
    try:
        if target:
            payload = graph.explain_path(source=concept, target=target, max_hops=max_hops)
        else:
            payload = graph.explain_concept(concept_id=concept, limit=limit)
    finally:
        graph.close()

    print(json.dumps(payload, indent=2, ensure_ascii=False))


@app.command("cmf-dryrun")
def cmf_dryrun(
    goal: str = typer.Option(..., help="Primary objective"),
    objective: str = typer.Option("", help="Task objective override"),
    complexity: int = typer.Option(6, min=1, max=10, help="Task complexity for routing"),
    risk_level: str = typer.Option("medium", help="Risk level: low|medium|high|critical"),
    max_blocks: int = typer.Option(6, min=2, max=20, help="Maximum context blocks after rerank"),
    doc: list[str] = typer.Option([], "--doc", help="Additional context document"),
    constraint: list[str] = typer.Option([], "--constraint", help="Operational constraint"),
) -> None:
    """Run the 2026 CMF module chain locally (no external API required)."""
    settings = get_settings()
    setup_logging(settings.log_level)

    run_id = f"cmf_{uuid4().hex[:10]}"
    intent = goal.strip()
    task_objective = (objective or goal).strip()
    constraints = constraint or [
        "Preserve evidence traceability",
        "Respect cost and latency budget",
        "No unsafe or destructive action",
    ]

    frame = WWWWWHSFrame(
        who="EGO orchestrator for Neo",
        what=intent,
        why="Build mathematically functional cognition with explicit evidence",
        where="/Users/home/ECS-SIMULACRE and /Users/home/TRINITY_SCIENTIFIC_LOGBOOK",
        when="Now, iterative mission mode",
        how="PRD chain: ingest -> enrich -> compress -> compile -> route -> validate -> log",
        safety="No malware, no destructive actions, no unverifiable claims",
    )

    ingestor = IngestionTokenizer()
    documents = [{"source": "intent", "content": intent}]
    documents.extend({"source": f"user_doc_{i+1}", "content": text} for i, text in enumerate(doc))
    blocks = ingestor.ingest_documents(documents)

    enricher = ContextualRetrievalEnricher()
    prepared = enricher.prepare_blocks(blocks, max_chunks_per_block=2, chunk_size_chars=1200)
    reranked = enricher.rerank(intent, prepared, top_k=max_blocks)

    compressor = SemanticCompressor()
    recent = reranked[:2]
    episodic = reranked[2:4]
    historical = reranked[4:]
    decayed = compressor.apply_non_linear_decay(recent=recent, episodic=episodic, historical=historical)

    compiler = ContextCompilerXMLMarkdown()
    system_directives = "## WWWWWHS\n" + format_wwwwhs(frame)
    compiled_context = compiler.compile(
        system_directives=system_directives,
        working_context=decayed,
        operational_constraints=constraints,
        task_objective=task_objective,
    )

    router = ReasoningRouter()
    route = router.route(complexity=complexity, risk_level=risk_level)

    validator = EvidenceValidator()
    claims = [
        {"text": f"Block {block.block_id} selected", "sources": [block.source]}
        for block in decayed[: max(1, min(5, len(decayed)))]
    ]
    evidence = validator.validate_claims(claims)

    logger = ScientificLogger(base_path="/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research")
    log_path = logger.log(
        run_id=run_id,
        stage="cmf_dryrun",
        payload={
            "goal": intent,
            "objective": task_objective,
            "complexity": complexity,
            "risk_level": risk_level,
            "route": asdict(route),
            "evidence": asdict(evidence),
            "blocks": [asdict(block) for block in decayed],
        },
    )

    token_report = ingestor.count_tokens(compiled_context)
    result = {
        "run_id": run_id,
        "route": asdict(route),
        "evidence": asdict(evidence),
        "token_report": asdict(token_report),
        "block_count": len(decayed),
        "log_file": str(log_path),
        "compiled_context": compiled_context,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


@app.command("ipc-contract")
def ipc_contract(
    target: str = typer.Option(..., help="Target CLI: trinity|morpheus|oracle"),
    objective: str = typer.Option(..., help="Immediate mission objective"),
    what: str = typer.Option(..., help="WWWWWHS WHAT"),
    why: str = typer.Option(..., help="WWWWWHS WHY"),
    where: str = typer.Option("/Users/home/ECS-SIMULACRE", help="WWWWWHS WHERE"),
    when: str = typer.Option("now", help="WWWWWHS WHEN"),
    how: str = typer.Option("execute contract exactly and return evidence", help="WWWWWHS HOW"),
    safety: str = typer.Option("no unsafe or destructive actions", help="WWWWWHS SAFETY"),
    who: str = typer.Option("EGO orchestrator for Neo", help="WWWWWHS WHO"),
    constraint: list[str] = typer.Option([], "--constraint", help="Operational constraint"),
    evidence: list[str] = typer.Option([], "--evidence", help="Evidence line"),
) -> None:
    """Render WWWWWHS prompt contract for inter-CLI IPC."""
    frame = WWWWWHSFrame(
        who=who,
        what=what,
        why=why,
        where=where,
        when=when,
        how=how,
        safety=safety,
    )
    payload = render_ego_contract(
        target=target,
        frame=frame,
        objective=objective,
        constraints=constraint,
        evidence=evidence,
    )
    print(payload)


@app.command("intent-translate")
def intent_translate(
    text: str = typer.Option(..., "--text", help="Raw human input to translate"),
    who: str = typer.Option("EGO orchestrator for Neo", help="WWWWWHS WHO"),
    where: str = typer.Option("/Users/home/ECS-SIMULACRE", help="WWWWWHS WHERE"),
    when: str = typer.Option("now", help="WWWWWHS WHEN"),
    safety: str = typer.Option("no unsafe or destructive actions", help="WWWWWHS SAFETY"),
) -> None:
    """Fundamental translator: human input -> simulacre algorithmic spec."""
    translator = FundamentalIntentTranslator()
    translation = translator.translate(text)
    frame = translator.to_wwwwhs(
        translation,
        who=who,
        where=where,
        when=when,
        safety=safety,
    )
    thesis = translator.render_algorithmic_thesis(translation)

    payload = {
        "translation": asdict(translation),
        "wwwwwhs": asdict(frame),
        "algorithmic_thesis": thesis,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    app()
