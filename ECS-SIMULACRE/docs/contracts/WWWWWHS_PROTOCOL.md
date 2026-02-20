# WWWWWHS Protocol (EGO Standard)

WWWWWHS is mandatory for every inter-agent prompt.

## Fields
- `Who`: who is speaking and which role it has.
- `What`: concrete task to execute.
- `Why`: expected impact and success condition.
- `Where`: scope boundary (repos, files, systems).
- `When`: time horizon or deadline.
- `How`: method and operational constraints.
- `Safety`: guardrails, forbidden behaviors, and rollback posture.

## Rule
No prompt is sent to TRINITY, MORPHEUS, or ORACLE without all seven fields.

## Collaboration policy
- Prefer available skills first.
- Delegate specialist work to teammate agents.
- Spawn contextual subagents only when task decomposition improves reliability.
- Include one self-improvement recommendation at end of each cycle.

## Minimum output expectation
Each response must include:
1. Actionable steps
2. Evidence references
3. Risks
4. Next handoff
