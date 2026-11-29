"""Tarayici hattinin bugun gecip gecmedigini olcer; kod degistirmez."""

from __future__ import annotations

import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from worker import tarayici  # noqa: E402

KELIME = "erzurum escort"
DOMAIN = "cassiepotsuzukimorris.tumblr.com"


def main() -> None:
    """Uc kez dener ve sonucu yazar."""
    print("kullanilabilir:", tarayici.kullanilabilir())
    for sira in range(1, 4):
        sonuc = tarayici.serp_oku(KELIME, DOMAIN, azami=1)
        siralar = [(k["position"], k["link"][:60]) for k in sonuc["organik"]]
        hedef = [p for p, l in siralar if DOMAIN in l]
        print(
            f"{sira} result={sonuc['result']} bag={len(sonuc['organik'])}"
            f" hedef={hedef} url={sonuc['url'][:60]} mesaj={sonuc['mesaj'][:60]}"
        )
        for p, l in siralar[:7]:
            print(f"   {p} {l}")


if __name__ == "__main__":
    main()
