import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

ek = sys.argv[1]
adet = int(sys.argv[2]) if len(sys.argv) > 2 else 3
adres = "https://www.google.com/search?q=erzurum+escort&hl=tr&gl=tr" + ek
gecen = 0
for i in range(1, adet + 1):
    proxy = havuz.sec_mod(None, mobil_acik=False)[1]
    profil = tempfile.mkdtemp(prefix="upb_", dir="veri")
    try:
        with sync_playwright() as p:
            b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                                    tarayici.MASUSTU, tarayici.MASUSTU_UA, False, profil, False)
            s = b.new_page()
            try:
                s.goto(adres, wait_until="commit", timeout=20_000)
            except Exception as hata:  # noqa: BLE001
                print(f"  {i}: gitmedi {str(hata)[:40]}")
                b.close()
                continue
            s.wait_for_timeout(5_000)
            duvar = "/sorry/" in s.url
            try:
                h3 = s.eval_on_selector_all("#rso a h3", "e => e.length")
            except Exception:  # noqa: BLE001
                h3 = -1
            gecti = (not duvar) and h3 > 0
            gecen += 1 if gecti else 0
            print(f"  {i}: duvar={duvar} h3={h3} gecti={gecti}")
            b.close()
    finally:
        shutil.rmtree(profil, ignore_errors=True)
print(f"SONUC ek='{ek}' gecen={gecen}/{adet}")
