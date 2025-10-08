# Session Notes – 2025-10-08

## Current Snapshot
- Core stack: FastAPI + SQLAlchemy 2 + Postgres (docker-compose) + Jinja2 + HTMX + Alpine.js + Tailwind (CDN) + highlight.js.
- Auth model: Session code + name (unique per session); instructor endpoints protected by `X-Admin-Key`.
- Real-time: Polling + WebSocket skeleton (not yet leveraged for instructor/student updates).
- Scoring: Base + linear speed bonus; stored per response.
- UI: Complete redesign implemented today (design system, instructor & student layouts, code styling, leaderboard polish, accessibility improvements).

## Outstanding Todos (Active Backlog)
1. Run scripts / Poetry tasks (dev, test) – simplify local workflow.
2. Connection status & latency indicator – implement WS ping/pong + UI pill.
3. Documentation cleanup – README screenshots + design system section.
4. WebSocket event pipeline – replace polling for: question open/close, leaderboard updates, reveal state.
5. Alembic migrations – generate initial revision; remove `Base.metadata.create_all` from `main.py`.
6. Answer change policy – optional one-change logic + server validation.
7. Rate limiting / throttle per student per question (basic IP + student guard).
8. CSV export improvement – stream as downloadable file with proper headers.
9. Timer synchronization – server authoritative open timestamp; push to clients; progress bar uses remaining time.
10. Join lock – disallow new joins after configurable seconds if enabled.
11. Logging – structured logs (uvicorn access override or loguru) minimal fields (session_code, student_id, event_type).
12. Quiz management – (future) small admin to upload quiz via UI (multipart) & validate.
13. Security hardening – ensure filename whitelist for quiz load (already limited to directory, double-check path traversal).
14. Testing expansion – API tests (join, answer, leaderboard ordering, scoring edge cases) + name suggestion conflict tests.

## Short-Term Priority Order (Proposed)
P1: Migrations, WebSocket real-time events, Latency indicator.
P2: Timer synchronization, CSV streaming, Answer change policy.
P3: Rate limiting, Join lock, Logging improvements.
P4: Upload quiz UI, Extended tests, Documentation polish.

## Suggested Implementation Strategy (Next Session)
- Phase 1: Create Alembic migration (autogenerate), remove `create_all`. Add `alembic upgrade head` note to README.
- Phase 2: WS Message Bus: define event types: `question_open`, `question_close`, `leaderboard`, `reveal_toggle`, `heartbeat`.
- Phase 3: Latency: client sends periodic `ping` with timestamp; server echoes `pong`; compute RTT; update pill class.
- Phase 4: Replace student poll loop with WebSocket subscription; fallback to poll if WS fails.
- Phase 5: Timer: store `question_opened_at` & `window_seconds`; broadcast on open; students animate bar relative to current time.

## Data Model Review
- Tables: sessions, quizzes, questions, choices, students, responses.
- Need migration for all + potential index on (session_id, student_id, question_id) to enforce uniqueness.

## Technical Debt / Watch Items
- Direct file load for quiz: sanitize (`os.path.basename`).
- No explicit transaction wrapping multi-step operations (low risk currently).
- No caching for quizzes; acceptable scale.
- Polling intervals – can be dropped once WS events live.

## Potential Nice-to-Haves
- Animated confetti for correct reveal.
- Instructor dashboard: live per-choice counts bar chart.
- Theming (light mode toggle) using CSS variables.
- Offline resilience: localStorage for student id & last session code.

## Environment Notes
- Postgres via docker-compose; ensure container is running before `uvicorn`.
- Add a Makefile (optional) or Poetry scripts for `dev`, `lint`, `test`.

## Fast Follow Tasks (Concrete)
```text
[ ] Create alembic revision: `alembic revision --autogenerate -m "initial"`
[ ] Remove Base.metadata.create_all from main
[ ] Implement websocket manager broadcasting structured JSON events
[ ] Add leaderboard broadcast after answer receipt (throttled)
[ ] Implement ping/pong latency logic
```

## Open Questions
- Should incorrect answers have a penalty configurable >0? (Currently 0.)
- Should leaderboard hide exact scores until end? (Privacy / motivation question.)
- Need persistent instructor session resume? (Currently ephemeral nature acceptable.)

## Quick Run Reminder
```bash
# Start database
docker compose up -d
# Run app (Poetry example)
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---
Prepared for continuation on 2025-10-09.
