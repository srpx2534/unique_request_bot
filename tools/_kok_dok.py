"""Kok anahtari ve link bicimi (gecici)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import tarayici  # noqa: E402
from worker.serp_ortak import kok  # noqa: E402

print("kok('sites.google.com') =", repr(kok("sites.google.com")))
print("kok('erzurumescortr.com') =", repr(kok("erzurumescortr.com")))
print("kok('https://www.google.com/goto?url=CAESabc') =", repr(kok("https://www.google.com/goto?url=CAESabc")))

sonuc = tarayici.serp_oku("erzurum escort", azami=2, sehir="erzurum",
                          isinma_aralik=(3_000, 5_000))
print("result:", sonuc["result"], "adet:", len(sonuc["organik"]))
for k in sonuc["organik"][:12]:
    print(f"  {k['position']}. {k['link'][:55]} -> {kok(str(k['link']))!r}")