"""_ara kendi adresini kurmasin; cagiranin adresini kullansin."""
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
    '''def _ara(sayfa, sorgu: str):''',
    '''def _ara(sayfa, sorgu: str, adres: str | None = None):''',
    "ara imzasi",
)

degistir(
    '''    if YOL == "adres":
        _iz("ara: adresle")
        # `commit` + 20 sn: liste zaten `_sonuc_bekle` ile ayrica bekleniyor.
        # `domcontentloaded` olu IP'de 2x45 saniye yiyordu.
        adres = f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"''',
    '''    if YOL == "adres":
        _iz("ara: adresle")
        # Adres cagirandan gelir: `gs_lcrp`/`uule` orada ekleniyor ve kohortu
        # belirleyen sey o. Burada yeniden kurulunca 1. sayfa onlarsiz gidiyordu.
        # `commit` + 20 sn: liste zaten `_sonuc_bekle` ile ayrica bekleniyor.
        # `domcontentloaded` olu IP'de 2x45 saniye yiyordu.
        adres = adres or f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"''',
    "ara adresi",
)

degistir(
    '''            _iz(f"sayfa 1: {YOL}")
            yanit = _ara(sayfa, sorgu)''',
    '''            _iz(f"sayfa 1: {YOL}")
            yanit = _ara(sayfa, sorgu, adres)''',
    "ara cagrisi",
)

degistir(
    '''            yanit = _ara(sayfa, sorgu) if sira == 0 else _git(sayfa, adres)''',
    '''            yanit = _ara(sayfa, sorgu, adres) if sira == 0 else _git(sayfa, adres)''',
    "onay sonrasi arama",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
