"""Gercek tarayici ile SERP okuma — olcum hattinin birinci yolu.

Yerel kullanicinin gordugu sayfayi uretmenin tek guvenilir yolu budur:
TR residential proxy uzerinden gercek Chromium, `tr-TR` yerel ayari,
Istanbul saat dilimi, masaustu olcude pencere. IP sinifi ve JS ile kurulan
sonuc listesi gercek kullaniciya yaklasir.

Neden gerekli: SERP API'leri otomatik trafige tam gorunen ama farkli sonuc
listesi dondurebiliyor (zehirlenmis SERP). Ayrica Google sonuc baglantilarini
`google.com/goto` ile sarmaladigi icin ham HTML'de hedef adres yoktur;
render edilmis `href` gercek adresi verir.

Playwright kurulu degilse `kullanilabilir()` False doner ve cagiran taraf
API yedegine duser; modul importu bu yuzden kosulludur.

Kullanim: worker/olcum_a.py, tools/serp_karsilastir.py.
"""

from __future__ import annotations

import base64
import os
import random
import re
import shutil
import tempfile
import time
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

from worker import guven, havuz, isinma, zehir
from worker.serp_ortak import anahtar, kok

try:  # pragma: no cover - kurulum ortamina bagli
    from playwright.sync_api import sync_playwright
except Exception:  # noqa: BLE001
    sync_playwright = None  # type: ignore[assignment]

KOK = Path(__file__).resolve().parents[1]
# Kalici profil: cerezler ve guven biriksin, her kosuda sifirdan baslamasin.
PROFIL = KOK / "veri" / "tarayici_profil"
# `AutomationControlled` kapatilir; yoksa yeni headless de yakalaniyor.
# Google h2 oturumunda `ACCEPT_CH` cercevesi gonderiyor. Kimlik dogrulamali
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
)
GIZLE_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => false});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
Object.defineProperty(navigator, 'languages', {get: () => ['tr-TR', 'tr']});
window.chrome = { runtime: {}, loadTimes() {}, csi() {}, app: {} };
Object.defineProperty(window.screen, 'width', {get: () => 1920});
Object.defineProperty(window.screen, 'height', {get: () => 1080});
Object.defineProperty(window.screen, 'colorDepth', {get: () => 24});
"""
# Baslik seti artik MINIMAL: Chromium'un kendi urettigi `sec-fetch-*`,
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
    if BASLIK_SETI != "1":
        return {}
    basliklar = {
        "accept": ACCEPT,
        "accept-language": "tr-TR,tr;q=0.9,en;q=0.8",
        "cache-control": "max-age=0",
    }
    surum = ""
    if ua:
        es = re.search(r"Chrome/(\d+)", ua)
        surum = es.group(1) if es else ""
    if surum:
        tam = TAM_SURUM or f"{surum}.0.0.0"
        basliklar["sec-ch-ua"] = (
            f'"Chromium";v="{surum}", "Google Chrome";v="{surum}", "Not/A)Brand";v="8"')
        basliklar["sec-ch-ua-full-version"] = f'"{tam}"'
        basliklar["sec-ch-ua-full-version-list"] = (
            f'"Chromium";v="{tam}", "Google Chrome";v="{tam}", "Not/A)Brand";v="8.0.0.0"')
        basliklar["sec-ch-ua-mobile"] = "?1" if mobil else "?0"
        basliklar["sec-ch-ua-platform"] = '"Android"' if mobil else '"Windows"'
    return basliklar


# Headless UA'sinda "HeadlessChrome" yaziyor; markali Chrome kanali bunu
# degistirmiyor (olculdu). UA, kurulu Chrome'un gercek surumuyle ezilir.


def _surum() -> tuple[str, str]:
    """Kurulu Chrome surumunu verir.

    Returns:
        (tam surum, ana surum); okunamazsa ("", "").
    """
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\\Google\\Chrome\\BLBeacon") as anahtar:
            tam = str(winreg.QueryValueEx(anahtar, "version")[0]).strip()
    except Exception:  # noqa: BLE001
        return "", ""
    ana = tam.split(".")[0]
    return (tam, ana) if ana.isdigit() else ("", "")


TAM_SURUM, ANA_SURUM = _surum()
MASUSTU_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              f"(KHTML, like Gecko) Chrome/{ANA_SURUM or '157'}.0.0.0 Safari/537.36")
MOBIL_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")

ARAMA_URL = "https://www.google.com/search"
SAYFA_BASI = 10  # Google tek sayfada 10 organik sonuc verir
AZAMI_SAYFA = 10  # ilk 100 sira
ZAMAN_ASIMI_MS = 45_000
BEKLEME_MS = 2_500
DUVAR_BEKLEME_MS = 3_000  # duvar sonrasi kisa bekleme; asil cozum yeni IP
DUVAR_DENEME = 0  # ayni IP'de hic denenmez: 429 alan IP birakilir
IP_DENEME = 8  # duvar IP basina olasiliksal (~%40 gecer): hizli IP degistirilir
# --- Deney anahtarlari ---------------------------------------------------
# YOL=adres: arama dogrudan /search adresine gider (calisan curl de bunu
# yapiyordu). YOL=kutu: ana sayfadan kutuya yazilir. Profil varsayilan olarak
# her IP icin gecici; `TARAYICI_PROFIL=paylasimli` eski davranisa dondurur.
YOL = (os.environ.get("TARAYICI_YOL") or "adres").strip().lower()
PAYLASIMLI = (os.environ.get("TARAYICI_PROFIL") or "gecici").strip().lower() == "paylasimli"
GUVEN = (os.environ.get("TARAYICI_GUVEN") or ("1" if PAYLASIMLI else "0")).strip() == "1"
# Kanal: markali Chrome. Kurulu degilse ilk denemede chromium'a dusulur.
KANAL = "chrome"
# `extra_http_headers` h2 uzerinde duvari tetikliyor (olculdu: mevcut duvar,
# basliksiz 10 sonuc). Varsayilan kapali; `TARAYICI_BASLIK=1` ile acilir.
BASLIK_SETI = os.environ.get("TARAYICI_BASLIK") or "0"
# Isinma: varsayilan KAPALI. Olculdu, ayni IP'de aramadan once Google'a
# trafik atmak IP'yi yoruyor (isinmali 1/8, isinmasiz 3/4) ve deneme basina
# 30-45 saniye harciyor. `TARAYICI_ISINMA=1` ile acilir.
ISINMA = os.environ.get("TARAYICI_ISINMA") or "0"
# Eslesme ayiklamasi icin ham cite/href dokumu; `TARAYICI_HAM=1` ile acilir.
HAM = os.environ.get("TARAYICI_HAM") == "1"
# Konumu IP'ye ek olarak `uule` ile bildirir; `TARAYICI_UULE=1` ile acilir.
UULE = os.environ.get("TARAYICI_UULE") or "0"
# Istemci baglami. Google bunu gorunce aramayi gercek Chrome kohortunda
# yapiyor: olculdu, 4/4 kosuda hedef listede ve hic duvar yok. Cok guncel bir
# deger degilse `TARAYICI_GS_LCRP` ile degistirilir, `0` ile kapatilir.
GS_LCRP = os.environ.get("TARAYICI_GS_LCRP") or "EgZjaHJvbWUyBggAEEUYOdIBCDMzODlqMGo3qAIAsAIA"
if os.environ.get("TARAYICI_HTTP1") == "1":
    ARGUMANLAR += ("--disable-http2",)
COZUM_SINIRI = 0  # sayfa basina en fazla kac /goto adresi cozulur  # duvarda en fazla kac kez beklenip yeniden denenir  # sonuc listesi JS ile kurulur, kisa bekleme yetmez
# Onay duvarini atlar; cerezler oturum boyunca korunur.
# Onay cerezleri (2024 SOCS/CONSENT) artik duvari acmiyor; taze profilde hic
# cerez gondermemek daha iyi sonuc veriyor. Baslik seti onay duvarini zaten
# asiyor, bu yuzden liste bos.
ONAY_CEREZLERI: list[dict]
# 2024 tarihli SOCS/CONSENT duvari acmiyor; taze profilde cerez gondermemek
# daha iyi sonuc veriyor, baslik seti onay duvarini zaten asiyor.
ONAY_CEREZLERI = [] = []
MASUSTU = {"width": 1366, "height": 768}
MOBIL = {"width": 412, "height": 915}
# Organik sonuc baglantilari: baslik (h3) tasiyan ve arama kutusunun icinde
# kalan baglantilar. Reklam ve "ilgili aramalar" h3 tasimadigi icin elenir.
# Baslik (h3) tasiyan baglantilar organik sonuctur; reklam ve gezinme
# baglantilari h3 tasimadigi icin elenir. `#rso` yoksa govdeye dusulur.
# Baslik (h3) tasiyan baglanti organik sonuctur. Organik baglanti cogu zaman
# `/url?q=` sarmalindadir, bu yuzden href oneki `http` ile suzulmez.
AYIKLA_JS = r"""
() => {
  // `#rso` tek basina yetmiyor: reklam, maps ve sitelink satirlari disarida
  // kaliyordu. Govde taranir, ayni adres bir kez sayilir.
  const gorulen = new Set();
  return Array.from(document.body.querySelectorAll('a[href]'))
    .filter(a => a.querySelector('h3'))
    .filter(a => (gorulen.has(a.href) ? false : (gorulen.add(a.href), true)))
    .map(a => {
      const kutu = a.closest('div.g') || a.closest('div.MjjYud') ||
                   a.closest('div[data-hveid]') || a.parentElement;
      const cite = kutu ? kutu.querySelector('cite') : null;
      let gorunen = cite ? cite.innerText : '';
      if (!gorunen && kutu) {
        // Modern isaretlemede `cite` yok; adres satir metninde gorunuyor.
        gorunen = (kutu.innerText || '').split('\\n').map(t => t.trim())
          .find(t => /^https?:\/\/\S+/.test(t) || /^[\w-]+(\.[\w-]+)+(\s|$)/.test(t)) || '';
      }
      return { cite: gorunen, baslik: (a.querySelector('h3') || {}).innerText || '', href: a.href };
    });
}
"""


def _iz(ad: str) -> None:
    """`TARAYICI_IZ=1` iken adim zaman damgasi basar."""
    if os.environ.get("TARAYICI_IZ") == "1":
        print(f"[iz {time.strftime('%H:%M:%S')}] {ad}", flush=True)


def kullanilabilir() -> bool:
    """Playwright ve Chromium kullanilabilir mi.

    Returns:
        Tarayici yolu denenebilirse True.
    """
    return sync_playwright is not None


def _proxy_sozlugu(proxy_adres: str | None) -> dict | None:
    """Proxy dizesini Playwright bicimine cevirir.

    Args:
        proxy_adres: http://kullanici:sifre@host:port

    Returns:
        Playwright proxy sozlugu ya da None.
    """
    if not proxy_adres:
        return None
    parca = proxy_adres.split("://", 1)[-1]
    kimlik, _, host = parca.rpartition("@")
    if not kimlik:
        return {"server": f"http://{host}"}
    kullanici, _, sifre = kimlik.partition(":")
    return {"server": f"http://{host}", "username": kullanici, "password": sifre}


def _gercek_adres(adres: str) -> str:
    """Google'in `/url?q=` sarmalini cozer; sarmal yoksa adresi oldugu gibi verir.

    Args:
        adres: Sayfadan toplanan ham adres.

    Returns:
        Hedef adres; cozulemezse ham adres.
    """
    try:
        parca = urlparse(adres)
    except ValueError:
        return adres
    if "google." in parca.netloc and parca.path == "/url":
        hedef = parse_qs(parca.query).get("q")
        if hedef:
            return unquote(hedef[0])
    return adres


def _google_mu(adres: str) -> bool:
    """Adres arama sayfasi ya da statik Google mi.

    `sites.google.com` bir sonuc olarak sayilir; yalniz arama sayfasi ve
    gstatic elenir.

    Args:
        adres: Denetlenecek adres.

    Returns:
        Elenmesi gerekiyorsa True.
    """
    try:
        host = (urlparse(adres).hostname or "").lower()
    except ValueError:
        return False
    if not host:
        return False
    if host in ("gstatic.com",) or host.endswith(".gstatic.com"):
        return True
    return host in ("google.com", "www.google.com") or host.startswith("google.") \
        or host.startswith("www.google.")


def _cite_kok(cite: str) -> str:
    """Sonuc satirindaki gorunen adresten kok alan adini cikarir.

    Google `cite` alanini yol izi olarak veriyor (`www.site.com › alt`); ham
    metin `kok()`'a verilirse `com` gibi anlamsiz kokler uretiyordu.

    Args:
        cite: Sonuc satirindan okunan gorunen adres.

    Returns:
        Kok alan adi; metin adres gibi degilse bos metin.
    """
    ham = (cite or "").strip()
    if not ham:
        return ""
    # Adres izi bosluk ve " › " ile devam ediyor; yalniz ilk parca alinir.
    # `urlparse` bu satirlarda netloc'u tum metin sandigi icin siralama onemli.
    for ayrac in ("›", ">", " "):
        ham = ham.split(ayrac)[0].strip()
    if "://" in ham:
        ham = ham.split("://", 1)[1]
    for ayrac in ("/", "?", "#", ":"):
        ham = ham.split(ayrac)[0].strip()
    ham = ham.removeprefix("www.")
    if not ham or "." not in ham:
        return ""
    return ham


def _goto_coz(baglam, adres: str) -> str:
    """`/goto?url=` sarmalini gercek adrese cozer.

    Google sonuc baglantilarini sifreli bir yonlendirmeye sarar; sarmalin
    icinde hedef yoktur. Ayni baglamin istek tasiyicisi cerezleri paylastigi
    icin yonlendirme kovalanip gercek adres alinir. Cozulemezse bos doner ve
    cagiran taraf `cite` ile yetinir.

    Args:
        baglam: Acik tarayici baglami.
        adres: `/goto` adresi.

    Returns:
        Gercek adres; cozulemezse bos metin.
    """
    try:
        yanit = baglam.request.get(adres, timeout=ZAMAN_ASIMI_MS, max_redirects=5)
    except Exception:  # noqa: BLE001
        return ""
    son = str(getattr(yanit, "url", "") or "")
    if not son.startswith("http") or "google." in son:
        return ""
    return son

def _cite_yol(cite: str) -> str:
    """Gorunen adresten tam adres uretir.

    Google Sites sonuclarinda yol ayirt edici oldugu icin korunur; diger
    adreslerde kok alan adi yeter. `cite` yol izi bicimindedir
    (`https://sites.google.com \u203a view \u203a x`), egik cizgiye cevrilir.

    Args:
        cite: Sonuc satirindan okunan gorunen adres.

    Returns:
        Tam adres ya da kok alan adi.
    """
    k = _cite_kok(cite)
    if k != "sites.google.com":
        return k
    ham = (cite or "").strip()
    for ayrac in ("\u203a", ">", " "):
        ham = ham.replace(ayrac, "/")
    ham = ham.split("://")[-1].split("?")[0].split("#")[0]
    ham = "/".join(p for p in ham.split("/") if p)
    return ham if ham.startswith("sites.google.com/") else k


def _temizle(adresler: list[str], cozucu=None) -> list[dict]:
    """Adres listesini benzersiz kok ve 1 tabanli siraya cevirir.

    Args:
        adresler: Sayfadan toplanan ham adresler.

    Returns:
        {"position", "link"} sozlukleri.
    """
    gorulen: set[str] = set()
    kayitlar: list[dict] = []
    cozulen = 0
    for kayit in adresler:
        if isinstance(kayit, dict):
            cite = str(kayit.get("cite") or "").strip()
            ham = str(kayit.get("href") or "")
            baslik = str(kayit.get("baslik") or "").strip()
        else:
            cite, ham, baslik = "", str(kayit), ""
        # `/goto?url=CAES...` yerel cozulemiyor; sonuc satirinda gorunen adres
        # (`cite`) zaten hedef koku veriyor, ek istek gerekmiyor.
        adres = ""
        if cozucu and "/goto?" in ham and cozulen < COZUM_SINIRI:
            cozulen += 1
            adres = cozucu(ham)
        if not adres:
            # Sirasiyla: cozulmus sarmal, duz adres, gorunen adres. Duz adres
            # google'e cikiyorsa atlanir, cite'in host kismina dusulur.
            duz = _gercek_adres(ham)
            if duz and not _google_mu(duz):
                adres = duz
        if not adres:
            adres = _cite_yol(cite)
        if not adres or _google_mu(adres):
            continue
        anahtar_d = anahtar(adres)
        if not anahtar_d or anahtar_d in gorulen:
            continue
        gorulen.add(anahtar_d)
        kayitlar.append({
            "position": len(kayitlar) + 1,
            "baslik": baslik,
            "link": adres if "://" in adres else f"https://{adres}",
            # Tiklama bu sarmala gider: Google CTR'yi bu adreste sayar.
            "sarmal": ham if "/goto?" in ham else "",
        })
    return kayitlar


def _bekle(sayfa, ms: int) -> bool:
    """Sayfayi bekler; sayfa kapanmissa False doner.

    Args:
        sayfa: Acik sayfa.
        ms: Bekleme, milisaniye.

    Returns:
        Sayfa hala aciksa True.
    """
    try:
        sayfa.wait_for_timeout(ms)
        return True
    except Exception:  # noqa: BLE001
        return False


def _baglam_ac(p, headless: bool, proxy_ayar, olcek, ua, mobil: bool = False,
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
    global KANAL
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
            profil or str(PROFIL), channel=KANAL, **ayar)
    baglam.add_init_script(GIZLE_JS)
    # Kabul gormus set varsa yuklenir; yoksa duragan onay cerezleri.
    if guven_var:
        guven.uygula(baglam)
    elif ONAY_CEREZLERI:
        baglam.add_cookies(ONAY_CEREZLERI)
    return baglam


def _git(sayfa, adres: str, deneme: int = 2):
    """Sayfayi acar; gezinme baska bir gezinmeyle kesilirse tekrar dener.

    Args:
        sayfa: Acik sayfa.
        adres: Gidilecek adres.
        deneme: Toplam deneme sayisi.

    Returns:
        Goto yaniti; son denemede de duserse hata yukari birakilir.
    """
    for i in range(deneme):
        try:
            return sayfa.goto(adres, wait_until="domcontentloaded",
                              timeout=ZAMAN_ASIMI_MS)
        except Exception:  # noqa: BLE001
            if i == deneme - 1:
                raise
    return None


def _ara(sayfa, sorgu: str, adres: str | None = None):
    """Aramayi yapar.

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
        # Adres cagirandan gelir: `gs_lcrp`/`uule` orada ekleniyor ve kohortu
        # belirleyen sey o. Burada yeniden kurulunca 1. sayfa onlarsiz gidiyordu.
        # `commit` + 20 sn: liste zaten `_sonuc_bekle` ile ayrica bekleniyor.
        # `domcontentloaded` olu IP'de 2x45 saniye yiyordu.
        adres = adres or f"{ARAMA_URL}?q={quote(sorgu)}&hl=tr&gl=tr"
        for deneme in range(2):
            try:
                return sayfa.goto(adres, wait_until="commit", timeout=20_000)
            except Exception:  # noqa: BLE001
                if deneme:
                    return None
        return None
    # `commit` ile acilir, arama kutusu beklenir: proxy'de domcontentloaded
    # 45 saniyeyi doldurup olcumu dusuruyordu. Bir kez de tekrar denenir.
    ana = f"{ARAMA_URL.rsplit('/', 1)[0]}/?hl=tr"
    secici_kutu = "textarea[name=q], input[name=q]"
    _iz("ara basladi")
    for deneme in range(2):
        try:
            sayfa.goto(ana, wait_until="commit", timeout=20_000)
            _iz("ana sayfa acildi")
            sayfa.wait_for_selector(secici_kutu, timeout=12_000)
            break
        except Exception:  # noqa: BLE001
            if deneme == 1:
                pass
    for secici in ("button:has-text('Tümünü kabul et')", "button:has-text('Accept all')"):
        try:
            sayfa.click(secici, timeout=2_500)
            break
        except Exception:  # noqa: BLE001
            pass
    try:
        _iz("kutu dolduruluyor")
        # `fill` tek olayla yazar, tus olayi uretmez; gercek kullanici tus tus
        # yazar ve Google arama kutusunda tus olaylarina bakiyor.
        sayfa.click("textarea[name=q], input[name=q]")
        sayfa.keyboard.type(sorgu, delay=random.randint(70, 150))
        _bekle(sayfa, random.randint(250, 700))
        sayfa.keyboard.press("Enter")
        sayfa.wait_for_url("**/search**", timeout=15_000)
        _iz("arama sayfasi")
    except Exception:  # noqa: BLE001
        pass
    # Durum kodu performans kaydindan okunur: `expect_navigation` her sayfada
    # 45 saniye zaman asimina ugrayip olcumu dakikalara cikariyordu.
    durum = 0
    try:
        durum = int(sayfa.evaluate(
            "() => (performance.getEntriesByType('navigation')[0] || {}).responseStatus || 0"))
    except Exception:  # noqa: BLE001
        pass
    return type("Yanit", (), {"status": durum})() if durum else None


def _sonraki(sayfa) -> bool:
    """Sonraki sonuc sayfasina gecer.

    Args:
        sayfa: Acik sayfa.

    Returns:
        Gecildiyse True.
    """
    eski = sayfa.url
    try:
        sayfa.click("a#pnnext", timeout=8_000)
        sayfa.wait_for_url(lambda adres: adres != eski, timeout=15_000)
        # Gercek sayfalama `start=` uretir; uretmediyse cagiran adrese duser.
        return "start=" in sayfa.url
    except Exception:  # noqa: BLE001
        return False


def _sonuc_bekle(sayfa, en_az: int = 6, ms: int = 15_000) -> bool:
    """Sonuc listesi kurulana kadar bekler.

    `#rso` onceki sayfadan da var oldugu icin secici tek basina yetmiyordu;
    baslikli baglanti sayisi esige ulasana kadar beklenir.

    Args:
        sayfa: Acik sayfa.
        en_az: Gereken en az sonuc sayisi.
        ms: Zaman asimi, milisaniye.

    Returns:
        Liste kurulduysa True.
    """
    try:
        sayfa.wait_for_function(
            f"() => document.querySelectorAll('#rso a h3').length >= {en_az}",
            timeout=ms,
        )
        return True
    except Exception:  # noqa: BLE001
        return False


def _hedef_mi(link: str, domain: str) -> bool:
    """Baglanti hedef alan adina mi ait.

    Alt alan adlari ve alt yollar da hedef sayilir: `blog.site.com` icin
    hedef `site.com`, `sites.google.com/view/x/y` icin hedef
    `sites.google.com/view/x` eslesir.

    Args:
        link: Sonuc baglantisi.
        domain: Hedef alan adi (yol tasiyabilir).

    Returns:
        Eslesiyorsa True.
    """
    a, h = anahtar(link), anahtar(domain)
    if not a or not h:
        return False
    if a == h or a.endswith("." + h) or a.startswith(h + "/"):
        return True
    # `sites.google.com` tum siteleri ayni host'ta topluyor, orada yol ayirt
    # edicidir. Diger alan adlarinda host eslesmesi yeterlidir (or. tumblr
    # blogu: hedef blogun kendisidir, tek tek yazilar degil).
    a_host, h_host = a.split("/")[0], h.split("/")[0]
    if h_host == "sites.google.com":
        return False
    return a_host == h_host or a_host.endswith("." + h_host)


def _liste_otur(sayfa, ms: int = 4_000) -> int:
    """Liste sayisi degismeyi birakana kadar bekler.

    `_sonuc_bekle` esige ulasinca donuyor, liste tamamlanmamis olabiliyordu
    (10 yerine 7-9 kayit). Sayi iki olcumde ayni kalirsa liste oturmus sayilir.

    Args:
        sayfa: Acik sayfa.
        ms: En fazla bekleme, milisaniye.

    Returns:
        Son sayilan baslikli baglanti sayisi.
    """
    onceki = -1
    son = 0
    bitis = time.monotonic() + ms / 1000
    while time.monotonic() < bitis:
        try:
            son = int(sayfa.eval_on_selector_all("#rso a h3", "e => e.length"))
        except Exception:  # noqa: BLE001
            break
        if son and son == onceki:
            break
        onceki = son
        if not _bekle(sayfa, 400):
            break
    return son


def _uule(sehir: str) -> str:
    """Sehri `uule` parametresine cevirir.

    Bicim: `w+CAIQICI` + uzunluk bayti + sehir, base64. Google konumu bundan
    okur; proxy IP'si tek basina yeterli sinyal olmuyor.

    Args:
        sehir: Il adi (kucuk harf).

    Returns:
        Parametre degeri.
    """
    ham = b"w+CAIQICI" + bytes([len(sehir)]) + sehir.encode("utf-8")
    return base64.urlsafe_b64encode(ham).decode().rstrip("=")


def _sca_li(adres: str, kaynak: str) -> str:
    """Adrese kaynaktaki `sca_esv` cipasini ekler.

    Cipasiz adresle gidince Google bos kabuk donduruyordu; sayfalama
    baglantisi bulunamadiginda yedek yol kiriliyordu.

    Args:
        adres: Gidilecek adres.
        kaynak: Cipanin okunacagi adres (acik sayfa).

    Returns:
        Cipali adres; cipa yoksa adres aynen.
    """
    cipa = _sca(kaynak)
    if cipa == "-" or "sca_esv=" in adres:
        return adres
    return f"{adres}&sca_esv={cipa}"


def _duvar_mi(sayfa, yanit) -> bool:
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
    try:
        metin = sayfa.inner_text("body")[:2_000].lower()
    except Exception:  # noqa: BLE001
        return False
    return ("sıra dışı" in metin or "unusual traffic" in metin
            or "captcha-form" in metin or "automated queries" in metin
            or "our systems have detected" in metin
            or "robot olmadığınızı" in metin or "robot olmadigini" in metin)


def _sca(adres: str) -> str:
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
          guven_var: bool | None = None,
          uule: str | None = None) -> dict:
    """Sayfalari gezer ve organik kayitlari toplar.

    Args:
        baglam: Tarayici baglami.
        sorgu: Aranacak kelime.
        domain: Hedef alan adi; bulununca tarama kesilir.
        azami: En fazla sayfa.
        sonuc: Doldurulacak sozluk.
        isinma_aralik: Isinma bekleme araligi; None ise ayardan okunur.

    Returns:
        Guncellenmis sonuc sozlugu.
    """
    cozucu = (lambda h: _goto_coz(baglam, h)) if hasattr(baglam, "request") else None
    # Isinma ayri sayfada kosar: ayni sayfada kalirsa arama gezinmesi
    # "interrupted by another navigation" ile dusuyordu. Cerezler baglamda
    # ortak oldugu icin isitma etkisi korunur.
    # Kabul gormus cerez seti varsa isinma atlanir: her hit'te 2-6 saniye ve
    # birkac yuz kilobayt proxy trafigi bosa gidiyordu.
    if guven_var is None:
        guven_var = guven.taze_mi()
    if guven_var or ISINMA != "1":
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi" + (": guven cerezi" if guven_var else ": kapali"))
    else:
        _iz("isinma basliyor")
        isinma_sayfasi = baglam.new_page()
        sonuc["isinma"] = isinma.tarayicida(
            isinma_sayfasi, aralik=isinma_aralik, adet=1)["result"]
        if sonuc["isinma"] == "error":
            # IP ilk gezinmede dustu; ikinci sayfayla bir kez daha denenir.
            sonuc["isinma"] = isinma.tarayicida(
                baglam.new_page(), aralik=isinma_aralik, adet=1)["result"]
        _iz(f"isinma bitti: {sonuc['isinma']}")
        try:
            isinma_sayfasi.close()
        except Exception:  # noqa: BLE001
            pass
    sayfa = baglam.new_page()
    # Onbellek kapatilir: ayni URL'nin duvar yaniti onbellekten donunce yeni
    # IP'de bile istek Google'a hic cikmiyordu.
    try:
        cdp = baglam.new_cdp_session(sayfa)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    except Exception:  # noqa: BLE001
        pass
    http_hatasi = False
    for sira in range(azami):
        basla = sira * SAYFA_BASI
        # Ulusal olcumde uule gonderilmez (66): IP cografyasi yeterli sinyal,
        # uule listeyi baska kumeye dusuruyordu. gl/hl dil ve ulke sinyalidir.
        # `start=0` bile kohortu degistiriyor: 1. sayfada hic yazilmaz.
        # Adres cubugu isaretleri: gercek Chrome aramayi boyle kuruyor.
        # `oq` yazilan sorgu, `sourceid`/`source=chrome.ob` cubuk kaynagi.
        adres = (f"{ARAMA_URL}?q={quote(sorgu)}&oq={quote(sorgu)}"
                 f"&hl=tr&gl=tr&ie=UTF-8&sourceid=chrome&source=chrome.ob")
        if sira:
            adres += f"&start={basla}"
        if uule:
            adres += f"&uule={uule}"
        if GS_LCRP and GS_LCRP != "0":
            adres += f"&gs_lcrp={GS_LCRP}"
        if sira:
            # Sonraki sayfalarda cipa onceki adresten tasinir; yoksa bos kabuk.
            adres = _sca_li(adres, sayfa.url)
        if sira == 0:
            # `TARAYICI_YOL=adres` iken dogrudan adres, `kutu` iken ana
            # sayfadan yazilarak gidilir (bkz. `_ara`).
            _iz(f"sayfa 1: {YOL}")
            yanit = _ara(sayfa, sorgu, adres)
        else:
            # Sonraki sayfalar "Sonraki" baglantisiyla gecilir.
            _iz(f"sayfa {sira + 1}: sonraki baglantisi")
            yanit = None
            if not _sonraki(sayfa):
                _iz(f"sayfa {sira + 1}: baglanti yok, adresle")
                yanit = _git(sayfa, adres)
        sonuc["url"] = sayfa.url
        _iz(f"sayfa {sira + 1}: yanit {getattr(yanit, 'status', '?')} {sayfa.url[:120]}")
        _iz(f"sayfa {sira + 1}: sca_esv {_sca(sayfa.url)}")
        # Cerez onay sayfasi duvar degildir: kabul edilip devam edilir.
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
            yanit = _ara(sayfa, sorgu, adres) if sira == 0 else _git(sayfa, adres)
        if _duvar_mi(sayfa, yanit):
            sonuc["result"] = "captcha"
            sonuc["mesaj"] = "duvar: /sorry/"
            _iz("sayfa: captcha")
            return sonuc
        # Sonraki sayfa 429 verse de elimizdeki liste gecerlidir; ama hic sonuc
        # yokken gelen 5xx basarili olcum degildir (77).
        if yanit is not None and yanit.status >= 400 and not sonuc["organik"]:
            sonuc["mesaj"] = f"http {yanit.status}"
            http_hatasi = True
            _iz(f"sayfa {sira + 1}: http {yanit.status}, duruluyor")
            break
        _iz(f"sayfa {sira + 1}: liste bekleniyor")
        hazir = _sonuc_bekle(sayfa, ms=DUVAR_BEKLEME_MS + 6_000)
        if not hazir and _duvar_mi(sayfa, yanit):
            # Duvar 200 ile gelip `/sorry/`ye JS ile gec yonlendiriyor; erken
            # kontrol kaciriyordu. Liste kurulmadiysa duvar ikinci kez aranir.
            sonuc["result"] = "captcha"
            sonuc["mesaj"] = "duvar: /sorry/ (gec)"
            _iz("sayfa: captcha (gec)")
            return sonuc
        if not hazir and sira > 0:
            # "Sonraki" yarim kaldiysa adresle bir kez daha denenir.
            _iz(f"sayfa {sira + 1}: liste gelmedi, adresle")
            yanit = _git(sayfa, adres)
            hazir = _sonuc_bekle(sayfa)
        if hazir:
            _iz(f"sayfa {sira + 1}: liste oturuyor")
            _iz(f"sayfa {sira + 1}: oturdu {_liste_otur(sayfa)}")
        _iz(f"sayfa {sira + 1}: liste {'hazir' if hazir else 'yok'}")
        if not hazir and not _bekle(sayfa, BEKLEME_MS):
            _iz(f"sayfa {sira + 1}: sayfa kapandi")
            break
        _iz(f"sayfa {sira + 1}: ayiklaniyor")
        adresler = sayfa.eval_on_selector_all("a[href]", AYIKLA_JS)
        _iz(f"sayfa {sira + 1}: ham {len(adresler)}")
        if HAM:
            for kayit in adresler:
                _iz(f"  ham cite={str(kayit.get('cite'))[:45]!r} "
                    f"href={str(kayit.get('href'))[:70]!r}")
        if not adresler:
            _iz(f"sayfa {sira + 1}: bos, yeniden git")
            yanit = _git(sayfa, adres)
            _sonuc_bekle(sayfa)
            adresler = sayfa.eval_on_selector_all("a[href]", AYIKLA_JS)
            _iz(f"sayfa {sira + 1}: ham (tekrar) {len(adresler)}")
            if not adresler:
                _iz(f"sayfa {sira + 1}: bos, duruluyor")
                break
        onceki = len(sonuc["organik"])
        _iz(f"sayfa {sira + 1}: temizle")
        for kayit in _temizle(adresler, cozucu):
            sonuc["organik"].append(
                {"position": onceki + kayit["position"], "link": kayit["link"]}
            )
        _iz(f"sayfa {sira + 1}: toplam {len(sonuc['organik'])}")
        if domain and any(
            _hedef_mi(str(k["link"]), domain) for k in sonuc["organik"]
        ):
            _iz("hedef bulundu")
            # Erken donus: `ok` yalniz dongu sonunda yaziliyordu, hedef bulunan
            # tur `error` sanilip cagiran tarafta cope atiliyordu.
            sonuc["result"] = "ok"
            return sonuc
        if len(sonuc["organik"]) >= 100:
            break
    if sonuc["organik"]:
        sonuc["result"] = "ok"
    elif http_hatasi:
        # 500/502 "ilk 100'de yok" gibi yazilip siralamayi bozmasin (77).
        sonuc["result"] = "error"
    else:
        sonuc["result"] = "not_found"
    _iz(f"tarama bitti: {sonuc['result']} {len(sonuc['organik'])}")
    return sonuc

def _ip_al(proxy_adres: str | None) -> str:
    """Proxy'nin cikis IP'sini verir; alinamazsa bos metin.

    Args:
        proxy_adres: http://kullanici:sifre@host:port

    Returns:
        Cikis IP'si ya da bos metin.
    """
    if not proxy_adres:
        return ""
    try:
        import curl_cffi

        return curl_cffi.requests.get(
            "https://ipinfo.io/ip", proxy=proxy_adres, impersonate="chrome", timeout=15
        ).text.strip()
    except Exception:  # noqa: BLE001
        return ""


def serp_oku(
    sorgu: str, domain: str | None = None, mobil: bool = False, azami: int = AZAMI_SAYFA,
    sehir: str | None = None,
    proxy_yok: bool = False,
    isinma_aralik: tuple[int, int] | None = None,
) -> dict:
    """SERP'i gercek tarayiciyla okur.

    Once gizli denenir; duvara carparsa ayni profille gorunur pencereye gecilir
    ve kullaniciya cozme suresi verilir. Duvari asmanin guvenilir yolu budur.

    Sayfa baska bir kelimenin listesini donduruyorsa (zehirlenmis SERP) sonuc
    kaydedilmez: yeni bir proxy IP'siyle bastan denenir. Zehirlenme IP'ye
    baglidir, bu yuzden ayni IP'de tekrar denemek ise yaramaz.

    Args:
        sorgu: Aranacak kelime.
        domain: Hedef alan adi; bulunursa tarama kesilir.
        mobil: True ise mobil pencere ve mobil UA kullanilir.
        azami: Taranacak en fazla sayfa sayisi.

    Returns:
        result, organik, url ve mesaj alanlarini tasiyan sozluk.
        result: ok, captcha, zehirli, not_found, error.
    """
    sonuc: dict = {"result": "error", "organik": [], "url": "", "mesaj": ""}
    if sync_playwright is None:
        sonuc["mesaj"] = "playwright yok"
        return sonuc

    uule = _uule(sehir) if (sehir and UULE == "1") else None
    olcek = MOBIL if mobil else MASUSTU
    ua = (MOBIL_UA if mobil else MASUSTU_UA)

    try:
        with sync_playwright() as p:
            kullanilan: set[str] = set()
            for deneme in range(1, IP_DENEME + 1):
                # Her deneme yeni IP: ne zehirlenme ne duvar IP'ye yapisik kalir.
                secim = None if proxy_yok else havuz.sec_mod(sehir, mobil_acik=False)
                proxy_ayar = _proxy_sozlugu(secim[1] if secim else None)
                # Ayni cikis IP'si tekrar gelirse yeni IP istenir: duvar IP'ye
                # yapisik kaliyor, ayni IP'de tekrar denemek bosa gidiyor.
                ip = ""
                for _ in range(3):
                    ip = _ip_al(secim[1] if secim else None)
                    if not ip or ip not in kullanilan:
                        break
                    secim = None if proxy_yok else havuz.sec_mod(sehir, mobil_acik=False)
                    proxy_ayar = _proxy_sozlugu(secim[1] if secim else None)
                if ip:
                    kullanilan.add(ip)
                _iz(f"deneme {deneme}: ip {ip or '(yok)'}")
                sonuc = {"result": "error", "organik": [], "url": "", "mesaj": ""}

                # 1) gizli dene; sonuc geldiyse zehir denetimine gec.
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
                                  isinma_aralik=isinma_aralik, guven_var=guven_var,
                                  uule=uule)
                    if sonuc["organik"]:
                        # Kabul gormus seti tazele; sonraki IP'ler bundan baslar.
                        guven.kaydet(baglam.cookies())
                finally:
                    try:
                        baglam.close()
                    except Exception:  # noqa: BLE001
                        pass
                    if not PAYLASIMLI:
                        shutil.rmtree(profil, ignore_errors=True)

                if sonuc["result"] == "captcha":
                    # Set reddedildi: ust uste reddedilirse bayatlar, isitmaya donulur.
                    guven.reddet()
                if sonuc["result"] in ("captcha", "error"):
                    if deneme < IP_DENEME:
                        continue
                    return sonuc

                if sonuc["organik"] and zehir.zehirli_mi(sorgu, sonuc["organik"]):
                    sonuc["result"] = "zehirli"
                    sonuc["mesaj"] = "baska kelimenin listesi"
                    if deneme < IP_DENEME:
                        continue
                    return sonuc

                return sonuc
    except Exception as hata:  # noqa: BLE001
        sonuc["mesaj"] = str(hata)[:200]
        return sonuc
    return sonuc
