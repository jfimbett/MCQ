# Copilot Instructions — MCQ Live Quiz App (FastAPI + PostgreSQL)

You are an expert full-stack developer. Build a **lightweight, professional** web application to run **live multiple-choice quizzes** for a Python class. The app runs **on my Mac** (server) but I’ll code mostly from **Windows**. Students join from their phones on the same **eduroam** network (or via **ngrok** if needed).

The whole app lives in the repo folder `MCQ/`. Optimize for **clarity, minimal dependencies, and reliability**.

---

## 🎯 Core Requirements

1. **Stack**
   - **Backend:** FastAPI (Python 3.11+), SQLAlchemy 2.x, Alembic, Pydantic.
   - **DB:** PostgreSQL 15+.
   - **Realtime:** FastAPI WebSockets.
   - **Views:** Jinja2 + HTMX + Alpine.js (no heavy SPA). Use Tailwind **via CDN**.
   - **Code rendering:** highlight.js (client-side) for Python snippets on the **instructor screen only**.
   - **Auth model:** simple session code + name claim (no accounts).
   - **Packaging:** Poetry (preferred) or pip + requirements.txt if needed.
   - **Container:** `docker-compose` only for Postgres.

2. **User Flows**
   - **Instructor (desktop browser on projector):**
     - Creates a **session** (generates short code, e.g., `4-6 chars`).
     - Uploads or selects a **quiz** (YAML/JSON file with questions).
     - Presents **one question at a time** with Python code nicely rendered.
     - Starts/stops **answer window**; sees **live answer counts** and a **Top-5 leaderboard** at any time.
     - Can **skip**, **re-open**, or **end** the session; can export **CSV results**.
   - **Student (phone):**
     - Enters **session code** and **name** (name must be unique **within session**; suggest available variants if taken).
     - Sees only **answer choices** (no full question text or code).
     - Taps an answer; receives confirmation and (optionally) post-question feedback when the instructor closes the question.

3. **Scoring**
   - Each question has a **base score** (e.g., 1000).
   - Add **speed bonus** decreasing over answer window:
     - Let `t` be seconds from question open until student answer.
     - Let `T` be total answer window seconds.
     - **Bonus**: `round(max(0, 500 * (1 - t/T)))` (linear decay) — configurable per session.
   - **Wrong answers**: 0 pts (configurable penalty; default `0`).
   - Store **per-question score** + **cumulative score**. Leaderboard shows **Top 5** by cumulative score, tie-break by earliest total answered time.
   - Prevent multiple answers per question per student; allow **one change** within window if configured.

4. **Data & Flexibility**
   - Quiz content loaded from `MCQ/quizzes/*.yml` or `*.json`.
   - Reusable across classes. **Namespace by `course_code`** and `session_code`.
   - **Instructor UI** to pick quiz and start a session.
   - **Live controls**: open/close current question, next/prev, reveal correct answer, show top-5, pause.
   - **CSV exports**: per session (student, answers, correctness, timestamps, scores).

5. **Network**
   - Bind server to `0.0.0.0:8000`.
   - Show **LAN URL** (e.g., `http://<mac-ip>:8000/join`) for eduroam.
   - Optional **ngrok** fallback (https public URL).
   - Provide a tiny “**Connection Status**” box (WebSocket connected, latency).

6. **Nice Instructor Screen**
   - Large, readable layout with **Python code** (monospace, `highlight.js`).
   - Question title + any code block (rendered) + optional image.
   - Live tally: A/B/C/D counts (no correctness until closed).
   - “Reveal” toggles correct answer highlight.
   - **Answers table** (hidden by default) to see individual responses in real time.

7. **Students See Only Answers**
   - For each question, student page shows:
     - Choices (A/B/C/D, text only).
     - Subtle timer/progress bar (time remaining).
     - Answered state & ability to change (if allowed) until closed.

8. **What I Might Have Forgotten (Please include)**
   - **Name collisions**: Suggest `"{name}-{2}"` etc. if taken (within session).
   - **Rate limiting**: Debounce taps (e.g., 300ms); basic server-side throttle by client IP per question.
   - **Session controls**: lock joining after N seconds (configurable).
   - **Accessibility**: proper aria labels; large tap targets on mobile.
   - **Resilience**: handle WebSocket reconnects; persistent state in DB; idempotent APIs.
   - **Logging**: minimal structured logs; per-session CSV export.
   - **Admin secret**: `.env` `INSTRUCTOR_ADMIN_KEY` for instructor routes.
   - **Time sync**: server sends `question_opened_at` to compute fair bonuses client-side but validate on server.

---

## 🗂️ Repository Layout (under `MCQ/`)

