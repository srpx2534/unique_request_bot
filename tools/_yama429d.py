"""h2 kilitlenmesi: h2 kapatmak yerine ACCEPT_CH cercevesini kapat."""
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
    '''# Google h2 oturumunda `ACCEPT_CH` cercevesi gonderiyor. Kimlik dogrulamali
# proxide Chrome ana istegi `ERR_ABORTED` ile kesip client hint'lerle yeniden
# baslatiyor, yeniden baslayan istek hic cikmiyor, `goto` zaman asimina ugrayip
# about:blank birakiyor. Cozum h2'yi kapatmak degil, yalniz o cerceveyi
# kapatmak: h2 fingerprint'i (curl_cffi'nin gectigi yol) korunur.
# `TARAYICI_HTTP1=1` tasima katmanini h1.1'e zorlar.
# `--disable-features=IsolateOrigins,site-per-process` kalkti: gercek Chrome'da
# site izolasyonu aciktir.
ARGUMANLAR = (
    "--disable-blink-features=AutomationControlled",
    "--disable-features=AcceptCHFrame",
    "--no-first-run", "--no-zygote", "--disable-gpu", "--hide-scrollbars",
    "--mute-audio", "--force-color-profile=srgb",
)''',
    "accept-ch cercevesi",
)

degistir(
    '''if os.environ.get("TARAYICI_HTTP2") == "1":
    ARGUMANLAR = tuple(a for a in ARGUMANLAR if a != "--disable-http2")''',
    '''if os.environ.get("TARAYICI_HTTP1") == "1":
    ARGUMANLAR += ("--disable-http2",)''',
    "http1 anahtari",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
