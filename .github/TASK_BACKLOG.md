# Task Backlog & Priorities
(Updated: 2025-10-08)

## Priority Legend
- P1 – Critical next session foundation
- P2 – Important usability / correctness
- P3 – Enhancements / resilience
- P4 – Nice-to-have / polish

## P1 Items
### 1. Alembic Initial Migration
Acceptance: `alembic upgrade head` builds full schema; `Base.metadata.create_all` removed.
Notes: Add unique constraint suggestion for responses.

### 2. WebSocket Event Pipeline
Acceptance: Students and instructor receive immediate question open/close + reveal + leaderboard events without polling.
Events: `question_open`, `question_close`, `reveal_toggle`, `leaderboard`, `pong`.

### 3. Latency Indicator
Acceptance: UI pill shows Connected + RTT (ms) updated every ~10s; fallback to Degraded if >5s stale.

## P2 Items
### 4. Timer Synchronization
Acceptance: Student timer progress driven by server `opened_at` + `window_seconds` from event payload.

### 5. CSV Streaming Export
Acceptance: Instructor clicks Export; triggers file download with `Content-Disposition`.

### 6. Answer Change Policy
Acceptance: Config flag `ALLOW_ANSWER_CHANGE` with max changes=1; server enforces; student UI updates selected state.

### 7. Rate Limiting / Throttle
Acceptance: Reject >1 answer per 500ms per student per question; simple in-memory (per-process) counter.

## P3 Items
### 8. Join Lock Window
Acceptance: After N seconds (config), new joins are rejected with structured error.

### 9. Structured Logging
Acceptance: JSON lines: {timestamp, level, event, session_code, student_id?, question_index?, extra}.

### 10. Quiz Upload UI
Acceptance: Instructor can upload `.yml/.json` quiz; validation + stored to `quizzes/`.

### 11. Path Traversal Guard
Acceptance: Any filename resolving outside `quizzes/` rejected.

### 12. Enhanced Leaderboard Animation
Acceptance: Rows entering/leaving animate; top 3 medal icons.

## P4 Items
### 13. Visual Theme Toggle
Acceptance: Light/Dark toggle persists in localStorage.

### 14. Confetti on Correct Reveal
Acceptance: Small canvas bursts on reveal; low CPU.

### 15. Offline Resume (Student)
Acceptance: Student refresh retains identity and selection if same session.

### 16. Instructor Analytics Panel
Acceptance: Per question answer distribution bar chart (live updating).

## Testing Roadmap
- Unit: scoring edge cases, name suggestion collisions, timer rounding.
- API: join uniqueness, answer scoring path, leaderboard ordering ties, CSV export structure.
- WebSocket: event sequence correctness (open -> answer -> leaderboard -> close).

## Definition of Done (General)
- Code + tests (where practical).
- Updated docs (README and relevant .github notes).
- No lint/type errors.
- Backward compatible migrations.

## Stretch Ideas
- Multi-course dashboard.
- Instructor authentication (short-lived signed token instead of static key).
- Real-time analytics using materialized view or Redis pub/sub (only if scaling).

---
Maintain this file each session; archive completed items to a changelog section if it grows large.
