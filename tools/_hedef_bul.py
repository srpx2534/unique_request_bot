"""Hedefi arar; google satirlarini ve eslesmeyi doker (gecici)."""
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from worker import burst, tarayici  # noqa: E402
from worker.serp_ortak import anahtar  # noqa: E402

HEDEF = "sites.google.com/view/erzurumyakutiye864338"
print("DB hedefi:", HEDEF, "-> anahtar:", anahtar(HEDEF))

for deneme in range(1, 6):
    s = tarayici.serp_oku("erzurum escort", azami=3, sehir="erzurum")
    print(f"deneme {deneme}: {s['result']} {len(s['organik'])} sonuc", flush=True)
    if not s["organik"]:
        continue
    for k in s["organik"]:
        if "google" in k["link"].lower():
            print("   GOOGLE satiri:", k["position"], k["link"][:70],
                  "| anahtar:", anahtar(k["link"]), flush=True)
    konum = next((k for k in s["organik"] if anahtar(k["link"]) == anahtar(HEDEF)), None)
    if not konum:
        print("   tam eslesme yok", flush=True)
        continue
    print("   BULUNDU:", konum["link"], "sira:", konum["position"], flush=True)
    r = burst.burst_yap("erzurum escort", HEDEF, 2, hedef_url=konum["link"], geo_slug="erzurum")
    print("   burst:", r["result"], "ok:", r["ok"], "error:", r["error"], flush=True)
    for h in r["hits"]:
        print("    hit:", h["result"], h.get("http_status"), str(h.get("mesaj"))[:60], flush=True)
    break