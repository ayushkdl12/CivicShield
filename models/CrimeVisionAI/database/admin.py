import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "users.db"

conn = sqlite3.connect(DB)

cursor = conn.cursor()

cursor.execute("""
INSERT OR IGNORE INTO users
(username,password,role)

VALUES

('admin','admin123','Administrator')
""")

conn.commit()

print("Administrator Created")