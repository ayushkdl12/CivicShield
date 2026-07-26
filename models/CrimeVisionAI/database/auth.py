from pathlib import Path
import sqlite3

DB = Path(__file__).parent / "users.db"

conn = sqlite3.connect(DB)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    username TEXT UNIQUE,

    password TEXT,

    role TEXT

)
""")

conn.commit()

print("Users table created successfully!")