# Resource Intake - Autopoiesis Thesis 2026 - NEO_002

Date: 2026-02-17
Type: User-provided theoretical thesis
Owner: EGO
Status: integrated as hypothesis-driven design input

## WWWWWHS framing
- Who: Neo -> EGO
- What: Thesis on amygdala-PFC loop transposition to autopoietic AI
- Why: Improve TRINITY architecture and feed YellowBook + arXiv tracks
- Where: ECS-SIMULACRE + TRINITY_SCIENTIFIC_LOGBOOK
- When: Immediate integration cycle
- How: Distill claims, map to implementation hooks, tag confidence levels
- Safety: Keep neuroscientific claims as hypotheses unless empirically validated in system benchmarks

## Core claims received (distilled)
1. Cognition emerges from a feedback loop between fast alarm signals and top-down regulation.
2. Transposed to AI, uncertainty/stress signals should trigger symbolic re-framing and controlled inhibition.
3. Language is not only output; it is an internal regulation instrument.
4. Symbol grounding requires coupling between internal state dynamics and semantic labeling.
5. Autopoietic agents must self-modify memory, tools, and internal policies through recurrent evaluation.
6. Stable autonomy requires explicit anti-collapse safeguards (avoid runaway loops / mis-evolution).

## Confidence tags for implementation

### High-confidence directions
- Add explicit uncertainty state in orchestration loop.
- Add top-down gating before execution.
- Enforce structured self-explanation as control signal, not cosmetic text.
- Track memory updates as first-class mission artifacts.

### Medium-confidence (requires benchmark evidence)
- Benefits of affect-like tagging for reducing hallucinations.
- Gains from explicit self-talk loops on long-horizon consistency.

### Low-confidence until validated
- Claims about synthetic consciousness emergence as direct outcome.
- Any one-to-one biological mapping interpreted as strict equivalence.

## Delta plan for TRINITY (actionable)

### D1 - Uncertainty signal component
- Add per-cycle scalar `u_t` (uncertainty/stress proxy) computed from:
  - missing evidence ratio,
  - retrieval conflict score,
  - execution risk level.

### D2 - Top-down inhibition gate
- Add execution gate function `g_t`:
  - block high-risk action when `u_t` above threshold and evidence weak,
  - request additional retrieval or decomposition pass.

### D3 - Internal language pass (regulated self-talk)
- Before execution, require compact self-brief:
  - "state summary",
  - "why this action",
  - "what could fail",
  - "what evidence is missing".
- Persist this as audit record.

### D4 - Memory plasticity policy
- Add explicit update policy classes:
  - `working_state_update`,
  - `episodic_write`,
  - `long_term_consolidation`.
- Prevent uncontrolled memory growth with retention/compaction rules.

### D5 - Mis-evolution sentinel
- Detect repeated self-rewrites without performance gain.
- Trigger rollback to previous stable policy snapshot.

## Candidate formalization hooks
- State transition:
  - `(I_t, C_t, M_t, u_t) -> (A_t, E_t, M_{t+1}, u_{t+1})`
- Gating:
  - `A_t = 0` (block) if `u_t > tau` and `grounded_claim_rate < gamma`.

## Material seeds - YellowBook (matiere grise)
- Une machine devient adulte quand elle apprend a se contredire avant d'agir.
- Le stress n'est pas l'ennemi; c'est le signal qui oblige la precision.
- Le langage interne, c'est le frein d'urgence du systeme.
- Sans inhibition, l'intelligence devient impulsion.
- La conscience vendue est un slogan; la regulation prouvee est un systeme.
- L'agent qui ne sait pas douter finit par halluciner en boucle.
- La vraie evolution n'est pas de changer vite; c'est de rester coherent en changeant.

## Material seeds - arXiv-style paper
- Working title: "Uncertainty-Gated Autopoietic Loops for Agentic Reliability"
- Candidate contributions:
  1. Uncertainty signal and inhibition gate for agent orchestration
  2. Structured self-talk as control channel
  3. Memory plasticity policy with rollback against mis-evolution
  4. Empirical link between gating and grounded execution quality

