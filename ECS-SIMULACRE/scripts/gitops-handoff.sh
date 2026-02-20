#!/bin/bash
set -euo pipefail

ROOT="/Users/home/ECS-SIMULACRE"
OUT_DIR="/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/gitops_handoffs"
OBJECTIVE="Execute remote git push/merge for validated local Oracle changes."
ACTION="push+merge"
SEND_TMUX=0
SESSION="${TRINITY_SESSION:-trinity}"
WINDOW="${TRINITY_WINDOW:-0}"
PANE_INDEX=0

usage() {
  /bin/cat <<'EOF'
Usage:
  ./scripts/gitops-handoff.sh [options]

Options:
  --repo <path>         Repository root (default: /Users/home/ECS-SIMULACRE)
  --out-dir <path>      Handoff output directory
  --objective <text>    Objective to include in contract
  --action <value>      push | merge | push+merge (default: push+merge)
  --send-tmux           Send a short notification to Trinity tmux pane
  --session <name>      tmux session (default: $TRINITY_SESSION or trinity)
  --window <id>         tmux window (default: $TRINITY_WINDOW or 0)
  --pane-index <n>      tmux pane index for Trinity (default: 0)
  -h, --help            Show this help

Behavior:
  - Collects local git evidence.
  - Writes a WWWWWHS handoff contract for Trinity/Claude.
  - Never performs git push, merge, or any destructive git action.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo)
      ROOT="$2"
      shift 2
      ;;
    --out-dir)
      OUT_DIR="$2"
      shift 2
      ;;
    --objective)
      OBJECTIVE="$2"
      shift 2
      ;;
    --action)
      ACTION="$2"
      shift 2
      ;;
    --send-tmux)
      SEND_TMUX=1
      shift
      ;;
    --session)
      SESSION="$2"
      shift 2
      ;;
    --window)
      WINDOW="$2"
      shift 2
      ;;
    --pane-index)
      PANE_INDEX="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "[error] Unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
done

GIT_BIN="${GIT_BIN:-/usr/bin/git}"
DATE_BIN="${DATE_BIN:-/bin/date}"
MKDIR_BIN="${MKDIR_BIN:-/bin/mkdir}"

if [[ ! -x "$GIT_BIN" ]]; then
  echo "[error] git binary not executable at: $GIT_BIN" >&2
  exit 1
fi
if ! "$GIT_BIN" -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "[error] Not a git repository: $ROOT" >&2
  exit 1
fi

timestamp="$("$DATE_BIN" -u +%Y%m%dT%H%M%SZ)"
handoff_id="gitops-${timestamp}"
handoff_file="${OUT_DIR}/${handoff_id}.md"

"$MKDIR_BIN" -p "$OUT_DIR"

branch="$("$GIT_BIN" -C "$ROOT" branch --show-current 2>/dev/null || true)"
if [[ -z "$branch" ]]; then
  branch="(detached-or-unborn)"
fi

head_sha="$("$GIT_BIN" -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo "(unborn)")"
last_commit="$("$GIT_BIN" -C "$ROOT" log -1 --pretty=format:'%h %s (%ci)' 2>/dev/null || echo unknown)"
upstream="$("$GIT_BIN" -C "$ROOT" rev-parse --abbrev-ref --symbolic-full-name "@{upstream}" 2>/dev/null || echo "(no upstream)")"
repo_prefix="$("$GIT_BIN" -C "$ROOT" rev-parse --show-prefix 2>/dev/null || true)"
if [[ -n "$repo_prefix" ]]; then
  status_short="$("$GIT_BIN" -C "$ROOT" status --short -- "$repo_prefix" 2>/dev/null || true)"
  status_branch="$("$GIT_BIN" -C "$ROOT" status --short --branch -- "$repo_prefix" 2>/dev/null || true)"
  diff_unstaged="$("$GIT_BIN" -C "$ROOT" diff --stat -- "$repo_prefix" 2>/dev/null || true)"
  diff_staged="$("$GIT_BIN" -C "$ROOT" diff --cached --stat -- "$repo_prefix" 2>/dev/null || true)"
else
  status_short="$("$GIT_BIN" -C "$ROOT" status --short 2>/dev/null || true)"
  status_branch="$("$GIT_BIN" -C "$ROOT" status --short --branch 2>/dev/null || true)"
  diff_unstaged="$("$GIT_BIN" -C "$ROOT" diff --stat 2>/dev/null || true)"
  diff_staged="$("$GIT_BIN" -C "$ROOT" diff --cached --stat 2>/dev/null || true)"
fi

if [[ -z "$status_short" ]]; then
  status_short="(clean worktree)"
fi
if [[ -z "$diff_unstaged" ]]; then
  diff_unstaged="(no unstaged diff)"
fi
if [[ -z "$diff_staged" ]]; then
  diff_staged="(no staged diff)"
fi

/bin/cat >"$handoff_file" <<EOF
# GitOps Handoff Contract

- handoff_id: $handoff_id
- generated_utc: $timestamp

## WWWWWHS
- Who: ORACLE (Codex local execution seat)
- What: Delegate remote git ${ACTION} execution to TRINITY/Claude
- Why: Boot contract enforces local-only execution for ORACLE and explicit GitOps relay for push/merge
- Where: $ROOT
- When: $timestamp
- How: Validate evidence below, then execute remote git operations from Trinity seat
- Safety: No force-push, no history rewrite, no destructive git command without explicit Neo confirmation

## Objective
$OBJECTIVE

## Local Evidence Snapshot
- current_branch: $branch
- head_sha: $head_sha
- upstream: $upstream
- last_commit: $last_commit

\`\`\`text
$status_branch
\`\`\`

### Diff stat (unstaged)
\`\`\`text
$diff_unstaged
\`\`\`

### Diff stat (staged)
\`\`\`text
$diff_staged
\`\`\`

## Trinity Execution Checklist (proposed)
1. Review scope and validate branch policy.
2. Re-run tests/checks required by branch protection.
3. Execute git push and/or merge according to team policy.
4. Return proof bundle:
   - exact commands executed,
   - stdout/stderr snippets,
   - resulting commit SHA and remote branch/PR link.

## Explicit Non-Actions by ORACLE
- Did not run: \`git push\`
- Did not run: \`git merge\`
- Did not run: \`git rebase\`
- Did not run: \`git reset --hard\`
EOF

echo "[ok] handoff file: $handoff_file"

if [[ "$SEND_TMUX" -eq 1 ]]; then
  pane="${SESSION}:${WINDOW}.${PANE_INDEX}"
  if command -v tmux >/dev/null 2>&1 && tmux has-session -t "$SESSION" 2>/dev/null; then
    tmux send-keys -t "$pane" "GitOps handoff ready: $handoff_file" Enter
    echo "[ok] tmux notification sent to pane $pane"
  else
    echo "[warn] tmux unavailable or session missing; notification skipped"
  fi
fi
