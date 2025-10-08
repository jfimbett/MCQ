from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
from app.models.quiz import CourseSession, Student
from app.services.names import suggest_name

def setup_db():
    engine = create_engine('sqlite+pysqlite:///:memory:', future=True)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, future=True)
    return SessionLocal()

def test_name_suggestions():
    db = setup_db()
    cs = CourseSession(course_code='C', session_code='ABC12')
    db.add(cs); db.commit(); db.refresh(cs)
    db.add(Student(session=cs, display_name='Alice'))
    db.add(Student(session=cs, display_name='Alice-2'))
    db.commit()
    sugg = suggest_name(cs.id, 'Alice', db, limit=3)
    assert all(s.startswith('Alice-') for s in sugg)
    assert len(set(sugg)) == 3
