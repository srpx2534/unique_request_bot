import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

GS = "EgZjaHJvbWUyBggAEEUYOdIBCDMzODlqMGo3qAIAsAIA"
LOCAL = {"erzurumescortr.com", "yandex.com", "turkey.escortnews.com", "sexbomby.com",
         "erzurumescortvip.com", "rehberalem.com", "tumblr.com", "happyescorts.com",
         "escorterzurum.icu", "sites.google.com"}
cdp = sys.argv[1] == "1"
adres = f"https://www.google.com/search?q=erzurum%20escort&hl=tr&gl=tr&gs_lcrp={GS}"

for i in range(1, 3):
    proxy = havuz.sec_mod("erzurum", mobil_acik=False)[1]
    profil = tempfile.mkdtemp(prefix="upb_", dir="veri")
    try:
        with sync_playwright() as p:
            b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                                    tarayici.MASUSTU, tarayici.MASUSTU_UA, False, profil, False)
            s = b.new_page()
            if cdp:
                c = b.new_cdp_session(s)
                c.send("Network.enable")
                c.send("Network.setCacheDisabled", {"cacheDisabled": True})
            s.goto(adres, wait_until="commit", timeout=20_000)
            s.wait_for_timeout(4_500)
            if "/sorry/" in s.url:
                print(f"cdp={cdp} {i}: DUVAR")
                b.close()
                continue
            kayitlar = s.eval_on_selector_all("a[href]", tarayici.AYIKLA_JS)
            kokler = {tarayici._cite_kok(str(r.get("cite"))) for r in kayitlar} - {""}
            print(f"cdp={cdp} {i}: puan={len(kokler & LOCAL)}/10 tumblr="
                  f"{'cassiepotsuzukimorris.tumblr.com' in kokler} {sorted(kokler)}")
            b.close()
    finally:
        shutil.rmtree(profil, ignore_errors=True)
