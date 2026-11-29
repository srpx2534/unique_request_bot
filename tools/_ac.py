"""Test icin kelime ve saglayici kilidini acar (gecici)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))

import db  # noqa: E402

c = db.baglan()
cur = c.cursor()
cur.execute("UPDATE keyword SET state='active', hedef_yok_sayac=0 WHERE state='paused'")
print("kelime acildi:", cur.rowcount)
cur.execute("UPDATE provider SET state='active', hata_sayac=0, weight=100, quarantine_until=NULL")
print("saglayici acildi:", cur.rowcount)
cur.execute("UPDATE alert SET acknowledged=1 WHERE acknowledged=0")
print("uyarilar kapatildi:", cur.rowcount)
c.commit()
c.close()