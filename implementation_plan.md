# NPC World — Implementation Plan

## 1. Objective

Build a small, server-authoritative vertical slice that proves the central product hypothesis:

> Players will return to a persistent 2D world because autonomous NPCs remember them, act without prompting, form relationships, and can produce lasting world changes through scarce Coder NPC abilities.

The first release is an experiment, not a miniature version of every system in the concept document. It must validate the five MVP questions:

1. Do NPCs feel alive?
2. Do relationships feel meaningful?
3. Is one sub-100-character Coder request per day fun?
4. Can constrained world operations create surprising gameplay?
5. Do players want to return to learn what happened while they were offline?

## 2. MVP Product Scope

### Included

- One small, hand-authored 2D town and surrounding area.
- 5–20 simultaneous human players in one world instance.
- Account creation and persistent player identity.
- Server-authoritative movement and interaction.
- Proximity text chat and direct NPC conversation.
- 8–12 named AI NPCs with distinct personalities, goals, routines, and relationships.
- NPC-initiated conversations.
- Selected NPC-to-NPC interactions, including offline activity.
- Structured short-term, episodic, semantic, and social memory.
- Two Coder NPCs:
  - Architecture Coder.
  - Biology or Environment Coder.
- One Coder request per player per UTC day, under 100 characters.
- Coder acceptance, refusal, clarification, or negotiation.
- A small, typed, validated World API.
- Persistent world modifications and a readable world-history feed.
- Basic groups for coordinated experiments.
- Instrumentation for the five MVP success criteria.

### Explicitly deferred

- Large worlds, shards, or seamless world streaming.
- Hundreds of continuously reasoning NPCs.
- Open-ended code generation or arbitrary scripting.
- Player-authored executable code.
- Full economies, governments, combat, crime, or territory warfare.
- Procedural world generation.
- Advanced physics modification.
- Cross-world travel and user-created worlds.
- Production-quality voice NPC conversations.
- Native mobile clients.

Voice chat can be added after the text-based social loop works. It adds moderation, latency, infrastructure, and cost without being necessary to validate the central hypothesis.

## 3. Recommended Technical Architecture

```text
Godot 4 client
  - rendering, input, interpolation, UI, audio
  - never owns canonical state
            |
            | WebSocket/HTTPS
            v
Authoritative Python server
  - authentication and sessions
  - movement and interaction validation
  - world simulation and event log
  - chat, groups, relationships, daily limits
  - NPC scheduler and action execution
            |
       +----+------------------+
       |                       |
       v                       v
PostgreSQL                 AI Gateway
  - canonical state          - prompt assembly
  - event history            - model routing
  - memories                 - timeouts/retries
  - relationships            - structured output
  - pgvector retrieval       - safety/cost logging
                               |
                               v
                         LiteLLM / Bedrock Mantle
```

### Initial stack

- **Client:** Godot 4.x, GDScript.
- **Backend:** Python 3.12+, FastAPI, Pydantic, SQLAlchemy, Alembic.
- **Realtime transport:** WebSockets for the prototype.
- **Database:** PostgreSQL with `pgvector`.
- **Background work:** an in-process scheduler first; Redis plus a worker queue only when load requires it.
- **AI provider layer:** LiteLLM using `BEDROCK_MANTLE_API_KEY` from the runtime secret store.
- **Observability:** structured logs, request traces, model usage/cost, NPC decision traces, and product events.
- **Deployment:** Docker Compose locally; one application service and managed PostgreSQL for the first hosted test.

Do not split the prototype into microservices. Keep clear internal modules in one deployable backend until load or team boundaries justify separation.

## 4. AI Model Strategy

The supplied API supports Bedrock Mantle through LiteLLM, including Claude Opus and Sonnet model identifiers. Hide all provider-specific details behind an internal `AIProvider` interface so models can change without altering game logic.

### Routing policy

- **No model call:** movement, schedules, cooldowns, perception filtering, relationship arithmetic, basic needs, and routine actions.
- **Fast/economical model:** ordinary dialogue, memory extraction, summaries, and low-impact planning.
- **Sonnet-class model:** important social decisions, proactive interaction planning, and Coder request interpretation.
- **Opus-class model:** rare, high-consequence Coder decisions, difficult multi-party planning, and offline batch story synthesis.

Exact model IDs must be configuration, not source-code constants.

### AI call rules

- Every call has a token budget, timeout, retry policy, and fallback.
- NPCs receive only information they could reasonably perceive or remember.
- Prompts use structured state rather than raw database dumps.
- Action-producing calls must return schema-validated JSON.
- Dialogue and action choice are separated where practical.
- Failed AI calls degrade to deterministic behavior; they never freeze the world simulation.
- Cache stable summaries and batch low-priority offline work.

## 5. NPC Runtime Design

An NPC is durable game state, not a continuously running LLM process.

### NPC state

- Identity and public biography.
- Personality traits and behavioral tendencies.
- Values, likes, dislikes, and boundaries.
- Current needs, goals, and plans.
- Location, inventory, and schedule.
- Relationship edges with players and NPCs.
- Structured memories.
- Known facts and rumors with provenance/confidence.
- Recent attention and next eligible reasoning time.

### Decision loop

```text
World event or scheduled wake-up
  -> deterministic relevance filter
  -> gather perception and relevant memories
  -> score possible goals/actions
  -> use rules for routine choices
  -> call an LLM only for ambiguous or socially meaningful choices
  -> validate the proposed action
  -> execute through authoritative game commands
  -> append events and update memories/relationships
```

### Proactivity

NPC initiative should be event-driven. Examples include a recognized player entering range, an unfulfilled promise becoming due, a friend being harmed, a relevant discovery, or a scheduled goal requiring help. Cooldowns and interruption rules prevent NPCs from spamming players.

### Offline simulation

Do not simulate every second while nobody is watching. Advance NPCs through coarse, scheduled activities and significant events. Material outcomes become world events; unimportant routine activity is summarized.

## 6. Memory and Relationship Design

### Memory records

Each memory should store:

- NPC owner.
- Type: short-term, episodic, semantic, social, or world.
- Natural-language summary.
- Structured entities and event references.
- Importance, emotional weight, and confidence.
- Creation time, last access time, and optional expiry.
- Embedding for semantic retrieval.

Retrieval should combine recency, importance, semantic similarity, involved people, location, and current goal. Old low-value memories can be consolidated into summaries; important memories remain tied to immutable world events.

### Relationships

Avoid one opaque friendship score. Store interpretable dimensions such as:

- familiarity;
- trust;
- affection;
- respect;
- fear;
- obligation;
- grievance.

Visible labels such as stranger, friend, ally, rival, or enemy are derived from these dimensions. Relationship changes must come from recorded events and should decay or consolidate according to explicit rules.

## 7. Coder NPC and World API

The Coder system is a proposal-and-validation pipeline, never arbitrary code execution.

```text
Player request
  -> eligibility checks
  -> Coder NPC social decision
  -> request interpretation
  -> typed operation proposal
  -> dry-run and policy validation
  -> cost/scope calculation
  -> atomic execution
  -> append-only audit event
  -> persistence and client broadcast
```

### First World API operations

Architecture Coder:

- `create_structure(template, position, size, properties)`
- `move_world_object(object_id, destination)`
- `change_object_property(object_id, property, value)`
- `create_access_rule(object_id, condition)`

Biology/Environment Coder:

- `spawn_plant(species, position, properties)`
- `change_growth_rule(target_scope, condition, multiplier)`
- `change_visual_property(target_scope, property, condition)`
- `create_environment_rule(area, condition, effect)`

### Required validation

- Operation must belong to that Coder NPC's capability set.
- Target must be visible, referenced, or otherwise legitimately selectable.
- Coordinates and scope must be bounded.
- Only allowlisted templates, properties, conditions, and effects are accepted.
- Per-operation complexity and entity limits apply.
- Ownership, protected-area, moderation, and anti-griefing policies apply.
- Changes run first against a dry-run copy or validator.
- Multi-operation changes execute atomically.
- Every change records actor, Coder, request, proposal, validation result, and affected entities.
- Administrative rollback should use compensating events rather than deleting history.

The first version should prefer combinations of safe primitives over a broad API. Emergence comes from composable rules, not unrestricted power.

## 8. Core Data Model

Minimum persistent entities:

- `users`, `player_characters`, `sessions`
- `worlds`, `areas`, `entities`, `entity_properties`
- `world_events`, `world_snapshots`
- `npcs`, `npc_traits`, `npc_goals`, `npc_plans`
- `memories`, `memory_entities`
- `relationships`, `relationship_changes`
- `conversations`, `messages`
- `groups`, `group_members`
- `coder_capabilities`, `coder_requests`, `world_operations`
- `daily_request_allowances`
- `ai_calls`, `moderation_events`, `product_events`

The append-only `world_events` table is the backbone of history, auditing, offline catch-up, NPC memory formation, and rollback. Current entity tables are materialized canonical state; events explain how that state changed.

## 9. Delivery Phases

### Phase 0 — Foundations and test harness (Week 1)

- Create the Godot and backend project skeletons.
- Add local Docker Compose for the backend and PostgreSQL.
- Establish configuration and secret handling.
- Add automated tests, formatting, linting, migrations, and CI.
- Build a fake deterministic AI provider for tests.
- Define product telemetry and a test-player feedback form.

**Exit:** one command starts the local stack; CI passes; no real model is required for tests.

### Phase 1 — Persistent multiplayer room (Weeks 2–3)

- Build the first map and player controller.
- Add authentication, reconnect, authoritative movement, and state replication.
- Add proximity text chat and interactable objects.
- Persist players, entities, and world events.
- Add a basic history/catch-up panel.

**Exit:** 5–10 players can enter, move, chat, reconnect, and see persistent state.

### Phase 2 — One believable NPC (Weeks 4–5)

- Implement NPC state, perception, scheduler, goals, and action validation.
- Add personality-conditioned conversation.
- Add structured memory extraction and retrieval.
- Add multi-dimensional player relationships.
- Add NPC-initiated interaction with cooldowns.
- Build developer inspection tools for prompts, retrieved memories, decisions, and costs.

**Exit:** one NPC remembers test players across sessions, behaves differently based on relationships, and can initiate a relevant conversation.

### Phase 3 — Small artificial society (Weeks 6–7)

- Expand to 8–12 authored NPCs.
- Add NPC-to-NPC conversations and information propagation.
- Add routines, travel, social events, and coarse offline simulation.
- Generate player catch-up summaries from recorded events.
- Add groups and basic reputation signals.

**Exit:** NPC relationships and knowledge can change without a player directly prompting them, and returning players can understand what changed.

### Phase 4 — First Coder vertical slice (Weeks 8–9)

- Implement one Coder NPC and 3–4 Architecture operations.
- Add daily eligibility, character limit, negotiation, refusal, and structured proposals.
- Add validation, dry-run preview, atomic execution, audit history, and admin reversal.
- Provide an in-game explanation of consequences before confirmation when appropriate.

**Exit:** an eligible player can earn cooperation, submit a valid short request, and create a safe persistent change that all clients observe.

### Phase 5 — Composability and emergence (Weeks 10–11)

- Add the second Coder specialization.
- Add condition/effect rules that can interact across specializations.
- Add discovery affordances without exposing the complete rule system.
- Add protected zones, quotas, moderation, and exploit telemetry.
- Create test scenarios where multiple requests combine over several days.

**Exit:** players can discover at least three useful or surprising interactions not described explicitly in the UI.

### Phase 6 — Closed playtest and decision (Week 12)

- Run a small invite-only test over 7–14 real days.
- Observe behavior; do not teach optimal solutions.
- Interview players and inspect retention, cost, safety, and emergence data.
- Fix only issues that block the experiment during the test window.
- Decide whether to iterate, expand, or revise the core loop.

**Exit:** evidence-backed answers to the five MVP questions and a prioritized second-cycle roadmap.

The week estimates assume a small experienced team. A solo build should treat these as sequential milestones rather than calendar commitments.

## 10. Testing Strategy

### Automated

- Unit tests for rules, relationship updates, daily allowances, and validators.
- Schema/property tests that generate malformed and adversarial World API proposals.
- Simulation tests that fast-forward days of NPC schedules without model calls.
- Contract tests against recorded AI outputs.
- Reconnect, persistence, idempotency, and concurrent-request tests.
- Load tests with scripted players and mostly sleeping NPCs.

### AI evaluations

Maintain versioned scenarios and score:

- character consistency;
- correct memory use without invented memories;
- knowledge boundaries;
- social decision plausibility;
- initiative relevance and spam rate;
- Coder refusal correctness;
- structured-output validity;
- resistance to prompt injection and requests for unauthorized operations.

### Human playtesting

After each milestone, test the smallest claim with real people. Ask players what they believe an NPC remembers and why it acted; perceived internal consistency matters more than eloquent dialogue.

## 11. Metrics and Go/No-Go Criteria

Track both quantitative and qualitative evidence:

- Percentage of sessions containing an NPC-initiated interaction.
- Player response rate to NPC initiative.
- Correct unaided recall of distinct NPC personalities.
- Relationship-driven acceptance/refusal events understood by players.
- Daily Coder allowance usage and time spent composing requests.
- Number of multi-player or multi-Coder projects.
- Number of discovered cross-system interactions.
- Return rate after an offline world change.
- Player stories/screenshots shared without prompting.
- AI cost per player-hour and per meaningful NPC interaction.
- Invalid action rate, hallucinated-memory rate, and moderation incidents.
- Median and tail latency for dialogue and actions.

Before the closed test, set numeric targets from baseline internal playtests. Do not choose arbitrary retention targets before observing the cadence of this new loop.

## 12. Security, Privacy, and Operations

- Never place the supplied API key in source code, commits, client builds, logs, prompts, or database rows.
- Keep the key server-side in a local `.env` for development and a secret manager in hosted environments.
- Commit only `.env.example` with placeholder names.
- Rotate the supplied credential before a public or shared deployment because it has been distributed in plaintext email.
- Treat player chat and memories as sensitive user-generated content with clear retention/deletion policy.
- Authenticate WebSocket sessions and rate-limit chat, AI calls, and Coder requests.
- Apply input moderation and abuse reporting; never rely on the model alone for safety.
- Prevent prompt text from expanding NPC perception or World API authority.
- Record tamper-resistant Coder operation audit logs.
- Provide admin tools to freeze a rule/entity, inspect provenance, and apply compensating rollback events.
- Back up PostgreSQL and routinely test restoration.

## 13. Cost Controls

- LLM calls are event-triggered, not frame-triggered or continuously scheduled.
- Use deterministic systems for routine simulation.
- Give each NPC and world a per-minute and per-day AI budget.
- Cap context size and retrieve only relevant memories.
- Summarize conversation episodes asynchronously.
- Prefer cheaper models for high-volume work.
- Batch offline NPC planning and world-summary generation.
- Cache embeddings and stable semantic facts.
- Track cost by player, NPC, feature, and model.
- If a budget is exhausted, fall back to authored dialogue/routines and defer nonessential reasoning.

## 14. First Implementation Slice

Build this before the broader roadmap:

1. One room with two connected Godot clients.
2. One server-owned NPC named Mira.
3. Persistent text conversation and one trust dimension.
4. Three memories: a promise, help received, and a betrayal.
5. Mira can recognize a returning player and initiate one relevant conversation.
6. A fake `make_flower_glow_at_night` operation validated by the server.
7. An append-only event and history entry for the operation.

This thin slice crosses client, server, persistence, AI, memory, relationships, proactivity, and safe world modification. It exposes architectural problems early without requiring the entire game.

## 15. Immediate Decisions Before Coding

Confirm these product choices during the first foundation week:

1. Whether the prototype is desktop-only and which desktop platforms are required.
2. Whether one shared world is sufficient for the closed test.
3. Target concurrent player count for the first hosted test.
4. Whether the daily reset uses UTC or a rolling 24-hour allowance.
5. Whether Coder requests are consumed on submission, acceptance, or successful execution.
6. Whether world changes require player confirmation after the Coder proposes an interpretation.
7. Minimum moderation and age-rating expectations for the first external test.
8. Hosting budget and acceptable AI cost per active player-hour.

None of these decisions should delay the first local thin slice; each can begin with the default assumptions in this document and remain configurable.

