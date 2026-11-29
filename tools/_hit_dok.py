"""hit kolonlari ve son hata metinleri (gecici)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))

import db  # noqa: E402

c = db.baglan()
cur = c.cursor()
cur.execute("SHOW COLUMNS FROM hit")
print("kolonlar:", [s[0] for s in cur.fetchall()])
cur.execute("SELECT * FROM hit ORDER BY id DESC LIMIT 5")
adlar = [s[0] for s in cur.description]
for satir in cur.fetchall():
    print("---")
    for ad, deger in zip(adlar, satir):
        if deger not in (None, "", 0):
            print(f"  {ad}: {str(deger)[:200]}")
c.close()