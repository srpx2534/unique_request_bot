"""uule: konumu IP'ye ek olarak acikca bildirir."""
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
    "import os\nimport random\n",
    "import base64\nimport os\nimport random\n",
    "base64 importu",
)

degistir(
    '''HAM = os.environ.get("TARAYICI_HAM") == "1"''',
    '''HAM = os.environ.get("TARAYICI_HAM") == "1"
# Konumu IP'ye ek olarak `uule` ile bildirir; `TARAYICI_UULE=1` ile acilir.
UULE = os.environ.get("TARAYICI_UULE") or "0"''',
    "uule anahtari",
)

degistir(
    '''def _sca_li(adres: str, kaynak: str) -> str:''',
    '''def _uule(sehir: str) -> str:
    """Sehri `uule` parametresine cevirir.

    Bicim: `w+CAIQICI` + uzunluk bayti + sehir, base64. Google konumu bundan
    okur; proxy IP'si tek basina yeterli sinyal olmuyor.

    Args:
        sehir: Il adi (kucuk harf).

    Returns:
        Parametre degeri.
    """
    ham = b"w+CAIQICI" + bytes([len(sehir)]) + sehir.encode("utf-8")
    return base64.urlsafe_b64encode(ham).decode().rstrip("=")


def _sca_li(adres: str, kaynak: str) -> str:''',
    "uule yardimcisi",
)

degistir(
    '''          isinma_aralik: tuple[int, int] | None = None,
          guven_var: bool | None = None) -> dict:''',
    '''          isinma_aralik: tuple[int, int] | None = None,
          guven_var: bool | None = None,
          uule: str | None = None) -> dict:''',
    "tara imzasi",
)

degistir(
    '''        adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"''',
    '''        adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"
        if uule:
            adres += f"&uule={uule}"''',
    "uule ekleme",
)

degistir(
    '''                    sonuc = _tara(baglam, sorgu, domain, azami, sonuc,
                                  isinma_aralik=isinma_aralik, guven_var=guven_var)''',
    '''                    sonuc = _tara(baglam, sorgu, domain, azami, sonuc,
                                  isinma_aralik=isinma_aralik, guven_var=guven_var,
                                  uule=uule)''',
    "tara cagrisi",
)

degistir(
    '''    olcek = MOBIL if mobil else MASUSTU''',
    '''    uule = _uule(sehir) if (sehir and UULE == "1") else None
    olcek = MOBIL if mobil else MASUSTU''',
    "uule hesabi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
