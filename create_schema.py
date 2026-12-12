import sqlite3

conn = sqlite3.connect("tickets.db")
cur = conn.cursor()

cur.execute(
    """
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY,
        author TEXT NOT NULL,
        description TEXT NOT NULL,
        entry_date TEXT NOT NULL,
        status INTEGER
    )
    """
)

conn.commit()
conn.close()
