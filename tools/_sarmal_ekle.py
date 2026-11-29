"""Kayit sozlugune sarmal alanini ekler; baska alana dokunmaz."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
METIN = YOL.read_text(encoding="utf-8")

ESKI = '''        kayitlar.append({
            "position": len(kayitlar) + 1,
            "baslik": baslik,
            "link": adres if "://" in adres else f"https://{adres}",
        })'''
YENI = '''        kayitlar.append({
            "position": len(kayitlar) + 1,
            "baslik": baslik,
            "link": adres if "://" in adres else f"https://{adres}",
            # Tiklama bu sarmala gider: Google CTR'yi bu adreste sayar.
            "sarmal": ham if "/goto?" in ham else "",
        })'''

bulunan = METIN.count(ESKI)
assert bulunan == 1, f"beklenen 1, bulunan {bulunan}"
YOL.write_text(METIN.replace(ESKI, YENI), encoding="utf-8", newline="\n")
print("ok: sarmal kayda eklendi")
