"""Havuz: karantinadakiler yedek; proxy yoksa kelime durdurulmaz."""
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
    '''def _aday_sorgusu(geo_kodu: int | None) -> str:''',
    '''def _aday_sorgusu(geo_kodu: int | None, yedek: bool = False) -> str:''',
    "sorgu imzasi",
)

yama(
    "worker/havuz.py",
    '''    kosullar = [
        "kind = %s",
        "state = 'active'",
        # Ya tam kimlik ya hiç kimlik: yarım kimlikli satır işe yaramaz.
        "((kullanici IS NOT NULL AND sifre IS NOT NULL)"
        " OR (kullanici IS NULL AND sifre IS NULL))",
        "gateway IS NOT NULL",
        "(quarantine_until IS NULL OR quarantine_until < NOW(3))",
        # Kotasi dolmus saglayici yeni hit almaz; kota yoksa hep uygundur.
        "(quota_bytes IS NULL OR bytes_month < quota_bytes)",
    ]''',
    '''    kosullar = ["kind = %s"]
    # Yedek turda karantinadakiler de aday olur: tek saglayici karantinaya
    # girince havuz tamamen kapaniyor ve burst'ler proxy'siz cikiyordu.
    kosullar.append("state IN ('active', 'quarantine')" if yedek else "state = 'active'")
    # Ya tam kimlik ya hiç kimlik: yarım kimlikli satır işe yaramaz.
    kosullar.append(
        "((kullanici IS NOT NULL AND sifre IS NOT NULL)"
        " OR (kullanici IS NULL AND sifre IS NULL))")
    kosullar.append("gateway IS NOT NULL")
    if not yedek:
        kosullar.append("(quarantine_until IS NULL OR quarantine_until < NOW(3))")
    # Kotasi dolmus saglayici yeni hit almaz; kota yoksa hep uygundur.
    kosullar.append("(quota_bytes IS NULL OR bytes_month < quota_bytes)")''',
    "kosullar",
)

yama(
    "worker/havuz.py",
    '''        + " ORDER BY (ulke = 'TR') DESC, -LOG(RAND()) / weight LIMIT 1"''',
    '''        + (" ORDER BY (state = 'active') DESC, (ulke = 'TR') DESC,"
           " -LOG(RAND()) / GREATEST(weight, 1) LIMIT 1" if yedek
           else " ORDER BY (ulke = 'TR') DESC, -LOG(RAND()) / weight LIMIT 1")''',
    "siralama",
)

yama(
    "worker/havuz.py",
    '''            for kod in kodlar:
                # İl hedefli denemede kimse yoksa ulusal sorguya düşülür (C17).
                for tur in sira:
                    sorgu = _aday_sorgusu(kod)
                    parametreler = (tur, kod) if kod is not None else (tur,)
                    imlec.execute(sorgu, parametreler)
                    kayit = imlec.fetchone()
                    if kayit:
                        saglayici_id, ad, gateway, kullanici, sifre, ulke = kayit
                        mod = "city" if kod else ("tr_fallback" if ulke == "TR" else "yabanci")
                        # Yabanci cikista ulke parametresi saglayicinin kendi ulkesi
                        # olur; TR yollarinda sabit TR yazilir (C40). Ulke yoksa
                        # parametre hic yazilmaz, karari saglayici verir.
                        cikis_ulke = "TR" if mod in ("city", "tr_fallback") else ulke
                        return saglayici_id, proxy.dize(
                            gateway, kullanici, sifre, cikis_ulke,
                            geo_slug, bicim=proxy.bicim_bul(ad)
                        ), mod, tur''',
    '''            # Once aktifler; havuz bossa ikinci tur karantinadakileri dener.
            for yedek in (False, True):
                for kod in kodlar:
                    # İl hedefli denemede kimse yoksa ulusal sorguya düşülür (C17).
                    for tur in sira:
                        sorgu = _aday_sorgusu(kod, yedek)
                        parametreler = (tur, kod) if kod is not None else (tur,)
                        imlec.execute(sorgu, parametreler)
                        kayit = imlec.fetchone()
                        if kayit:
                            saglayici_id, ad, gateway, kullanici, sifre, ulke = kayit
                            mod = "city" if kod else (
                                "tr_fallback" if ulke == "TR" else "yabanci")
                            # Yabanci cikista ulke parametresi saglayicinin kendi
                            # ulkesi olur; TR yollarinda sabit TR yazilir (C40).
                            cikis_ulke = "TR" if mod in ("city", "tr_fallback") else ulke
                            return saglayici_id, proxy.dize(
                                gateway, kullanici, sifre, cikis_ulke,
                                geo_slug, bicim=proxy.bicim_bul(ad)
                            ), mod, tur''',
    "yedek tur",
)

yama(
    "worker/burst.py",
    '''    if atilan and sonuc["ok"] == 0:
        saglik_db.saglayici_yok_dur(sorgu, hedef_domain)''',
    '''    proxy_yok = sum(1 for h in sonuc["hits"] if h.get("mesaj") == "proxy yok")
    # Hepsi "proxy yok" ise sorun sitede degil havuzda: kelime durdurulmaz,
    # yoksa tek bir havuz boslugunda kelime kalici olarak duruyordu.
    if atilan and sonuc["ok"] == 0 and proxy_yok < atilan:
        saglik_db.saglayici_yok_dur(sorgu, hedef_domain)''',
    "kelime durdurma",
)

print("bitti")
