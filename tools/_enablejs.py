import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curl_cffi import requests as cr

from worker import havuz

proxy = havuz.sec_mod(None, mobil_acik=False)[1]
s = cr.Session(impersonate="chrome")
ilk = s.get("https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr",
            proxy=proxy, timeout=25, headers={"Accept-Language": "tr-TR,tr;q=0.9"})
h = ilk.content.decode("utf-8", "replace")
es = re.search(r"enablejs\?sei=([\w-]+)", h)
print("ilk", ilk.status_code, "sei", es.group(1) if es else "yok")
if not es:
    raise SystemExit("sei bulunamadi")
adres = "https://www.google.com/httpservice/retry/enablejs?sei=" + es.group(1)
r2 = s.get(adres, proxy=proxy, timeout=25, allow_redirects=False,
           headers={"Accept-Language": "tr-TR,tr;q=0.9"})
print("enablejs", r2.status_code, "location", r2.headers.get("location", "-")[:70])
yer = r2.headers.get("location")
if yer:
    tam = yer if yer.startswith("http") else "https://www.google.com" + yer
    r3 = s.get(tam, proxy=proxy, timeout=25, headers={"Accept-Language": "tr-TR,tr;q=0.9"})
    h3 = r3.content.decode("utf-8", "replace")
    print("hedef", r3.status_code, "bayt", len(h3), "h3", h3.count("<h3"),
          "urlq", h3.count("/url?q="), "sorry", "/sorry/" in r3.url)
    Path("veri/_son.html").write_text(h3, encoding="utf-8")
s.close()
