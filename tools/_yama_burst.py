"""azami_sayfa havuzdan okunur; burst hedefi once tarayiciyla cozer."""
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
    open(yol, "w", encoding="utf-8", newline="").write(
        metin.replace("\n", "\r\n") if crlf else metin)
    print(f"ok: {ad}")


yama(
    "worker/havuz.py",
    '''def slug_bul(geo_kodu: int) -> str | None:''',
    '''AZAMI_SAYFA_VARSAYILAN = 3
AZAMI_SAYFA_UST = 10


def kelime_azami(kelime: str) -> int:
    """Kelimenin taranacak azami sayfa sayisini verir.

    Args:
        kelime: Kelime metni.

    Returns:
        1 ile 10 arasi sayi; kayit yoksa ya da okunamazsa varsayilan 3.
    """
    try:
        baglanti = _baglan()
    except Exception:  # noqa: BLE001
        return AZAMI_SAYFA_VARSAYILAN
    try:
        with baglanti.cursor() as imlec:
            imlec.execute(
                "SELECT azami_sayfa FROM keyword WHERE text = %s LIMIT 1", (kelime,))
            satir = imlec.fetchone()
            if satir and satir[0]:
                return max(1, min(AZAMI_SAYFA_UST, int(satir[0])))
            return AZAMI_SAYFA_VARSAYILAN
    except Exception:  # noqa: BLE001
        return AZAMI_SAYFA_VARSAYILAN
    finally:
        baglanti.close()


def slug_bul(geo_kodu: int) -> str | None:''',
    "kelime_azami",
)

yama(
    "worker/burst.py",
    '''    else:
        # Hedef adres bir kez çözülür: 100 hit için 1000 API isteği gitmesin.
        cozum = serp.serp_getir(sorgu, hedef_domain=hedef_domain, uule=uule)
        if cozum["result"] == "anahtar_yok":
            sonuc["result"] = "anahtar_yok"
            return sonuc
        if cozum["result"] not in ("ok", "not_found"):
            # Geçici API hatası (timeout, 429, 5xx): hedef yok sayılmaz ve
            # sayaç artmaz; yoksa tek bir 429 kelimeyi durdurabilirdi.
            sonuc["result"] = "serp_hata"
            sonuc["hata"] = cozum.get("mesaj", "")
            return sonuc
        if cozum["result"] == "not_found" or not cozum["position"]:
            # API listesi canli SERP'ten sapabiliyor (ayni kelimede bos liste
            # dondugu goruldu). Hedefi yok saymadan once tarayiciyla dogrulanir;
            # boylece tek bir API sapmasi kelimeyi durdurmaz.
            dogrula = tarayici.serp_oku(sorgu, domain=hedef_domain, azami=3)
            konum = next(
                (k["position"] for k in dogrula.get("organik") or []
                 if anahtar(str(k.get("link") or "")) == anahtar(hedef_domain)),
                None,
            )
            if konum:
                cozum = {**dogrula, "position": konum}
            elif dogrula["result"] in ("captcha", "error"):
                sonuc["result"] = "serp_hata"
                sonuc["hata"] = dogrula.get("mesaj", "")
                return sonuc
        if cozum["result"] == "not_found" or not cozum["position"]:''',
    '''    else:
        # Hedef adres bir kez çözülür: 100 hit için 1000 arama gitmesin.
        # Sıra tarayıcı önce: SERP API'si başka kohort döndürüyor ve tıklama
        # canlı sıralamada olmayan bir adrese gidiyordu.
        cozum = tarayici.serp_oku(
            sorgu, domain=hedef_domain, azami=havuz.kelime_azami(sorgu), sehir=geo_slug)
        if cozum["result"] in ("captcha", "error"):
            # Tarayıcı düştü: API yedeği yalnızca adresi çözmek için kullanılır.
            cozum = serp.serp_getir(sorgu, hedef_domain=hedef_domain, uule=uule)
        if cozum["result"] == "anahtar_yok":
            sonuc["result"] = "anahtar_yok"
            return sonuc
        if cozum["result"] not in ("ok", "not_found"):
            # Geçici hata (timeout, 429, 5xx): hedef yok sayılmaz ve sayaç
            # artmaz; yoksa tek bir 429 kelimeyi durdurabilirdi.
            sonuc["result"] = "serp_hata"
            sonuc["hata"] = cozum.get("mesaj", "")
            return sonuc
        konum = next(
            (k["position"] for k in cozum.get("organik") or []
             if tarayici._hedef_mi(str(k.get("link") or ""), hedef_domain)),
            None,
        )
        if konum:
            cozum["position"] = konum
        if cozum["result"] == "not_found" or not cozum["position"]:''',
    "hedef cozumu",
)

print("bitti")
