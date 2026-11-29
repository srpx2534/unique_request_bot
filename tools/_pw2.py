"""Tarayici mod olcumu: headless/headed, UA surum uyumu, kanal.

Gonderilen kimlik basliklari ve JS degerleri de basilir; amac farkin
nereden dogdugunu gormek. Proxy kullanilmaz.
"""

from __future__ import annotations

import pathlib
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from playwright.sync_api import sync_playwright  # noqa: E402

KELIME = "erzurum escort"
TEKRAR = 2


def isaret(govde: str) -> str:
    """Duvari ve captcha'yi gövde isaretlerinden tanir."""
    d = govde.lower()
    bulunan = []
    for anahtar, etiket in (
        ("/sorry/", "sorry"),
        ("captcha", "captcha"),
        ("systems have detected", "systems"),
        ("consent.google", "consent"),
    ):
        if anahtar in d:
            bulunan.append(etiket)
    return ",".join(bulunan) or "-"


def basliklar(sayfa) -> dict:
    """Arama isteginin kimlik basliklarini yakalar."""
    kutu: dict = {}

    def dinle(istek) -> None:
        if "google.com/search" in istek.url and not kutu:
            for anahtar in (
                "user-agent",
                "sec-ch-ua",
                "sec-ch-ua-mobile",
                "sec-ch-ua-platform",
                "accept-language",
                "sec-fetch-mode",
            ):
                kutu[anahtar] = istek.headers.get(anahtar)

    sayfa.on("request", dinle)
    return kutu


def dene(pw, etiket: str, gorunur: bool, kanal: str | None, url: str, sira: int) -> None:
    """Tek varyanti kosar ve kimlik basliklarini yazar."""
    ek = {"channel": kanal} if kanal else {}
    try:
        tarayici = pw.chromium.launch(headless=not gorunur, **ek)
    except Exception as hata:  # noqa: BLE001
        print(f"{etiket:16} {sira} kanal yok: {str(hata)[:70]}")
        return
    surum = tarayici.version
    ua = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        f" (KHTML, like Gecko) Chrome/{surum} Safari/537.36"
    )
    baglam = tarayici.new_context(
        locale="tr-TR", viewport={"width": 1366, "height": 900}, user_agent=ua
    )
    sayfa = baglam.new_page()
    kutu = basliklar(sayfa)
    try:
        yanit = sayfa.goto(url, wait_until="domcontentloaded", timeout=40000)
        govde = sayfa.content()
        durum = yanit.status if yanit else 0
        js = sayfa.evaluate(
            "() => [navigator.webdriver, navigator.userAgentData"
            " ? navigator.userAgentData.brands.map(b => b.brand + b.version).join('|')"
            " : 'yok']"
        )
        print(
            f"{etiket:16} {sira} {durum} {len(govde.encode('utf-8'))}B {isaret(govde)}"
            f" | webdriver={js[0]} marka={js[1]}"
        )
        print(f"    ua={kutu.get('user-agent')}")
        print(
            f"    ch={kutu.get('sec-ch-ua')} mobil={kutu.get('sec-ch-ua-mobile')}"
            f" platform={kutu.get('sec-ch-ua-platform')} dil={kutu.get('accept-language')}"
        )
    except Exception as hata:  # noqa: BLE001
        print(f"{etiket:16} {sira} HATA {hata.__class__.__name__} {str(hata)[:110]}")
    finally:
        baglam.close()
        tarayici.close()


def main() -> None:
    """Varyantlari kosar."""
    url = (
        "https://www.google.com/search?q="
        + urllib.parse.quote_plus(KELIME)
        + "&hl=tr&gl=tr&num=10"
    )
    with sync_playwright() as pw:
        for sira in range(1, TEKRAR + 1):
            dene(pw, "chromium-headless", False, None, url, sira)
            dene(pw, "chromium-headed", True, None, url, sira)
            dene(pw, "chrome-headless", False, "chrome", url, sira)
            dene(pw, "chrome-headed", True, "chrome", url, sira)


if __name__ == "__main__":
    main()
