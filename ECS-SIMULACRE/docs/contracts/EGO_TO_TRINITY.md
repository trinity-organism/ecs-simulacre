# Contract: EGO -> TRINITY

## Purpose
Planning, alignment, and mission decomposition.

## Input format
Use WWWWWHS + objective + constraints + evidence bundle.
Inciter usage de skills + teammate agents + subagents contextuels.

## Output format
1. Goal decomposition (3-7 bullets)
2. Risk table (risk, impact, mitigation)
3. Acceptance criteria (numbered)
4. Handoff packet:
```json
{
  "for_morpheus": ["..."],
  "for_oracle": ["..."],
  "priority": "high|medium|low"
}
```

## Reject conditions
- Missing WWWWWHS fields
- No measurable acceptance criteria
