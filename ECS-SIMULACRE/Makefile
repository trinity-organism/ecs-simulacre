.PHONY: setup test run init api frontend dev trinity trinity-kill wake wake-kill wake-dry labnote book404-init missionend yellowbook-init council-panes council ipc-panes ipc-dry ipc-run ipc-symbiosis oracle-narrate

setup:
	./scripts/start.sh

test:
	. .venv/bin/activate && pytest -q

api:
	. .venv/bin/activate && uvicorn ecs_simulacre.api.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

dev:
	@echo "Start API and frontend in parallel (use two terminals or tmux)"
	@echo "  Terminal 1: make api"
	@echo "  Terminal 2: make frontend"

init:
	. .venv/bin/activate && ecs-simulacre init

run:
	. .venv/bin/activate && ecs-simulacre run --goal "Construire une ontologie mimétique du système limbique" --depth 1

trinity:
	./scripts/trinity_tmux.sh

trinity-kill:
	./scripts/trinity_tmux.sh --kill

wake:
	./scripts/trinity_tmux.sh

wake-kill:
	./scripts/trinity_tmux.sh --kill

wake-dry:
	./scripts/trinity_tmux.sh --dry-run

labnote:
	./scripts/new_lab_note.sh "session"

book404-init:
	./scripts/book404.sh init

missionend:
	./scripts/mission_end.sh "mission" --summary "to_fill"

yellowbook-init:
	./scripts/yellow_book.sh init

council-panes:
	./scripts/tmux_council.sh panes

council:
	./scripts/tmux_council.sh council --objective "Audit calibration ECS-SIMULACRE vs these mimetisme cerveau"

ipc-panes:
	./scripts/tmux_ipc_pipeline.sh panes

ipc-dry:
	./scripts/tmux_ipc_pipeline.sh run --dry-run --objective "Audit calibration ECS-SIMULACRE vs these mimetisme cerveau"

ipc-run:
	./scripts/tmux_ipc_pipeline.sh run --objective "Audit calibration ECS-SIMULACRE vs these mimetisme cerveau"

ipc-symbiosis:
	./scripts/tmux_ipc_pipeline.sh run --execution symbiosis --objective "Audit calibration ECS-SIMULACRE vs these mimetisme cerveau"

oracle-narrate:
	./oracle_parallel_chat.py
