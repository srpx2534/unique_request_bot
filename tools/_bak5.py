"""Anahtar sabitlerin tum gecislerini satir numarasiyla yazdirir."""

from __future__ import annotations

import pathlib

ANAHTARLAR = ("GS_LCRP", "BASLIK_SETI", "ISINMA", "YOL =", "KANAL", "PAYLASIMLI", "GUVEN")
SATIRLAR = pathlib.Path("worker/tarayici.py").read_text(encoding="utf-8").split("\n")

for numara, satir in enumerate(SATIRLAR, start=1):
    if any(a in satir for a in ANAHTARLAR):
        print(f"{numara:4} |{satir}")
