"""Tarayici baglamini kalici profile ve tam Chromium'a cevirir."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/tarayici.py")
METIN = YOL.read_text(encoding="utf-8")


def kes(eski: str, yeni: str, adet: int = 1) -> None:
    """Metni degistirir ve beklenen sayida eslesme oldugunu dogrular."""
    global METIN
    bulunan = METIN.count(eski)
    assert bulunan == adet, f"beklenen {adet}, bulunan {bulunan}: {eski[:60]!r}"
    METIN = METIN.replace(eski, yeni)


kes(
    "from __future__ import annotations\n",
    "from __future__ import annotations\n\nimport os\nfrom pathlib import Path\n",
)

kes(
    "\ndef serp_oku(",
    '''

PROFIL_KOK = Path(__file__).resolve().parent.parent / "veri" / "tarayici_profil"


def _kalici_baglam(pw, proxy_ayar, olcek, ua):
    """Kalici profilli tarayici baglami acar.

    Kalici profil cerezleri ve onay durumunu tasir; duvar ancak boyle asiliyor.
    Slot adi TARAYICI_PROFIL ile verilir, varsayilan "ortak". Slot basina tek
    surec calisabilir; paralel kullanimda her is parcali baska slot alir.

    Args:
        pw: sync_playwright nesnesi.
        proxy_ayar: Playwright proxy sozlugu ya da None.
        olcek: Pencere olcusu.
        ua: User-Agent; None ise tarayicinin kendi degeri kalir.

    Returns:
        (baglam, tarayici) ikilisi.
    """
    slot = os.environ.get("TARAYICI_PROFIL", "ortak")
    dizin = PROFIL_KOK / slot
    dizin.mkdir(parents=True, exist_ok=True)
    ek = {
        "headless": True,
        "args": ["--disable-blink-features=AutomationControlled"],
        "locale": "tr-TR",
        "timezone_id": "Europe/Istanbul",
        "viewport": olcek,
        "proxy": proxy_ayar,
    }
    if ua:
        ek["user_agent"] = ua
    try:
        # Tam Chromium yeni headless modda calisir: UA'da HeadlessChrome kalmaz.
        baglam = pw.chromium.launch_persistent_context(
            str(dizin), channel="chromium", **ek
        )
    except Exception:  # noqa: BLE001
        # Tam surum yoksa varsayilan surucuye dusulur; kalici profil korunur.
        baglam = pw.chromium.launch_persistent_context(str(dizin), **ek)
    baglam.add_init_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    baglam.add_cookies(ONAY_CEREZLERI)
    return baglam, baglam.browser


def serp_oku(''',
)

kes(
    '''            tarayici = p.chromium.launch(headless=True, proxy=proxy_ayar)
            baglam = tarayici.new_context(
                locale="tr-TR", timezone_id="Europe/Istanbul",
                viewport=olcek, user_agent=ua,
            )
            baglam.add_cookies(ONAY_CEREZLERI)
            sayfa = baglam.new_page()''',
    '''            baglam, tarayici = _kalici_baglam(p, proxy_ayar, olcek, ua)
            sayfa = baglam.new_page()''',
)

YOL.write_text(METIN, encoding="utf-8", newline="\n")
print("ok: kalici baglam eklendi")
