import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curl_cffi import requests as cr

from worker import havuz, tarayici

hedef = "cassiepotsuzukimorris.tumblr.com"
for i in range(1, 6):
    proxy = havuz.sec_mod("erzurum", mobil_acik=False)[1]
    ip = tarayici._ip_al(proxy)
    sehir = "-"
    try:
        v = cr.get(f"https://ipinfo.io/{ip}/json", timeout=15).json()
        sehir = f"{v.get('city')}/{v.get('region')}"
    except Exception as hata:  # noqa: BLE001
        sehir = f"hata:{str(hata)[:20]}"
    s = tarayici.serp_oku("erzurum escort", domain=hedef, azami=1)
    bulundu = any("tumblr" in k["link"] for k in s["organik"])
    print(f"{i}: ip={ip} sehir={sehir} sonuc={s['result']} "
          f"organik={len(s['organik'])} hedef={bulundu} "
          f"ilk3={', '.join(k['link'].split('/')[2] for k in s['organik'][:3] if '://' in k['link'])}")
