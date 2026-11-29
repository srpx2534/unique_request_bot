"""Son burst, uyari ve hit dokumu (gecici)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))

import db  # noqa: E402

c = db.baglan()
cur = c.cursor()

def dok(baslik, sql, adet=10):
    print(f"--- {baslik}")
    try:
        cur.execute(sql)
        for satir in cur.fetchall():
            print("  ", satir)
    except Exception as hata:  # noqa: BLE001
        print("   HATA", str(hata)[:120])

dok("burst", "SELECT id, keyword_geo_id, step, target_count, started_at, ended_at, stats FROM burst ORDER BY id DESC LIMIT 5")
dok("uyari", "SELECT id, kind, message, created_at FROM alert ORDER BY id DESC LIMIT 8")
dok("position", "SELECT id, keyword_id, channel, rank, saglayici, checked_at, LEFT(kume, 200) FROM position ORDER BY id DESC LIMIT 8")
dok("hit son", "SELECT id, burst_id, durum, provider_id, created_at FROM hit ORDER BY id DESC LIMIT 8")
dok("hit sayim", "SELECT provider_id, durum, COUNT(*) FROM hit GROUP BY provider_id, durum ORDER BY 3 DESC LIMIT 15")
dok("provider", "SELECT id, name, state, weight, captcha_pct, quarantine_until FROM provider ORDER BY id")
c.close()