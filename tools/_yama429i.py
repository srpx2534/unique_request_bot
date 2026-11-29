"""Isinma varsayilan kapali, duvar isaretleri genis, deneme sayisi yuksek."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def yama(dosya, eski, yeni, ad):
    yol = KOK / dosya
    ham = open(yol, encoding="utf-8", newline="").read()
    crlf = "\r\n" in ham
    metin = ham.replace("\r\n", "\n")
    adet = metin.count(eski)
    if adet != 1:
        raise SystemExit(f"DURDU: {ad} -> {adet} eslesme (1 olmali)")
    metin = metin.replace(eski, yeni)
    cikti = metin.replace("\n", "\r\n") if crlf else metin
    open(yol, "w", encoding="utf-8", newline="").write(cikti)
    print(f"ok: {ad}")


yama(
    "worker/tarayici.py",
    '''IP_DENEME = 4  # duvar IP basina olasiliksal (~1/3 gecer): hizli IP degistirilir''',
    '''IP_DENEME = 8  # duvar IP basina olasiliksal (~%40 gecer): hizli IP degistirilir''',
    "deneme sayisi",
)

yama(
    "worker/tarayici.py",
    '''BASLIK_SETI = os.environ.get("TARAYICI_BASLIK") or "0"''',
    '''BASLIK_SETI = os.environ.get("TARAYICI_BASLIK") or "0"
# Isinma: varsayilan KAPALI. Olculdu, ayni IP'de aramadan once Google'a
# trafik atmak IP'yi yoruyor (isinmali 1/8, isinmasiz 3/4) ve deneme basina
# 30-45 saniye harciyor. `TARAYICI_ISINMA=1` ile acilir.
ISINMA = os.environ.get("TARAYICI_ISINMA") or "0"''',
    "isinma anahtari",
)

yama(
    "worker/tarayici.py",
    '''    if guven_var:
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi: guven cerezi var")
    else:''',
    '''    if guven_var or ISINMA != "1":
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi" + (": guven cerezi" if guven_var else ": kapali"))
    else:''',
    "isinma kosulu",
)

yama(
    "worker/tarayici.py",
    '''    return ("sıra dışı" in metin or "unusual traffic" in metin
            or "captcha-form" in metin)''',
    '''    return ("sıra dışı" in metin or "unusual traffic" in metin
            or "captcha-form" in metin or "automated queries" in metin
            or "our systems have detected" in metin
            or "robot olmadığınızı" in metin or "robot olmadigini" in metin)''',
    "duvar isaretleri",
)

yama(
    "worker/tarayici.py",
    '''        if _duvar_mi(sayfa, yanit):
            sonuc["result"] = "captcha"
            sonuc["mesaj"] = "duvar: /sorry/"''',
    '''        # Cerez onay sayfasi duvar degildir: kabul edilip devam edilir.
        if "consent.google.com" in (sayfa.url or ""):
            _iz("onay sayfasi: kabul ediliyor")
            for onay in ("button:has-text('Tümünü kabul et')",
                         "button:has-text('Accept all')"):
                try:
                    sayfa.click(onay, timeout=2_500)
                    break
                except Exception:  # noqa: BLE001
                    pass
            _bekle(sayfa, 1_500)
            yanit = _ara(sayfa, sorgu) if sira == 0 else _git(sayfa, adres)
        if _duvar_mi(sayfa, yanit):
            sonuc["result"] = "captcha"
            sonuc["mesaj"] = "duvar: /sorry/"''',
    "onay sayfasi",
)

yama(
    "worker/test_tarayici.py",
    '''        # Guven dosyasi gercek olabilir; isinma testleri ondan etkilenmesin.
        monkeypatch.setattr(tarayici.guven, "taze_mi", lambda: False)''',
    '''        # Guven dosyasi gercek olabilir; isinma testleri ondan etkilenmesin.
        # Isinma varsayilan kapali oldugu icin testlerde acilir.
        monkeypatch.setattr(tarayici, "ISINMA", "1")
        monkeypatch.setattr(tarayici.guven, "taze_mi", lambda: False)''',
    "test fiksturu",
)

print("bitti")
