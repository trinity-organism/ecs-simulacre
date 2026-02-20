#!/usr/bin/env bash
set -euo pipefail

LAB_ROOT="${TRINITY_LAB_ROOT:-/Users/home/TRINITY_SCIENTIFIC_LOGBOOK}"
TEMPLATE="$LAB_ROOT/templates/NOTE_TEMPLATE.md"
INDEX="$LAB_ROOT/INDEX.md"
PERSONA="${TRINITY_LOG_PERSONA:-NEO404}"
SUMMARY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --persona)
      PERSONA="${2:-$PERSONA}"
      shift 2
      ;;
    --persona=*)
      PERSONA="${1#*=}"
      shift
      ;;
    --summary)
      SUMMARY="${2:-}"
      shift 2
      ;;
    --summary=*)
      SUMMARY="${1#*=}"
      shift
      ;;
    *)
      break
      ;;
  esac
done

mkdir -p "$LAB_ROOT/entries"

TS_UTC="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
TS_FILE="$(date -u +"%Y-%m-%d_%H%M%S")"
TITLE="${*:-session}"
SAFE_TITLE="$(printf '%s' "$TITLE" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '_' | sed 's/^_//;s/_$//')"
FILE="$LAB_ROOT/entries/${TS_FILE}_${SAFE_TITLE}.md"
SUMMARY_SINGLE_LINE="$(printf '%s' "$SUMMARY" | tr '\n' ' ' | sed 's/[[:space:]]\+/ /g; s/^ //; s/ $//')"
if [[ -z "$SUMMARY_SINGLE_LINE" ]]; then
  SUMMARY_SINGLE_LINE="non renseigne"
fi

if [[ -f "$FILE" ]]; then
  echo "[error] note already exists: $FILE" >&2
  exit 1
fi

PERSONA_KEY="$(printf '%s' "$PERSONA" | tr '[:lower:]' '[:upper:]')"

if [[ "$PERSONA_KEY" == "NEO404" ]]; then
  cat > "$FILE" <<NOTE
# Session $TS_UTC - $TITLE

**Persona actif:** NEO404

## Logion
Le style impressionne, la preuve gouverne.

## Faits observes
- horodatage_utc: $TS_UTC
- mission: $TITLE
- resume_operatoire: $SUMMARY_SINGLE_LINE
- trace_execution: commandes terminal + logs + fichiers modifies

## Decompilation
- Ce que la trace confirme: la mission a produit une mutation technique observable.
- Ce que la trace ne confirme pas encore: la robustesse long terme hors scenario teste.
- Loi active NEO404: "verite testable, pas promesse mystique".

## Contre-hypothese
- Le resultat peut etre un faux positif local (etat machine courant) et non une stabilite globale.

## Decision operationnelle
- Geler l'etat utile, rejouer le scenario en conditions froides, puis ecrire le delta.

## Next step (testable)
- [ ] Reexecuter la mission a froid.
- [ ] Capturer la preuve minimale (commande, sortie, fichier).
- [ ] Mettre a jour BOOK_404 + YELLOW_BOOK avec le delta valide.
NOTE
elif [[ -f "$TEMPLATE" ]]; then
  sed \
    -e "s/{{TIMESTAMP}}/$TS_UTC/g" \
    -e "s/{{TITLE}}/$TITLE/g" \
    -e "s/{{PERSONA}}/$PERSONA/g" \
    "$TEMPLATE" > "$FILE"
else
  cat > "$FILE" <<NOTE
# Session $TS_UTC - $TITLE

**Persona actif:** $PERSONA

## Hypothese

## Contexte

## Protocole

## Observations

## Resultats

## Next step
NOTE
fi

if [[ -f "$INDEX" ]]; then
  printf -- "- %s: %s [%s]\n" "$(date -u +"%Y-%m-%d")" "$TITLE" "$PERSONA" >> "$INDEX"
fi

echo "[ok] created: $FILE"
