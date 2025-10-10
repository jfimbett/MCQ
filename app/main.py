from __future__ import annotations
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.api.instructor import router as instructor_router
from app.api.student import router as student_router
from app.api.ws import router as ws_router
from app.core.db import engine
from app.models.base import Base

app = FastAPI(title="MCQ Live Quiz")

# create tables if not using migrations yet (helpful for early dev)
Base.metadata.create_all(bind=engine)

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(instructor_router)
app.include_router(student_router)
app.include_router(ws_router)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("instructor.html", {"request": request})

@app.get("/join", response_class=HTMLResponse)
async def join(request: Request):
    return templates.TemplateResponse("student.html", {"request": request})

@app.get("/answers.html", response_class=HTMLResponse)
async def answers(request: Request):
    # Purely client-side rendered via Alpine.js using /student/answers/{student_id}
    return templates.TemplateResponse("answers.html", {"request": request})
