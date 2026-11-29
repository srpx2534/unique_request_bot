import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import tarayici

kelime = sys.argv[1] if len(sys.argv) > 1 else "erzurum escort"
for i in range(1, 3):
    bas = time.time()
    s = tarayici.serp_oku(kelime, azami=1)
    print(f"{i}: {s['result']} organik={len(s['organik'])} "
          f"sure={time.time() - bas:.1f}s mesaj={s['mesaj'][:40]}")
