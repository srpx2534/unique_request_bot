import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import curl_cffi

from worker import havuz, tarayici

kelime = os.environ.get("TEST_KELIME", "erzurum escort")
sabit = havuz.sec_mod(None, mobil_acik=False)
havuz.sec_mod = lambda *a, **k: sabit
proxy = sabit[1]
print("ip", tarayici._ip_al(proxy))
for i in range(2):
    y = curl_cffi.requests.get(
        "https://www.google.com/search",
        params={"q": kelime, "hl": "tr", "gl": "tr"},
        proxy=proxy, impersonate="chrome", timeout=30)
    print(f"curl {i + 1}: {y.status_code} sorry={'/sorry/' in y.url}")
    time.sleep(2)
for i in range(2):
    bas = time.time()
    s = tarayici.serp_oku(kelime, azami=1)
    print(f"tarayici {i + 1}: {s['result']} {len(s['organik'])} {time.time() - bas:.1f}s")
