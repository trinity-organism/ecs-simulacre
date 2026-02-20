#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

TITLE=""
SUMMARY=""
PERSONA="${TRINITY_LOG_PERSONA:-NEO404}"
PAGE_OVERRIDE=""
CHAPTER_OVERRIDE=""
ROMAN_CHAPTER_OVERRIDE=""
ROMAN_PAGE_OVERRIDE=""
WITH_ROMAN=1

usage() {
  cat <<'EOF'
Usage:
  mission_end.sh "title" [--summary "text"] [--persona NEO404] [--page N] [--chapter N] [--roman-chapter N] [--roman-page N] [--no-roman]

Behavior:
  1) Create a lab note in TRINITY_SCIENTIFIC_LOGBOOK/entries
  2) Close a chapter in BOOK_404 and mutate one target page by sections
  3) Update YELLOW_BOOK roman chapter (enabled by default)
EOF
}

if [[ $# -eq 0 || "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

TITLE="$1"
shift

while [[ $# -gt 0 ]]; do
  case "$1" in
    --summary) SUMMARY="${2:-}"; shift 2 ;;
    --persona) PERSONA="${2:-}"; shift 2 ;;
    --page) PAGE_OVERRIDE="${2:-}"; shift 2 ;;
    --chapter) CHAPTER_OVERRIDE="${2:-}"; shift 2 ;;
    --roman-chapter) ROMAN_CHAPTER_OVERRIDE="${2:-}"; shift 2 ;;
    --roman-page) ROMAN_PAGE_OVERRIDE="${2:-}"; shift 2 ;;
    --no-roman) WITH_ROMAN=0; shift ;;
    *) echo "[error] unknown option: $1" >&2; exit 1 ;;
  esac
done

NOTE_CMD_BASE=( "$ROOT/scripts/new_lab_note.sh" --persona "$PERSONA" )
BOOK_CMD=( "$ROOT/scripts/book404.sh" close-mission "$TITLE" )
YELLOW_CMD=( "$ROOT/scripts/yellow_book.sh" close-mission "$TITLE" )

if [[ -n "$SUMMARY" ]]; then
  NOTE_CMD_BASE+=( --summary "$SUMMARY" )
  BOOK_CMD+=( --summary "$SUMMARY" )
  YELLOW_CMD+=( --summary "$SUMMARY" )
fi
if [[ -n "$PAGE_OVERRIDE" ]]; then
  BOOK_CMD+=( --page "$PAGE_OVERRIDE" )
fi
if [[ -n "$CHAPTER_OVERRIDE" ]]; then
  BOOK_CMD+=( --chapter "$CHAPTER_OVERRIDE" )
fi
if [[ -n "$ROMAN_CHAPTER_OVERRIDE" ]]; then
  YELLOW_CMD+=( --chapter "$ROMAN_CHAPTER_OVERRIDE" )
fi
if [[ -n "$ROMAN_PAGE_OVERRIDE" ]]; then
  YELLOW_CMD+=( --page "$ROMAN_PAGE_OVERRIDE" )
fi

NOTE_CMD=( "${NOTE_CMD_BASE[@]}" "$TITLE" )

"${NOTE_CMD[@]}"
"${BOOK_CMD[@]}"
if [[ "$WITH_ROMAN" -eq 1 ]]; then
  "${YELLOW_CMD[@]}"
fi

if [[ "$WITH_ROMAN" -eq 1 ]]; then
  echo "[ok] mission closed -> journal + BOOK_404 + YELLOW_BOOK updated"
else
  echo "[ok] mission closed -> journal + BOOK_404 updated (roman disabled)"
fi
