import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curl_cffi import requests as cr

from worker import havuz

profil = sys.argv[1]
ek = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "yok" else ""
proxy = havuz.sec_mod(None, mobil_acik=False)[1]
temel = "https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr"
try:
    s = cr.Session(impersonate=profil)
    r = s.get(temel + ek, proxy=proxy, timeout=25,
              headers={"Accept-Language": "tr-TR,tr;q=0.9"})
    h = r.content.decode("utf-8", "replace")
    print(f"profil={profil:10} ek='{ek:8}' status={r.status_code} bayt={len(h)} "
          f"h3={h.count('<h3')} urlq={h.count('/url?q=')} sorry={'/sorry/' in r.url}")
    s.close()
except Exception as hata:  # noqa: BLE001
    print(f"profil={profil} ek='{ek}' HATA {str(hata)[:60]}")
