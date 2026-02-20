#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SESSION="trinity-yolo"
DRY_RUN=0
ATTACH=1
ACTION="start"
GEMINI_CTRL_Y="${TRINITY_GEMINI_CTRL_Y:-1}"
SOURCE_VENV="${TRINITY_SOURCE_VENV:-0}"
EXTRA_PATH="/Applications/Codex.app/Contents/Resources:/Users/home/.local/bin:/Users/home/.nvm/versions/node/v20.20.0/bin"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/trinity_tmux.sh [session_name]
  ./scripts/trinity_tmux.sh --kill [session_name]
  ./scripts/trinity_tmux.sh --dry-run [session_name]
  ./scripts/trinity_tmux.sh --no-attach [session_name]

Environment overrides:
  TRINITY_CODEX_CMD   (command for Codex seat, danger/full access expected)
  TRINITY_TRINITY_CMD (command for Trinity seat, defaults to Claude dangerous flag)
  TRINITY_MORPHEUS_CMD(command for Morpheus seat, defaults to Gemini interactive mode)
  TRINITY_GEMINI_CTRL_Y (default: 1, sends Ctrl+Y in Gemini pane after startup)
  TRINITY_SOURCE_VENV (default: 0, set 1 to source .venv on boot)
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --kill)
      ACTION="kill"
      shift
      if [[ $# -gt 0 && "${1:-}" != --* ]]; then
        SESSION="$1"
        shift
      fi
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      if [[ $# -gt 0 && "${1:-}" != --* ]]; then
        SESSION="$1"
        shift
      fi
      ;;
    --no-attach)
      ATTACH=0
      shift
      if [[ $# -gt 0 && "${1:-}" != --* ]]; then
        SESSION="$1"
        shift
      fi
      ;;
    *)
      SESSION="$1"
      shift
      ;;
  esac
done

if ! command -v tmux >/dev/null 2>&1; then
  echo "[error] tmux not found in PATH"
  exit 1
fi

if [[ "$ACTION" == "kill" ]]; then
  if tmux has-session -t "$SESSION" 2>/dev/null; then
    tmux kill-session -t "$SESSION"
    echo "[ok] killed session: $SESSION"
  else
    echo "[info] no session named: $SESSION"
  fi
  exit 0
fi

has_help_flag() {
  local cmd="$1"
  local flag="$2"
  "$cmd" --help 2>/dev/null | grep -q -- "$flag"
}

build_default_cmds() {
  local codex="codex"
  local trinity="claude"
  local morpheus="gemini"
  local codex_bin=""
  local claude_bin=""
  local gemini_bin=""

  if codex_bin="$(command -v codex 2>/dev/null)"; then
    if has_help_flag "$codex_bin" "--dangerously-bypass-approvals-and-sandbox"; then
      codex="$codex_bin --dangerously-bypass-approvals-and-sandbox"
    else
      codex="$codex_bin -a never -s danger-full-access"
    fi
  elif [[ -x "/Applications/Codex.app/Contents/Resources/codex" ]]; then
    codex="/Applications/Codex.app/Contents/Resources/codex --dangerously-bypass-approvals-and-sandbox"
  fi

  if claude_bin="$(command -v claude 2>/dev/null)"; then
    if has_help_flag "$claude_bin" "--dangerously-skip-permissions"; then
      trinity="$claude_bin --dangerously-skip-permissions"
    else
      trinity="$claude_bin --permission-mode bypassPermissions"
    fi
  fi

  if [[ -x "/Users/home/.nvm/versions/node/v20.20.0/bin/gemini" ]]; then
    morpheus="/Users/home/.nvm/versions/node/v20.20.0/bin/gemini --sandbox false --approval-mode yolo --include-directories '$ROOT'"
  elif gemini_bin="$(command -v gemini 2>/dev/null)"; then
    morpheus="$gemini_bin --sandbox false --approval-mode yolo --include-directories '$ROOT'"
  fi

  echo "$codex|$trinity|$morpheus"
}

DEFAULTS="$(build_default_cmds)"
CODEX_DEFAULT="${DEFAULTS%%|*}"
REST_DEFAULTS="${DEFAULTS#*|}"
TRINITY_DEFAULT="${REST_DEFAULTS%%|*}"
MORPHEUS_DEFAULT="${REST_DEFAULTS##*|}"

CODEX_CMD="${TRINITY_CODEX_CMD:-$CODEX_DEFAULT}"
TRINITY_CMD="${TRINITY_TRINITY_CMD:-${TRINITY_CLAUDE_CMD:-$TRINITY_DEFAULT}}"
MORPHEUS_CMD="${TRINITY_MORPHEUS_CMD:-${TRINITY_GEMINI_CMD:-$MORPHEUS_DEFAULT}}"

check_binary() {
  local cmdline="$1"
  local label="$2"
  local bin="${cmdline%% *}"
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "[warn] $label command not found: $bin (pane will stay in shell)"
    return 1
  fi
  return 0
}

print_plan() {
  cat <<EOF
[plan] session: $SESSION
[plan] root:    $ROOT
[plan] codex:   $CODEX_CMD
[plan] trinity: $TRINITY_CMD
[plan] morpheus:$MORPHEUS_CMD
EOF
}

if tmux has-session -t "$SESSION" 2>/dev/null; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    print_plan
    echo "[dry-run] session already running: $SESSION"
    exit 0
  fi
  if [[ "$ATTACH" -eq 1 ]]; then
    tmux attach -t "$SESSION"
  else
    echo "[ok] session already running: $SESSION"
  fi
  exit 0
fi

check_binary "$CODEX_CMD" "Codex" || true
check_binary "$TRINITY_CMD" "Trinity" || true
check_binary "$MORPHEUS_CMD" "Morpheus" || true

print_plan

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "[dry-run] no tmux session created"
  exit 0
fi

tmux new-session -d -s "$SESSION" -n trinity -c "$ROOT"
tmux split-window -h -t "$SESSION":trinity.0 -c "$ROOT"
tmux split-window -v -t "$SESSION":trinity.0 -c "$ROOT"
tmux select-layout -t "$SESSION":trinity tiled
tmux set-option -t "$SESSION" -g mouse on
tmux set-option -t "$SESSION" -g allow-set-title off
tmux set-window-option -t "$SESSION":trinity pane-border-status top
tmux set-window-option -t "$SESSION":trinity pane-border-format '#{pane_title}'
tmux select-pane -t "$SESSION":trinity.0 -T "TRINITY"
tmux select-pane -t "$SESSION":trinity.1 -T "MORPHEUS"
tmux select-pane -t "$SESSION":trinity.2 -T "ORACLE"

BOOTSTRAP_CMD="export PATH='$EXTRA_PATH:\$PATH'; cd '$ROOT'"
if [[ "$SOURCE_VENV" == "1" ]]; then
  BOOTSTRAP_CMD="$BOOTSTRAP_CMD; if [ -f .venv/bin/activate ]; then source .venv/bin/activate || true; fi"
fi

tmux respawn-pane -k -t "$SESSION":trinity.0 "$BOOTSTRAP_CMD; exec $TRINITY_CMD"
tmux respawn-pane -k -t "$SESSION":trinity.1 "$BOOTSTRAP_CMD; exec $MORPHEUS_CMD"
tmux respawn-pane -k -t "$SESSION":trinity.2 "$BOOTSTRAP_CMD; exec $CODEX_CMD"
if [[ "$GEMINI_CTRL_Y" == "1" ]]; then
  tmux run-shell "sleep 1.8; tmux send-keys -t '$SESSION':trinity.1 C-y"
fi

tmux select-pane -t "$SESSION":trinity.0
tmux display-message -t "$SESSION":trinity "Trinity YOLO session ready: $SESSION"
if [[ "$ATTACH" -eq 1 ]]; then
  tmux attach -t "$SESSION"
fi
