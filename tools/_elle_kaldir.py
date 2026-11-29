"""elle yolunu kaldirir, google sites ayrimini ekler (gecici)."""
import re
from pathlib import Path

YOL = Path("worker/tarayici.py")
metin = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")

metin = re.sub(r"\n *elle: bool = False,(?=\n)", "", metin, count=1)
metin = re.sub(r"\n *elle: Duvar cikarsa[^\n]*", "", metin, count=1)
metin = re.sub(r'\n        if "/sorry/" in sayfa\.url and elle:.*?sonuc\["url"\] = sayfa\.url\n',
               "\n", metin, count=1, flags=re.S)

ifade = 'if sonuc["result"] == "captcha" and deneme == IP_DENEME:'
ilk = metin.index(ifade)
ikinci = metin.index(ifade, ilk + 10)
bas = metin.rindex("\n", 0, ilk)
while True:
    onceki = metin.rindex("\n", 0, bas)
    if metin[onceki + 1:bas].strip().startswith("#"):
        bas = onceki
    else:
        break
kuyruk = metin[ikinci:].replace(ifade, 'if sonuc["result"] == "captcha":', 1)
metin = metin[:bas] + "\n" + kuyruk

yardimci = '''
def _anahtar(adres: str) -> str:
    """Benzersizlik anahtari.

    Google Sites sonuclari ayni kok alani (`google.com`) tasiyor; hepsi tek
    satira dusmesin diye yol da anahtara katilir. Diger adreslerde kok yeter.

    Args:
        adres: Sonuc adresi.

    Returns:
        Karsilastirma anahtari.
    """
    k = kok(adres)
    if k != "google.com":
        return k
    try:
        parca = urlparse(adres if "://" in adres else f"https://{adres}")
    except ValueError:
        return k
    return f"google.com{parca.path.rstrip('/')}"

'''
metin = metin.replace("\n\ndef _temizle(", yardimci + "\ndef _temizle(", 1)
metin = re.sub(r"        k = kok\(adres\)\n        if not k or k in gorulen:\n            continue\n        gorulen\.add\(k\)",
               "        anahtar = _anahtar(adres)\n        if not anahtar or anahtar in gorulen:\n            continue\n        gorulen.add(anahtar)", metin, count=1)

YOL.write_text(metin, encoding="utf-8", newline="\n")

TY = Path("tools/serp_karsilastir.py")
t = TY.read_text(encoding="utf-8").replace("\r\n", "\n").replace('"erzurum escort"', '"<kelime>"')
TY.write_text(t, encoding="utf-8", newline="\n")

print("elle kalan:", metin.count("elle"))
print("anahtar:", metin.count("_anahtar("))
print("gorunur pencere:", metin.count("gorunur pencere"))