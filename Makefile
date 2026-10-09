.PHONY: setup db-up db-wait db-stop db-logs test lint typecheck check run migrate godot client client-1 client-2 smoke-multiplayer smoke-npc

DB_CONTAINER ?= npc-world-database
DB_VOLUME ?= npc_world_postgres
GODOT ?= ./tools/godot/Godot
PROFILE ?= default
NPC_SMOKE_PROVIDER ?= fake
UV := env -u VIRTUAL_ENV UV_CACHE_DIR=$(CURDIR)/.uv-cache uv

setup:
	cd server && $(UV) sync --all-extras --dev

db-up:
	@docker start $(DB_CONTAINER) >/dev/null 2>&1 || docker run \
		--name $(DB_CONTAINER) \
		--detach \
		--env POSTGRES_DB=npc_world \
		--env POSTGRES_USER=npc_world \
		--env POSTGRES_PASSWORD=npc_world \
		--publish 5432:5432 \
		--volume $(DB_VOLUME):/var/lib/postgresql/data \
		pgvector/pgvector:pg16 >/dev/null
	@$(MAKE) db-wait

db-wait:
	@attempt=0; \
	until docker exec $(DB_CONTAINER) pg_isready -U npc_world -d npc_world >/dev/null 2>&1; do \
		attempt=$$((attempt + 1)); \
		if [ $$attempt -ge 30 ]; then echo "PostgreSQL did not become ready"; exit 1; fi; \
		sleep 1; \
	done
	@echo "PostgreSQL is ready on localhost:5432"

db-stop:
	@docker stop $(DB_CONTAINER) >/dev/null
	@echo "PostgreSQL stopped; its data remains in Docker volume $(DB_VOLUME)"

db-logs:
	docker logs $(DB_CONTAINER)

test:
	cd server && $(UV) run pytest

lint:
	cd server && $(UV) run ruff check .

typecheck:
	cd server && $(UV) run mypy src scripts

check: lint typecheck test

run:
	cd server && $(UV) run uvicorn npc_world_server.main:app --reload

migrate:
	cd server && $(UV) run alembic upgrade head

godot:
	$(GODOT) --editor --path client

client:
	$(GODOT) --path client -- --profile=$(PROFILE)

client-1:
	$(GODOT) --path client --position 40,80 -- --profile=client1

client-2:
	$(GODOT) --path client --position 520,140 -- --profile=client2

smoke-multiplayer:
	cd server && $(UV) run python scripts/smoke_multiplayer.py

smoke-npc:
	cd server && NPC_WORLD_AI_PROVIDER=$(NPC_SMOKE_PROVIDER) $(UV) run python scripts/smoke_npc.py
