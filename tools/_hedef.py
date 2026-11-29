import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import tarayici

hedef = sys.argv[1]
s = tarayici.serp_oku("erzurum escort", domain=hedef, azami=10, sehir="erzurum")
print("SONUC", s["result"], "organik", len(s["organik"]), "mesaj", s["mesaj"][:60])
for k in s["organik"]:
    isaret = " <== HEDEF" if "cassiepotsuzukimorris" in k["link"] else ""
    print(f"  {k['position']:3}. {k['link'][:70]}{isaret}")
yer = [k["position"] for k in s["organik"] if "cassiepotsuzukimorris" in k["link"]]
print("SIRA:", yer[0] if yer else "yok")
