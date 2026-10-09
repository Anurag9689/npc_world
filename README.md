# NPC World

NPC World is an early, playable vertical slice of an AI-native persistent 2D social world. Players share a server-authoritative Godot world, chat with nearby players, and meet **Mira**, an NPC who can remember prior interactions and build a relationship with each player.

The long-term product vision is documented in [AI-Native Persistent 2D Social World](ai_native_persistent_2d_social_world.md). The scoped implementation plan is in [implementation_plan.md](implementation_plan.md).

> **Project status:** prototype / active development. The current slice is intended for local development and playtesting, not production deployment.

## What is included today

- Godot 4 client with a shared 2D scene.
- FastAPI and WebSocket backend that owns multiplayer state.
- PostgreSQL + pgvector persistence, managed through Alembic migrations.
- Persistent guest identities, movement, proximity chat, and nearby interactions.
- A persistent NPC with conversations, memories, relationship state, and proactive greetings.
- A deterministic fake AI provider for offline, no-cost development; LiteLLM support is optional.

## Requirements

- [Python](https://www.python.org/) 3.12 or 3.13
- [uv](https://docs.astral.sh/uv/) (Python package and environment manager)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) or Docker Engine with access to `docker`
- [Godot](https://godotengine.org/download/) 4.7 or newer
- GNU Make (Linux/macOS only; Windows instructions below do not require it)

The backend needs PostgreSQL 16 with pgvector. The supplied Docker command starts a compatible local database, so no separate PostgreSQL installation is necessary.

## Quick start — Windows

These commands use PowerShell. Run them from the repository root.

```powershell
Copy-Item .env.example .env
cd server
uv sync --all-extras --dev
cd ..
docker run --name npc-world-database --detach --env POSTGRES_DB=npc_world --env POSTGRES_USER=npc_world --env POSTGRES_PASSWORD=npc_world --publish 5432:5432 --volume npc_world_postgres:/var/lib/postgresql/data pgvector/pgvector:pg16
```

Wait until PostgreSQL is ready:

```powershell
docker exec npc-world-database pg_isready -U npc_world -d npc_world
```

If it reports that the server is not ready, run the command again after a few seconds. Then migrate and start the backend:

```powershell
cd server
uv run alembic upgrade head
uv run uvicorn npc_world_server.main:app --reload
```

Open `client/project.godot` in Godot and press **F6** or **F5** to run it. Keep the backend terminal open.

To stop and later resume the database:

```powershell
docker stop npc-world-database
docker start npc-world-database
```

## Quick start — Linux and macOS

From the repository root:

```bash
cp -n .env.example .env
make setup
make db-up
make migrate
make run
```

In another terminal, open the Godot project:

```bash
make godot
```

`make godot` expects a local executable at `tools/godot/Godot`. If you installed Godot elsewhere, open `client/project.godot` through the Godot Project Manager, or set the path explicitly:

```bash
make godot GODOT=/path/to/Godot
```

### Docker Compose alternative

With Docker Compose available, this single command starts PostgreSQL, applies migrations, and starts the backend:

```bash
docker compose up --build
```

Copy `.env.example` to `.env` first. On Windows, run the same command in PowerShell.

## Running the game

1. Start the database, apply migrations, and run the backend using one of the setup paths above.
2. Open `client/project.godot` in Godot and run the project.
3. Choose a display name and connect.
4. Move with **WASD** or the arrow keys. Press **Enter** for chat. Near Mira, press **E** to start or continue a conversation; press **Esc** to leave it.

The player UUID shown on the connection screen is the persistent identity. Changing the display name does not create another player.

The client connects to the local backend (`ws://127.0.0.1:8000`) by default. To connect a client to a backend on another machine, first start the backend on a LAN-reachable interface:

```bash
cd server
uv run uvicorn npc_world_server.main:app --host 0.0.0.0 --port 8000
```

Then start Godot with the complete WebSocket endpoint as a user argument:

```text
--server-url=ws://SERVER_HOST_OR_IP:8000/ws/world/main
```

For example, in Godot's editor use **Run > Customize Run Instances > Main Run Args**. When launching the executable directly, put the argument after `--`, for example: `Godot --path client -- --server-url=ws://192.168.1.20:8000/ws/world/main`. This prototype has no authentication or TLS, so keep LAN use to trusted networks and do not expose it directly to the public internet.

For local multiplayer testing on Linux/macOS, launch two separately persisted client profiles:

```bash
make client-1
make client-2
```

Or run a named profile with `make client PROFILE=my_name`.

## Development commands

Run these from the repository root on Linux/macOS:

```bash
make check              # lint, type-check, and test the backend
make smoke-multiplayer  # exercise multiplayer persistence and realtime flow
make smoke-npc          # exercise Mira using the deterministic fake provider
make db-logs            # show PostgreSQL logs
make db-stop            # stop PostgreSQL; data remains in its Docker volume
```

The equivalent backend checks on any platform are:

```bash
cd server
uv run ruff check .
uv run mypy src scripts
uv run pytest
```

`make smoke-npc NPC_SMOKE_PROVIDER=litellm` deliberately makes one request to the configured live provider and may incur charges.

## Configuration and secrets

Copy `.env.example` to `.env` and edit only `.env`. It is intentionally ignored by Git. The sample configuration uses `NPC_WORLD_AI_PROVIDER=fake`, which is deterministic, offline, and needs no API key. To use LiteLLM, change it to `litellm` and add a valid `BEDROCK_MANTLE_API_KEY` to your local `.env` or deployment secret manager.

Never commit API keys, database credentials for shared environments, or generated runtime files. The repository's `.gitignore` excludes local environments, caches, Godot editor state, downloaded Godot binaries, and common secret-file formats.

## Platform notes

The application code is platform-independent: Python runs the backend and Godot runs the client on Windows, Linux, and macOS. The included `Makefile` uses POSIX shell commands, so it is a convenience layer for Linux/macOS (or Windows through WSL), not a Windows requirement. Windows users should use the PowerShell commands above or Docker Compose.

`/var/lib/postgresql/data` appears in the Docker configuration only as a path **inside the Linux PostgreSQL container**. It is backed by Docker's named volume, not a host filesystem path. No repository file references a contributor's home directory or an absolute host-machine path.

## Repository layout

```text
client/                         Godot 4 client and scenes
server/                         FastAPI backend, migrations, tests, and scripts
docs/                           Playtest, telemetry, and multiplayer notes
ai_native_persistent_2d_social_world.md  Product vision
implementation_plan.md         Phased implementation plan
compose.yaml                   Local database/backend Compose stack
```

## Before your first GitHub push

Review what Git will publish, especially if you have ever staged files before:

```bash
git status --short
git check-ignore -v .env Godot_v4.7.2-stable_linux.x86_64.zip server/.venv
```

This directory does not currently contain Git repository metadata, so initialize it before making the first commit if needed:

```bash
git init
git add .
git status
git commit -m "Initial commit"
```

Create an empty GitHub repository, add it as `origin`, and push your default branch. Choose and add a license before publishing if you want others to have explicit permission to reuse the code; no license has been selected for this project yet.
