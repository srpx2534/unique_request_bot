"""429 yamasi: baslik, kimlik ve hiz duzeltmeleri."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
HEDEF = KOK / "worker" / "tarayici.py"
ham = open(HEDEF, encoding="utf-8", newline="").read()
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
    "import os\nimport time\nfrom pathlib import Path\n",
    "import os\nimport random\nimport re\nimport shutil\nimport tempfile\nimport time\nfrom pathlib import Path\n",
    "importlar",
)

degistir(
    '''ARGUMANLAR = (
    "--disable-blink-features=AutomationControlled",
    "--disable-features=IsolateOrigins,site-per-process",
    # HTTP/2 proxy tunelinde kilitleniyor: Data Impulse uzerinden google'da
    # goto hic commit etmiyordu (about:blank), HTTP/1.1'de ayni istek 200
    # donuyor. Arama sonucu ayni; yalniz tasima katmani degisiyor.
    "--disable-http2",
    "--no-first-run", "--no-zygote", "--disable-gpu", "--hide-scrollbars",
    "--mute-audio", "--force-color-profile=srgb",
)''',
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
    "argumanlar",
)

degistir(
    '''# Tarayicinin varsayilan basliklari Google'in duvarini aciyor: ayni proxy IP'sinde
# curl 200 alirken chromium `/sorry/`e dusuyordu. Asagidaki set curl'un gercek
# Chrome basliklariyla birebir ayni; tek tek hicbiri yetmiyor, set birlikte
# duvari kaldiriyor. `sec-fetch-*` gezinme istegine ait degerlerdir.
BASLIKLAR = {
    "accept": ("text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,"
               "image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7"),
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "en-US,en;q=0.9",
    "cache-control": "max-age=0",
    "priority": "u=0, i",
    "sec-fetch-dest": "document",
    "sec-fetch-mode": "navigate",
    "sec-fetch-site": "none",
    "sec-fetch-user": "?1",
}
MOBIL_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
MASUSTU_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36")''',
    '''# Baslik seti artik MINIMAL: Chromium'un kendi urettigi `sec-fetch-*`,
# `accept-encoding`, `priority` ve `sec-ch-ua` basliklarina dokunulmuyor.
# Elle yazilan set bunlari eziyor ve gercek Chrome'un hic uretmedigi bir
# birlesim cikiyordu: `sec-fetch-*` var ama `sec-ch-ua` yok, arama gezinmesine
# `sec-fetch-site: none` yaziliyor, yerel ayar tr-TR iken `accept-language`
# en-US gidiyor. Uc celiski tek basina otomasyon imzasi.
ACCEPT = ("text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,"
          "image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7")


def _basliklar(ua: str, mobil: bool) -> dict:
    """Eksik olan gercek Chrome basliklarini uretir.

    UA ezilmediginde tarayici kendi UA'sini ve client hint'lerini gonderir;
    surum ikisi arasinda kendiliginden tutarli kalir. Mobilde UA ezildigi icin
    hint'ler de ayni surumden uretilir.

    Args:
        ua: Ezilen user-agent; bos ise tarayicinin kendi UA'si kullanilir.
        mobil: Mobil parmak izi mi.

    Returns:
        Eklenecek basliklar.
    """
    basliklar = {
        "accept": ACCEPT,
        "accept-language": "tr-TR,tr;q=0.9,en;q=0.8",
        "cache-control": "max-age=0",
    }
    surum = ""
    if ua:
        es = re.search(r"Chrome/(\\d+)", ua)
        surum = es.group(1) if es else ""
    if surum:
        basliklar["sec-ch-ua"] = (
            f\'"Chromium";v="{surum}", "Not_A Brand";v="24", "Google Chrome";v="{surum}"\')
        basliklar["sec-ch-ua-mobile"] = "?1" if mobil else "?0"
        basliklar["sec-ch-ua-platform"] = \'"Android"\' if mobil else \'"Windows"\'
    return basliklar


# Bos UA: tarayici kendi surumunu yazsin, client hint ile celismesin.
MASUSTU_UA = ""
MOBIL_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")''',
    "basliklar",
)

degistir(
    "IP_DENEME = 4  # duvar IP basina olasiliksal (~1/3 gecer): hizli IP degistirilir\n",
    '''IP_DENEME = 4  # duvar IP basina olasiliksal (~1/3 gecer): hizli IP degistirilir
# --- Deney anahtarlari ---------------------------------------------------
# YOL=adres: arama dogrudan /search adresine gider (calisan curl de bunu
# yapiyordu). YOL=kutu: ana sayfadan kutuya yazilir. Profil varsayilan olarak
# her IP icin gecici; `TARAYICI_PROFIL=paylasimli` eski davranisa dondurur.
YOL = (os.environ.get("TARAYICI_YOL") or "adres").strip().lower()
PAYLASIMLI = (os.environ.get("TARAYICI_PROFIL") or "gecici").strip().lower() == "paylasimli"
GUVEN = (os.environ.get("TARAYICI_GUVEN") or ("1" if PAYLASIMLI else "0")).strip() == "1"
if os.environ.get("TARAYICI_HTTP1") == "1":
    ARGUMANLAR += ("--disable-http2",)
''',
    "deney anahtarlari",
)

degistir(
    '''def _baglam_ac(p, headless: bool, proxy_ayar, olcek, ua):
    """Kalici profille baglam acar.

    Args:
        p: Playwright nesnesi.
        headless: Gizli mi calissin; duvarda gorunur pencereye gecmek icin False.
        proxy_ayar: Proxy sozlugu ya da None.
        olcek: Pencere olcusu.
        ua: User-Agent.

    Returns:
        Baglam.
    """
    baglam = p.chromium.launch_persistent_context(
        str(PROFIL), headless=headless, channel="chromium", proxy=proxy_ayar,
        locale="tr-TR", timezone_id="Europe/Istanbul", viewport=olcek,
        user_agent=ua, args=list(ARGUMANLAR), extra_http_headers=BASLIKLAR,
        ignore_default_args=["--enable-automation"],
    )
    baglam.add_init_script(GIZLE_JS)
    # Kabul gormus Google cerez seti varsa onay cerezleri yerine o yuklenir:
    # arama isitilmis kimlikten cikar ve her IP icin tarayici isitmasi gerekmez.
    if not guven.uygula(baglam) and ONAY_CEREZLERI:
        baglam.add_cookies(ONAY_CEREZLERI)
    return baglam''',
    '''def _baglam_ac(p, headless: bool, proxy_ayar, olcek, ua, mobil: bool = False,
               profil: str | None = None, guven_var: bool | None = None):
    """Baglam acar.

    Profil verilmezse kalici profil kullanilir. Kalici profilde ayni `NID`
    cerez seti saniyeler arayla dort ayri IP'den gidiyordu; Google bunu tek
    oturum sayip 429 veriyor ve `sca_esv` her denemede ayni kaliyordu.

    Args:
        p: Playwright nesnesi.
        headless: Gizli mi calissin.
        proxy_ayar: Proxy sozlugu ya da None.
        olcek: Pencere olcusu.
        ua: User-Agent; bos ise tarayicinin kendi UA'si.
        mobil: Mobil parmak izi mi.
        profil: Profil klasoru; None ise kalici profil.
        guven_var: Kabul gormus cerez seti eklensin mi; None ise dosyaya bakilir.

    Returns:
        Baglam.
    """
    if guven_var is None:
        guven_var = guven.taze_mi()
    ayar = {
        "headless": headless, "channel": "chromium", "proxy": proxy_ayar,
        "locale": "tr-TR", "timezone_id": "Europe/Istanbul", "viewport": olcek,
        "args": list(ARGUMANLAR), "extra_http_headers": _basliklar(ua, mobil),
        "ignore_default_args": ["--enable-automation"],
    }
    if ua:
        ayar["user_agent"] = ua
    baglam = p.chromium.launch_persistent_context(profil or str(PROFIL), **ayar)
    baglam.add_init_script(GIZLE_JS)
    # Kabul gormus set varsa yuklenir; yoksa duragan onay cerezleri.
    if guven_var:
        guven.uygula(baglam)
    elif ONAY_CEREZLERI:
        baglam.add_cookies(ONAY_CEREZLERI)
    return baglam''',
    "baglam ac",
)

degistir(
    '''    """Aramayi kutuya yazarak yapar.

    Adrese `hl/gl/start` yazmak baska bir SERP varyanti getiriyordu; kutuya
    yazinca Google kendi `sca_esv` cipasini uretiyor ve liste yerel aramayla
    ortusuyor.

    Args:
        sayfa: Acik sayfa.
        sorgu: Aranacak kelime.

    Returns:
        Arama gezinmesinin yaniti; yakalanamazsa None.
    """
    # `commit` ile acilir, arama kutusu beklenir: proxy'de domcontentloaded
    # 45 saniyeyi doldurup olcumu dusuruyordu. Bir kez de tekrar denenir.
    ana = f"{ARAMA_URL.rsplit('/', 1)[0]}/?hl=tr"''',
    '''    """Aramayi yapar.

    `TARAYICI_YOL=adres` (varsayilan) dogrudan `/search`e gider: ayni proxy
    IP'sinde curl_cffi 200 alirken tarayici duvara dusuyordu ve calisan curl de
    tam olarak bunu yapiyordu. `kutu` secilirse ana sayfa acilip kutuya tus tus
    yazilir.

    Args:
        sayfa: Acik sayfa.
        sorgu: Aranacak kelime.

    Returns:
        Arama yaniti; yakalanamazsa None.
    """
    if YOL == "adres":
        _iz("ara: adresle")
        try:
            return _git(sayfa, f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr")
        except Exception:  # noqa: BLE001
            return None
    # `commit` ile acilir, arama kutusu beklenir: proxy'de domcontentloaded
    # 45 saniyeyi doldurup olcumu dusuruyordu. Bir kez de tekrar denenir.
    ana = f"{ARAMA_URL.rsplit('/', 1)[0]}/?hl=tr"''',
    "ara yolu",
)

degistir(
    '''        sayfa.fill("textarea[name=q], input[name=q]", sorgu)
        sayfa.keyboard.press("Enter")''',
    '''        # `fill` tek olayla yazar, tus olayi uretmez; gercek kullanici tus tus
        # yazar ve Google arama kutusunda tus olaylarina bakiyor.
        sayfa.click("textarea[name=q], input[name=q]")
        sayfa.keyboard.type(sorgu, delay=random.randint(70, 150))
        _bekle(sayfa, random.randint(250, 700))
        sayfa.keyboard.press("Enter")''',
    "tus tus yazma",
)

degistir(
    '''def _tara(baglam, sorgu: str, domain: str | None, azami: int, sonuc: dict,
          isinma_aralik: tuple[int, int] | None = None) -> dict:''',
    '''def _sca(adres: str) -> str:
    """Adresteki `sca_esv` cipasini verir; yoksa tire.

    Ayni cipa her denemede tekrar ediyorsa cerez kimligi IP'ler arasinda
    tasiniyor demektir.

    Args:
        adres: Sayfa adresi.

    Returns:
        Cipa ya da "-".
    """
    try:
        return (parse_qs(urlparse(adres).query).get("sca_esv") or ["-"])[0]
    except ValueError:
        return "-"


def _tara(baglam, sorgu: str, domain: str | None, azami: int, sonuc: dict,
          isinma_aralik: tuple[int, int] | None = None,
          guven_var: bool | None = None) -> dict:''',
    "tara imzasi",
)

degistir(
    '''    if guven.taze_mi():
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi: guven cerezi var")
    else:
        _iz("isinma basliyor")
        isinma_sayfasi = baglam.new_page()
        sonuc["isinma"] = isinma.tarayicida(
            isinma_sayfasi, aralik=isinma_aralik, adet=1)["result"]
        _iz(f"isinma bitti: {sonuc['isinma']}")''',
    '''    if guven_var is None:
        guven_var = guven.taze_mi()
    if guven_var:
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi: guven cerezi var")
    else:
        _iz("isinma basliyor")
        isinma_sayfasi = baglam.new_page()
        sonuc["isinma"] = isinma.tarayicida(
            isinma_sayfasi, aralik=isinma_aralik, adet=1)["result"]
        if sonuc["isinma"] == "error":
            # IP ilk gezinmede dustu; ikinci sayfayla bir kez daha denenir.
            sonuc["isinma"] = isinma.tarayicida(
                baglam.new_page(), aralik=isinma_aralik, adet=1)["result"]
        _iz(f"isinma bitti: {sonuc['isinma']}")''',
    "isinma kosulu",
)

degistir(
    '''        _iz(f"sayfa {sira + 1}: yanit {getattr(yanit, 'status', '?')} {sayfa.url[:120]}")''',
    '''        _iz(f"sayfa {sira + 1}: yanit {getattr(yanit, 'status', '?')} {sayfa.url[:120]}")
        _iz(f"sayfa {sira + 1}: sca_esv {_sca(sayfa.url)}")''',
    "sca izi",
)

degistir(
    '''                # 1) gizli dene; sonuc geldiyse zehir denetimine gec.
                try:
                    baglam = _baglam_ac(p, True, proxy_ayar, olcek, ua)
                except Exception as hata:  # noqa: BLE001
                    sonuc["mesaj"] = f"baglam acilmadi: {hata}"[:200]
                    continue
                try:
                    sonuc = _tara(baglam, sorgu, domain, azami, sonuc, isinma_aralik=isinma_aralik)
                    if sonuc["organik"]:
                        # Kabul gormus seti tazele; sonraki IP'ler bundan baslar.
                        guven.kaydet(baglam.cookies())
                finally:
                    try:
                        baglam.close()
                    except Exception:  # noqa: BLE001
                        pass''',
    '''                # 1) gizli dene; sonuc geldiyse zehir denetimine gec.
                # Profil IP ile birlikte yenilenir; `TARAYICI_PROFIL=paylasimli`
                # ile eski (IP'ler arasi ortak) davranisa donulur.
                profil = str(PROFIL) if PAYLASIMLI else tempfile.mkdtemp(
                    prefix="upb_", dir=str(KOK / "veri"))
                guven_var = bool(GUVEN and guven.taze_mi())
                try:
                    baglam = _baglam_ac(p, True, proxy_ayar, olcek, ua, mobil,
                                        profil, guven_var)
                except Exception as hata:  # noqa: BLE001
                    sonuc["mesaj"] = f"baglam acilmadi: {hata}"[:200]
                    if not PAYLASIMLI:
                        shutil.rmtree(profil, ignore_errors=True)
                    continue
                try:
                    sonuc = _tara(baglam, sorgu, domain, azami, sonuc,
                                  isinma_aralik=isinma_aralik, guven_var=guven_var)
                    if sonuc["organik"]:
                        # Kabul gormus seti tazele; sonraki IP'ler bundan baslar.
                        guven.kaydet(baglam.cookies())
                finally:
                    try:
                        baglam.close()
                    except Exception:  # noqa: BLE001
                        pass
                    if not PAYLASIMLI:
                        shutil.rmtree(profil, ignore_errors=True)''',
    "serp_oku govdesi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(HEDEF, "w", encoding="utf-8", newline="").write(cikti)
print(f"yazildi (crlf={crlf})")
