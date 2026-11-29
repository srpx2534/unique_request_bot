import sys
from pathlib import Path
sys.path.insert(0, str(Path("tools").resolve()))
import db
c = db.baglan(); cur = c.cursor()
cur.execute("""SELECT id, step, target_count,
                      TIMESTAMPDIFF(SECOND, started_at, ended_at) AS sn, stats
                 FROM burst WHERE ended_at IS NOT NULL ORDER BY id DESC LIMIT 10""")
for satir in cur.fetchall():
    bid, adim, hedef, sn, st = satir
    print(f"burst {bid} adim {adim} hedef {hedef} sure {sn}s stats {st}")
c.close()