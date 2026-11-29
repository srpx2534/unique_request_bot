import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import tarayici

hedef = "cassiepotsuzukimorris.tumblr.com"
for i in range(1, 5):
    s = tarayici.serp_oku("erzurum escort", domain=hedef, azami=3)
    bulundu = any("cassiepotsuzukimorris" in k["link"] for k in s["organik"])
    ilk = ", ".join(k["link"].split("/")[2] if "://" in k["link"] else k["link"]
                    for k in s["organik"][:5])
    print(f"{i}: {s['result']} organik={len(s['organik'])} hedef={bulundu} ilk5={ilk}")
