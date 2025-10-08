# MCQ Live Quiz App

FastAPI-based lightweight live multiple-choice quiz system for in-class use. Students join with a short session code and answer from their phones; instructor shows live tallies and leaderboard.

## Features (MVP)
- Create session with short code
- Load quiz from YAML/JSON in `quizzes/`
- Open/close questions one at a time
- Students answer choices only
- Scoring with speed bonus (server authoritative timing)
- Live WebSocket relay scaffolding
- Leaderboard (Top 5)
- CSV export utility

## Stack
- FastAPI, SQLAlchemy 2.x, Alembic
- PostgreSQL 15 (docker-compose provided)
- Jinja2 + HTMX + Alpine.js + Tailwind CDN
- highlight.js on instructor screen

## Getting Started
```bash
# copy environment
cp .env.example .env

# start postgres (Docker Desktop required)
docker compose up -d db

# install deps (Poetry required)
poetry install

# run migrations (optional early dev uses create_all)
poetry run alembic revision --autogenerate -m "initial"
poetry run alembic upgrade head

# run app
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Visit: http://localhost:8000 for instructor, http://localhost:8000/join for students.

Instructor requests must include header `X-Admin-Key: <value from .env INSTRUCTOR_ADMIN_KEY>`.

## Quiz File Format (YAML)
```yaml
slug: sample-python
title: Sample Python Quiz
questions:
  - prompt: What does len([1,2,3]) return?
    choices:
      - {label: A, text: '2', is_correct: false}
      - {label: B, text: '3', is_correct: true}
      - {label: C, text: 'len', is_correct: false}
```
Optional fields per question: `code`, `image`, `base_score`, `answer_window_seconds`.

Place files under `quizzes/`.

## Tests
```bash
poetry run pytest -q
```

## Key Endpoints
| Purpose | Method | Path | Notes |
|---------|--------|------|-------|
| Create session | POST | /instructor/session | Header `X-Admin-Key` |
| List quizzes | GET | /instructor/quizzes | Header `X-Admin-Key` |
| Load quiz | POST | /instructor/session/{id}/load-quiz | Body `{filename}` |
| Open question | POST | /instructor/session/{id}/open | Body `{index}` |
| Close question | POST | /instructor/session/{id}/close |  |
| Leaderboard | GET | /instructor/session/{id}/leaderboard | Top 5 |
| Quiz details | GET | /instructor/session/{id}/quiz | Full question data |
| Export CSV | GET | /instructor/session/{id}/export | Returns JSON with `csv` string |
| Student join | POST | /student/join | 409 gives suggestions |
| Submit answer | POST | /student/answer | Speed bonus applied |
| Current question | GET | /student/session/{code}/current | Index + open flag |
| Public question (choices) | GET | /student/public/session/{code}/question/{index} | Minimal data |

## Next Steps / TODO
- Robust WebSocket events (broadcast state changes)
- Allow single answer change if configured
- Connection status + latency ping
- Rate limiting & debouncing
- Session join locking
- Reveal correct answer broadcast logic & push
- Replace CSV JSON return with streaming `text/csv` response
- Harden admin key transport (cookie / secure header strategy)
- Accessibility & ARIA improvements

## License
MIT
