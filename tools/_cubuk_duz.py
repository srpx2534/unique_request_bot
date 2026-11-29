"""Adrese adres cubugu isaretlerini ekler; baska yere dokunmaz."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
METIN = YOL.read_text(encoding="utf-8")
SATIRLAR = METIN.split("\n")

print("=== 815-826")
for i in range(814, 826):
    print(f"{i + 1:4} |{SATIRLAR[i]}")

ESKI = '        adres = f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"'
YENI = ('        # Adres cubugu isaretleri: gercek Chrome aramayi boyle kuruyor.\n'
        '        # `oq` yazilan sorgu, `sourceid`/`source=chrome.ob` cubuk kaynagi.\n'
        '        adres = (f"{ARAMA_URL}?q={quote(sorgu)}&oq={quote(sorgu)}"\n'
        '                 f"&hl=tr&gl=tr&ie=UTF-8&sourceid=chrome&source=chrome.ob")')

bulunan = METIN.count(ESKI)
assert bulunan == 1, f"beklenen 1, bulunan {bulunan}"
METIN = METIN.replace(ESKI, YENI)

YOL.write_text(METIN, encoding="utf-8", newline="\n")
print("ok: adres cubugu isaretleri eklendi")
