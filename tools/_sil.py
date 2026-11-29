import sys
from pathlib import Path
sys.path.insert(0, str(Path("tools").resolve()))
import db

c = db.baglan()
cur = c.cursor()
cur.execute("SELECT id FROM site WHERE domain = 'erzurumescortvip.com'")
satir = cur.fetchone()
if satir:
    cur.execute("DELETE FROM keyword WHERE site_id = %s", (satir[0],))
    cur.execute("DELETE FROM site WHERE id = %s", (satir[0],))
    c.commit()
    print("silindi", satir[0])
else:
    print("yok")
c.close()