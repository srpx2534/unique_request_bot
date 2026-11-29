"""Tarayici varyant olcumu: http2 ve UA etkisi, gövde dökümüyle.

Ayni yerel IP uzerinde uc varyant denenir; hicbiri proxy kullanmaz.
Ilk gövde veri/ altina yazilir ki duvarin ne oldugu okunabilsin.
"""

from __future__ import annotations

import pathlib
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from playwright.sync_api import sync_playwright  # noqa: E402

KELIME = "erzurum escort"
TEKRAR = 3
CHROME_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
VARYANTLAR = [
    ("h1-headless", ["--disable-http2"], None),
    ("h2-headless", [], None),
    ("h2-chrome-ua", [], CHROME_UA),
]


def isaret(govde: str) -> str:
    """Duvari ve captcha'yi gövde isaretlerinden tanir."""
    d = govde.lower()
    bulunan = []
    for anahtar, etiket in (
        ("/sorry/", "sorry"),
        ("captcha", "captcha"),
        ("unusual traffic", "traffic"),
        ("systems have detected", "systems"),
        ("consent.google", "consent"),
        ("enablejs", "enablejs"),
        ("recaptcha", "recaptcha"),
        ("iframe", "iframe"),
    ):
        if anahtar in d:
            bulunan.append(etiket)
    return ",".join(bulunan) or "-"


def dene(pw, etiket: str, args: list[str], ua: str | None, url: str, sira: int) -> None:
    """Tek varyanti kosar, sonucu ve gövde metnini yazar."""
    tarayici = pw.chromium.launch(
        headless=True, args=args + ["--disable-blink-features=AutomationControlled"]
    )
    ek = {"user_agent": ua} if ua else {}
    baglam = tarayici.new_context(
        locale="tr-TR", viewport={"width": 1366, "height": 900}, **ek
    )
    sayfa = baglam.new_page()
    try:
        yanit = sayfa.goto(url, wait_until="domcontentloaded", timeout=40000)
        durum = yanit.status if yanit else 0
        govde = sayfa.content()
        try:
            metin = sayfa.inner_text("body")[:200].replace("\n", " ")
        except Exception:  # noqa: BLE001
            metin = "metin yok"
        sonuc = govde.count("/url?q=") + govde.count("<cite")
        print(
            f"{etiket:14} {sira} {durum} {len(govde.encode('utf-8'))}B"
            f" r={sonuc} {isaret(govde)} | {metin}"
        )
        if sira == 1:
            yol = KOK / "veri" / f"_pw_{etiket}.html"
            yol.parent.mkdir(exist_ok=True)
            yol.write_text(govde, encoding="utf-8")
    except Exception as hata:  # noqa: BLE001
        print(f"{etiket:14} {sira} HATA {hata.__class__.__name__} {str(hata)[:120]}")
    finally:
        baglam.close()
        tarayici.close()


def main() -> None:
    """Varyantlari sirayla kosar."""
    url = (
        "https://www.google.com/search?q="
        + urllib.parse.quote_plus(KELIME)
        + "&hl=tr&gl=tr&num=10"
    )
    with sync_playwright() as pw:
        for etiket, args, ua in VARYANTLAR:
            for sira in range(1, TEKRAR + 1):
                dene(pw, etiket, args, ua, url, sira)


if __name__ == "__main__":
    main()
