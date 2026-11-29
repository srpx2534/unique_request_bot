import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

varyant = sys.argv[1]
if varyant == "h1":
    tarayici.ARGUMANLAR += ("--disable-http2",)
elif varyant == "basliksiz":
    tarayici._basliklar = lambda ua, mobil: {}
elif varyant == "acceptch":
    tarayici.ARGUMANLAR = tuple(
        a for a in tarayici.ARGUMANLAR if a != "--disable-features=AcceptCHFrame")

proxy = havuz.sec_mod(None, mobil_acik=False)[1]
profil = tempfile.mkdtemp(prefix="upb_", dir="veri")
with sync_playwright() as p:
    b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                            tarayici.MASUSTU, tarayici.MASUSTU_UA, False, profil, False)
    s = b.new_page()
    s.goto("https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr",
           wait_until="commit", timeout=25_000)
    s.wait_for_timeout(7_000)
    duvar = "/sorry/" in s.url
    try:
        h3 = s.eval_on_selector_all("#rso a h3", "e => e.length")
    except Exception:  # noqa: BLE001
        h3 = -1
    print(f"{varyant:10} duvar={duvar} h3={h3} url={s.url[:55]}")
    b.close()
