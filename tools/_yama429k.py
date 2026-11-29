"""Hedef eslesmesi: yol yalniz sites.google.com'da zorunlu."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "tarayici.py"
ham = open(YOL, encoding="utf-8", newline="").read()
crlf = "\r\n" in ham
metin = ham.replace("\r\n", "\n")

eski = '''    a, h = anahtar(link), anahtar(domain)
    if not a or not h:
        return False
    return a == h or a.endswith("." + h) or a.startswith(h + "/")'''
yeni = '''    a, h = anahtar(link), anahtar(domain)
    if not a or not h:
        return False
    if a == h or a.endswith("." + h) or a.startswith(h + "/"):
        return True
    # `sites.google.com` tum siteleri ayni host'ta topluyor, orada yol ayirt
    # edicidir. Diger alan adlarinda host eslesmesi yeterlidir (or. tumblr
    # blogu: hedef blogun kendisidir, tek tek yazilar degil).
    a_host, h_host = a.split("/")[0], h.split("/")[0]
    if h_host == "sites.google.com":
        return False
    return a_host == h_host or a_host.endswith("." + h_host)'''
adet = metin.count(eski)
if adet != 1:
    raise SystemExit(f"DURDU: {adet} eslesme")
yeni_metin = metin.replace(eski, yeni)
open(YOL, "w", encoding="utf-8", newline="").write(
    yeni_metin.replace("\n", "\r\n") if crlf else yeni_metin)
print("ok: hedef eslesmesi")
