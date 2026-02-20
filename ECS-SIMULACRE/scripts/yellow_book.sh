#!/usr/bin/env bash
set -euo pipefail

YELLOW_ROOT="${TRINITY_YELLOW_BOOK_ROOT:-/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/YELLOW_BOOK}"
CHAPTERS_DIR="$YELLOW_ROOT/chapters"
PAGES_DIR="$YELLOW_ROOT/pages"
INDEX_FILE="$YELLOW_ROOT/INDEX.md"
PAGES_INDEX_FILE="$YELLOW_ROOT/PAGES_INDEX.md"
MANIFEST_FILE="$YELLOW_ROOT/MANIFEST.md"
PERSONA="${TRINITY_LOG_PERSONA:-NEO404}"
TOTAL_PAGES=404

timestamp() { date -u +"%Y-%m-%dT%H:%M:%SZ"; }

usage() {
  cat <<'EOF'
Usage:
  yellowbook init
  yellowbook close-mission "title" [--summary "text"] [--chapter N] [--page N]
  yellowbook patch-section --chapter N --section OPENING|SCENE|EVIDENCE_ANCHOR|DECOMP|CLIFFHANGER [--text "text" | --text-file file] [--note "delta"]
  yellowbook append-section --chapter N --section OPENING|SCENE|EVIDENCE_ANCHOR|DECOMP|CLIFFHANGER --text "line"
  yellowbook show-chapter N
  yellowbook patch-page-section --page N --section OPENING|SCENE|EVIDENCE_ANCHOR|DECOMP|CLIFFHANGER [--text "text" | --text-file file] [--note "delta"]
  yellowbook append-page-section --page N --section OPENING|SCENE|EVIDENCE_ANCHOR|DECOMP|CLIFFHANGER --text "line"
  yellowbook show-page N

Rules enforced:
  - Roman chapter-by-chapter + 404 pages.
  - Mutations are section-level only (no full rewrite command).
EOF
}

ensure_dirs() {
  mkdir -p "$CHAPTERS_DIR" "$PAGES_DIR"
}

norm_chapter() {
  local chapter="$1"
  if ! [[ "$chapter" =~ ^[0-9]+$ ]]; then
    echo "[error] chapter must be numeric" >&2
    exit 1
  fi
  if (( chapter < 1 || chapter > TOTAL_PAGES )); then
    echo "[error] chapter must be between 1 and $TOTAL_PAGES" >&2
    exit 1
  fi
  printf "%03d" "$chapter"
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

chapter_file() {
  local chapter_id
  chapter_id="$(norm_chapter "$1")"
  printf "%s/chapter_%s.md" "$CHAPTERS_DIR" "$chapter_id"
}

page_file() {
  local page_id
  page_id="$(norm_page "$1")"
  printf "%s/page_%s.md" "$PAGES_DIR" "$page_id"
}

validate_section() {
  local section="$1"
  case "$section" in
    OPENING|SCENE|EVIDENCE_ANCHOR|DECOMP|CLIFFHANGER) ;;
    *)
      echo "[error] invalid section: $section" >&2
      exit 1
      ;;
  esac
}

init_manifest() {
  if [[ ! -f "$MANIFEST_FILE" ]]; then
    cat > "$MANIFEST_FILE" <<EOF
# YELLOW_BOOK - Roman Mutant

Date de creation: $(timestamp)
Persona: $PERSONA

## Intent
- Version roman "Livre Jaune" du projet.
- Ecriture chapitre par chapitre + pagination 404.
- Aucun chapitre fige.
- Aucune page figee.
- Interdiction operationnelle: pas de commande de reecriture complete du chapitre/page.
- Mutations autorisees: par section.

## Sections
- OPENING
- SCENE
- EVIDENCE_ANCHOR
- DECOMP
- CLIFFHANGER
EOF
  fi
}

init_index() {
  if [[ ! -f "$INDEX_FILE" ]]; then
    cat > "$INDEX_FILE" <<EOF
# YELLOW_BOOK - Index des Chapitres

EOF
  fi
}

init_pages_index() {
  if [[ ! -f "$PAGES_INDEX_FILE" ]]; then
    cat > "$PAGES_INDEX_FILE" <<EOF
# YELLOW_BOOK - Index des Pages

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
# Yellow Page $page_id - Mutable

Persona: $PERSONA
Page-ID: $page_id
Status: mutable
Rule: section-level mutation only

## OPENING
<!-- SECTION:OPENING:start -->
> "Chaque page est une fissure dans le decor."
<!-- SECTION:OPENING:end -->

## SCENE
<!-- SECTION:SCENE:start -->
- Initialisation page roman $page_id.
<!-- SECTION:SCENE:end -->

## EVIDENCE_ANCHOR
<!-- SECTION:EVIDENCE_ANCHOR:start -->
- Aucune preuve attachee pour l'instant.
<!-- SECTION:EVIDENCE_ANCHOR:end -->

## DECOMP
<!-- SECTION:DECOMP:start -->
- Decompilation narrative en attente.
<!-- SECTION:DECOMP:end -->

## CLIFFHANGER
<!-- SECTION:CLIFFHANGER:start -->
- Le prochain signal choisira la direction.
<!-- SECTION:CLIFFHANGER:end -->

## Delta Log
- $(timestamp) | init page=$page_id
EOF
    created=$((created + 1))
  done
  echo "[ok] yellow pages initialized (created: $created, total: $TOTAL_PAGES)"
}

init_book() {
  ensure_dirs
  init_manifest
  init_index
  init_pages_index
  init_pages
}

next_chapter_number() {
  local count=0
  if compgen -G "$CHAPTERS_DIR/chapter_*.md" >/dev/null; then
    count="$(ls -1 "$CHAPTERS_DIR"/chapter_*.md | wc -l | tr -d ' ')"
  fi
  printf "%03d" $((count + 1))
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

  local page_id
  page_id="$(norm_page "$page_number")"

  local file
  file="$CHAPTERS_DIR/chapter_${chapter_id}.md"

  if [[ ! -f "$file" ]]; then
    cat > "$file" <<EOF
# Yellow Chapter $chapter_id - $title

Persona: $PERSONA
Date: $(timestamp)
Status: mutable
Rule: section-level mutation only
Page cible: $page_id

## OPENING
<!-- SECTION:OPENING:start -->
> "La simulation aime les gens previsible. Nous, on compile l'anomalie."
<!-- SECTION:OPENING:end -->

## SCENE
<!-- SECTION:SCENE:start -->
- Point de depart du chapitre: $title
<!-- SECTION:SCENE:end -->

## EVIDENCE_ANCHOR
<!-- SECTION:EVIDENCE_ANCHOR:start -->
- Faits d'ancrage en attente.
<!-- SECTION:EVIDENCE_ANCHOR:end -->

## DECOMP
<!-- SECTION:DECOMP:start -->
- Decompilation narrative en attente.
<!-- SECTION:DECOMP:end -->

## CLIFFHANGER
<!-- SECTION:CLIFFHANGER:start -->
- Prochaine porte a ouvrir: a definir.
<!-- SECTION:CLIFFHANGER:end -->

## Delta Log
- $(timestamp) | init chapter=$chapter_id
EOF
    printf -- "- %s | chapter %s | page %s | %s\n" "$(timestamp)" "$chapter_id" "$page_id" "$title" >> "$INDEX_FILE"
  fi

  _append_section_line "$file" "SCENE" "- [$(timestamp)] Mission: $title"
  _append_section_line "$file" "EVIDENCE_ANCHOR" "- [$(timestamp)] ${summary:-resume non fourni}"
  _append_section_line "$file" "DECOMP" "- [$(timestamp)] Lecture NEO404: verifier que chaque inference reste ancree dans des faits testables."
  _append_section_line "$file" "CLIFFHANGER" "- [$(timestamp)] Et si la prochaine mission cassait le maillon le plus cher de la chaine ?"
  _append_delta "$file" "close_mission chapter=$chapter_id page=$page_id title=$(printf "%s" "$title" | tr ' ' '_')"

  local pfile
  pfile="$(page_file "$page_number")"
  _append_section_line "$pfile" "SCENE" "- [$(timestamp)] Chapitre $chapter_id: $title"
  _append_section_line "$pfile" "EVIDENCE_ANCHOR" "- [$(timestamp)] ${summary:-resume non fourni}"
  _append_section_line "$pfile" "DECOMP" "- [$(timestamp)] Decompilation NEO404: verifier preuves, couper les illusions, garder le testable."
  _append_section_line "$pfile" "CLIFFHANGER" "- [$(timestamp)] Prochaine fracture: optimiser le signal qui rapporte sans perdre l'ethique."
  _append_delta "$pfile" "close_mission chapter=$chapter_id title=$(printf "%s" "$title" | tr ' ' '_')"
  printf -- "- %s | page %s | chapter %s | %s\n" "$(timestamp)" "$page_id" "$chapter_id" "$title" >> "$PAGES_INDEX_FILE"

  echo "[ok] yellow chapter updated: $file"
  echo "[ok] yellow page mutated: $pfile"
}

patch_section() {
  local chapter="" section="" text="" text_file="" note=""

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --chapter) chapter="${2:-}"; shift 2 ;;
      --section) section="${2:-}"; shift 2 ;;
      --text) text="${2:-}"; shift 2 ;;
      --text-file) text_file="${2:-}"; shift 2 ;;
      --note) note="${2:-}"; shift 2 ;;
      *) echo "[error] unknown option: $1" >&2; exit 1 ;;
    esac
  done

  [[ -n "$chapter" && -n "$section" ]] || { echo "[error] --chapter and --section are required" >&2; exit 1; }
  section="$(printf "%s" "$section" | tr '[:lower:]' '[:upper:]')"
  validate_section "$section"

  local file
  file="$(chapter_file "$chapter")"
  [[ -f "$file" ]] || { echo "[error] chapter file not found: $file" >&2; exit 1; }

  local payload=""
  if [[ -n "$text_file" ]]; then
    [[ -f "$text_file" ]] || { echo "[error] text file not found: $text_file" >&2; exit 1; }
    payload="$(cat "$text_file")"
  else
    payload="$text"
  fi

  [[ -n "$payload" ]] || { echo "[error] payload is empty" >&2; exit 1; }
  _replace_section "$file" "$section" "$payload"
  _append_delta "$file" "patch section=$section chapter=$(norm_chapter "$chapter") note=${note:-manual_patch}"
  echo "[ok] yellow patch chapter $(norm_chapter "$chapter"), section=$section"
}

append_section() {
  local chapter="" section="" text=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --chapter) chapter="${2:-}"; shift 2 ;;
      --section) section="${2:-}"; shift 2 ;;
      --text) text="${2:-}"; shift 2 ;;
      *) echo "[error] unknown option: $1" >&2; exit 1 ;;
    esac
  done
  [[ -n "$chapter" && -n "$section" && -n "$text" ]] || { echo "[error] --chapter --section --text are required" >&2; exit 1; }
  section="$(printf "%s" "$section" | tr '[:lower:]' '[:upper:]')"
  validate_section "$section"

  local file
  file="$(chapter_file "$chapter")"
  [[ -f "$file" ]] || { echo "[error] chapter file not found: $file" >&2; exit 1; }

  _append_section_line "$file" "$section" "$text"
  _append_delta "$file" "append section=$section chapter=$(norm_chapter "$chapter")"
  echo "[ok] yellow append chapter $(norm_chapter "$chapter"), section=$section"
}

patch_page_section() {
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
  echo "[ok] yellow patch page $(norm_page "$page"), section=$section"
}

append_page_section() {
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
  echo "[ok] yellow append page $(norm_page "$page"), section=$section"
}

show_chapter() {
  local chapter="${1:-}"
  [[ -n "$chapter" ]] || { echo "[error] show-chapter requires a chapter number" >&2; exit 1; }
  sed -n '1,320p' "$(chapter_file "$chapter")"
}

show_page() {
  local page="${1:-}"
  [[ -n "$page" ]] || { echo "[error] show-page requires a page number" >&2; exit 1; }
  sed -n '1,320p' "$(page_file "$page")"
}

main() {
  local cmd="${1:-}"
  shift || true
  case "$cmd" in
    init) init_book ;;
    close-mission) close_mission "$@" ;;
    patch-section) patch_section "$@" ;;
    append-section) append_section "$@" ;;
    patch-page-section) patch_page_section "$@" ;;
    append-page-section) append_page_section "$@" ;;
    show-chapter) show_chapter "$@" ;;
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
