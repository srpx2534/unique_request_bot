"""Baslik enjeksiyonu: h2 uzerinde duvari tetikliyor, varsayilan kapali."""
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
    '''# Kanal: markali Chrome. Kurulu degilse ilk denemede chromium'a dusulur.
KANAL = "chrome"''',
    '''# Kanal: markali Chrome. Kurulu degilse ilk denemede chromium'a dusulur.
KANAL = "chrome"
# `extra_http_headers` h2 uzerinde duvari tetikliyor (olculdu: mevcut duvar,
# basliksiz 10 sonuc). Varsayilan kapali; `TARAYICI_BASLIK=1` ile acilir.
BASLIK_SETI = os.environ.get("TARAYICI_BASLIK") or "0"''',
    "baslik anahtari",
)

degistir(
    '''    basliklar = {
        "accept": ACCEPT,''',
    '''    if BASLIK_SETI != "1":
        return {}
    basliklar = {
        "accept": ACCEPT,''',
    "basliksiz varsayilan",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
