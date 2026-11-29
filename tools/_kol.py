import sys
from pathlib import Path
sys.path.insert(0, str(Path("tools").resolve()))
import db
c = db.baglan()
cur = c.cursor()
for tablo in ("keyword", "site"):
    cur.execute(f"SHOW COLUMNS FROM {tablo}")
    print(tablo, [s[0] for s in cur.fetchall()])
c.close()