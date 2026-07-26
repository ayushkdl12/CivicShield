import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "users.db"

conn = sqlite3.connect(DB)

cursor = conn.cursor()

cursor.execute("SELECT * FROM users")

for row in cursor.fetchall():
    print(row)