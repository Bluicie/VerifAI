# Handles storing and retrieving test run results in SQLite
import sqlite3
import os

def get_db_path():
    return os.path.join(os.path.dirname(__file__), 'dashboard.db')

def init_db():
    conn = sqlite3.connect(get_db_path())
    with conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS test_runs (
            id TEXT PRIMARY KEY,
            timestamp TEXT,
            testcase TEXT
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS test_steps (
            run_id TEXT,
            step TEXT,
            result TEXT,
            screenshot TEXT,
            FOREIGN KEY(run_id) REFERENCES test_runs(id)
        )''')
    conn.close()


def delete_test_run(run_id):
    conn = sqlite3.connect(get_db_path())
    cur = conn.cursor()
    # Get all screenshot filenames for this run
    cur.execute('SELECT screenshot FROM test_steps WHERE run_id=?', (run_id,))
    screenshots = [row[0] for row in cur.fetchall() if row[0]]
    # Delete screenshot files
    screenshots_dir = os.path.join(os.path.dirname(__file__), 'screenshots', run_id)
    for filename in screenshots:
        file_path = os.path.join(screenshots_dir, filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
    # Remove DB records
    with conn:
        conn.execute('DELETE FROM test_steps WHERE run_id=?', (run_id,))
        conn.execute('DELETE FROM test_runs WHERE id=?', (run_id,))
    conn.close()
def add_test_run(run_id, timestamp, testcase):
    conn = sqlite3.connect(get_db_path())
    with conn:
        conn.execute('INSERT OR IGNORE INTO test_runs (id, timestamp, testcase) VALUES (?, ?, ?)', (run_id, timestamp, testcase))
    conn.close()

def add_test_step(run_id, step, result, screenshot):
    conn = sqlite3.connect(get_db_path())
    with conn:
        conn.execute('INSERT INTO test_steps (run_id, step, result, screenshot) VALUES (?, ?, ?, ?)', (run_id, step, result, screenshot))
    conn.close()

def get_test_runs():
    conn = sqlite3.connect(get_db_path())
    cur = conn.cursor()
    cur.execute('SELECT id, timestamp, testcase FROM test_runs ORDER BY timestamp DESC')
    runs = cur.fetchall()
    conn.close()
    return runs

def get_test_steps(run_id):
    conn = sqlite3.connect(get_db_path())
    cur = conn.cursor()
    cur.execute('SELECT step, result, screenshot FROM test_steps WHERE run_id=?', (run_id,))
    steps = cur.fetchall()
    conn.close()
    return steps

# Initialize DB on import
init_db()
