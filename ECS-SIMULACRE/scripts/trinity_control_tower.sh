#!/usr/bin/env bash
set -euo pipefail

TRINITY_ROOT="${TRINITY_ROOT:-/Users/home/TRINITY_OS}"
ECS_ROOT="${ECS_ROOT:-/Users/home/ECS-SIMULACRE}"
LOGBOOK_ROOT="${TRINITY_LAB_ROOT:-/Users/home/TRINITY_SCIENTIFIC_LOGBOOK}"
LAUNCHD_DIR="${LAUNCHD_DIR:-/Users/home/Library/LaunchAgents}"
SELF_NAME="trinityctl"

now_utc() {
  date -u +"%Y-%m-%dT%H:%M:%SZ"
}

ts_file() {
  date -u +"%Y-%m-%d_%H%M%S"
}

print_header() {
  printf "\n=== %s ===\n" "$1"
}

safe_type() {
  local cmd="$1"
  zsh -lic "type $cmd" 2>/dev/null || printf "%s: not found\n" "$cmd"
}

safe_which_all() {
  local cmd="$1"
  zsh -lic "which -a $cmd" 2>/dev/null || true
}

show_entrypoints() {
  print_header "Entrypoints"
  printf "time_utc: %s\n" "$(now_utc)"
  printf "TRINITY_ROOT: %s\n" "$TRINITY_ROOT"
  printf "ECS_ROOT: %s\n" "$ECS_ROOT"
  printf "\n-- shell resolution --\n"
  safe_type wakeup
  safe_type wake
  safe_type trinity
  safe_type morpheus
  printf "\n-- binaries in PATH --\n"
  safe_which_all wakeup
  safe_which_all wake
  safe_which_all trinity
  safe_which_all morpheus
  safe_which_all missionend
  safe_which_all yellowbook
  safe_which_all book404
  printf "\n-- wrapper targets --\n"
  ls -la /Users/home/bin/wakeup /Users/home/bin/wake /Users/home/bin/trinity /Users/home/bin/missionend /Users/home/bin/yellowbook /Users/home/bin/book404 2>/dev/null || true
}

show_tmux() {
  print_header "Tmux"
  tmux ls 2>/dev/null || printf "no tmux session\n"
  printf "\n-- panes --\n"
  tmux list-panes -a -F '#{session_name}:#{window_name}.#{pane_index} title=#{pane_title} cmd=#{pane_current_command} path=#{pane_current_path}' 2>/dev/null || true
}

launchd_labels() {
  find "$LAUNCHD_DIR" -maxdepth 1 -type f -name 'com.trinity*.plist' -print | sort
}

plist_arg() {
  local plist="$1"
  local idx="$2"
  /usr/libexec/PlistBuddy -c "Print :ProgramArguments:${idx}" "$plist" 2>/dev/null || true
}

job_field() {
  local label="$1"
  local pattern="$2"
  launchctl print "gui/$(id -u)/$label" 2>/dev/null \
    | awk -F'= ' -v pat="$pattern" '$0 ~ pat {print $2; exit}' \
    || true
}

show_launchd() {
  print_header "LaunchAgents com.trinity*"
  local plist
  for plist in $(launchd_labels); do
    local base label cmd0 cmd1 target exists state pid runs last
    base="$(basename "$plist")"
    label="${base%.plist}"
    cmd0="$(plist_arg "$plist" 0)"
    cmd1="$(plist_arg "$plist" 1)"
    target="$cmd1"
    if [[ -z "$target" ]]; then
      target="$cmd0"
    fi

    exists="n/a"
    if [[ "$target" == /* ]]; then
      if [[ -e "$target" ]]; then
        exists="yes"
      else
        exists="no"
      fi
    fi

    state="$(job_field "$label" 'state =')"
    pid="$(job_field "$label" 'pid =')"
    runs="$(job_field "$label" 'runs =')"
    last="$(job_field "$label" 'last exit code =')"

    printf "%s\n" "$label"
    printf "  cmd0: %s\n" "${cmd0:-<none>}"
    printf "  cmd1: %s\n" "${cmd1:-<none>}"
    printf "  target_exists: %s\n" "$exists"
    printf "  state: %s\n" "${state:-unloaded_or_unknown}"
    printf "  pid: %s\n" "${pid:-n/a}"
    printf "  runs: %s\n" "${runs:-n/a}"
    printf "  last_exit: %s\n" "${last:-n/a}"
  done
}

show_processes() {
  print_header "Runtime Processes"
  ps -axo pid,ppid,%cpu,%mem,etime,command \
    | rg -i 'TRINITY_OS|trinity_loop.py|overlay_dashboard.py|proactive_daemon|sovereign_voice_daemon|agent_subtitles.py|aura_bridge.py|morpheus_omniscient.py|ipc_radio.py|xtts_daemon.py|openclaw|trinity_daemon.js' \
    | rg -v 'rg -i' \
    | sed -n '1,220p' || true
}

show_issues() {
  print_header "Detected Issues"

  local issue_count=0

  if zsh -lic 'type wakeup' 2>/dev/null | rg -q 'alias.*WAKE_UP_NEO\.sh'; then
    issue_count=$((issue_count + 1))
    printf "[%02d] wakeup alias overrides /Users/home/bin/wakeup (legacy boot still default)\n" "$issue_count"
  fi

  local proactive_count
  proactive_count="$(pgrep -af 'AutoDreamScheduler.*TRINITY_OS|core\.proactive.*FileObserver' | wc -l | tr -d ' ')"
  if [[ "${proactive_count:-0}" -gt 1 ]]; then
    issue_count=$((issue_count + 1))
    printf "[%02d] duplicate proactive daemons detected: %s\n" "$issue_count" "$proactive_count"
  fi

  local plist
  for plist in $(launchd_labels); do
    local base label cmd0 cmd1 target exists state last
    base="$(basename "$plist")"
    label="${base%.plist}"
    cmd0="$(plist_arg "$plist" 0)"
    cmd1="$(plist_arg "$plist" 1)"
    target="$cmd1"
    if [[ -z "$target" ]]; then
      target="$cmd0"
    fi

    exists="n/a"
    if [[ "$target" == /* ]]; then
      if [[ -e "$target" ]]; then
        exists="yes"
      else
        exists="no"
      fi
    fi

    state="$(job_field "$label" 'state =')"
    last="$(job_field "$label" 'last exit code =')"

    if [[ "$exists" == "no" ]]; then
      issue_count=$((issue_count + 1))
      printf "[%02d] %s target missing: %s\n" "$issue_count" "$label" "$target"
    fi

    if [[ "${state:-}" == "spawn scheduled" ]]; then
      issue_count=$((issue_count + 1))
      printf "[%02d] %s in crash/restart loop (state=spawn scheduled, last_exit=%s)\n" "$issue_count" "$label" "${last:-n/a}"
    fi
  done

  if [[ "$issue_count" -eq 0 ]]; then
    printf "No critical issue detected by static checks.\n"
  fi
}

launchd_bootout_label() {
  local label="$1"
  launchctl bootout "gui/$(id -u)/$label" >/dev/null 2>&1 || true
  launchctl unload "$LAUNCHD_DIR/$label.plist" >/dev/null 2>&1 || true
}

launchd_disable_label() {
  local label="$1"
  launchctl disable "gui/$(id -u)/$label" >/dev/null 2>&1 || true
}

safe_mode() {
  print_header "Safe Mode"
  printf "time_utc: %s\n" "$(now_utc)"
  printf "goal: stop broken launch loops + dedupe runaway daemons\n"

  local broken_labels=(
    "com.trinity.daemon"
    "com.trinity.ralph-loop"
    "com.trinity.bmad.harvest"
    "com.trinity.bmad.watchdog"
    "com.trinity.bmad.weeklyreview"
  )

  printf "\n-- launchd quarantine --\n"
  local label
  for label in "${broken_labels[@]}"; do
    if [[ -f "$LAUNCHD_DIR/$label.plist" ]]; then
      launchd_bootout_label "$label"
      launchd_disable_label "$label"
      printf "[ok] quarantined %s\n" "$label"
    else
      printf "[skip] %s plist not found\n" "$label"
    fi
  done

  printf "\n-- proactive dedupe --\n"
  mapfile -t proactive_pids < <(
    pgrep -af 'AutoDreamScheduler.*TRINITY_OS|core\.proactive.*FileObserver' \
      | awk '{print $1}' \
      | sort -n
  )

  local count
  count="${#proactive_pids[@]}"
  if [[ "$count" -le 1 ]]; then
    printf "[ok] proactive instances: %s\n" "$count"
  else
    local keep_pid
    keep_pid="${proactive_pids[$((count - 1))]}"
    printf "[ok] keeping proactive pid=%s (newest by pid)\n" "$keep_pid"
    local pid
    for pid in "${proactive_pids[@]}"; do
      if [[ "$pid" == "$keep_pid" ]]; then
        continue
      fi
      kill "$pid" >/dev/null 2>&1 || true
      sleep 0.2
      kill -9 "$pid" >/dev/null 2>&1 || true
      printf "[ok] stopped duplicate proactive pid=%s\n" "$pid"
    done
  fi

  printf "\n-- post-check --\n"
  show_issues
}

status_all() {
  show_entrypoints
  show_tmux
  show_launchd
  show_processes
  show_issues
}

write_report() {
  mkdir -p "$LOGBOOK_ROOT/entries"
  local out
  out="$LOGBOOK_ROOT/entries/$(ts_file)_trinity_control_report.md"
  {
    printf "# Trinity Control Report - %s\n\n" "$(now_utc)"
    status_all
  } > "$out"
  printf "report_written: %s\n" "$out"
}

usage() {
  cat <<USAGE
Usage:
  $SELF_NAME status       # Full control snapshot (default)
  $SELF_NAME entrypoints  # Shell alias/bin resolution
  $SELF_NAME tmux         # tmux sessions + panes
  $SELF_NAME launchd      # com.trinity* launch agents
  $SELF_NAME processes    # runtime process view
  $SELF_NAME issues       # anomaly detection
  $SELF_NAME safe-mode    # quarantine broken launch loops + dedupe daemons
  $SELF_NAME report       # write markdown report in logbook entries
USAGE
}

cmd="${1:-status}"
case "$cmd" in
  status) status_all ;;
  entrypoints) show_entrypoints ;;
  tmux) show_tmux ;;
  launchd) show_launchd ;;
  processes) show_processes ;;
  issues) show_issues ;;
  safe-mode) safe_mode ;;
  report) write_report ;;
  -h|--help|help) usage ;;
  *)
    printf "unknown command: %s\n" "$cmd" >&2
    usage
    exit 1
    ;;
esac
