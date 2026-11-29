"""Profil tazeligi ve baslik enjeksiyonu olcumu.

A: taze profil, basliksiz. B: paylasilan profil (bugunku davranis).
C: taze profil + baslik enjeksiyonu. Her deneme yeni IP alir.
"""

from __future__ import annotations

import pathlib
import shutil
import sys
import tempfile
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from playwright.sync_api import sync_playwright  # noqa: E402

from worker import havuz, tarayici  # noqa: E402

KELIME = "erzurum escort"
TEKRAR = 3
PAYLASILAN = KOK / "veri" / "_deneme_profil"


def isaret(govde: str, url: str) -> str:
    """Duvari gövde ve adresten tanir."""
    d = govde.lower()
    bulunan = []
    if "/sorry/" in url:
        bulunan.append("sorry-url")
    for anahtar, etiket in (("captcha", "captcha"), ("systems have detected", "systems")):
        if anahtar in d:
            bulunan.append(etiket)
    return ",".join(bulunan) or "-"


def kos(pw, etiket: str, dizin: pathlib.Path, baslik: bool, url: str, sira: int) -> None:
    """Tek denemeyi kosar."""
    secim = havuz.sec_mod(None, False, None)
    proxy_ayar = tarayici._proxy_sozlugu(secim[1] if secim else None)
    ek = {
        "headless": True, "proxy": proxy_ayar, "locale": "tr-TR",
        "timezone_id": "Europe/Istanbul", "viewport": tarayici.MASUSTU,
        "args": list(tarayici.ARGUMANLAR),
        "ignore_default_args": ["--enable-automation"],
    }
    if baslik:
        ek["extra_http_headers"] = tarayici._basliklar(None, False)
    try:
        baglam = pw.chromium.launch_persistent_context(
            str(dizin), channel="chromium", **ek)
    except Exception as hata:  # noqa: BLE001
        print(f"{etiket:6} {sira} acilamadi {hata.__class__.__name__}")
        return
    try:
        baglam.add_init_script(tarayici.GIZLE_JS)
        baglam.add_cookies(tarayici.ONAY_CEREZLERI)
        sayfa = baglam.new_page()
        yanit = sayfa.goto(url, wait_until="domcontentloaded", timeout=40000)
        govde = sayfa.content()
        bag = sayfa.eval_on_selector_all(
            "#rso a[href]", "e => e.filter(a => a.querySelector('h3')).length")
        print(
            f"{etiket:6} {sira} {yanit.status if yanit else 0} {len(govde)}B"
            f" sonuc={bag} {isaret(govde, sayfa.url)}"
        )
    except Exception as hata:  # noqa: BLE001
        print(f"{etiket:6} {sira} HATA {hata.__class__.__name__}")
    finally:
        baglam.close()


def main() -> None:
    """Varyantlari sirayla kosar."""
    url = (
        "https://www.google.com/search?q="
        + urllib.parse.quote_plus(KELIME)
        + "&hl=tr&gl=tr"
    )
    PAYLASILAN.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        for sira in range(1, TEKRAR + 1):
            taze = pathlib.Path(tempfile.mkdtemp(prefix="tar_"))
            kos(pw, "taze", taze, False, url, sira)
            shutil.rmtree(taze, ignore_errors=True)
            kos(pw, "paylas", PAYLASILAN, False, url, sira)
            taze2 = pathlib.Path(tempfile.mkdtemp(prefix="tar_"))
            kos(pw, "baslik", taze2, True, url, sira)
            shutil.rmtree(taze2, ignore_errors=True)


if __name__ == "__main__":
    main()
