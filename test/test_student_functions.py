import pytest
from backend.database import run_query

def test_student_count():
    df = run_query("SELECT COUNT(*) AS c FROM student")
    assert "c" in df.columns
    assert df["c"][0] >= 0

def test_students_have_name():
    df = run_query("SELECT name FROM student LIMIT 1")
    if len(df) > 0:
        assert isinstance(df["name"][0], str)
