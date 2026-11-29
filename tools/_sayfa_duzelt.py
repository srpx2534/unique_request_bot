"""Sayfalama ve bekleme duzeltmesi (gecici)."""
from pathlib import Path

YOL = Path("worker/tarayici.py")
m = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")

yardimci = '''def _sonuc_bekle(sayfa, en_az: int = 6, ms: int = 15_000) -> bool:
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


'''
m = m.replace("\ndef _tara(", "\n" + yardimci + "def _tara(", 1)

eski_bekle = '''        try:
            _iz(f"sayfa {sira + 1}: rso bekleniyor")
            sayfa.wait_for_selector("#rso", timeout=15_000)
            sayfa.wait_for_load_state("networkidle", timeout=15_000)
        except Exception:  # noqa: BLE001
            pass
        _iz(f"sayfa {sira + 1}: rso hazir")
        if not _bekle(sayfa, BEKLEME_MS):
            _iz(f"sayfa {sira + 1}: sayfa kapandi")
            break
'''
yeni_bekle = '''        _iz(f"sayfa {sira + 1}: liste bekleniyor")
        hazir = _sonuc_bekle(sayfa)
        if not hazir and sira > 0:
            # "Sonraki" yarim kaldiysa adresle bir kez daha denenir.
            _iz(f"sayfa {sira + 1}: liste gelmedi, adresle")
            yanit = _git(sayfa, adres)
            hazir = _sonuc_bekle(sayfa)
        _iz(f"sayfa {sira + 1}: liste {'hazir' if hazir else 'yok'}")
        if not hazir and not _bekle(sayfa, BEKLEME_MS):
            _iz(f"sayfa {sira + 1}: sayfa kapandi")
            break
'''
if eski_bekle not in m:
    raise SystemExit("bekleme capasi yok")
m = m.replace(eski_bekle, yeni_bekle, 1)

eski_bos = '''        if not adresler:
            # Bos sayfa taramayi erken kesiyordu (429 ya da gec yukleme): bir
            # kez daha denenir, yine bossa durulur.
            if not _bekle(sayfa, 2_500):
                _iz(f"sayfa {sira + 1}: sayfa kapandi (bos)")
                break
            _iz(f"sayfa {sira + 1}: bos, yeniden git")
            yanit = _git(sayfa, adres)
            try:
                _iz(f"sayfa {sira + 1}: rso tekrar bekleniyor")
                sayfa.wait_for_selector("#rso", timeout=10_000)
            except Exception:  # noqa: BLE001
                pass
            if not _bekle(sayfa, BEKLEME_MS):
                break
            adresler = sayfa.eval_on_selector_all("a[href]", AYIKLA_JS)
            _iz(f"sayfa {sira + 1}: ham (tekrar) {len(adresler)}")
            if not adresler:
                _iz(f"sayfa {sira + 1}: bos, duruluyor")
                break
'''
yeni_bos = '''        if not adresler:
            _iz(f"sayfa {sira + 1}: bos, yeniden git")
            yanit = _git(sayfa, adres)
            _sonuc_bekle(sayfa)
            adresler = sayfa.eval_on_selector_all("a[href]", AYIKLA_JS)
            _iz(f"sayfa {sira + 1}: ham (tekrar) {len(adresler)}")
            if not adresler:
                _iz(f"sayfa {sira + 1}: bos, duruluyor")
                break
'''
if eski_bos not in m:
    raise SystemExit("bos capasi yok")
m = m.replace(eski_bos, yeni_bos, 1)

eski_son = '''        sayfa.wait_for_url(lambda adres: adres != eski, timeout=15_000)
        return True'''
yeni_son = '''        sayfa.wait_for_url(lambda adres: adres != eski, timeout=15_000)
        # Gercek sayfalama `start=` uretir; uretmediyse cagiran adrese duser.
        return "start=" in sayfa.url'''
if eski_son not in m:
    raise SystemExit("sonraki capasi yok")
m = m.replace(eski_son, yeni_son, 1)

YOL.write_text(m, encoding="utf-8", newline="\n")
print("yazildi")