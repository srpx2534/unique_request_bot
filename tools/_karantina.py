"""Karantinayi acar, captcha esigini 60'a ceker."""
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
    charset="utf8mb4", autocommit=True,
)
try:
    with b.cursor() as i:
        i.execute(
            "UPDATE provider SET state = 'active', weight = COALESCE(weight_yedek, 100),"
            " weight_yedek = NULL, quarantine_until = NULL, captcha_pct = 0,"
            " hits_1h = 0, captcha_1h = 0, hata_sayac = 0 WHERE id = 72")
        print("karantina acildi:", i.rowcount)
        i.execute("INSERT INTO ayar (anahtar, deger) VALUES ('esik_captcha', '60')"
                  " ON DUPLICATE KEY UPDATE deger = '60'")
        print("esik_captcha = 60")
        i.execute("SELECT id, state, weight, captcha_pct, quarantine_until FROM provider")
        for s in i.fetchall():
            print(s)
finally:
    b.close()
