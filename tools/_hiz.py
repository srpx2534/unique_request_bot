"""429'da IP degistir, isinmayi kis (gecici)."""
from pathlib import Path

T = Path("worker/tarayici.py")
t = T.read_text(encoding="utf-8").replace("\r\n", "\n")
t = t.replace("DUVAR_DENEME = 1  # ayni IP'de israr etmek yavas: duvar gelince IP degisir",
              "DUVAR_DENEME = 0  # ayni IP'de hic denenmez: 429 alan IP birakilir", 1)

eski = '''    _iz("isinma basliyor")
    isinma_sayfasi = baglam.new_page()
    sonuc["isinma"] = isinma.tarayicida(isinma_sayfasi, aralik=isinma_aralik)["result"]
    _iz(f"isinma bitti: {sonuc['isinma']}")
    try:
        isinma_sayfasi.close()
    except Exception:  # noqa: BLE001
        pass
'''
yeni = '''    # Kabul gormus cerez seti varsa isinma atlanir: her hit'te 2-6 saniye ve
    # birkac yuz kilobayt proxy trafigi bosa gidiyordu.
    if guven.taze_mi():
        sonuc["isinma"] = "atlandi"
        _iz("isinma atlandi: guven cerezi var")
    else:
        _iz("isinma basliyor")
        isinma_sayfasi = baglam.new_page()
        sonuc["isinma"] = isinma.tarayicida(
            isinma_sayfasi, aralik=isinma_aralik, adet=1)["result"]
        _iz(f"isinma bitti: {sonuc['isinma']}")
        try:
            isinma_sayfasi.close()
        except Exception:  # noqa: BLE001
            pass
'''
if eski not in t:
    raise SystemExit("isinma capasi yok")
t = t.replace(eski, yeni, 1)
T.write_text(t, encoding="utf-8", newline="\n")

I = Path("worker/isinma.py")
i = I.read_text(encoding="utf-8").replace("\r\n", "\n")
i = i.replace('''    aralik: tuple[int, int] | None = None,
) -> dict:
    """Acik tarayici sayfasinda isinma yapar.''', '''    aralik: tuple[int, int] | None = None,
    adet: int | None = None,
) -> dict:
    """Acik tarayici sayfasinda isinma yapar.''', 1)
i = i.replace('''        aralik: Bekleme araligi; verilmezse ayardan okunur.''',
              '''        aralik: Bekleme araligi; verilmezse ayardan okunur.
        adet: Acilacak sayfa sayisi; verilmezse ayardan okunur.''', 1)
i = i.replace('''    for adres in sayfa_sec(r):''', '''    secilecek = sayfa_sec(r)
    if adet:
        secilecek = secilecek[:max(1, adet)]
    for adres in secilecek:''', 1)
I.write_text(i, encoding="utf-8", newline="\n")
print("yazildi")