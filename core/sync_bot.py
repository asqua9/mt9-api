import sqlite3
import requests
import time
from datetime import datetime

# DigitalOcean sunucunuzun IP adresi (Bulut API)
CLOUD_API_URL = "http://DIGITAL_OCEAN_IP_ADRESINIZ:8000/api"
# Lokal (Otoparktaki) veritabanınız
LOCAL_DB_PATH = "data/app.db"


def get_local_conn():
    conn = sqlite3.connect(LOCAL_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def webden_aboneleri_al_ve_lokale_yaz():
    """Web panelinden (Bulut) güncel abone listesini çeker, lokal SQLite'a kaydeder."""
    try:
        res = requests.get(f"{CLOUD_API_URL}/aboneler", timeout=5)
        if res.status_code == 200:
            bulut_aboneleri = res.json().get("veri", [])

            conn = get_local_conn()
            cur = conn.cursor()

            # Senkronizasyon için lokaldeki mevcut aboneleri temizleyip buluttakileri yazıyoruz 
            # (En basit ve garanti senkronizasyon yöntemi budur)
            cur.execute("DELETE FROM subscribers")

            for abone in bulut_aboneleri:
                cur.execute(
                    "INSERT INTO subscribers (plate, name, phone, note) VALUES (?, ?, ?, ?)",
                    (abone['plate'], abone.get('name', ''), abone.get('phone', ''), abone.get('note', ''))
                )
            conn.commit()
            conn.close()
            print(f"[{datetime.now()}] ✅ Aboneler web ile senkronize edildi ({len(bulut_aboneleri)} araç).")
    except Exception as e:
        print(f"[{datetime.now()}] ⚠️ Web paneline bağlanılamadı. Lokal çalışmaya devam ediliyor...")


def lokaldeki_girisleri_webe_gonder():
    """Lokal kameraların okuduğu ve app.db'ye yazılan girişleri web paneline yollar."""
    try:
        conn = get_local_conn()
        cur = conn.cursor()

        # Sadece son 50 geçişi web'e yollayalım (Şimdilik test amaçlı)
        cur.execute("SELECT * FROM entries ORDER BY timestamp DESC LIMIT 50")
        lokal_girisler = [dict(row) for row in cur.fetchall()]
        conn.close()

        if lokal_girisler:
            # Bulut API'ye girişleri POST ediyoruz
            res = requests.post(f"{CLOUD_API_URL}/sync/girisler", json={"girisler": lokal_girisler}, timeout=5)
            if res.status_code == 200:
                print(f"[{datetime.now()}] ☁️ Geçiş logları web paneline gönderildi.")
    except Exception as e:
        pass  # Hata olursa sessizce geç, internet gelince tekrar dener


if __name__ == "__main__":
    print("MT9 Tech - Senkronizasyon Botu Başladı...")
    while True:
        # 1. Önce web sitesinde eklenen yeni araçlar var mı diye bak
        webden_aboneleri_al_ve_lokale_yaz()

        # 2. Sonra bizim kameranın okuduğu girişleri web paneline raporla
        lokaldeki_girisleri_webe_gonder()

        # Sistemi yormamak için 15 saniye bekle, sonra işlemi tekrarla
        time.sleep(15)