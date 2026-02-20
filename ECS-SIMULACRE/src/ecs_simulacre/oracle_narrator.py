from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


DEFAULT_IPC_ROOT = Path("/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs")
DEFAULT_OUTPUT_ROOT = Path("/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/oracle_outputs")
DEFAULT_XTTS_MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"


@dataclass
class AnalysisBundle:
    objective: str
    actions: list[str]
    decisions: list[str]
    risks: list[str]
    next_steps: list[str]


def _uniq(items: Iterable[str], max_items: int = 6) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in items:
        item = " ".join(raw.strip().split())
        if not item:
            continue
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
        if len(out) >= max_items:
            break
    return out


def _extract_matches(lines: list[str], patterns: list[str], max_items: int = 6) -> list[str]:
    rx = re.compile("|".join(patterns), re.IGNORECASE)
    return _uniq([line for line in lines if rx.search(line)], max_items=max_items)


def build_analysis(chat_text: str) -> AnalysisBundle:
    lines = [line.strip() for line in chat_text.splitlines() if line.strip()]
    if not lines:
        return AnalysisBundle(
            objective="Aucun objectif detecte.",
            actions=[],
            decisions=[],
            risks=[],
            next_steps=[],
        )

    objective = "Aucun objectif explicite detecte."
    for line in lines:
        if re.search(r"\b(objective|objectif|mission|goal)\b", line, re.IGNORECASE):
            objective = line
            break
    if objective == "Aucun objectif explicite detecte.":
        objective = lines[0][:220]

    actions = _extract_matches(
        lines,
        patterns=[
            r"\b(run|execute|executer|launch|lancer|apply|patch|build|implement|implementer|send|envoyer)\b",
            r"\b(wakeup|tmux|pytest|python|pip|make|git|docker)\b",
            r"^\$",
        ],
    )
    decisions = _extract_matches(
        lines,
        patterns=[r"\b(decision|verdict|go/nogo|go\b|nogo|gate|trigger|choix|priorite)\b"],
    )
    risks = _extract_matches(
        lines,
        patterns=[r"\b(risk|risque|error|erreur|timeout|blocked|degraded|fail|echec|warning|warn)\b"],
    )
    next_steps = _extract_matches(
        lines,
        patterns=[r"\b(next|prochaine|ensuite|todo|to do|next step|action suivante)\b"],
    )

    return AnalysisBundle(
        objective=objective,
        actions=actions,
        decisions=decisions,
        risks=risks,
        next_steps=next_steps,
    )


def build_narration(bundle: AnalysisBundle) -> str:
    actions = "; ".join(bundle.actions[:3]) if bundle.actions else "aucune action explicite detectee"
    risks = "; ".join(bundle.risks[:3]) if bundle.risks else "aucun risque critique explicite"
    nxt = "; ".join(bundle.next_steps[:3]) if bundle.next_steps else "prochaine action non explicite"
    return "\n".join(
        [
            "Resume pour Neo:",
            f"Objectif: {bundle.objective}",
            f"Actions cles: {actions}.",
            f"Risques: {risks}.",
            f"Prochaine etape: {nxt}.",
        ]
    )


def render_analysis_txt(bundle: AnalysisBundle, xtts_executed: bool) -> str:
    execution_label = "Tested / Observed" if xtts_executed else "NOT EXECUTED"
    risks = bundle.risks or ["Aucun risque explicite detecte."]
    next_steps = bundle.next_steps or ["Definir une prochaine action mesurable <=30 min."]
    actions = bundle.actions or ["Aucune action explicite detectee."]
    decisions = bundle.decisions or ["Aucune decision explicite detectee."]

    return "\n".join(
        [
            "ORACLE Parallel Analysis",
            "",
            f"Objective: {bundle.objective}",
            "",
            "Evidence tiers:",
            f"- Tested / Observed: generation des fichiers de narration ({execution_label} pour XTTS)",
            f"- Probable: {actions[0]}",
            f"- Speculative: {risks[0]}",
            "",
            "Actions:",
            *[f"- {item}" for item in actions],
            "",
            "Decisions:",
            *[f"- {item}" for item in decisions],
            "",
            "Risks:",
            *[f"- {item}" for item in risks],
            "",
            "Next:",
            *[f"- {item}" for item in next_steps],
        ]
    )


def _latest_run_dir(ipc_root: Path) -> Path:
    runs = [p for p in ipc_root.glob("ipc_*") if p.is_dir()]
    if not runs:
        raise FileNotFoundError(f"No ipc run found under {ipc_root}")
    return max(runs, key=lambda p: p.stat().st_mtime)


def load_chat_text(chat_file: Path | None, ipc_root: Path = DEFAULT_IPC_ROOT) -> tuple[str, list[str]]:
    if chat_file is not None:
        return chat_file.read_text(encoding="utf-8"), [str(chat_file)]

    run_dir = _latest_run_dir(ipc_root)
    sources: list[str] = []
    chunks: list[str] = []
    for name in ("TRINITY.md", "MORPHEUS.md", "ORACLE.md", "TRINITY_MONITOR.md", "EGO_SUMMARY.md"):
        path = run_dir / name
        if path.exists():
            sources.append(str(path))
            chunks.append(f"### {name}\n{path.read_text(encoding='utf-8')}")
    if not chunks:
        raise FileNotFoundError(f"No readable markdown outputs found in {run_dir}")
    return "\n\n".join(chunks), sources


def synthesize_xtts(
    *,
    text: str,
    out_wav: Path,
    model_name: str = DEFAULT_XTTS_MODEL,
    language: str = "fr",
    speaker_wav: Path | None = None,
) -> dict:
    tts_bin = shutil.which("tts")
    if not tts_bin:
        return {
            "executed": False,
            "status": "NOT EXECUTED",
            "reason": "tts binary not found in PATH",
            "out_wav": str(out_wav),
        }

    cmd = [
        tts_bin,
        "--model_name",
        model_name,
        "--text",
        text,
        "--out_path",
        str(out_wav),
    ]
    if speaker_wav:
        cmd.extend(["--speaker_wav", str(speaker_wav)])
        cmd.extend(["--language_idx", language])
    else:
        cmd.extend(["--language_idx", language])

    try:
        completed = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return {
            "executed": True,
            "status": "Tested / Observed",
            "out_wav": str(out_wav),
            "stdout_tail": completed.stdout[-1000:],
        }
    except subprocess.CalledProcessError as exc:
        return {
            "executed": False,
            "status": "NOT EXECUTED",
            "reason": "xtts command failed",
            "stderr_tail": (exc.stderr or "")[-1200:],
            "out_wav": str(out_wav),
        }


def run_oracle_parallel_chat(
    *,
    chat_file: Path | None,
    output_dir: Path,
    enable_xtts: bool,
    xtts_model: str,
    xtts_language: str,
    speaker_wav: Path | None,
) -> dict:
    chat_text, sources = load_chat_text(chat_file)
    run_id = datetime.now(timezone.utc).strftime("oracle_%Y%m%dT%H%M%SZ")
    run_dir = output_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        future_analysis = pool.submit(build_analysis, chat_text)
        future_narration = pool.submit(lambda text: build_narration(build_analysis(text)), chat_text)
        bundle = future_analysis.result()
        narration = future_narration.result()

    narration_path = run_dir / "neo_summary.txt"
    analysis_path = run_dir / "oracle_analysis.txt"
    audio_script_path = run_dir / "neo_audio_script.txt"
    report_path = run_dir / "oracle_report.json"
    audio_out = run_dir / "neo_summary_xtts.wav"

    xtts_status = {
        "executed": False,
        "status": "NOT EXECUTED",
        "reason": "XTTS disabled by flag",
        "out_wav": str(audio_out),
    }
    if enable_xtts:
        xtts_status = synthesize_xtts(
            text=narration,
            out_wav=audio_out,
            model_name=xtts_model,
            language=xtts_language,
            speaker_wav=speaker_wav,
        )

    narration_path.write_text(narration + "\n", encoding="utf-8")
    audio_script_path.write_text(narration + "\n", encoding="utf-8")
    analysis_path.write_text(render_analysis_txt(bundle, xtts_executed=bool(xtts_status.get("executed"))), encoding="utf-8")

    report = {
        "run_id": run_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "sources": sources,
        "output_dir": str(run_dir),
        "analysis": asdict(bundle),
        "xtts": xtts_status,
        "files": {
            "summary_txt": str(narration_path),
            "analysis_txt": str(analysis_path),
            "audio_script_txt": str(audio_script_path),
            "audio_wav": str(audio_out),
        },
    }
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ORACLE parallel text analysis + narration + XTTS output")
    parser.add_argument("--chat", type=Path, default=None, help="Path to chat txt/md input. If omitted, uses latest ipc run.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
        help=f"Output root directory (default: {DEFAULT_OUTPUT_ROOT})",
    )
    parser.add_argument("--xtts-model", default=DEFAULT_XTTS_MODEL, help="XTTS model name")
    parser.add_argument("--xtts-language", default="fr", help="XTTS language index")
    parser.add_argument("--speaker-wav", type=Path, default=None, help="Optional speaker reference wav")
    parser.add_argument("--no-xtts", action="store_true", help="Disable XTTS synthesis")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    report = run_oracle_parallel_chat(
        chat_file=args.chat,
        output_dir=args.out_dir,
        enable_xtts=not args.no_xtts,
        xtts_model=args.xtts_model,
        xtts_language=args.xtts_language,
        speaker_wav=args.speaker_wav,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

