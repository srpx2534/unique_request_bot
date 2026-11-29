import pathlib

yol = pathlib.Path("worker/test_havuz.py")
metin = yol.read_text(encoding="utf-8")
eski = """    def aday(kod):
        sira.append(kod)
        return "SELECT 1"
"""
yeni = """    def aday(kod, yedek=False):
        # Yedek tur ayni kodu tekrar sorar; sira izi yalniz normal turu tutar.
        if not yedek:
            sira.append(kod)
        return "SELECT 1"
"""
adet = metin.count(eski)
assert adet == 1, f"beklenen 1, bulunan {adet}"
yol.write_text(metin.replace(eski, yeni), encoding="utf-8", newline="\n")
print("ok: _sira_izle taklidi yedek parametresini kabul ediyor")
