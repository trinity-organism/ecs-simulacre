from __future__ import annotations

from pathlib import Path

from ecs_simulacre.cmf.models import WWWWWHSFrame
from ecs_simulacre.pipeline.prompts import load_prompt

TARGET_TO_TEMPLATE = {
    "trinity": "ipc_ego_to_trinity.txt",
    "morpheus": "ipc_ego_to_morpheus.txt",
    "oracle": "ipc_ego_to_oracle.txt",
}

ROOT_DIR = Path(__file__).resolve().parents[3]
UNIVERSAL_ALIGNMENT_FILES = [
    ROOT_DIR / "NEO_ALIGNMENT_CONTRACT_v4_1.md",
    ROOT_DIR / "NEO_ALIGNMENT_CONTRACT_v4.md",
]
ROLE_ALIGNMENT_FILES = {
    "trinity": ROOT_DIR / "TRINITY_ALIGNMENT_ROOT.md",
    "morpheus": ROOT_DIR / "MORPHEUS_ALIGNMENT_ROOT.md",
    "oracle": ROOT_DIR / "ORACLE_ALIGNMENT_ROOT.md",
}


def _load_alignment_contract(target: str) -> str:
    chunks: list[str] = []
    for file_path in UNIVERSAL_ALIGNMENT_FILES:
        if file_path.exists():
            chunks.append(file_path.read_text(encoding="utf-8").strip())
            break
    role_file = ROLE_ALIGNMENT_FILES.get(target)
    if role_file is not None and role_file.exists():
        chunks.append(role_file.read_text(encoding="utf-8").strip())
    if not chunks:
        return (
            "NEO alignment fallback active: keep language simple, include mandatory output header, "
            "and if alignment <96% ask 3 clarification questions then stop."
        )
    return "\n\n".join(chunks)


def render_ego_contract(
    *,
    target: str,
    frame: WWWWWHSFrame,
    objective: str,
    constraints: list[str] | None = None,
    evidence: list[str] | None = None,
) -> str:
    key = target.strip().lower()
    template_name = TARGET_TO_TEMPLATE.get(key)
    if template_name is None:
        raise ValueError(f"Unsupported IPC target: {target}")

    template = load_prompt(template_name)
    constraints_blob = "\n".join(f"- {item}" for item in (constraints or ["No extra constraints"]))
    evidence_blob = "\n".join(f"- {item}" for item in (evidence or ["No explicit evidence provided"]))
    alignment_blob = _load_alignment_contract(key)
    return template.format(
        who=frame.who,
        what=frame.what,
        why=frame.why,
        where=frame.where,
        when=frame.when,
        how=frame.how,
        safety=frame.safety,
        objective=objective.strip(),
        constraints=constraints_blob,
        evidence=evidence_blob,
        alignment_contract=alignment_blob,
    )
