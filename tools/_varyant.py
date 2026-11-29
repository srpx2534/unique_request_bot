import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

LOCAL = {"erzurumescortr.com", "yandex.com", "turkey.escortnews.com", "sexbomby.com",
         "erzurumescortvip.com", "rehberalem.com", "tumblr.com", "happyescorts.com",
         "escorterzurum.icu", "sites.google.com"}
varyant = sys.argv[1]

for i in range(1, 3):
    proxy = havuz.sec_mod("erzurum", mobil_acik=False)[1]
    profil = tempfile.mkdtemp(prefix="upb_", dir="veri")
    try:
        with sync_playwright() as p:
            b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                                    tarayici.MASUSTU, tarayici.MASUSTU_UA, False, profil, False)
            s = b.new_page()
            if varyant in ("onay", "box"):
                s.goto("https://www.google.com/?hl=tr", wait_until="commit", timeout=20_000)
                for onay in ("button:has-text('Tümünü kabul et')", "button:has-text('Accept all')"):
                    try:
                        s.click(onay, timeout=3_000)
                        break
                    except Exception:  # noqa: BLE001
                        pass
                s.wait_for_timeout(2_500)
            if varyant == "box":
                s.fill("textarea[name=q], input[name=q]", "erzurum escort")
                s.keyboard.press("Enter")
                try:
                    s.wait_for_url("**/search**", timeout=15_000)
                except Exception:  # noqa: BLE001
                    pass
            else:
                kok = "www.google.com.tr" if varyant == "google_tr" else "www.google.com"
                ek = "&pws=0&nfpr=1" if varyant == "pws" else ""
                s.goto(f"https://{kok}/search?q=erzurum+escort&hl=tr&gl=tr" + ek,
                       wait_until="commit", timeout=20_000)
            s.wait_for_timeout(4_500)
            if "/sorry/" in s.url:
                print(f"{varyant} {i}: DUVAR")
                b.close()
                continue
            kayitlar = s.eval_on_selector_all("a[href]", tarayici.AYIKLA_JS)
            kokler = {tarayici._cite_kok(str(r.get("cite"))) for r in kayitlar} - {""}
            print(f"{varyant} {i}: puan={len(kokler & LOCAL)}/10 kayit={len(kokler)} "
                  f"{sorted(kokler)}")
            b.close()
    finally:
        shutil.rmtree(profil, ignore_errors=True)
