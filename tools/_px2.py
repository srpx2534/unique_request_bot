"""Kullanici adi bicim sondasi: hangi bicim baglaniyor, hangi ulkeye cikiyor."""

from __future__ import annotations

import pathlib
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from curl_cffi import requests as creq  # noqa: E402

from worker import havuz, proxy  # noqa: E402

OTURUM = "deneme1234"


def main() -> None:
    """Varyantlari sirayla dener ve cikis IP'sini yazar."""
    bag = havuz._baglan()
    try:
        with bag.cursor() as imlec:
            imlec.execute(
                "SELECT gateway, kullanici, sifre, name FROM provider WHERE id = 72"
            )
            gateway, kullanici, sifre, ad = imlec.fetchone()
    finally:
        bag.close()

    print("bicim_bul:", proxy.bicim_bul(ad))
    varyantlar = [
        ("A mevcut kod", kullanici, "TR", None),
        ("B taban __cr.tr", kullanici + ".tr", "TR", None),
        ("C il hedefli", kullanici, "TR", "erzurum"),
        ("D ulke yok", kullanici, None, None),
    ]
    for etiket, k, ulke, il in varyantlar:
        dize = proxy.dize(gateway, k, sifre, ulke, il, OTURUM, "dataimpulse")
        print(f"--- {etiket}: {dize.replace(sifre, '***')}")
        try:
            r = creq.get("https://api.ipify.org?format=json", proxy=dize, timeout=25)
            ip = r.json().get("ip")
            print(f"    ip={ip}")
            b = creq.get(
                f"http://ip-api.com/json/{ip}?fields=country,city,as,hosting", timeout=20
            ).json()
            print(f"    {b.get('country')}/{b.get('city')} {b.get('as')} host={b.get('hosting')}")
        except Exception as hata:  # noqa: BLE001
            print(f"    HATA {hata.__class__.__name__} {str(hata)[:160]}")


if __name__ == "__main__":
    main()
