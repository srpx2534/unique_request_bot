"""Deneme IP'sini konsola yazar (gecici)."""
from pathlib import Path

YOL = Path("worker/tarayici.py")
m = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")
eski = '''                if ip:
                    kullanilan.add(ip)'''
yeni = '''                if ip:
                    kullanilan.add(ip)
                _iz(f"deneme {deneme}: ip {ip or '(yok)'}")'''
if eski not in m:
    raise SystemExit("capa yok")
m = m.replace(eski, yeni, 1)
YOL.write_text(m, encoding="utf-8", newline="\n")
print("yazildi")