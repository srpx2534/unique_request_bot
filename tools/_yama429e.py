"""Duvar kontrolu: sabit bekleme yerine liste kurulmazsa ikinci kontrol."""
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
    '''    if "/sorry/" in (sayfa.url or ""):
        return True
    _bekle(sayfa, 1_500)
    if "/sorry/" in (sayfa.url or ""):
        return True''',
    '''    if "/sorry/" in (sayfa.url or ""):
        return True''',
    "sabit bekleme kalkti",
)

degistir(
    '''        _iz(f"sayfa {sira + 1}: liste bekleniyor")
        hazir = _sonuc_bekle(sayfa)
        if not hazir and sira > 0:''',
    '''        _iz(f"sayfa {sira + 1}: liste bekleniyor")
        hazir = _sonuc_bekle(sayfa, ms=DUVAR_BEKLEME_MS + 6_000)
        if not hazir and _duvar_mi(sayfa, yanit):
            # Duvar 200 ile gelip `/sorry/`ye JS ile gec yonlendiriyor; erken
            # kontrol kaciriyordu. Liste kurulmadiysa duvar ikinci kez aranir.
            sonuc["result"] = "captcha"
            sonuc["mesaj"] = "duvar: /sorry/ (gec)"
            _iz("sayfa: captcha (gec)")
            return sonuc
        if not hazir and sira > 0:''',
    "gecikmeli duvar kontrolu",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
