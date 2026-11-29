"""tarayici.py icinde launch gecen satirlari cevresiyle yazdirir."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
SATIRLAR = YOL.read_text(encoding="utf-8").split("\n")

for numara, satir in enumerate(SATIRLAR, start=1):
    if "launch" in satir or "def serp_oku" in satir or "def _tara" in satir:
        print(f"--- {numara}")
        for i in range(max(0, numara - 4), min(len(SATIRLAR), numara + 6)):
            print(f"{i + 1:4} |{SATIRLAR[i]}")
print("toplam satir:", len(SATIRLAR))
