"""Fixture: tarayici hedefi bulur; hedef yok senaryolari bunu ezer."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "test_burst.py"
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
    '''    # API "yok" dediginde tarayiciyla dogrulama yapilir; varsayilan olarak
    # tarayici da bulamaz, testler bunu gerektiginde ezer.
    monkeypatch.setattr(burst.tarayici, "serp_oku", lambda *_a, **_k: {
        "result": "not_found", "organik": [], "url": "", "mesaj": ""})''',
    '''    # Hedef once tarayiciyla cozulur; varsayilan olarak hedef bulunur,
    # "hedef yok" senaryolarinda test bunu ezer.
    monkeypatch.setattr(burst.tarayici, "serp_oku", lambda *_a, **_k: {
        "result": "ok", "organik": [{"position": 1, "link": "https://a.com/"}],
        "url": "https://www.google.com/search?q=a", "mesaj": ""})''',
    "fikstur",
)

degistir(
    '''        "profil": None, "kaynak": "api", "mesaj": "", "http_status": 200,
        "elapsed_ms": 1, "bytes": 1})
    sonuc = burst.burst_yap("a", "yok.com", 5)''',
    '''        "profil": None, "kaynak": "api", "mesaj": "", "http_status": 200,
        "elapsed_ms": 1, "bytes": 1})
    monkeypatch.setattr(burst.tarayici, "serp_oku", lambda *_a, **_k: {
        "result": "not_found", "organik": [], "url": "", "mesaj": ""})
    sonuc = burst.burst_yap("a", "yok.com", 5)''',
    "hedef yok senaryosu",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
