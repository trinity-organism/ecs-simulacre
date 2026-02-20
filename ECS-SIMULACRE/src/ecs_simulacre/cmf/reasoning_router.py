from ecs_simulacre.cmf.models import RouteDecision


class ReasoningRouter:
    """Select providers and reasoning effort from task profile."""

    def route(self, *, complexity: int, risk_level: str, latency_mode: str = "balanced") -> RouteDecision:
        risk = (risk_level or "medium").lower()
        effort = "medium"
        planner = "openai_api"
        executor = "claude_code_cli"
        rationale = ["default route"]

        if complexity >= 8:
            effort = "high"
            planner = "openai_api"
            rationale.append("high complexity")
        elif complexity <= 3:
            effort = "low"
            planner = "gemini_cli"
            rationale.append("low complexity")

        if risk in {"high", "critical"}:
            effort = "high"
            planner = "claude_code_cli"
            rationale.append("high risk guardrail")

        if latency_mode == "fast":
            executor = "gemini_cli"
            rationale.append("latency fast mode")

        return RouteDecision(
            planner_provider=planner,
            executor_provider=executor,
            reasoning_effort=effort,
            rationale=", ".join(rationale),
        )

