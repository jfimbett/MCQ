# Architecture Overview

## High-Level Diagram (Conceptual)
```
+------------------+        REST / WS        +------------------+
|  Instructor UI   | <---------------------> |   FastAPI App    |
| (Jinja + HTMX +  |                         |  Routers:        |
|  Alpine + TW)    |                         |  - instructor    |
+------------------+                         |  - student       |
         ^                                   |  - public        |
         |                                   |  - websocket     |
         |                                   +---------+--------+
         |                                             |
+------------------+                                   | SQLAlchemy ORM
|   Student UI     |    Poll / (future WS)             v
| (Mobile friendly)|-------------------------->  +------------+
+------------------+                               | Postgres  |
                                                    +------------+
```

## Components
- FastAPI Application (`app/main.py`) mounts API routers, templates, static assets.
- Routers: `instructor`, `student`, `public`, `ws` (websocket skeleton).
- Domain Models: sessions, quizzes, questions, choices, students, responses.
- Services: quiz loader (YAML/JSON), scoring, name suggestion, CSV export.
- Templates: Instructor and Student pages use HTMX for selective updates (currently polling) and Alpine.js for state management.
- Styling: Tailwind via CDN + custom design system (`/static/css/app.css`).
- Realtime Path: WebSocket router prepared; currently logic uses polling until events pipeline implemented.

## Request Lifecycle (Representative)
1. Instructor creates session (POST `/instructor/session`).
2. Instructor loads quiz file (POST `/instructor/session/{id}/load-quiz`).
3. Student joins (POST `/student/join`) using session code and name (unique constraint enforced in app logic).
4. Instructor opens question (POST `/instructor/session/{id}/open`). Timestamp stored for speed bonus.
5. Student polls `/student/session/{code}/current` then fetches minimal question data via public endpoint.
6. Student submits answer with elapsed ms; server computes score.
7. Instructor requests leaderboard; ordering by cumulative score then total time.

## Scoring Algorithm
```
score = base_score + bonus
bonus = round(max(0, bonus_max * (1 - t/T)))
```
Where t = elapsed seconds until answer; T = answer window seconds. Wrong answers yield 0 (configurable future).

## Planned WebSocket Events
- `question_open`: { index, opened_at, window_seconds }
- `question_close`: { index }
- `leaderboard`: { top: [ { name, score, time_ms } ] }
- `reveal_toggle`: { index, reveal: bool }
- `heartbeat` / `pong`: latency measurement.

## Data Integrity / Constraints
- Enforce single response per (student, question) via application logic (future DB unique index advisable).
- Session codes are generated short random strings (retry on collision).

## Security
- Instructor endpoints require `X-Admin-Key` header; value loaded from environment.
- Student endpoints rely on possession of session code + name uniqueness.
- Quiz file loading restricted to `quizzes/` directory (path traversal mitigation required).

## Performance & Scale Considerations
- Poll intervals are modest (3–3.5s). Future websocket broadcast removes polling overhead.
- Quiz sizes are small; in-memory caching unnecessary now.
- Index recommendations:
  - `responses (student_id, question_id)` unique
  - `responses (question_id)` for per-question stats
  - `students (session_id)` for session membership queries.

## Future Enhancements
| Area | Proposal | Benefit |
|------|----------|---------|
| Realtime | WebSocket broadcast hub | Instant UI updates |
| Latency | Ping/pong + status pill | Network diagnostics |
| Timer | Server-sent open timestamp | Fair scoring consistency |
| CSV | Streaming response + download | Usability |
| Rate limiting | Per-question answer throttle | Abuse prevention |
| Logging | Structured JSON logs | Traceability |
| Upload UI | Instructor quiz upload | Workflow simplification |

## Technology Choices Rationale
- FastAPI: Modern async performance, easy WebSocket support.
- Tailwind (CDN): Rapid styling without build pipeline.
- Alpine.js + HTMX: Keep logic lightweight; avoid heavy SPA overhead.
- highlight.js: Client-side code highlighting (Python focus) with minimal complexity.
- PostgreSQL: Reliable relational store for scoring and history.

## Open Questions / Decisions Pending
- Do we permit mid-question answer changes (and how many)?
- Do we need instructor authentication beyond a static key (e.g., per-session secret)?
- Should incorrect answers penalize score? (Config default 0.)

## Deployment / Environment
- Local: `docker compose up -d` for Postgres; run uvicorn.
- Potential remote exposure: `ngrok http 8000` for student remote participation.

## Risks
- Without migrations, schema drift risk (address with Alembic next session).
- Polling overhead if class size scales dramatically (>200). WebSocket needed.
- Single admin key in env; rotation strategy needed for production contexts.

---
Document created 2025-10-08 to support continued development.
