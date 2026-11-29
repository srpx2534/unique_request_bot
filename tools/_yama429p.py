"""start yalniz sayfa 2+ icin; 1. sayfada start=0 kohortu bozuyor."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "tarayici.py"
ham = open(YOL, encoding="utf-8", newline="").read()
crlf = "\r\n" in ham
metin = ham.replace("\r\n", "\n")

eski = '''        adres = f"{ARAMA_URL}?q={quote(sorgu)}&start={basla}&hl=tr&gl=tr"'''
yeni = '''        # `start=0` bile kohortu degistiriyor: 1. sayfada hic yazilmaz.
        adres = f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"
        if sira:
            adres += f"&start={basla}"'''
adet = metin.count(eski)
if adet != 1:
    raise SystemExit(f"DURDU: {adet} eslesme")
yeni_metin = metin.replace(eski, yeni)
open(YOL, "w", encoding="utf-8", newline="").write(
    yeni_metin.replace("\n", "\r\n") if crlf else yeni_metin)
print("ok: start kaldirildi")
