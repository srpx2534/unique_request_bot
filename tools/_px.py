"""Proxy dizesi sondasi: saglayici satirlarini ve dize varyantlarini dener."""

from __future__ import annotations

import pathlib
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from curl_cffi import requests as creq  # noqa: E402

from worker import havuz  # noqa: E402


def maskele(deger: str | None) -> str:
    """Sifreyi uzunluk ve uc karakterle gosterir."""
    if not deger:
        return "YOK"
    return f"len={len(deger)} {deger[:3]}...{deger[-2:]}"


def main() -> None:
    """Tabloyu basar, sonra dize varyantlarini dener."""
    bag = havuz._baglan()
    try:
        with bag.cursor() as imlec:
            imlec.execute(
                "SELECT id, name, gateway, kullanici, sifre, kind, state FROM provider ORDER BY id"
            )
            satirlar = imlec.fetchall()
    finally:
        bag.close()

    print(f"{len(satirlar)} saglayici satiri")
    for satir in satirlar:
        kimlik, ad, gateway, kullanici, sifre, tur, durum = satir
        print(
            f"id={kimlik} ad={ad!r} tur={tur} durum={durum} gateway={gateway!r}"
            f" kullanici={kullanici!r} sifre={maskele(sifre)}"
        )

    for satir in satirlar:
        kimlik, ad, gateway, kullanici, sifre, tur, durum = satir
        if not gateway or not kullanici:
            continue
        print(f"--- id={kimlik} deneniyor")
        for etiket, ayirici in (("ham", ";"), ("kodlanmis", "%3B")):
            ad2 = kullanici
            if "__cr." not in ad2:
                ad2 += "__cr.tr"
            ad2 += ayirici + "sessid.deneme1234"
            k = urllib.parse.quote(ad2, safe=";._-")
            s = urllib.parse.quote(sifre or "", safe="")
            dize = f"http://{k}:{s}@{gateway}"
            print(f"  {etiket}: {dize[:120]}")
            try:
                r = creq.get(
                    "https://api.ipify.org?format=json", proxy=dize, timeout=20
                )
                print(f"  {etiket}: {r.status_code} {r.text[:80]}")
            except Exception as hata:  # noqa: BLE001
                print(f"  {etiket}: {hata.__class__.__name__} {str(hata)[:200]}")


if __name__ == "__main__":
    main()
