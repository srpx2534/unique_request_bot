"""Son hit'lerin nerede oldugunu okur; sadece SELECT."""

from __future__ import annotations

import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from worker import havuz  # noqa: E402


def yaz(imlec, baslik: str, sorgu: str, parametre: tuple = ()) -> None:
    """Sorguyu kosar ve kolon adlariyla birlikte yazar."""
    print("==", baslik)
    imlec.execute(sorgu, parametre)
    kolonlar = [k[0] for k in imlec.description]
    satirlar = imlec.fetchall()
    print("kolonlar:", kolonlar)
    for satir in satirlar:
        print(dict(zip(kolonlar, satir)))


def main() -> None:
    """Tanilama sorgularini kosar."""
    bag = havuz._baglan()
    try:
        with bag.cursor() as imlec:
            imlec.execute("SHOW COLUMNS FROM hit")
            print("hit kolonlari:", [k[0] for k in imlec.fetchall()])
            yaz(imlec, "son hit'ler", "SELECT * FROM hit ORDER BY id DESC LIMIT 8")
            yaz(imlec, "kelime 322", "SELECT * FROM keyword WHERE id = 322")
            yaz(
                imlec,
                "site",
                "SELECT s.* FROM site s JOIN keyword k ON k.site_id = s.id WHERE k.id = 322",
            )
            yaz(
                imlec,
                "son burst'ler",
                "SELECT * FROM burst ORDER BY id DESC LIMIT 5",
            )
            yaz(imlec, "ayar anahtarlari", "SELECT anahtar, LEFT(deger, 12) FROM ayar")
    finally:
        bag.close()


if __name__ == "__main__":
    main()
