import sqlite3

DB_PATH = "data/app.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS subscribers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT UNIQUE,
        name TEXT,
        phone TEXT,
        note TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS entries(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT,
        timestamp TEXT,
        is_subscriber INTEGER
    )""")
    conn.commit()
    conn.close()