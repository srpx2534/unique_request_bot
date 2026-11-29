"""Google sites yolunu korur, eslestirmeyi anahtara cevirir (gecici)."""
from pathlib import Path

S = Path("src/server/site.ts")
s = S.read_text(encoding="utf-8").replace("\r\n", "\n")

eski_host = '''function host(ham: string): string {
  let s = ham.trim().toLowerCase();
  s = s.replace(/^[a-z][a-z0-9+.-]*:\\/\\//, "");
  s = s.replace(/^www\\./, "");
  return s.split(/[/?#]/)[0];
}'''
yeni_host = '''function host(ham: string): string {
  let s = ham.trim().toLowerCase();
  s = s.replace(/^[a-z][a-z0-9+.-]*:\\/\\//, "");
  s = s.replace(/^www\\./, "");
  const kes = s.search(/[?#]/);
  if (kes >= 0) s = s.slice(0, kes);
  const egik = s.indexOf("/");
  if (egik < 0) return s;
  const ad = s.slice(0, egik);
  const yol = s.slice(egik).replace(/\\/+$/, "");
  // Yol yalniz Google Sites'ta anlamli: her sayfa ayri sonuctur.
  return ad.endsWith(".google.com") ? ad + yol : ad;
}'''
if eski_host not in s:
    raise SystemExit("host capasi yok")
s = s.replace(eski_host, yeni_host, 1)
s = s.replace('.regex(/^[a-z0-9.-]+\\.[a-z]{2,}$/i, "geçerli bir alan adı yaz"),',
              '.regex(/^[a-z0-9.-]+\\.[a-z]{2,}(\\/[a-z0-9._~:@%+-]+)*$/i, "geçerli bir alan adı yaz"),', 1)
S.write_text(s, encoding="utf-8", newline="\n")

O = Path("worker/olcum_a.py")
a = O.read_text(encoding="utf-8").replace("\r\n", "\n")
a = a.replace("aranan = kok(domain)", "aranan = anahtar(domain)", 1)
a = a.replace('if kok(str(kayit.get("link") or "")) == aranan:',
              'if anahtar(str(kayit.get("link") or "")) == aranan:', 1)
O.write_text(a, encoding="utf-8", newline="\n")

T = Path("worker/tarayici.py")
t = T.read_text(encoding="utf-8").replace("\r\n", "\n")
t = t.replace('kok(str(k["link"])) == kok(domain)', 'anahtar(str(k["link"])) == anahtar(domain)', 1)
T.write_text(t, encoding="utf-8", newline="\n")
print("yazildi")