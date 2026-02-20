from __future__ import annotations

from ecs_simulacre.cmf.models import ContextBlock, WWWWWHSFrame


def format_wwwwhs(frame: WWWWWHSFrame) -> str:
    return "\n".join(
        [
            f"- Who: {frame.who}",
            f"- What: {frame.what}",
            f"- Why: {frame.why}",
            f"- Where: {frame.where}",
            f"- When: {frame.when}",
            f"- How: {frame.how}",
            f"- Safety: {frame.safety}",
        ]
    )


class ContextCompilerXMLMarkdown:
    """Compile prompt payloads using XML wrappers + Markdown content."""

    def compile(
        self,
        *,
        system_directives: str,
        working_context: list[ContextBlock],
        operational_constraints: list[str],
        task_objective: str,
    ) -> str:
        context_parts = []
        for block in working_context:
            context_parts.append(
                "\n".join(
                    [
                        f"### Block {block.block_id} ({block.source})",
                        block.content.strip(),
                    ]
                )
            )
        constraints = "\n".join(f"{i}. {line}" for i, line in enumerate(operational_constraints, start=1))
        context_blob = "\n\n".join(context_parts).strip() or "_No working context_"
        constraints_blob = constraints.strip() or "1. No explicit constraints provided."

        return (
            "<system_directives>\n"
            f"{system_directives.strip()}\n"
            "</system_directives>\n\n"
            "<working_context>\n"
            f"{context_blob}\n"
            "</working_context>\n\n"
            "<operational_constraints>\n"
            f"{constraints_blob}\n"
            "</operational_constraints>\n\n"
            "<task_objective>\n"
            f"{task_objective.strip()}\n"
            "</task_objective>\n"
        )

