"""Duvar tespiti: 200 + JS yonlendirmesi de duvar sayilir."""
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
    '''def _sca(adres: str) -> str:''',
    '''def _duvar_mi(sayfa, yanit) -> bool:
    """Google duvari mi.

    Duvar artik 429 yerine 200 + JS yonlendirmesiyle geliyor: `goto` commit
    ettigi anda adres hala `/search` oluyor ve kontrol duvari kacirip 15 saniye
    bos liste bekliyordu. Durum kodu, kisa bekleme sonrasi adres ve govde metni
    birlikte bakilir.

    Args:
        sayfa: Acik sayfa.
        yanit: Goto yaniti; olmayabilir.

    Returns:
        Duvar ise True.
    """
    if (getattr(yanit, "status", 0) or 0) in (429, 503):
        return True
    if "/sorry/" in (sayfa.url or ""):
        return True
    _bekle(sayfa, 1_500)
    if "/sorry/" in (sayfa.url or ""):
        return True
    try:
        metin = sayfa.inner_text("body")[:2_000].lower()
    except Exception:  # noqa: BLE001
        return False
    return ("sıra dışı" in metin or "unusual traffic" in metin
            or "captcha-form" in metin)


def _sca(adres: str) -> str:''',
    "duvar yardimcisi",
)

degistir(
    '''        # Duvar kontrolu durum kodundan once gelir; duvar 429/503 ile geliyor.
        deneme = 0
        while "/sorry/" in sayfa.url and deneme < DUVAR_DENEME:
            deneme += 1
            _iz(f"sayfa {sira + 1}: duvar, bekleme {deneme}")
            if not _bekle(sayfa, DUVAR_BEKLEME_MS * deneme):
                break
            yanit = _git(sayfa, adres)
            sonuc["url"] = sayfa.url
        if "/sorry/" in sayfa.url:
            sonuc["result"] = "captcha"''',
    '''        if _duvar_mi(sayfa, yanit):
            sonuc["result"] = "captcha"''',
    "duvar cagrisi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
