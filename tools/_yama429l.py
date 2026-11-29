"""Yedek adreslemede sca_esv cipasi korunur."""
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
    '''def _duvar_mi(sayfa, yanit) -> bool:''',
    '''def _sca_li(adres: str, kaynak: str) -> str:
    """Adrese kaynaktaki `sca_esv` cipasini ekler.

    Cipasiz adresle gidince Google bos kabuk donduruyordu; sayfalama
    baglantisi bulunamadiginda yedek yol kiriliyordu.

    Args:
        adres: Gidilecek adres.
        kaynak: Cipanin okunacagi adres (acik sayfa).

    Returns:
        Cipali adres; cipa yoksa adres aynen.
    """
    cipa = _sca(kaynak)
    if cipa == "-" or "sca_esv=" in adres:
        return adres
    return f"{adres}&sca_esv={cipa}"


def _duvar_mi(sayfa, yanit) -> bool:''',
    "sca yardimcisi",
)

degistir(
    '''        adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"''',
    '''        adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"
        if sira:
            # Sonraki sayfalarda cipa onceki adresten tasinir; yoksa bos kabuk.
            adres = _sca_li(adres, sayfa.url)''',
    "cipa tasima",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
