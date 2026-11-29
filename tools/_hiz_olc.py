import sys
from pathlib import Path
sys.path.insert(0, str(Path("tools").resolve()))
import db
c = db.baglan(); cur = c.cursor()
cur.execute("SELECT COUNT(*), ROUND(AVG(latency_ms)), MIN(latency_ms), MAX(latency_ms) FROM hit WHERE result='ok'")
print("ok hit: adet/ort/min/max (ms):", cur.fetchone())
cur.execute("SELECT COUNT(*) FROM hit WHERE created_at > UTC_TIMESTAMP(3) - INTERVAL 10 MINUTE")
print("son 10 dk hit:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM hit")
print("toplam hit:", cur.fetchone()[0])
c.close()