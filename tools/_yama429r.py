"""Hedef bulununca sonuc 'ok' olarak isaretlenir."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "tarayici.py"
ham = open(YOL, encoding="utf-8", newline="").read()
crlf = "\r\n" in ham
metin = ham.replace("\r\n", "\n")

eski = '''            _iz("hedef bulundu")
            return sonuc'''
yeni = '''            _iz("hedef bulundu")
            # Erken donus: `ok` yalniz dongu sonunda yaziliyordu, hedef bulunan
            # tur `error` sanilip cagiran tarafta cope atiliyordu.
            sonuc["result"] = "ok"
            return sonuc'''
adet = metin.count(eski)
if adet != 1:
    raise SystemExit(f"DURDU: {adet} eslesme")
yeni_metin = metin.replace(eski, yeni)
open(YOL, "w", encoding="utf-8", newline="").write(
    yeni_metin.replace("\n", "\r\n") if crlf else yeni_metin)
print("ok: erken donus")
