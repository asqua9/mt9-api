from db.database import get_conn

# --- Subscribers CRUD ---
def add_subscriber(plate, name, phone, note):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO subscribers(plate,name,phone,note) VALUES(?,?,?,?)",
        (plate, name, phone, note)
    )
    conn.commit()
    conn.close()

def update_subscriber(plate, name, phone, note):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE subscribers SET name=?, phone=?, note=? WHERE plate=?",
        (name, phone, note, plate)
    )
    conn.commit()
    conn.close()

def delete_subscriber(plate):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM subscribers WHERE plate=?", (plate,))
    conn.commit()
    conn.close()

def list_subscribers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT plate, name, phone, note FROM subscribers ORDER BY plate")
    rows = cur.fetchall()
    conn.close()
    return rows

def get_subscriber(plate):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT plate, name, phone, note FROM subscribers WHERE plate=?", (plate,))
    row = cur.fetchone()
    conn.close()
    return row

# --- Entries ---
def add_entry(plate, timestamp, is_subscriber):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO entries(plate, timestamp, is_subscriber) VALUES(?,?,?)",
        (plate, timestamp, 1 if is_subscriber else 0)
    )
    conn.commit()
    conn.close()

def list_entries_today(today_prefix):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT plate, timestamp, is_subscriber FROM entries WHERE timestamp LIKE ? ORDER BY timestamp DESC",
        (f"{today_prefix}%",)
    )
    rows = cur.fetchall()
    conn.close()
    return rows

def list_entries_month(month_prefix):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT plate, timestamp, is_subscriber FROM entries WHERE timestamp LIKE ? ORDER BY timestamp DESC",
        (f"{month_prefix}%",)
    )
    rows = cur.fetchall()
    conn.close()
    return rows