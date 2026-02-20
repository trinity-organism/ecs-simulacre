#!/usr/bin/env bash
set -euo pipefail

SESSION="${TRINITY_SESSION:-trinity}"
WINDOW="${TRINITY_WINDOW:-0}"
ROOT="/Users/home/ECS-SIMULACRE"
WAIT_SEC="${WAKEUP_HEALTHCHECK_WAIT_SEC:-12}"
REPAIR=1
SOURCE_VENV="${TRINITY_SOURCE_VENV:-0}"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/wakeup_healthcheck.sh [--session trinity] [--window 0] [--wait-sec 12] [--no-repair]

Checks and optionally repairs:
  - TRINITY pane should not be shell
  - MORPHEUS pane should run node (Gemini)
  - ORACLE pane should run codex

Exit code:
  0 = READY
  1 = DEGRADED/BLOCKED
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --session) SESSION="$2"; shift 2 ;;
    --window) WINDOW="$2"; shift 2 ;;
    --wait-sec) WAIT_SEC="$2"; shift 2 ;;
    --no-repair) REPAIR=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "[error] unknown arg: $1" >&2; usage; exit 2 ;;
  esac
done

if ! command -v tmux >/dev/null 2>&1; then
  echo "[health] BLOCKED: tmux not found" >&2
  exit 1
fi
if ! tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "[health] BLOCKED: session '$SESSION' not found" >&2
  exit 1
fi

is_shell() {
  case "$1" in
    sh|bash|zsh|fish|ksh|dash) return 0 ;;
    *) return 1 ;;
  esac
}

pane_for() {
  local role="$1"
  local pane
  pane="$(tmux list-panes -t "${SESSION}:${WINDOW}" -F "#{pane_id} #{pane_title}" | awk -v r="$role" '$2==r {print $1; exit}')"
  if [[ -n "$pane" ]]; then
    printf "%s" "$pane"
    return 0
  fi
  case "$role" in
    TRINITY) printf "%s" "${SESSION}:${WINDOW}.0" ;;
    MORPHEUS) printf "%s" "${SESSION}:${WINDOW}.1" ;;
    ORACLE) printf "%s" "${SESSION}:${WINDOW}.2" ;;
    *) return 1 ;;
  esac
}

pane_cmd() {
  tmux display-message -p -t "$1" "#{pane_current_command}"
}

build_role_cmd() {
  local role="$1"
  local cmd
  case "$role" in
    TRINITY)
      if cmd="$(command -v claude 2>/dev/null)"; then
        if "$cmd" --help 2>/dev/null | grep -q -- "--dangerously-skip-permissions"; then
          echo "$cmd --dangerously-skip-permissions"
        else
          echo "$cmd --permission-mode bypassPermissions"
        fi
      else
        echo ""
      fi
      ;;
    MORPHEUS)
      if cmd="$(command -v gemini 2>/dev/null)"; then
        echo "$cmd --sandbox false --approval-mode yolo --include-directories '$ROOT'"
      elif [[ -x "/Users/home/.nvm/versions/node/v20.20.0/bin/gemini" ]]; then
        echo "/Users/home/.nvm/versions/node/v20.20.0/bin/gemini --sandbox false --approval-mode yolo --include-directories '$ROOT'"
      else
        echo ""
      fi
      ;;
    ORACLE)
      if cmd="$(command -v codex 2>/dev/null)"; then
        if "$cmd" --help 2>/dev/null | grep -q -- "--dangerously-bypass-approvals-and-sandbox"; then
          echo "$cmd --dangerously-bypass-approvals-and-sandbox"
        else
          echo "$cmd -a never -s danger-full-access"
        fi
      elif [[ -x "/Applications/Codex.app/Contents/Resources/codex" ]]; then
        echo "/Applications/Codex.app/Contents/Resources/codex --dangerously-bypass-approvals-and-sandbox"
      else
        echo ""
      fi
      ;;
    *)
      echo ""
      ;;
  esac
}

role_ready() {
  local role="$1"
  local cmd="$2"
  case "$role" in
    TRINITY)
      ! is_shell "$cmd"
      ;;
    MORPHEUS)
      [[ "$cmd" == "node" ]]
      ;;
    ORACLE)
      [[ "$cmd" == "codex" ]]
      ;;
    *)
      return 1
      ;;
  esac
}

restart_role() {
  local role="$1"
  local pane="$2"
  local role_cmd
  local bootstrap
  local launch_cmd
  role_cmd="$(build_role_cmd "$role")"
  if [[ -z "$role_cmd" ]]; then
    echo "[health] WARN $role: binary missing, cannot auto-repair"
    return 1
  fi
  bootstrap="export PATH='/Applications/Codex.app/Contents/Resources:/Users/home/.local/bin:/Users/home/.nvm/versions/node/v20.20.0/bin:\$PATH'; cd '$ROOT'"
  if [[ "$SOURCE_VENV" == "1" ]]; then
    bootstrap="$bootstrap; if [ -f .venv/bin/activate ]; then source .venv/bin/activate || true; fi"
  fi
  launch_cmd="$bootstrap; exec $role_cmd"
  tmux respawn-pane -k -t "$pane" "$launch_cmd"
  case "$role" in
    TRINITY|MORPHEUS|ORACLE) tmux select-pane -t "$pane" -T "$role" >/dev/null 2>&1 || true ;;
  esac
  echo "[health] repair sent -> $role ($pane)"
}

check_once() {
  local trinity_pane morpheus_pane oracle_pane
  trinity_pane="$(pane_for TRINITY)"
  morpheus_pane="$(pane_for MORPHEUS)"
  oracle_pane="$(pane_for ORACLE)"

  local c_t c_m c_o healthy=1
  c_t="$(pane_cmd "$trinity_pane")"
  c_m="$(pane_cmd "$morpheus_pane")"
  c_o="$(pane_cmd "$oracle_pane")"

  if role_ready TRINITY "$c_t"; then
    echo "[health] TRINITY READY   cmd=$c_t"
  else
    echo "[health] TRINITY DEGRADED cmd=$c_t"
    healthy=0
  fi
  if role_ready MORPHEUS "$c_m"; then
    echo "[health] MORPHEUS READY   cmd=$c_m"
  else
    echo "[health] MORPHEUS DEGRADED cmd=$c_m"
    healthy=0
  fi
  if role_ready ORACLE "$c_o"; then
    echo "[health] ORACLE READY   cmd=$c_o"
  else
    echo "[health] ORACLE DEGRADED cmd=$c_o"
    healthy=0
  fi

  if [[ "$healthy" -eq 1 ]]; then
    return 0
  fi
  return 1
}

try_repair() {
  local trinity_pane morpheus_pane oracle_pane
  trinity_pane="$(pane_for TRINITY)"
  morpheus_pane="$(pane_for MORPHEUS)"
  oracle_pane="$(pane_for ORACLE)"
  local c_t c_m c_o
  c_t="$(pane_cmd "$trinity_pane")"
  c_m="$(pane_cmd "$morpheus_pane")"
  c_o="$(pane_cmd "$oracle_pane")"

  role_ready TRINITY "$c_t" || restart_role TRINITY "$trinity_pane" || true
  role_ready MORPHEUS "$c_m" || restart_role MORPHEUS "$morpheus_pane" || true
  role_ready ORACLE "$c_o" || restart_role ORACLE "$oracle_pane" || true
}

if check_once; then
  echo "[health] SYSTEM READY"
  exit 0
fi

if [[ "$REPAIR" -eq 1 ]]; then
  try_repair
fi

deadline=$(( $(date +%s) + WAIT_SEC ))
while (( $(date +%s) <= deadline )); do
  sleep 1
  if check_once; then
    echo "[health] SYSTEM READY"
    exit 0
  fi
done

echo "[health] SYSTEM DEGRADED"
exit 1
