"""Guven cerezi duvari tetikliyor mu (gecici)."""
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from worker import guven, tarayici  # noqa: E402

HEDEF = "sites.google.com/view/erzurumyakutiye864338"

print("=== A: guven cerezi ACIK (mevcut davranis)")
for d in range(1, 4):
    s = tarayici.serp_oku("erzurum escort", domain=HEDEF, azami=1, sehir="erzurum")
    print(f"A{d}: {s['result']} {len(s['organik'])}", flush=True)

print("=== B: guven cerezi KAPALI")
tarayici.PROFIL = Path(tempfile.mkdtemp(prefix="ab_"))
guven.taze_mi = lambda: False
guven.uygula = lambda *a, **k: 0
for d in range(1, 4):
    s = tarayici.serp_oku("erzurum escort", domain=HEDEF, azami=1, sehir="erzurum")
    print(f"B{d}: {s['result']} {len(s['organik'])}", flush=True)