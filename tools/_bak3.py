"""780-870 arasini yazdirir; sadece okuma."""

from __future__ import annotations

import pathlib

SATIRLAR = pathlib.Path("worker/tarayici.py").read_text(encoding="utf-8").split("\n")
for i in range(779, 870):
    if i < len(SATIRLAR):
        print(f"{i + 1:4} |{SATIRLAR[i]}")
