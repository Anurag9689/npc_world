# Product Telemetry

Phase 0 defines event names before gameplay implementation so later experiments are measurable and consistent.

## Principles

- Collect only data needed to improve the product or operate it safely.
- Use opaque player identifiers in analytics.
- Keep raw conversation content out of analytics events; conversation storage has its own access and retention controls.
- Store event time on the authoritative server.
- Version event payloads from their first implementation.
- Document additions and changes here before emitting them.

## Foundation events

| Event | Trigger | Required properties |
|---|---|---|
| `server_started` | Backend process is ready | environment, version |
| `player_session_started` | Authenticated world session begins | player_id, world_id, session_id |
| `player_session_ended` | Session ends or times out | player_id, world_id, session_id, duration_seconds |
| `npc_interaction_started` | Player or NPC begins an interaction | world_id, npc_id, player_id, initiator |
| `npc_interaction_ended` | Interaction closes or times out | npc_id, player_id, duration_seconds, message_count |
| `npc_memory_used` | Retrieved memory affects an AI request | npc_id, memory_id, memory_type, relevance_bucket |
| `relationship_changed` | A recorded event changes a relationship | npc_id, subject_id, dimensions_changed, cause_event_id |
| `coder_request_submitted` | Eligible player submits a request | player_id, coder_id, character_count |
| `coder_request_resolved` | Coder accepts, refuses, or negotiates | player_id, coder_id, outcome, reason_code |
| `world_operation_validated` | Proposed operation is checked | operation_type, outcome, reason_code |
| `world_operation_executed` | Validated operation commits | operation_type, affected_entity_count, world_event_id |
| `ai_call_completed` | Model request succeeds or fails | purpose, provider, model, latency_ms, input_tokens, output_tokens, outcome |
| `offline_catchup_viewed` | Returning player opens catch-up | player_id, event_count, offline_duration_seconds |

No event should include an API key, authorization token, prompt containing hidden system instructions, or unrestricted model response.

## Initial dashboards

- Health: request errors, latency, active sessions, reconnects.
- AI: calls, failures, token usage, cost, and latency by purpose/model.
- NPC vitality: initiative rate, response rate, and repeated/spam interactions.
- Coder loop: eligibility, submissions, outcomes, operations, and validation failures.
- Return curiosity: catch-up views and sessions following material offline changes.

