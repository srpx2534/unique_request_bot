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
print("sei", es.group(1) if es else "yok")
if es:
    r2 = s.get("https://www.google.com/httpservice/retry/enablejs?sei=" + es.group(1),
               proxy=proxy, timeout=25, headers={"Accept-Language": "tr-TR,tr;q=0.9"})
    g = r2.content.decode("utf-8", "replace")
    Path("veri/_enable.html").write_text(g, encoding="utf-8")
    print("status", r2.status_code, "bayt", len(g), "h3", g.count("<h3"),
          "urlq", g.count("/url?q="), "sites.google", g.count("sites.google"),
          "sorry", "/sorry/" in r2.url, "refresh", g.count("http-equiv=\"refresh\""))
    print("BAS", g[:300].replace("\n", " "))
s.close()
