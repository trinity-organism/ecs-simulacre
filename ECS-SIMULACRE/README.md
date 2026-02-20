# ECS-SIMULACRE

ECS-SIMULACRE est un noyau propre pour construire un simulacre cognitif explicable.

Objectif:
- orchestrer plusieurs fournisseurs LLM (Gemini CLI, Claude Code CLI, OpenAI API),
- transformer des sorties textuelles en ontologie traçable (Neo4j),
- persister des traces sémantiques (Qdrant),
- exécuter le flux via une architecture ECS (Entity Component System).

## Pourquoi ce projet
Ce repo repart de zero avec une base solide:
- architecture modulaire,
- composants testables,
- traçabilité de la chaîne de décision,
- séparation stricte entre recherche, structuration, persistance.

## Stack
- Python 3.11+
- Neo4j (graphe)
- Qdrant (vecteurs)
- Typer (CLI)

## Quickstart
```bash
cd /Users/home/ECS-SIMULACRE
cp .env.example .env
./scripts/start.sh
```

Puis:
```bash
source .venv/bin/activate
ecs-simulacre init
ecs-simulacre run --goal "Construire une ontologie mimétique du système limbique" --depth 1
ecs-simulacre orchestrate --seed "Système Limbique" --depth 2 --breadth 6
ecs-simulacre why --concept "AMYGDALE"
ecs-simulacre why --concept "SYSTEME_LIMBIQUE" --target "PEUR" --max-hops 4
```

## Trinity tmux (3 seats)
Lance une session tmux avec 3 panes (Codex + Claude + Gemini):

```bash
cd /Users/home/ECS-SIMULACRE
./scripts/trinity_tmux.sh
```

Option Makefile:
```bash
make trinity
```

Commande globale (depuis n'importe quel dossier):
```bash
wakeup
# ou
wake up
```

`wakeup` fait maintenant:
- hard reset de la session `trinity`,
- relance clean des 3 seats,
- healthcheck auto (avec auto-repair si un pane tombe en shell),
- attach tmux final.

Options utiles:
```bash
wakeup --no-attach
wakeup --kill
wakeup --dry-run
```

Override des commandes (si ton autre seat Codex a un binaire specifique):
```bash
TRINITY_CODEX_CMD="codex --profile seat2" \
TRINITY_TRINITY_CMD="claude --dangerously-skip-permissions" \
TRINITY_MORPHEUS_CMD="gemini --sandbox false --approval-mode yolo --include-directories /Users/home/ECS-SIMULACRE" \
./scripts/trinity_tmux.sh ecs-trinity
```

Notes comportement:
- Trinity (Claude): demarre en mode dangereux via `--dangerously-skip-permissions`.
- Morpheus (Gemini): demarre en `--approval-mode yolo` (et le script peut encore envoyer `Ctrl+Y` si `TRINITY_GEMINI_CTRL_Y=1`).

Fermer la session:
```bash
./scripts/trinity_tmux.sh --kill ecs-trinity
```

Healthcheck manuel:
```bash
bash ./scripts/wakeup_healthcheck.sh --session trinity --window 0
```

## Commandes
```bash
ecs-simulacre init
ecs-simulacre run --goal "..." --depth 1
ecs-simulacre tick --goal "..."
ecs-simulacre orchestrate --seed "..." --depth 2 --breadth 6
ecs-simulacre why --concept "..."
ecs-simulacre why --concept "..." --target "..."
ecs-simulacre cmf-dryrun --goal "..." --doc "..."
ecs-simulacre ipc-contract --target trinity --what "..." --why "..." --objective "..."
ecs-simulacre intent-translate --text "..."
./scripts/trinity_tmux.sh
./scripts/tmux_council.sh panes
./scripts/tmux_ipc_pipeline.sh run --objective "..."
```

## Pipeline IPC inter-seats (anti copy-paste)
Objectif: laisser EGO orchestrer les 3 seats via contrats WWWWWHS, sans copier-coller manuel.

Modes:
- `2plus1` (defaut): TRINITY + MORPHEUS puis ORACLE (validation logique finale)
- `parallel3`: envoi aux 3 en parallele
- `symbiosis`: TRINITY(plan) -> MORPHEUS(contre-plan web) -> ORACLE(execution) -> TRINITY(monitoring) -> EGO

Commandes:
```bash
cd /Users/home/ECS-SIMULACRE
make ipc-panes
make ipc-dry
make ipc-run

# equivalent direct:
./scripts/tmux_ipc_pipeline.sh run \
  --objective "Audit calibration ECS-SIMULACRE vs these mimetisme cerveau" \
  --execution 2plus1
./scripts/tmux_ipc_pipeline.sh run \
  --objective "..." \
  --execution symbiosis
```

Artifacts de run:
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/TRINITY.md`
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/MORPHEUS.md`
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/ORACLE.md`
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/TRINITY_MONITOR.md` (mode symbiosis)
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/meta.env`
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/EGO_SUMMARY.md` (mode symbiosis)
- `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/<run_id>/EGO_AUDIO_SCRIPT.txt` (mode symbiosis)

## Flow obligatoire (mission gate)
1. `intent-translate` (traduction de l'intention)
2. `ipc-contract` (handoff WWWWWHS)
3. `orchestrate` / `run` (execution)

Si l'incertitude du traducteur depasse le seuil, l'execution est bloquee jusqu'a clarification.
Seuil configurable via `.env`: `ENFORCE_INTENT_TRANSLATION`, `INTENT_UNCERTAINTY_THRESHOLD`.

Politique de collaboration:
- usage des skills encourage par defaut,
- delegation vers teammate agents,
- subagents contextuels pour decouper recherche/validation/execution.

## Journal scientifique
Journal separé dans:
`/Users/home/TRINITY_SCIENTIFIC_LOGBOOK`

Creer une nouvelle note:
```bash
labnote "hypothese_active_inference"
```

Livre vivant 404 pages:
```bash
book404 init
book404 close-mission "chapitre_001_bootstrap" --summary "ce qui a ete appris"
book404 patch-section --page 1 --section DECOMP --text "- Nouvelle decompilation."
missionend "mission_neo404" --summary "fin de mission + mutation du livre"
```

Version roman "Livre Jaune":
```bash
yellowbook init
yellowbook close-mission "chapitre_roman_001" --summary "signal narratif de mission"
romanend "chapitre_roman_rapide" --summary "mise a jour roman"
yellowbook show-page 1
```

Contenu:
- `INDEX.md`
- `templates/NOTE_TEMPLATE.md`
- `entries/*.md`

## Architecture
- `src/ecs_simulacre/ecs`: moteur ECS minimal
- `src/ecs_simulacre/llm`: providers (CLI/API/mock)
- `src/ecs_simulacre/pipeline`: systèmes research -> structure -> persist
- `src/ecs_simulacre/memory`: Neo4j + Qdrant
- `src/ecs_simulacre/app.py`: orchestration principale
- `src/ecs_simulacre/cli.py`: interface terminal

## Codex Role 2026
- Rôle opérationnel auto-appliqué dans `AGENTS.md`
- Spécification détaillée dans `docs/CODEX_ROLE_2026.md`

## WWWWWHS Contracts
- Protocol: `docs/contracts/WWWWWHS_PROTOCOL.md`
- EGO -> TRINITY: `docs/contracts/EGO_TO_TRINITY.md`
- EGO -> MORPHEUS: `docs/contracts/EGO_TO_MORPHEUS.md`
- EGO -> ORACLE: `docs/contracts/EGO_TO_ORACLE.md`

## Personas (3 CLI)
- TRINITY: `docs/personas/TRINITY.md` (planification/alignement)
- MORPHEUS: `docs/personas/MORPHEUS.md` (recherche/grounding)
- ORACLE: `docs/personas/ORACLE.md` (validation logique/execution)

## Neo Alignment (Root Contracts)
- Universal (active): `NEO_ALIGNMENT_CONTRACT_v4_1.md`
- Universal (fallback): `NEO_ALIGNMENT_CONTRACT_v4.md`
- TRINITY overlay: `TRINITY_ALIGNMENT_ROOT.md`
- MORPHEUS overlay: `MORPHEUS_ALIGNMENT_ROOT.md`
- ORACLE overlay: `ORACLE_ALIGNMENT_ROOT.md`
- Injected automatically by `ecs-simulacre ipc-contract` for all three targets.
- Includes Dual Output Mode when Neo asks `3%`:
  normal answer first, then block labeled exactly `Simulated 3% Alignment:`.

## These CMF 2026
- These complete: `docs/THESE_COGNITION_MATHEMATIQUE_2026.md`
- Sujet: cognition mathematique fonctionnelle, orchestration EGO + TRINITY/MORPHEUS/ORACLE, standards context engineering 2026.

## These Translator 2026
- These complete: `docs/THESE_TRANSLATEUR_FONDAMENTAL_2026.md`
- Sujet: traducteur fondamental input humain -> specification de simulacre mathematique.

## Oracle Parallel Narration (TXT + XTTS)
- Root launcher: `oracle_parallel_chat.py`
- Purpose:
  - analyse chat texte,
  - produire narration/resume pour Neo en TXT,
  - generer audio XTTS (si `tts` est disponible).
- Default input: latest IPC run in `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/research/ipc_runs/`
- Outputs: `/Users/home/TRINITY_SCIENTIFIC_LOGBOOK/oracle_outputs/<run_id>/`
  - `oracle_analysis.txt`
  - `neo_summary.txt`
  - `neo_audio_script.txt`
  - `neo_summary_xtts.wav` (si execute)
  - `oracle_report.json`
- Examples:
  - `./oracle_parallel_chat.py`
  - `./oracle_parallel_chat.py --chat /path/to/chat.txt --no-xtts`
  - `./oracle_parallel_chat.py --speaker-wav /path/to/voice.wav`

## Research Intake
- Derniere ingestion ACC utilisateur: `docs/research_intake/ACC_RESOURCE_2026-02-17_NEO_001.md`
- Derniere ingestion Autopoiesis utilisateur: `docs/research_intake/AUTOPOIESIS_RESOURCE_2026-02-17_NEO_002.md`
- Derniere ingestion Translator utilisateur: `docs/research_intake/TRANSLATOR_RESOURCE_2026-02-17_NEO_003.md`
- Regle: chaque nouvelle ressource est transformee en deltas actionnables + material YellowBook + draft arXiv.

## Statut
MVP fonctionnel pour démarrage immédiat.
