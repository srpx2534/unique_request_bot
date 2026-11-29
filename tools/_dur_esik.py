"""Hedef yok kararini dogrular, saglayiciyi olumecek kadar kapatmaz (gecici)."""
from pathlib import Path

B = Path("worker/burst.py")
b = B.read_text(encoding="utf-8").replace("\r\n", "\n")
b = b.replace("from worker import cookie, fingerprint, havuz, saglik, saglik_db, serp",
              "from worker import cookie, fingerprint, havuz, saglik, saglik_db, serp, tarayici", 1)
b = b.replace("from worker.burst_hit import sayaclar, tek_hit",
              "from worker.burst_hit import sayaclar, tek_hit\nfrom worker.serp_ortak import anahtar", 1)

eski = '''        if cozum["result"] == "not_found" or not cozum["position"]:
            sonuc["result"] = "hedef_yok"'''
yeni = '''        if cozum["result"] == "not_found" or not cozum["position"]:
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
        if cozum["result"] == "not_found" or not cozum["position"]:
            sonuc["result"] = "hedef_yok"'''
if eski not in b:
    raise SystemExit("burst capasi yok")
b = b.replace(eski, yeni, 1)
B.write_text(b, encoding="utf-8", newline="\n")

S = Path("worker/saglik_db.py")
s = S.read_text(encoding="utf-8").replace("\r\n", "\n")
s = s.replace("HATA_ESIGI = 3", "HATA_ESIGI = 5", 1)
s = s.replace('''            imlec.execute(
                "UPDATE provider SET state = 'disabled', hata_sayac = 0 WHERE id = %s",
                (saglayici_id,),
            )''', '''            # `disabled` tek saglayicida sistemi tamamen durduruyordu; agirlik
            # 1'e dusurulup acik birakilir, basarili hit agirligi geri verir.
            imlec.execute(
                "UPDATE provider SET hata_sayac = 0, weight = 1 WHERE id = %s",
                (saglayici_id,),
            )''', 1)
s = s.replace('''          f"saglayici {saglayici_id} calismiyor · {HATA_ESIGI} ardisik hata")''',
              '''          f"saglayici {saglayici_id} zayifladi · {HATA_ESIGI} ardisik hata")''', 1)
s = s.replace('''                "UPDATE provider SET hata_sayac = 0 WHERE id = %s AND hata_sayac > 0",''',
              '''                "UPDATE provider SET hata_sayac = 0, weight = IF(weight < 100, 100, weight)"
                " WHERE id = %s AND hata_sayac > 0",''', 1)
S.write_text(s, encoding="utf-8", newline="\n")
print("yazildi")