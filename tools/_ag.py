import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from importlib.metadata import version
from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

print("playwright", version("playwright"))
proxy = havuz.sec_mod(None, mobil_acik=False)[1]
print("ip", tarayici._ip_al(proxy))
olay = []
govde = {}
bas = time.time()


def ts():
    return f"{time.time() - bas:6.2f}s"


with sync_playwright() as p:
    b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                            tarayici.MASUSTU, tarayici.MASUSTU_UA)
    print("kanal", tarayici.KANAL, "surum", b.browser.version if b.browser else "?")
    s = b.new_page()

    def yanit(r):
        olay.append(f"{ts()} YANIT {r.status} {r.url[:90]} "
                    f"ct={r.headers.get('content-type', '-')} "
                    f"cl={r.headers.get('content-length', '-')}")
        if r.request.is_navigation_request():
            govde[r.url] = r

    s.on("response", yanit)
    s.on("requestfailed", lambda r: olay.append(f"{ts()} FAILED {r.url[:80]} {r.failure}"))
    s.on("framenavigated",
         lambda f: olay.append(f"{ts()} NAV {f.url[:90]}") if f == s.main_frame else None)

    s.goto("https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr",
           wait_until="commit", timeout=25_000)
    s.wait_for_timeout(8_000)

    for adres, r in govde.items():
        try:
            boy = len(r.body())
        except Exception as hata:  # noqa: BLE001
            boy = f"hata:{hata}"
        olay.append(f"GOVDE {adres[:80]} bayt={boy}")

    print("\n".join(olay))
    print("UA", s.evaluate("() => navigator.userAgent"))
    print("son url", s.url[:110])
    b.close()


