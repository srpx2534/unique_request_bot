"""olcum_a: kelimenin azami sayfasi ve _hedef_mi eslesmesi."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "olcum_a.py"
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
    '''        cevap = tarayici.serp_oku(kelime, mobil=mobil)''',
    '''        # Sayfa siniri kelimeden gelir; ayarsiz kelimede varsayilan 3.
        cevap = tarayici.serp_oku(kelime, mobil=mobil, azami=havuz.kelime_azami(kelime))''',
    "sayfa siniri",
)

degistir(
    '''                aranan = anahtar(domain)
                for kayit in cevap["organik"]:
                    if anahtar(str(kayit.get("link") or "")) == aranan:''',
    '''                for kayit in cevap["organik"]:
                    if tarayici._hedef_mi(str(kayit.get("link") or ""), domain):''',
    "hedef eslesmesi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
