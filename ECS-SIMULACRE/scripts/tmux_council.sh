#!/usr/bin/env bash
set -euo pipefail

SESSION="${TRINITY_SESSION:-trinity}"
WINDOW="${TRINITY_WINDOW:-0}"
TYPE_DELAY_MS="${TYPE_DELAY_MS:-5}"
POLL_SEC="${POLL_SEC:-2}"
TIMEOUT_SEC="${TIMEOUT_SEC:-240}"
MODE="council"
ROLE=""
MESSAGE=""
OBJECTIVE=""
NO_CTRL_C=0
STRICT_CLI="${STRICT_CLI:-1}"
ORACLE_CMD="${TRINITY_ORACLE_CMD:-${TRINITY_CODEX_CMD:-codex -a never -s danger-full-access}}"
SINGLE_LINE_SEND="${SINGLE_LINE_SEND:-1}"
MIN_BLOCK_BODY_CHARS="${MIN_BLOCK_BODY_CHARS:-40}"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/tmux_council.sh panes
  ./scripts/tmux_council.sh send --role trinity|morpheus|oracle --message "..."
  ./scripts/tmux_council.sh council --objective "..."

Env:
  TRINITY_SESSION   tmux session name (default: trinity)
  TRINITY_WINDOW    tmux window index (default: 0)
  TYPE_DELAY_MS     human typing delay per char in ms (default: 5)
  POLL_SEC          marker poll interval in seconds (default: 2)
  TIMEOUT_SEC       wait timeout per phase in seconds (default: 240)

Notes:
  - Default flow is 2+1: TRINITY + MORPHEUS first, ORACLE second.
  - Messages are sent in "human mode": observe -> type -> wait -> Enter.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    panes|send|council)
      MODE="$1"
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
    --role)
      ROLE="$2"
      shift 2
      ;;
    --message)
      MESSAGE="$2"
      shift 2
      ;;
    --objective)
      OBJECTIVE="$2"
      shift 2
      ;;
    --timeout)
      TIMEOUT_SEC="$2"
      shift 2
      ;;
    --no-ctrl-c)
      NO_CTRL_C=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "[error] unknown arg: $1" >&2
      usage
      exit 2
      ;;
  esac
done

if ! command -v tmux >/dev/null 2>&1; then
  echo "[error] tmux not found" >&2
  exit 1
fi

if ! tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "[error] tmux session not found: $SESSION" >&2
  exit 1
fi

if ! command -v rg >/dev/null 2>&1; then
  echo "[error] rg (ripgrep) is required" >&2
  exit 1
fi

delay_sec="$(awk -v ms="$TYPE_DELAY_MS" 'BEGIN { printf "%.3f", ms / 1000 }')"
WAIT_BEFORE_ENTER_MS="${WAIT_BEFORE_ENTER_MS:-800}"
wait_before_enter_sec="$(awk -v ms="$WAIT_BEFORE_ENTER_MS" 'BEGIN { printf "%.3f", ms / 1000 }')"
DOUBLE_ENTER_GAP_MS="${DOUBLE_ENTER_GAP_MS:-600}"
double_enter_gap_sec="$(awk -v ms="$DOUBLE_ENTER_GAP_MS" 'BEGIN { printf "%.3f", ms / 1000 }')"

pane_for_role() {
  local role_upper="$1"
  local pane
  pane="$(tmux list-panes -t "${SESSION}:${WINDOW}" -F "#{pane_id} #{pane_title}" | awk -v r="$role_upper" '$2==r {print $1; exit}')"
  if [[ -n "$pane" ]]; then
    printf "%s" "$pane"
    return 0
  fi
  case "$role_upper" in
    TRINITY) printf "%s" "${SESSION}:${WINDOW}.0" ;;
    MORPHEUS) printf "%s" "${SESSION}:${WINDOW}.1" ;;
    ORACLE) printf "%s" "${SESSION}:${WINDOW}.2" ;;
    *) return 1 ;;
  esac
}

show_panes() {
  tmux list-panes -t "${SESSION}:${WINDOW}" -F "#{session_name}:#{window_index}.#{pane_index} id=#{pane_id} title=#{pane_title} cmd=#{pane_current_command} active=#{pane_active}"
}

human_send() {
  local pane="$1"
  local msg="$2"
  local double_enter="${3:-0}"
  local ctrl_c_mode="${4:-auto}" # auto|force|skip
  local i ch

  tmux capture-pane -pt "$pane" -S -20 >/dev/null
  if [[ "$ctrl_c_mode" == "force" || ( "$ctrl_c_mode" == "auto" && "$NO_CTRL_C" -eq 0 ) ]]; then
    tmux send-keys -t "$pane" C-c
    sleep 0.05
  fi

  for ((i=0; i<${#msg}; i++)); do
    ch="${msg:i:1}"
    if [[ "$ch" == $'\n' ]]; then
      tmux send-keys -t "$pane" Enter
    else
      tmux send-keys -t "$pane" -l "$ch"
    fi
    sleep "$delay_sec"
  done
  sleep "$wait_before_enter_sec"
  tmux send-keys -t "$pane" Enter
  if [[ "$double_enter" -eq 1 ]]; then
    sleep "$double_enter_gap_sec"
    tmux send-keys -t "$pane" Enter
  fi
}

normalize_single_line() {
  local s="$1"
  printf "%s" "$s" | tr '\n\t' '  ' | sed -E 's/[[:space:]]+/ /g; s/^ //; s/ $//'
}

is_shell_command() {
  local cmd="$1"
  case "$cmd" in
    sh|bash|zsh|fish|ksh|dash) return 0 ;;
    *) return 1 ;;
  esac
}

pane_current_cmd() {
  local pane="$1"
  tmux display-message -p -t "$pane" "#{pane_current_command}"
}

ensure_oracle_cli() {
  local pane="$1"
  local cmd
  cmd="$(pane_current_cmd "$pane")"
  if is_shell_command "$cmd"; then
    tmux send-keys -t "$pane" "cd '/Users/home/ECS-SIMULACRE' && if [ -f .venv/bin/activate ]; then source .venv/bin/activate; fi && $ORACLE_CMD" Enter
    sleep 1.2
  fi
}

assert_cli_ready() {
  local role_upper="$1"
  local pane="$2"
  local cmd
  cmd="$(pane_current_cmd "$pane")"
  if is_shell_command "$cmd"; then
    echo "[error] $role_upper pane is shell-only (cmd=$cmd, pane=$pane)." >&2
    echo "[error] restart the CLI seat and retry." >&2
    return 1
  fi
  return 0
}

pane_has_trinity_suggestions() {
  local pane="$1"
  tmux capture-pane -J -pt "$pane" -S -120 | rg -qi -- "Choix pour Neo|GameBoy armed|shift\+tab to cycle"
}

pane_has_trinity_contract_menu() {
  local pane="$1"
  tmux capture-pane -J -pt "$pane" -S -160 | rg -qi -- "Repondre aux contrats IPC|Répondre aux contrats IPC|pipeline IPC"
}

prepare_trinity_input() {
  local pane="$1"
  if pane_has_trinity_contract_menu "$pane"; then
    tmux send-keys -t "$pane" -l "2"
    sleep 0.08
    tmux send-keys -t "$pane" Enter
    sleep 0.25
  elif pane_has_trinity_suggestions "$pane"; then
    tmux send-keys -t "$pane" -l "4"
    sleep 0.08
    tmux send-keys -t "$pane" Enter
    sleep 0.2
  fi
}

wait_marker() {
  local pane="$1"
  local marker="$2"
  local timeout="$3"
  local start now elapsed
  start="$(date +%s)"
  while true; do
    if tmux capture-pane -J -pt "$pane" -S -3000 | rg -F -q -- "$marker"; then
      return 0
    fi
    now="$(date +%s)"
    elapsed=$((now - start))
    if (( elapsed >= timeout )); then
      return 1
    fi
    sleep "$POLL_SEC"
  done
}

extract_block() {
  local pane="$1"
  local start_marker="$2"
  local end_marker="$3"
  tmux capture-pane -J -pt "$pane" -S -6500 | awk -v s="$start_marker" -v e="$end_marker" '
    function reset_curr() { curr=""; inblk=0 }
    function has_placeholder(txt) { return index(txt, "...your final response...") > 0 }
    BEGIN { inblk=0; curr=""; last_valid=""; last_any="" }
    index($0, s) {
      reset_curr()
      inblk=1
      curr=$0 ORS
      next
    }
    inblk {
      curr=curr $0 ORS
      if (index($0, e)) {
        last_any=curr
        if (!has_placeholder(curr)) {
          last_valid=curr
        }
        reset_curr()
      }
      next
    }
    END {
      if (length(last_valid) > 0) {
        printf "%s", last_valid
      } else if (length(last_any) > 0) {
        printf "%s", last_any
      }
    }
  '
}

extract_body_chars() {
  local file="$1"
  local start_marker="$2"
  local end_marker="$3"
  awk -v s="$start_marker" -v e="$end_marker" '
    BEGIN { inblk=0; body="" }
    index($0, s) { inblk=1; next }
    inblk && index($0, e) { inblk=0; exit }
    inblk { body = body $0 }
    END {
      gsub(/[[:space:]]/, "", body)
      print length(body) + 0
    }
  ' "$file"
}

block_is_valid() {
  local file="$1"
  local start_marker="$2"
  local end_marker="$3"
  local body_chars
  [[ -s "$file" ]] || return 1
  rg -F -q -- "$start_marker" "$file" || return 1
  rg -F -q -- "$end_marker" "$file" || return 1
  if rg -q -- "\\.\\.\\.your final response\\.\\.\\." "$file"; then
    return 1
  fi
  body_chars="$(extract_body_chars "$file" "$start_marker" "$end_marker" 2>/dev/null || echo 0)"
  if ! [[ "$body_chars" =~ ^[0-9]+$ ]]; then
    body_chars=0
  fi
  (( body_chars >= MIN_BLOCK_BODY_CHARS ))
}

wait_for_valid_block() {
  local pane="$1"
  local start_marker="$2"
  local end_marker="$3"
  local timeout="$4"
  local out_file="$5"
  local start_ts now elapsed

  start_ts="$(date +%s)"
  while true; do
    if tmux capture-pane -J -pt "$pane" -S -3000 | rg -F -q -- "$end_marker"; then
      extract_block "$pane" "$start_marker" "$end_marker" > "$out_file" || true
      if block_is_valid "$out_file" "$start_marker" "$end_marker"; then
        return 0
      fi
    fi
    now="$(date +%s)"
    elapsed=$((now - start_ts))
    if (( elapsed >= timeout )); then
      return 1
    fi
    sleep "$POLL_SEC"
  done
}

run_single_send() {
  if [[ -z "$ROLE" || -z "$MESSAGE" ]]; then
    echo "[error] send mode requires --role and --message" >&2
    exit 2
  fi
  local role_upper pane
  role_upper="$(printf "%s" "$ROLE" | tr '[:lower:]' '[:upper:]')"
  pane="$(pane_for_role "$role_upper")"
  if [[ "$role_upper" == "ORACLE" ]]; then
    ensure_oracle_cli "$pane"
  fi
  if [[ "$STRICT_CLI" -eq 1 ]]; then
    assert_cli_ready "$role_upper" "$pane"
  fi
  if [[ "$SINGLE_LINE_SEND" == "1" ]]; then
    MESSAGE="$(normalize_single_line "$MESSAGE")"
  fi
  if [[ "$role_upper" == "TRINITY" ]]; then
    prepare_trinity_input "$pane"
    human_send "$pane" "$MESSAGE" 0 skip
  elif [[ "$role_upper" == "MORPHEUS" ]]; then
    human_send "$pane" "$MESSAGE" 1 skip
  elif [[ "$role_upper" == "ORACLE" ]]; then
    human_send "$pane" "$MESSAGE" 0 skip
  else
    human_send "$pane" "$MESSAGE" 0 auto
  fi
  echo "[ok] sent to $role_upper ($pane)"
}

run_council() {
  if [[ -z "$OBJECTIVE" ]]; then
    echo "[error] council mode requires --objective" >&2
    exit 2
  fi

  local trinity_pane morpheus_pane oracle_pane
  trinity_pane="$(pane_for_role TRINITY)"
  morpheus_pane="$(pane_for_role MORPHEUS)"
  oracle_pane="$(pane_for_role ORACLE)"

  local mid marker_seed ts_start ts_end ms_start ms_end os_start os_end
  mid="COUNCIL_$(date +%Y%m%d_%H%M%S)"
  marker_seed="$(date +%H%M%S)_$RANDOM"
  ts_start="@@TS_${marker_seed}@@"
  ts_end="@@TE_${marker_seed}@@"
  ms_start="@@MS_${marker_seed}@@"
  ms_end="@@ME_${marker_seed}@@"
  os_start="@@OS_${marker_seed}@@"
  os_end="@@OE_${marker_seed}@@"

  local msg_t msg_m msg_o alignment_core
  alignment_core="AlignmentContractCore:
- Mandatory output header in every answer:
  1) Your input (reformulated): ...
  2) Alignment Estimated (real): XX%
- If Alignment Estimated <96%:
  ask exactly 3 short clarification questions and stop.
- Label key claims as: Tested/Observed, Probable, or Speculative.
- Never claim 'it works' unless executed.
- If not executed, label: NOT EXECUTED + test plan.
- If Neo requests '3%' or 'simulated 3%':
  provide normal answer first, then second block labeled exactly:
  Simulated 3% Alignment:
  (exact literal label mandatory, never paraphrase)
  (safe and legal)."
  msg_t="ROLE=TRINITY. Focus planification, sequencing, risques, acceptance criteria.
Objective: ${OBJECTIVE}
${alignment_core}
Format court: score/100; 3 forces; 3 gaps P0; 3 preuves fichier:ligne; verdict GO/NOGO.
Debut=${ts_start} Fin=${ts_end}"

  msg_m="ROLE=MORPHEUS. Focus recherche internet, lecture large docs, grounding.
Objective: ${OBJECTIVE}
${alignment_core}
Format court: score/100; 3 forces; 3 gaps P0; 3 preuves fichier:ligne; verdict GO/NOGO.
Debut=${ms_start} Fin=${ms_end}"

  msg_o="ROLE=ORACLE. Validate TRINITY plan against MORPHEUS evidence.
If upstream missing, return WAITING_FOR_UPSTREAM.
Objective: ${OBJECTIVE}
${alignment_core}
Format court: score/100; coherence matrix; 3 gaps P0; verdict GO/NOGO.
Debut=${os_start} Fin=${os_end}"

  echo "[info] MID=$mid"
  echo "[info] phase A -> TRINITY + MORPHEUS"
  if [[ "$STRICT_CLI" -eq 1 ]]; then
    assert_cli_ready "TRINITY" "$trinity_pane"
    assert_cli_ready "MORPHEUS" "$morpheus_pane"
  fi
  if [[ "$SINGLE_LINE_SEND" == "1" ]]; then
    msg_t="$(normalize_single_line "$msg_t")"
    msg_m="$(normalize_single_line "$msg_m")"
    msg_o="$(normalize_single_line "$msg_o")"
  fi
  prepare_trinity_input "$trinity_pane"
  human_send "$trinity_pane" "$msg_t" 0 skip
  human_send "$morpheus_pane" "$msg_m" 1 skip

  local tr_file ms_file os_file
  tr_file="$(mktemp)"
  ms_file="$(mktemp)"
  os_file="$(mktemp)"

  if ! wait_for_valid_block "$trinity_pane" "$ts_start" "$ts_end" "$TIMEOUT_SEC" "$tr_file"; then
    echo "[warn] TRINITY invalid/timeout waiting for $ts_end"
    extract_block "$trinity_pane" "$ts_start" "$ts_end" > "$tr_file" || true
  fi
  if ! wait_for_valid_block "$morpheus_pane" "$ms_start" "$ms_end" "$TIMEOUT_SEC" "$ms_file"; then
    echo "[warn] MORPHEUS invalid/timeout waiting for $ms_end"
    extract_block "$morpheus_pane" "$ms_start" "$ms_end" > "$ms_file" || true
  fi

  echo "[info] phase B -> ORACLE"
  ensure_oracle_cli "$oracle_pane"
  if [[ "$STRICT_CLI" -eq 1 ]]; then
    assert_cli_ready "ORACLE" "$oracle_pane"
  fi
  human_send "$oracle_pane" "$msg_o" 0 skip
  if ! wait_for_valid_block "$oracle_pane" "$os_start" "$os_end" "$TIMEOUT_SEC" "$os_file"; then
    echo "[warn] ORACLE invalid/timeout waiting for $os_end"
    extract_block "$oracle_pane" "$os_start" "$os_end" > "$os_file" || true
  fi

  echo "----- TRINITY -----"
  cat "$tr_file" || true
  echo "----- MORPHEUS -----"
  cat "$ms_file" || true
  echo "----- ORACLE -----"
  cat "$os_file" || true

  rm -f "$tr_file" "$ms_file" "$os_file"
}

case "$MODE" in
  panes)
    show_panes
    ;;
  send)
    run_single_send
    ;;
  council)
    run_council
    ;;
  *)
    echo "[error] unsupported mode: $MODE" >&2
    usage
    exit 2
    ;;
esac
