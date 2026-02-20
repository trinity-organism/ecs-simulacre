#!/usr/bin/env bash
set -euo pipefail

BOOK_ROOT="${TRINITY_BOOK_ROOT:-/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/BOOK_404}"
PAGES_DIR="$BOOK_ROOT/pages"
CHAPTERS_DIR="$BOOK_ROOT/chapters"
MANIFEST_FILE="$BOOK_ROOT/MANIFEST.md"
INDEX_FILE="$BOOK_ROOT/CHAPTERS_INDEX.md"
TOTAL_PAGES=404

timestamp() { date -u +"%Y-%m-%dT%H:%M:%SZ"; }

usage() {
  cat <<'EOF'
Usage:
  book404 init
  book404 close-mission "title" [--summary "text"] [--chapter N] [--page N]
  book404 patch-section --page N --section CORE|EVIDENCE|DECOMP|MUTATION [--text "text" | --text-file file] [--note "delta"]
  book404 append-section --page N --section CORE|EVIDENCE|DECOMP|MUTATION --text "line"
  book404 show-page N

Rules enforced:
  - The book has 404 mutable pages.
  - Updates are section-level only (no full-page rewrite command).
EOF
}

ensure_dirs() {
  mkdir -p "$PAGES_DIR" "$CHAPTERS_DIR"
}

norm_page() {
  local page="$1"
  if ! [[ "$page" =~ ^[0-9]+$ ]]; then
    echo "[error] page must be numeric" >&2
    exit 1
  fi
  if (( page < 1 || page > TOTAL_PAGES )); then
    echo "[error] page must be between 1 and $TOTAL_PAGES" >&2
    exit 1
  fi
  printf "%03d" "$page"
}

page_file() {
  local page_id
  page_id="$(norm_page "$1")"
  printf "%s/page_%s.md" "$PAGES_DIR" "$page_id"
}

validate_section() {
  local section="$1"
  case "$section" in
    CORE|EVIDENCE|DECOMP|MUTATION) ;;
    *)
      echo "[error] invalid section: $section" >&2
      exit 1
      ;;
  esac
}

init_manifest() {
  if [[ ! -f "$MANIFEST_FILE" ]]; then
    cat > "$MANIFEST_FILE" <<EOF
# BOOK_404 - Protocole du Livre Vivant

Date de creation: $(timestamp)

## Intent
- Livre evolutif en 404 pages.
- Ecriture chapitre par chapitre a la fin de chaque mission.
- Aucune page n'est figee.
- Interdiction operationnelle: pas de commande de reecriture complete de page.
- Mutations autorisees: par section uniquement.

## Sections de page
- CORE
- EVIDENCE
- DECOMP
- MUTATION

## Persona par defaut
- NEO404
EOF
  fi
}

init_index() {
  if [[ ! -f "$INDEX_FILE" ]]; then
    cat > "$INDEX_FILE" <<EOF
# BOOK_404 - Index des Chapitres

EOF
  fi
}

init_pages() {
  local created=0
  for i in $(seq 1 "$TOTAL_PAGES"); do
    local page_id file
    page_id="$(printf "%03d" "$i")"
    file="$PAGES_DIR/page_${page_id}.md"
    if [[ -f "$file" ]]; then
      continue
    fi
    cat > "$file" <<EOF
# Page $page_id - Mutable

> Persona: NEO404
> Page-ID: $page_id
> Status: mutable
> Regle: modifications sectionnelles uniquement.

## CORE
<!-- SECTION:CORE:start -->
- [$(timestamp)] Initialisation de la page $page_id.
<!-- SECTION:CORE:end -->

## EVIDENCE
<!-- SECTION:EVIDENCE:start -->
- Aucun fait enregistre pour l'instant.
<!-- SECTION:EVIDENCE:end -->

## DECOMP
<!-- SECTION:DECOMP:start -->
- Decompilation en attente.
<!-- SECTION:DECOMP:end -->

## MUTATION
<!-- SECTION:MUTATION:start -->
- Prochaine mutation a definir.
<!-- SECTION:MUTATION:end -->

## Delta Log
- $(timestamp) | init page=$page_id
EOF
    created=$((created + 1))
  done
  echo "[ok] pages initialized (created: $created, total: $TOTAL_PAGES)"
}

init_book() {
  ensure_dirs
  init_manifest
  init_index
  init_pages
}

_replace_section() {
  local file="$1" section="$2" payload="$3"
  local start_marker end_marker
  start_marker="<!-- SECTION:${section}:start -->"
  end_marker="<!-- SECTION:${section}:end -->"

  if ! rg -q --fixed-strings "$start_marker" "$file" || ! rg -q --fixed-strings "$end_marker" "$file"; then
    echo "[error] section markers not found in $file ($section)" >&2
    exit 1
  fi

  PAYLOAD="$payload" python3 - "$file" "$start_marker" "$end_marker" <<'PY'
import sys
import os
from pathlib import Path

file_path = Path(sys.argv[1])
start_marker = sys.argv[2]
end_marker = sys.argv[3]
payload = os.environ.get("PAYLOAD", "")

text = file_path.read_text()
start_idx = text.find(start_marker)
end_idx = text.find(end_marker)
if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
    raise SystemExit(f"[error] markers not found in {file_path}")

start_line_end = text.find("\n", start_idx)
if start_line_end == -1:
    raise SystemExit(f"[error] invalid start marker line in {file_path}")

prefix = text[: start_line_end + 1]
suffix = text[end_idx:]

if payload and not payload.endswith("\n"):
    payload = payload + "\n"

file_path.write_text(prefix + payload + suffix)
PY
}

_append_section_line() {
  local file="$1" section="$2" line="$3"
  local end_marker
  end_marker="<!-- SECTION:${section}:end -->"
  local tmp
  tmp="$(mktemp)"
  awk -v e="$end_marker" -v line="$line" '
    {
      if ($0 == e) {
        print line
      }
      print $0
    }
  ' "$file" > "$tmp"
  mv "$tmp" "$file"
}

_append_delta() {
  local file="$1" note="$2"
  printf -- "- %s | %s\n" "$(timestamp)" "$note" >> "$file"
}

patch_section() {
  local page="" section="" text="" text_file="" note=""

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --page) page="${2:-}"; shift 2 ;;
      --section) section="${2:-}"; shift 2 ;;
      --text) text="${2:-}"; shift 2 ;;
      --text-file) text_file="${2:-}"; shift 2 ;;
      --note) note="${2:-}"; shift 2 ;;
      *) echo "[error] unknown option: $1" >&2; exit 1 ;;
    esac
  done

  [[ -n "$page" && -n "$section" ]] || { echo "[error] --page and --section are required" >&2; exit 1; }
  section="$(printf "%s" "$section" | tr '[:lower:]' '[:upper:]')"
  validate_section "$section"

  local file
  file="$(page_file "$page")"
  [[ -f "$file" ]] || { echo "[error] page file not found: $file" >&2; exit 1; }

  local payload=""
  if [[ -n "$text_file" ]]; then
    [[ -f "$text_file" ]] || { echo "[error] text file not found: $text_file" >&2; exit 1; }
    payload="$(cat "$text_file")"
  else
    payload="$text"
  fi

  [[ -n "$payload" ]] || { echo "[error] payload is empty" >&2; exit 1; }
  _replace_section "$file" "$section" "$payload"
  _append_delta "$file" "patch section=$section page=$(norm_page "$page") note=${note:-manual_patch}"
  echo "[ok] patched page $(norm_page "$page"), section=$section"
}

append_section() {
  local page="" section="" text=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --page) page="${2:-}"; shift 2 ;;
      --section) section="${2:-}"; shift 2 ;;
      --text) text="${2:-}"; shift 2 ;;
      *) echo "[error] unknown option: $1" >&2; exit 1 ;;
    esac
  done
  [[ -n "$page" && -n "$section" && -n "$text" ]] || { echo "[error] --page --section --text are required" >&2; exit 1; }
  section="$(printf "%s" "$section" | tr '[:lower:]' '[:upper:]')"
  validate_section "$section"

  local file
  file="$(page_file "$page")"
  [[ -f "$file" ]] || { echo "[error] page file not found: $file" >&2; exit 1; }

  _append_section_line "$file" "$section" "$text"
  _append_delta "$file" "append section=$section page=$(norm_page "$page")"
  echo "[ok] appended page $(norm_page "$page"), section=$section"
}

next_chapter_number() {
  local count=0
  if compgen -G "$CHAPTERS_DIR/chapter_*.md" >/dev/null; then
    count="$(ls -1 "$CHAPTERS_DIR"/chapter_*.md | wc -l | tr -d ' ')"
  fi
  printf "%03d" $((count + 1))
}

close_mission() {
  local title="${1:-}"
  shift || true
  [[ -n "$title" ]] || { echo "[error] close-mission requires a title" >&2; exit 1; }

  local summary="" forced_chapter="" forced_page=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --summary) summary="${2:-}"; shift 2 ;;
      --chapter) forced_chapter="${2:-}"; shift 2 ;;
      --page) forced_page="${2:-}"; shift 2 ;;
      *) echo "[error] unknown option: $1" >&2; exit 1 ;;
    esac
  done

  init_book

  local chapter_id
  if [[ -n "$forced_chapter" ]]; then
    chapter_id="$(printf "%03d" "$forced_chapter")"
  else
    chapter_id="$(next_chapter_number)"
  fi

  local page_number
  if [[ -n "$forced_page" ]]; then
    page_number="$forced_page"
  else
    page_number=$(( (10#$chapter_id - 1) % TOTAL_PAGES + 1 ))
  fi

  local page_id chapter_file
  page_id="$(norm_page "$page_number")"
  chapter_file="$CHAPTERS_DIR/chapter_${chapter_id}.md"

  if [[ ! -f "$chapter_file" ]]; then
    cat > "$chapter_file" <<EOF
# Chapitre $chapter_id - $title

Date: $(timestamp)
Persona: NEO404
Page cible: $page_id

## Signal
$title

## Resume mission
${summary:-A completer.}

## Faits
- A completer.

## Decompilation
- A completer.

## Mutation declenchee
- Page $page_id mise a jour par section.
EOF

    printf -- "- %s | chapitre %s | page %s | %s\n" "$(timestamp)" "$chapter_id" "$page_id" "$title" >> "$INDEX_FILE"
  fi

  _append_section_line "$(page_file "$page_number")" "CORE" "- [$(timestamp)] Chapitre $chapter_id: $title"
  _append_section_line "$(page_file "$page_number")" "EVIDENCE" "- [$(timestamp)] ${summary:-mission close sans resume explicite}"
  _append_section_line "$(page_file "$page_number")" "MUTATION" "- [$(timestamp)] Prochaine etape: approfondir chapitre $chapter_id"
  _append_delta "$(page_file "$page_number")" "close_mission chapter=$chapter_id title=$(printf "%s" "$title" | tr ' ' '_')"

  echo "[ok] chapter created: $chapter_file"
  echo "[ok] page mutated: $(page_file "$page_number")"
}

show_page() {
  local page="${1:-}"
  [[ -n "$page" ]] || { echo "[error] show-page requires a page number" >&2; exit 1; }
  sed -n '1,260p' "$(page_file "$page")"
}

main() {
  local cmd="${1:-}"
  shift || true

  case "$cmd" in
    init) init_book ;;
    close-mission) close_mission "$@" ;;
    patch-section) patch_section "$@" ;;
    append-section) append_section "$@" ;;
    show-page) show_page "$@" ;;
    -h|--help|"") usage ;;
    *)
      echo "[error] unknown command: $cmd" >&2
      usage
      exit 1
      ;;
  esac
}

main "$@"
