import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curl_cffi import requests as cr

from worker import havuz

proxy = havuz.sec_mod(None, mobil_acik=False)[1]
s = cr.Session(impersonate="chrome")
r = s.get("https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr",
          proxy=proxy, timeout=25, headers={"Accept-Language": "tr-TR,tr;q=0.9"})
h = r.content.decode("utf-8", "replace")
Path("veri/_govde.html").write_text(h, encoding="utf-8")
print("status", r.status_code, "bayt", len(h))
for iz in ("erzurum", "sites.google", "https:", "%3A%2F%2F", "AF_initDataCallback",
           "data-ved", "class=\"g\"", "MjjYud", "/url?q=", "http-equiv=\"refresh\""):
    print(f"  {iz!r}: {h.count(iz)}")
i = h.find("AF_initDataCallback")
print("--- ilk veri blogu ---")
print(h[i:i + 900].replace("\n", " ") if i >= 0 else "yok")
print("--- ilk 400 ---")
print(h[:400].replace("\n", " "))
s.close()
