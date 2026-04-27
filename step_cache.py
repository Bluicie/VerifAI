# Caches test steps and their actions using SQLite

import sqlite3

class StepCache:
    def __init__(self, db_path='step_cache.db'):
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def _create_table(self):
        with self.conn:
            self.conn.execute('''CREATE TABLE IF NOT EXISTS steps (
                step TEXT PRIMARY KEY,
                action TEXT
            )''')

    def get(self, step):
        cur = self.conn.cursor()
        cur.execute('SELECT action FROM steps WHERE step=?', (step,))
        row = cur.fetchone()
        return row[0] if row else None

    def set(self, step, action):
        with self.conn:
            self.conn.execute('REPLACE INTO steps (step, action) VALUES (?, ?)', (step, action))
