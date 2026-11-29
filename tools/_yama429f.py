"""HeadlessChrome UA'si: markali Chrome kanali, yoksa chromium + normal UA."""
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
    '''# Bos UA: tarayici kendi surumunu yazsin, client hint ile celismesin.
MASUSTU_UA = ""''',
    '''# Markali Chrome kanali kullanilirsa UA ezilmez: tarayici kendi UA'sini ve
# tutarli client hint'lerini yazar. Chromium build'ine dusulurse UA ezilir,
# cunku headless UA'sinda "HeadlessChrome" yaziyor ve Google bunu goruyor.
MASUSTU_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36")''',
    "masustu ua",
)

degistir(
    '''        basliklar["sec-ch-ua"] = (
            f\'"Chromium";v="{surum}", "Not_A Brand";v="24", "Google Chrome";v="{surum}"\')''',
    '''        basliklar["sec-ch-ua"] = (
            f\'"Chromium";v="{surum}", "Google Chrome";v="{surum}", "Not/A)Brand";v="8"\')''',
    "sec-ch-ua markasi",
)

degistir(
    '''GUVEN = (os.environ.get("TARAYICI_GUVEN") or ("1" if PAYLASIMLI else "0")).strip() == "1"''',
    '''GUVEN = (os.environ.get("TARAYICI_GUVEN") or ("1" if PAYLASIMLI else "0")).strip() == "1"
# Kanal: markali Chrome. Kurulu degilse ilk denemede chromium'a dusulur.
KANAL = "chrome"''',
    "kanal sabiti",
)

degistir(
    '''    if guven_var is None:
        guven_var = guven.taze_mi()
    ayar = {
        "headless": headless, "channel": "chromium", "proxy": proxy_ayar,
        "locale": "tr-TR", "timezone_id": "Europe/Istanbul", "viewport": olcek,
        "args": list(ARGUMANLAR), "extra_http_headers": _basliklar(ua, mobil),
        "ignore_default_args": ["--enable-automation"],
    }
    if ua:
        ayar["user_agent"] = ua
    baglam = p.chromium.launch_persistent_context(profil or str(PROFIL), **ayar)''',
    '''    global KANAL
    if guven_var is None:
        guven_var = guven.taze_mi()
    ayar = {
        "headless": headless, "proxy": proxy_ayar,
        "locale": "tr-TR", "timezone_id": "Europe/Istanbul", "viewport": olcek,
        "args": list(ARGUMANLAR), "extra_http_headers": _basliklar(ua, mobil),
        "ignore_default_args": ["--enable-automation"],
    }
    if ua:
        ayar["user_agent"] = ua
    try:
        baglam = p.chromium.launch_persistent_context(
            profil or str(PROFIL), channel=KANAL, **ayar)
    except Exception:
        # Chrome kurulu degil: chromium build'ine dusulur, UA ezilir.
        if KANAL != "chromium":
            KANAL = "chromium"
        ayar["user_agent"] = MASUSTU_UA if not mobil else MOBIL_UA
        baglam = p.chromium.launch_persistent_context(
            profil or str(PROFIL), channel=KANAL, **ayar)''',
    "kanal secimi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
