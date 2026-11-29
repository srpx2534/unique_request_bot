"""Sağlayıcı sağlığı ve son uyarılar (salt okuma)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pymysql

from worker import ayar

b = pymysql.connect(
    host=ayar.oku("MYSQL_HOST", "127.0.0.1"),
    port=int(ayar.oku("MYSQL_PORT", "3306")),
    user=ayar.oku("MYSQL_USER", "request"),
    password=ayar.oku("MYSQL_PASSWORD"),
    database=ayar.oku("MYSQL_DATABASE", "unique_request_bot"),
    charset="utf8mb4",
)
try:
    with b.cursor() as i:
        i.execute("SELECT id, name, kind, state, weight, hata_sayac, captcha_pct,"
                  " hits_1h, quarantine_until, quota_bytes, bytes_month FROM provider")
        print("--- saglayicilar ---")
        for s in i.fetchall():
            print(s)
        i.execute("SELECT provider_id, geo_code, hits_1h, captcha_pct, exhausted_until"
                  " FROM provider_geo ORDER BY provider_id")
        print("--- il ciftleri ---")
        for s in i.fetchall():
            print(s)
        i.execute("SELECT id, kind, ref_id, LEFT(message, 90), created_at FROM alert"
                  " ORDER BY id DESC LIMIT 15")
        print("--- son uyarilar ---")
        for s in i.fetchall():
            print(s)
        i.execute("SELECT id, text, azami_sayfa, state, hedef_yok_sayac FROM keyword")
        print("--- kelimeler ---")
        for s in i.fetchall():
            print(s)
        i.execute("SELECT id, channel, rank, checked_at FROM position ORDER BY id DESC LIMIT 8")
        print("--- son olcumler ---")
        for s in i.fetchall():
            print(s)
finally:
    b.close()
