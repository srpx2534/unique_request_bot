"""Testlerde guven sabitlenir (gecici)."""
from pathlib import Path

YOL = Path("worker/test_tarayici.py")
m = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")

if "taze_mi" not in m:
    m = m.replace('''        monkeypatch.setattr(tarayici.isinma, "acik", lambda: acik)''',
                  '''        # Guven dosyasi gercek olabilir; isinma testleri ondan etkilenmesin.
        monkeypatch.setattr(tarayici.guven, "taze_mi", lambda: False)
        monkeypatch.setattr(tarayici.isinma, "acik", lambda: acik)''', 1)
    m += '''

def test_guven_cerezi_varsa_isinma_atlanir(isinma_kur, monkeypatch):
    """Kabul gormus cerez seti varsa isinma atlanir, proxy trafigi bosa gitmez."""
    isinma_kur()
    monkeypatch.setattr(tarayici.guven, "taze_mi", lambda: True)
    olaylar: list = []
    sonuc = tarayici._tara(SahteBaglam(olaylar), "kelime", None, 1, _bos())

    assert sonuc["isinma"] == "atlandi"
    assert all("google" in adres for _, adres in olaylar)
'''
    YOL.write_text(m, encoding="utf-8", newline="\n")
    print("yazildi")
else:
    print("zaten var")