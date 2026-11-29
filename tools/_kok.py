"""Kok neden olcumu: ayni IP uzerinde curl ve tarayici, arti yerel kontrol.

Ulke hedefli, il hedefli ve proxysiz yerel cikis ayri olculur. Amac
"kod mu, IP mi" sorusunu sayiyla cevaplamak. Veritabanina yazilmaz.
"""

from __future__ import annotations

import json
import pathlib
import random
import string
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from curl_cffi import requests as creq  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from worker import havuz, proxy  # noqa: E402

KELIME = "erzurum escort"
DENEME = 4
GATEWAY = ""
KULLANICI = ""
SIFRE = ""


def saglayici() -> tuple[str, str, str]:
    """Gateway'i olan aktif saglayiciyi okur."""
    bag = havuz._baglan()
    try:
        with bag.cursor() as imlec:
            imlec.execute(
                "SELECT gateway, kullanici, sifre FROM provider"
                " WHERE gateway IS NOT NULL AND state = 'active' ORDER BY id LIMIT 1"
            )
            satir = imlec.fetchone()
    finally:
        bag.close()
    if not satir:
        raise SystemExit("aktif saglayici yok")
    return satir[0], satir[1] or "", satir[2] or ""


def oturum() -> str:
    """Yeni sticky oturum kimligi uretir."""
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(8))


def kur(il: str | None) -> tuple[str, dict]:
    """Proxy dizesini ve tarayicinin istedigi ayri alanlari kurar."""
    dize = proxy.dize(GATEWAY, KULLANICI, SIFRE, "TR", il, oturum(), "dataimpulse")
    parca = urllib.parse.urlsplit(dize)
    return dize, {
        "server": f"http://{parca.hostname}:{parca.port}",
        "username": urllib.parse.unquote(parca.username or ""),
        "password": urllib.parse.unquote(parca.password or ""),
    }


def istek(url: str, dize: str | None, timeout: int = 30):
    """curl_cffi istegi; impersonate desteklenmiyorsa duz istek yapar."""
    ek = {"proxy": dize} if dize else {}
    try:
        return creq.get(url, timeout=timeout, impersonate="chrome", **ek)
    except Exception:  # noqa: BLE001
        return creq.get(url, timeout=timeout, **ek)


def ip_bilgi(dize: str | None) -> tuple[str | None, dict]:
    """Cikis IP'sini ve ASN/ulke/sehir/hosting bilgisini okur."""
    try:
        ip = istek("https://api.ipify.org?format=json", dize, 25).json().get("ip")
    except Exception as hata:  # noqa: BLE001
        return None, {"hata": hata.__class__.__name__}
    try:
        j = istek(
            f"http://ip-api.com/json/{ip}?fields=country,city,as,hosting", dize, 20
        ).json()
    except Exception:  # noqa: BLE001
        j = {}
    return ip, j


def isaret(govde: str) -> str:
    """Duvari, captcha'yi ve cerez onayini gövde isaretlerinden tanir."""
    d = govde.lower()
    bulunan = []
    if "/sorry/" in d:
        bulunan.append("sorry")
    if "captcha" in d:
        bulunan.append("captcha")
    if "unusual traffic" in d or "olagan disi" in d:
        bulunan.append("traffic")
    if "systems have detected" in d or "sistemlerimiz" in d:
        bulunan.append("systems")
    if "consent.google" in d:
        bulunan.append("consent")
    return ",".join(bulunan) or "-"


def curl_ara(dize: str | None, url: str) -> tuple[int, int, str]:
    """Tarayicisiz arama."""
    try:
        r = istek(url, dize, 35)
        return r.status_code, len(r.content), r.content.decode("utf-8", "replace")
    except Exception as hata:  # noqa: BLE001
        return 0, 0, "hata:" + hata.__class__.__name__


def pw_ara(pw, ayar: dict | None, url: str) -> tuple[int, int, str]:
    """Ayni IP uzerinde gercek tarayici aramasi."""
    tarayici = pw.chromium.launch(
        headless=True,
        args=["--disable-blink-features=AutomationControlled", "--disable-http2"],
    )
    ek = {"proxy": ayar} if ayar else {}
    baglam = tarayici.new_context(
        locale="tr-TR", viewport={"width": 1366, "height": 900}, **ek
    )
    sayfa = baglam.new_page()
    try:
        yanit = sayfa.goto(url, wait_until="domcontentloaded", timeout=40000)
        durum = yanit.status if yanit else 0
        govde = sayfa.content()
        return durum, len(govde.encode("utf-8")), govde
    except Exception as hata:  # noqa: BLE001
        return 0, 0, "hata:" + hata.__class__.__name__
    finally:
        baglam.close()
        tarayici.close()


def satir(etiket: str, dize: str | None, pw, url: str, sayac: dict) -> None:
    """Tek bir kolu kosar ve sonucu yazar."""
    ip, j = ip_bilgi(dize)
    cs, cb, cg = curl_ara(dize, url)
    ps, pb, pg = pw_ara(pw, None if dize is None else AYAR, url)
    cr = cg.count("/url?q=") + cg.count("<cite")
    pr = pg.count("/url?q=") + pg.count("<cite")
    print(
        f"{etiket:9} ip={ip} {str(j.get('as', '?'))[:26]}"
        f" {j.get('country', '?')}/{j.get('city', '?')} host={j.get('hosting')}"
        f" | curl {cs} {cb}B r={cr} {isaret(cg)}"
        f" | pw {ps} {pb}B r={pr} {isaret(pg)}"
    )
    for arac, durum, sonuc in (("curl", cs, cr), ("pw", ps, pr)):
        anahtar = f"{etiket.strip()}/{arac}"
        if durum == 200 and sonuc > 0:
            sayac[anahtar + "/ok"] = sayac.get(anahtar + "/ok", 0) + 1
        else:
            sayac[f"{anahtar}/{durum}"] = sayac.get(f"{anahtar}/{durum}", 0) + 1


AYAR: dict = {}


def main() -> None:
    """Olcumu kosar ve ozet basar."""
    global GATEWAY, KULLANICI, SIFRE, AYAR
    GATEWAY, KULLANICI, SIFRE = saglayici()
    url = (
        "https://www.google.com/search?q="
        + urllib.parse.quote_plus(KELIME)
        + "&hl=tr&gl=tr&num=10"
    )
    sayac: dict[str, int] = {}
    with sync_playwright() as pw:
        print("--- yerel kontrol (proxy yok)")
        satir("yerel", None, pw, url, sayac)
        for sira in range(DENEME):
            for etiket, il in (("ulke", None), ("il", "erzurum")):
                dize, AYAR = kur(il)
                satir(f"{sira + 1} {etiket}", dize, pw, url, sayac)
    print("ozet:", json.dumps(sayac, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
