"""Test duzeltmesi (gecici)."""
from pathlib import Path

YOL = Path("worker/test_tarayici.py")
m = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")
m = m.replace('''    assert sonuc["isinma"] == "atlandi"
    assert all("google" in adres for _, adres in olaylar)''',
              '''    assert sonuc["isinma"] == "atlandi"
    # Isinma sayfasi yok: yalniz arama gezinmeleri kalmali.
    goto_adresleri = [adres for tur, adres in olaylar if tur == "goto"]
    assert goto_adresleri
    assert all("google" in adres for adres in goto_adresleri)''', 1)
YOL.write_text(m, encoding="utf-8", newline="\n")
print("yazildi")