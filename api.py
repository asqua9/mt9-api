from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os
from passlib.context import CryptContext

app = FastAPI(title="MT9 Tech API")

# --- CORS AYARLARI ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- VERİTABANI YOLU DÜZELTİLDİ (db yerine data) ---
DB_PATH = "/home/murat/mtapp/data/app.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Şifreleme ayarı
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ==========================================
# 🌟 OTOMATİK ADMİN VE TABLO KURULUMU 🌟
# ==========================================
def setup_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'staff'
    )""")

    admin_email = "murat@mt9.tech"
    cur.execute("SELECT * FROM users WHERE email = ?", (admin_email,))
    if not cur.fetchone():
        gizli_sifre = pwd_context.hash("123456")
        cur.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)", (admin_email, gizli_sifre, "admin"))
        print(f"✅ Doğru veritabanına ({DB_PATH}) Admin eklendi!")

    cur.execute(
        "CREATE TABLE IF NOT EXISTS subscribers (id INTEGER PRIMARY KEY AUTOINCREMENT, plate TEXT UNIQUE, name TEXT, phone TEXT, note TEXT)")
    cur.execute(
        "CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY AUTOINCREMENT, plate TEXT, timestamp TEXT, is_subscriber INTEGER)")

    conn.commit()
    conn.close()


setup_database()


# --- VERİ MODELLERİ (Pydantic) ---
class AboneEkle(BaseModel):
    plate: str
    name: Optional[str] = ""
    phone: Optional[str] = ""
    note: Optional[str] = ""


class LoginVerisi(BaseModel):
    email: str
    password: str


# ==========================================
#               ENDPOINT'LER
# ==========================================

@app.get("/api/girisler")
def get_girisler():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM entries ORDER BY timestamp DESC LIMIT 200")
        veriler = [dict(row) for row in cur.fetchall()]
        return {"durum": "basarili", "veri": veriler}
    except Exception as e:
        return {"durum": "hata", "veri": [], "mesaj": str(e)}
    finally:
        conn.close()


@app.get("/api/aboneler")
def get_aboneler():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM subscribers ORDER BY plate ASC")
        veriler = [dict(row) for row in cur.fetchall()]
        return {"durum": "basarili", "veri": veriler}
    except Exception as e:
        return {"durum": "hata", "veri": [], "mesaj": str(e)}
    finally:
        conn.close()


@app.post("/api/aboneler")
def add_abone(abone: AboneEkle):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO subscribers (plate, name, phone, note) VALUES (?, ?, ?, ?)",
            (abone.plate.upper(), abone.name, abone.phone, abone.note)
        )
        conn.commit()
        return {"durum": "basarili", "mesaj": f"{abone.plate} eklendi."}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Bu plaka sistemde zaten kayıtlı!")
    finally:
        conn.close()


@app.delete("/api/aboneler/{plate}")
def delete_abone(plate: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM subscribers WHERE plate = ?", (plate.upper(),))
    conn.commit()
    conn.close()
    return {"durum": "basarili", "mesaj": f"{plate} silindi."}


@app.post("/api/login")
def giris_yap(veri: LoginVerisi):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM users WHERE email = ?", (veri.email,))
        user = cur.fetchone()

        if not user or not pwd_context.verify(veri.password, user["password"]):
            raise HTTPException(status_code=401, detail="Hatalı e-posta veya şifre!")

        return {
            "durum": "basarili",
            "mesaj": "Giriş onaylandı",
            "role": user["role"],
            "email": user["email"]
        }
    except sqlite3.OperationalError:
        raise HTTPException(status_code=500, detail="Sunucu hatası: Tablolar kurulamadı.")
    finally:
        conn.close()
        from fastapi import Header

        # Senin belirlediğin gizli anahtar (İleride bunu veritabanından da çekebiliriz)
        API_KEY_MT9 = "mt9_secret_key_2026"

        async def verify_api_key(x_api_key: str = Header(...)):
            if x_api_key != API_KEY_MT9:
                raise HTTPException(status_code=403, detail="Geçersiz API Anahtarı!")