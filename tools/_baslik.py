import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from curl_cffi import requests as cr
from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

url = "https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr"
proxy = havuz.sec_mod(None, mobil_acik=False)[1]
print("ip", tarayici._ip_al(proxy))

s = cr.Session(impersonate="chrome")
r = s.get(url, proxy=proxy, timeout=25)
print("curl status", r.status_code, "sorry", "/sorry/" in r.url)
curl_baslik = list(r.request.headers.items())
print("CURL SIRA:", json.dumps([k for k, _ in curl_baslik], ensure_ascii=False))
print("CURL:", json.dumps(dict(curl_baslik), ensure_ascii=False)[:1800])
s.close()

kutu = {}
with sync_playwright() as p:
    b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy), tarayici.MASUSTU, "")
    sayfa = b.new_page()
    cdp = b.new_cdp_session(sayfa)

    def yakala(olay):
        if olay.get("type") == "Document" and "k" not in kutu:
            kutu["k"] = olay["request"]["headers"]

    cdp.on("Network.requestWillBeSent", yakala)
    cdp.send("Network.enable")
    sayfa.goto(url, wait_until="commit", timeout=25_000)
    sayfa.wait_for_timeout(3_000)
    print("tarayici url", sayfa.url[:100])
    b.close()

tar_baslik = list(kutu.get("k", {}).items())
print("TARAYICI SIRA:", json.dumps([k for k, _ in tar_baslik], ensure_ascii=False))
print("TARAYICI:", json.dumps(dict(tar_baslik), ensure_ascii=False)[:1800])
print("sadece curl:", sorted(set(dict(curl_baslik)) - set(dict(tar_baslik))))
print("sadece tarayici:", sorted(set(dict(tar_baslik)) - set(dict(curl_baslik))))
