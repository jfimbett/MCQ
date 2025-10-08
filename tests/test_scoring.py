from app.services.scoring import compute_score

def test_compute_score_start():
    assert compute_score(1000, 500, 25, 0) == 1500

def test_compute_score_mid():
    # halfway bonus ~250
    s = compute_score(1000, 500, 20, 10)
    assert 1245 <= s <= 1255

def test_compute_score_end():
    assert compute_score(1000, 500, 25, 25) == 1000

def test_export_after_session_end(tmp_path):
    # Minimal in-memory like test (not fully integration due to no test client here)
    # Ensure export_session_csv handles empty session safely.
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.models.base import Base
    from app.models.quiz import CourseSession
    from app.services.export_csv import export_session_csv

    engine = create_engine('sqlite:///:memory:', future=True)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, future=True)
    db = SessionLocal()
    cs = CourseSession(course_code='CS', session_code='ABC123')
    db.add(cs)
    db.commit()
    csv_text = export_session_csv(cs.id, db)
    assert 'student_name' in csv_text.splitlines()[0]
