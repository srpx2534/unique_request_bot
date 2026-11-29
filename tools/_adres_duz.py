"""Arama adresini tek kurucuya toplar; gs_lcrp parametresini geri getirir."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
METIN = YOL.read_text(encoding="utf-8")
SATIRLAR = METIN.split("\n")

print("=== adres kuran satirlar")
for numara, satir in enumerate(SATIRLAR, start=1):
    if "adres = " in satir or "adres or " in satir:
        print(f"{numara:4} |{satir}")

KURUCU = '''
# Istemci baglami: gercek Chrome'un adres cubugundan gelen arama isareti.
# Bu parametre olmadan Google otomatik kohortu donduruyor ve duvara dusuruyor;
# 3/3 duvarsiz, hedef listede. Blob degisirse TARAYICI_GSL ile ezilir.
GS_LCRP = os.environ.get(
    "TARAYICI_GSL", "EgZjaHJvbWUyBggAEEUYOdIBCDMzODlqMGo3qAIAsAIA")


def _adres(sorgu: str, start: int = 0, uule: str | None = None) -> str:
    """Arama adresini tek yerden kurar.

    Iki ayri adres kurucu vardi; biri parametreleri kaybedince hat duvara
    dusuyordu. `gs_lcrp` istemci baglamidir, `sourceid`/`source=chrome.ob`
    aramanin adres cubugundan geldigini bildirir, `oq` yazilan sorguyu tasir.

    Args:
        sorgu: Aranacak kelime.
        start: Ilk sonuc sirasi; 1. sayfada 0'dir ve yazilmaz.
        uule: Konum parametresi; yoksa yazilmaz.

    Returns:
        Tam arama adresi.
    """
    parcalar = [f"q={quote(sorgu)}", f"oq={quote(sorgu)}"]
    if start:
        parcalar.append(f"start={start}")
    if uule:
        parcalar.append("uule=" + quote(uule))
    parcalar.extend([
        "hl=tr", "gl=tr", "ie=UTF-8", "sourceid=chrome", "source=chrome.ob",
        "gs_lcrp=" + GS_LCRP,
    ])
    return f"{ARAMA_URL}?" + "&".join(parcalar)

'''


def kes(eski: str, yeni: str) -> None:
    """Metni degistirir; birebir tek eslesme yoksa dosyaya yazmaz."""
    global METIN
    bulunan = METIN.count(eski)
    assert bulunan == 1, f"beklenen 1, bulunan {bulunan}: {eski[:70]!r}"
    METIN = METIN.replace(eski, yeni)


kes('ARAMA_URL = "https://www.google.com/search"\n',
    'ARAMA_URL = "https://www.google.com/search"\n' + KURUCU)

kes('        adres = adres or f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"',
    '        adres = adres or _adres(sorgu)')

kes('                adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"',
    '                adres = _adres(sorgu, basla)')

YOL.write_text(METIN, encoding="utf-8", newline="\n")
print("ok: tek adres kurucu bagli, gs_lcrp geri geldi")
