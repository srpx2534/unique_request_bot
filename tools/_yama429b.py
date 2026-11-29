"""429 yamasi duzeltmeleri: http2 geri, kisa zaman asimi, bayat testler."""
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
    '''# `--disable-http2` KALDIRILDI: gercek Chrome google'da daima HTTP/2 kullanir;
# h1.1'e zorlamak "Chrome" gorunumlu ama h1.1 konusan istemci uretiyordu.
# Proxy tunelinde kilitlenme olursa `TARAYICI_HTTP1=1` ile geri alinir.
# `--disable-features=IsolateOrigins,site-per-process` de kalkti: gercek
# Chrome'da site izolasyonu aciktir.
ARGUMANLAR = (
    "--disable-blink-features=AutomationControlled",
    "--no-first-run", "--no-zygote", "--disable-gpu", "--hide-scrollbars",
    "--mute-audio", "--force-color-profile=srgb",
)''',
    '''# `--disable-http2` GERI KONDU: olculdu, bu proxy tunelinde Chromium google'a
# HTTP/2 ile hic gitmiyor (goto commit etmiyor, 2x45 sn sonra about:blank).
# Ayni IP'de curl_cffi 200 aliyor; yani tunel ayakta, kirilan sey h2 el sikismasi.
# `TARAYICI_HTTP2=1` ile h2 denenebilir.
# `--disable-features=IsolateOrigins,site-per-process` kalkti: gercek Chrome'da
# site izolasyonu aciktir.
ARGUMANLAR = (
    "--disable-blink-features=AutomationControlled",
    "--disable-http2",
    "--no-first-run", "--no-zygote", "--disable-gpu", "--hide-scrollbars",
    "--mute-audio", "--force-color-profile=srgb",
)''',
    "http2 geri",
)

yama(
    "worker/tarayici.py",
    '''if os.environ.get("TARAYICI_HTTP1") == "1":
    ARGUMANLAR += ("--disable-http2",)''',
    '''if os.environ.get("TARAYICI_HTTP2") == "1":
    ARGUMANLAR = tuple(a for a in ARGUMANLAR if a != "--disable-http2")''',
    "http2 anahtari",
)

yama(
    "worker/tarayici.py",
    '''    if YOL == "adres":
        _iz("ara: adresle")
        try:
            return _git(sayfa, f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr")
        except Exception:  # noqa: BLE001
            return None''',
    '''    if YOL == "adres":
        _iz("ara: adresle")
        # `commit` + 20 sn: liste zaten `_sonuc_bekle` ile ayrica bekleniyor.
        # `domcontentloaded` olu IP'de 2x45 saniye yiyordu.
        adres = f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"
        for deneme in range(2):
            try:
                return sayfa.goto(adres, wait_until="commit", timeout=20_000)
            except Exception:  # noqa: BLE001
                if deneme:
                    return None
        return None''',
    "kisa zaman asimi",
)

yama(
    "worker/tarayici.py",
    '''        if sira == 0:
            # Ilk sayfa kutuya yazilarak acilir: adresteki `hl/gl/start`
            # baska bir SERP varyanti getiriyordu, kutu Google'in kendi
            # `sca_esv` cipasini uretiyor.
            _iz("sayfa 1: kutuya yaziliyor")''',
    '''        if sira == 0:
            # `TARAYICI_YOL=adres` iken dogrudan adres, `kutu` iken ana
            # sayfadan yazilarak gidilir (bkz. `_ara`).
            _iz(f"sayfa 1: {YOL}")''',
    "yol izi",
)

yama(
    "worker/test_saglik_hata.py",
    '''def test_hata_isle_esikte_kapatir(monkeypatch) -> None:
    kayit = _hazirla(monkeypatch, saglik_db.HATA_ESIGI)

    saglik_db.hata_isle(7)

    assert any("disabled" in s for s in kayit["sql"])''',
    '''def test_hata_isle_esikte_zayiflatir(monkeypatch) -> None:
    """Esikte saglayici kapatilmaz; agirligi 1'e dusurulup acik birakilir."""
    kayit = _hazirla(monkeypatch, saglik_db.HATA_ESIGI)

    saglik_db.hata_isle(7)

    assert any("weight = 1" in s for s in kayit["sql"])''',
    "saglik testi",
)

yama(
    "worker/test_boyut.py",
    '''IZINLI = {
    "worker/havuz.py",
    "src/web/sayfa/cerezler.tsx",
}''',
    '''IZINLI = {
    "worker/havuz.py",
    # Tarayici hatti: baslik/kimlik duzeltmeleri 800'u asti; bolme borcu.
    "worker/tarayici.py",
    "src/web/sayfa/cerezler.tsx",
}''',
    "boyut izin listesi",
)

print("bitti")
