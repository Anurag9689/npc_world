# Phase 1 — Persistent Multiplayer Slice

## Status

Implemented and locally verified on 2026-08-30.

## Player experience

1. Start PostgreSQL, apply migrations, and run the backend.
2. Run the Godot project and choose a display name.
3. Enter First Light at the last persisted position for that identity.
4. Move with WASD or the arrow keys.
5. See other connected players and their interpolated movement.
6. Chat with nearby players by pressing Enter.
7. Approach the welcome sign and press E to interact.
8. Disconnect and reconnect without losing position.

## Local multi-client testing

All ordinary launches share Godot's default `user://identity.cfg`. A different display name is still the same player if the UUID is unchanged, and connecting it again intentionally replaces the older session.

Use separate local profiles to create independent clients:

```bash
make client-1
make client-2
```

The UI displays the active player ID and profile. Chat in this phase is human-to-human proximity chat; no AI NPC exists until Phase 2.

## Realtime protocol

The client connects to:

```text
ws://127.0.0.1:8000/ws/world/main?player_id=<uuid>&display_name=<name>
```

Client messages:

- `move`: monotonically increasing sequence and a bounded direction vector.
- `chat`: 1–300 characters, delivered only within the configured radius.
- `interact`: UUID of a nearby world entity.

Server messages:

- `welcome`: identity, world bounds, current players, entities, and recent history.
- `state`: authoritative player positions and acknowledged input sequences.
- `presence`: player joined or left.
- `chat`: nearby player message.
- `interaction`: validated object response.
- `error`: invalid input or rejected action.

The client never submits coordinates. The server integrates direction inputs at 20 Hz, broadcasts state at 10 Hz, normalizes diagonal input, ignores stale sequences, and clamps positions to world bounds.

## Persistence

- `worlds`: authoritative world metadata and bounds.
- `player_characters`: durable identity, name, position, and timestamps.
- `world_entities`: persistent server-owned interactable objects.
- `world_events`: append-only historical facts delivered during world entry.

Positions are saved periodically and immediately on a clean disconnect.

## Verification

- Python linting and strict type checking.
- Nine unit/API tests.
- Alembic migrations render in offline SQL mode and apply to PostgreSQL.
- Godot imports and runs headlessly without script errors.
- `make smoke-multiplayer` verifies movement, proximity chat, object interaction, history retrieval, disconnect/reconnect persistence, and ten simultaneous clients against the real application and database.

## Known prototype limitations

- Identities are durable local guest UUIDs, not authenticated accounts.
- One in-memory realtime world process is supported; horizontal scaling is deferred.
- Movement uses interpolation but not full client prediction or lag compensation.
- Chat moderation and rate limiting are not implemented yet.
- The map and first entity are deliberately minimal.
