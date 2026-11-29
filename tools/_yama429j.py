"""Liste oturmasi ve hedef eslesmesi."""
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
    '''def _duvar_mi(sayfa, yanit) -> bool:''',
    '''def _hedef_mi(link: str, domain: str) -> bool:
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
    return a == h or a.endswith("." + h) or a.startswith(h + "/")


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


def _duvar_mi(sayfa, yanit) -> bool:''',
    "yardimcilar",
)

degistir(
    '''        _iz(f"sayfa {sira + 1}: liste {'hazir' if hazir else 'yok'}")''',
    '''        if hazir:
            _iz(f"sayfa {sira + 1}: liste oturuyor")
            _iz(f"sayfa {sira + 1}: oturdu {_liste_otur(sayfa)}")
        _iz(f"sayfa {sira + 1}: liste {'hazir' if hazir else 'yok'}")''',
    "liste oturmasi",
)

degistir(
    '''        if domain and any(
            anahtar(str(k["link"])) == anahtar(domain) for k in sonuc["organik"]
        ):''',
    '''        if domain and any(
            _hedef_mi(str(k["link"]), domain) for k in sonuc["organik"]
        ):''',
    "hedef eslesmesi",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
