from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / "events.db"

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()


def log_event(timestamp, person_id, crime, confidence, image_path):

    cursor.execute(
        """
        INSERT INTO events(
            time,
            person_id,
            crime,
            confidence,
            image
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            timestamp,
            person_id,
            crime,
            confidence,
            image_path
        )
    )

    conn.commit()