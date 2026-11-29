import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from worker import tarayici

hedef = "cassiepotsuzukimorris.tumblr.com"
for i in range(1, 3):
    s = tarayici.serp_oku("erzurum escort", domain=hedef, azami=1, sehir="erzurum")
    print(f"--- {i}: {s['result']} organik={len(s['organik'])} "
          f"hedef={any('tumblr' in k['link'] for k in s['organik'])}")
    for k in s["organik"]:
        print(f"   {k['position']:2}. {k['link'][:70]}")
