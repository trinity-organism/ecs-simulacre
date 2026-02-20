# Resource Intake - ACC 2026 - NEO_001

Date: 2026-02-17
Type: User-provided strategic research note
Owner: EGO
Status: integrated as working hypothesis set

## WWWWWHS framing
- Who: Neo -> EGO
- What: New ACC architecture resource for Trinity improvement
- Why: Strengthen TRINITY design + feed YellowBook + arXiv study
- Where: ECS-SIMULACRE + TRINITY_SCIENTIFIC_LOGBOOK
- When: Immediate integration cycle
- How: Extract claims, tag confidence, convert to roadmap deltas
- Safety: Treat unverified benchmark numbers as hypotheses until reproducible

## Core claims received (distilled)
1. Monolithic scaling has structural limits (cost, latency, coherence drift).
2. Composite architecture should mirror biological specialization.
3. Functional decomposition should follow MAP-style modules:
   - Monitor, Actor, Predictor, Evaluator, TaskDecomposer, Orchestrator.
4. 2026 protocol stack should separate concerns:
   - A2A (agent-agent), MCP (agent-tool), AG-UI/A2UI (execution/UI events).
5. Production viability depends on memory hierarchy + low-latency infra.
6. Deterministic orchestration + dynamic routing outperforms naive single-model use in some tasks.
7. Multi-agent failure cascades are a first-class risk; auditability must be designed-in.

## Confidence tags for implementation

### High-confidence architecture directions
- Multi-role decomposition (planner/research/executor/supervisor)
- Memory layering (working + episodic + long-term)
- Protocol-level separation (agent-agent vs agent-tool)
- Need for explicit traceability and evidence chains

### Medium-confidence (requires local benchmarking)
- Exact gains from specific routers or EMA policies
- Tradeoff curves between deterministic routing and self-consistency
- Claimed latency/cost multipliers across providers for identical workloads

### Low-confidence until independently reproduced
- Vendor-specific benchmark rankings stated as absolute truth
- Exact performance percentages across evolving public benchmarks

## Delta plan for TRINITY (actionable)

### D1 - MAP function map in TRINITY runtime
- Add explicit components in routing metadata:
  - `monitor_role`, `actor_role`, `predictor_role`, `evaluator_role`, `decomposer_role`, `orchestrator_role`
- Bind default roles to current triad:
  - TRINITY: decomposer + evaluator + monitor
  - MORPHEUS: predictor + retrieval contextualizer
  - ORACLE: actor + execution validator

### D2 - Protocol abstraction layer
- Add internal contract objects for:
  - `agent_handoff` (A2A-like payload)
  - `tool_context` (MCP-like payload)
  - `ui_event` (AG-UI-like payload)
- Keep transport-agnostic, no hard dependency on one vendor protocol.

### D3 - Latency/cost policy engine
- Introduce policy modes:
  - `FAST`
  - `BALANCED`
  - `CONSISTENCY_K2`
- Emit metrics per mode: latency, token cost, grounded_claim_rate.

### D4 - Cascade-failure sentinel
- Add pre-execution gate in EGO:
  - reject action if evidence confidence below threshold
  - reject handoff if constraints missing
- Log intermediate states for postmortem.

### D5 - Accountability chain
- Add immutable-like event log shape:
  - `intent_id`, `handoff_id`, `decision_id`, `execution_id`, `evidence_ids`
- Guarantee trace reconstruction per mission.

## Material seeds - YellowBook (matiere grise)
- Un modele seul repond vite. Trois modeles d'accord repondent juste.
- La verite d'un agent commence quand son log peut etre rejoue.
- Le danger n'est pas l'IA qui pense. Le danger, c'est l'IA qui agit sans preuve.
- Plus de contexte n'est pas plus d'intelligence; c'est souvent plus de bruit.
- Un cerveau composite ne promet pas la conscience, il promet la coherence.
- La latence est le prix de la verification.
- Le futur n'appartient pas aux oracles, mais aux orchestrateurs.
- Sans protocole, il n'y a pas d'equipe multi-agents; il y a juste du chaos distribue.
- La memoire n'est pas un luxe de chatbot; c'est le systeme immunitaire de l'agent.
- Une decision non auditable est une hallucination differree.

## Material seeds - arXiv-style paper
- Working title: "Composite Cognitive Orchestration for Long-Horizon Agentic Reliability"
- Candidate contributions:
  1. Role-specialized tri-agent pipeline
  2. Protocol-separated handoff schema
  3. Non-linear context compression + reranking
  4. Evidence-first execution gate
- Core evaluation set:
  - Accuracy/grounding
  - Latency/cost
  - Failure cascade resistance

