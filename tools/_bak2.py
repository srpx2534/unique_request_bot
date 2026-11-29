"""Baglam acici bolgeyi ve bayrak kullanimini yazdirir."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
METIN = YOL.read_text(encoding="utf-8")
SATIRLAR = METIN.split("\n")

for i in range(380, 560):
    if i < len(SATIRLAR):
        print(f"{i + 1:4} |{SATIRLAR[i]}")

print("=== bayraklar")
for anahtar in ("TARAYICI_BASLIK", "TARAYICI_ISINMA", "TARAYICI_GUVEN", "KANAL", "guven_var"):
    print(anahtar, METIN.count(anahtar))
