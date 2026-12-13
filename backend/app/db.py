import sqlite3
from pathlib import Path
from contextlib import contextmanager
DB_PATH = Path(__file__).resolve().parents[1] / "pilgrim_demo.db"

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS pipeline_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, dataset TEXT, status TEXT,
            records_in INTEGER, records_out INTEGER, rejected INTEGER, duration_ms REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
        conn.execute('''CREATE TABLE IF NOT EXISTS usage_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, provider TEXT, event_type TEXT, latency_ms REAL,
            input_tokens INTEGER, output_tokens INTEGER, estimated_cost_inr REAL, provenance TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
