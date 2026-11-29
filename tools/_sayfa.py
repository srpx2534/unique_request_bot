import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import sync_playwright

from worker import havuz, tarayici

kelime = sys.argv[1] if len(sys.argv) > 1 else "erzurum escort"
proxy = havuz.sec_mod(None, mobil_acik=False)[1]
print("ip", tarayici._ip_al(proxy))
profil = tempfile.mkdtemp(prefix="upb_", dir="veri")
with sync_playwright() as p:
    b = tarayici._baglam_ac(p, True, tarayici._proxy_sozlugu(proxy),
                            tarayici.MASUSTU, "", False, profil, False)
    s = b.new_page()
    y = s.goto("https://www.google.com/search?q=" + quote(kelime) + "&hl=tr&gl=tr",
               wait_until="commit", timeout=20_000)
    s.wait_for_timeout(6_000)
    print("status", y.status)
    print("url", s.url)
    print("title", repr(s.title()))
    for sec in ("#rso", "#search", "#rso a h3", "h3", "a[href*='consent']",
                "button:has-text('Tumunu kabul')", "button:has-text('Tümünü kabul')",
                "textarea[name=q]", "div[role=dialog]"):
        try:
            print("secici", sec, s.locator(sec).count())
        except Exception as hata:  # noqa: BLE001
            print("secici", sec, "hata", hata)
    Path("veri/_sayfa.html").write_text(s.content(), encoding="utf-8")
    print("metin:", s.inner_text("body")[:400].replace("\n", " | "))
    b.close()
