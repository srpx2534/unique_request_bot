"""TARAYICI_HAM=1 iken ham cite/href dokulur."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "tarayici.py"
ham = open(YOL, encoding="utf-8", newline="").read()
crlf = "\r\n" in ham
metin = ham.replace("\r\n", "\n")


def degistir(eski, yeni, ad):
    global metin
    adet = metin.count(eski)
    if adet != 1:
        raise SystemExit(f"DURDU: {ad} -> {adet} eslesme (1 olmali)")
    metin = metin.replace(eski, yeni)
    print(f"ok: {ad}")


degistir(
    '''ISINMA = os.environ.get("TARAYICI_ISINMA") or "0"''',
    '''ISINMA = os.environ.get("TARAYICI_ISINMA") or "0"
# Eslesme ayiklamasi icin ham cite/href dokumu; `TARAYICI_HAM=1` ile acilir.
HAM = os.environ.get("TARAYICI_HAM") == "1"''',
    "ham anahtari",
)

degistir(
    '''        _iz(f"sayfa {sira + 1}: ham {len(adresler)}")''',
    '''        _iz(f"sayfa {sira + 1}: ham {len(adresler)}")
        if HAM:
            for kayit in adresler:
                _iz(f"  ham cite={str(kayit.get('cite'))[:45]!r} "
                    f"href={str(kayit.get('href'))[:70]!r}")''',
    "ham dokum",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
