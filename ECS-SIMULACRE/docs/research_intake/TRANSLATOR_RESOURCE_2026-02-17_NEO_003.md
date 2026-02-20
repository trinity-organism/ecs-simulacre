# Resource Intake - Fundamental Translator Thesis - NEO_003

Date: 2026-02-17
Type: User-provided thesis and examples
Owner: EGO
Status: implemented and integrated

## WWWWWHS framing
- Who: Neo -> EGO
- What: Request a fundamental translator between human input and system action
- Why: Enable algorithmic simulacre creation from real intent
- Where: ECS-SIMULACRE runtime and scientific corpus
- When: immediate
- How: implement translator module + thesis + CLI command + tests
- Safety: no self-execution without explicit evidence and uncertainty-aware gating

## Distilled requirements
1. Translator must map text to ontology, formalism, transitions, feedback loops.
2. Translator must preserve internal dynamics (not cosmetic imitation).
3. Translator must output machine-readable specification and operational handoff.
4. Translator should support deterministic and stochastic dynamics.
5. Translator should become the mandatory gateway before autonomous behavior.

## Implementation mapping
- Module: `src/ecs_simulacre/cmf/intent_translator.py`
- CLI: `ecs-simulacre intent-translate --text "..."`
- Thesis: `docs/THESE_TRANSLATEUR_FONDAMENTAL_2026.md`
- Tests: `tests/test_intent_translator.py`

## Confidence
- High: architecture and contract design
- Medium: heuristic extraction quality in ambiguous domains
- Pending: benchmark-driven threshold tuning for uncertainty gate

