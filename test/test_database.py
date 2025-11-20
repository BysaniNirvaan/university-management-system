import pytest
from backend.database import get_connection, run_query

def test_database_connection():
    conn = get_connection()
    assert conn.is_connected()
    conn.close()

def test_student_table_exists():
    df = run_query("SHOW TABLES LIKE 'student'")
    assert len(df) == 1
