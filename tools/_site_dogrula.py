"""Site alan adi dogrulayicisi URL kabul etsin (gecici)."""
from pathlib import Path

YOL = Path("src/server/site.ts")
m = YOL.read_text(encoding="utf-8").replace("\r\n", "\n")

yardimci = '''/**
 * Girdiyi çıplak alan adına indirger.
 *
 * Panelden `https://sites.google.com/view/x` gibi tam adres yapıştırılabiliyor;
 * şema, `www`, yol ve sorgu atılır, yalnız host kalır.
 */
function host(ham: string): string {
  let s = ham.trim().toLowerCase();
  s = s.replace(/^[a-z][a-z0-9+.-]*:\\/\\//, "");
  s = s.replace(/^www\\./, "");
  return s.split(/[/?#]/)[0];
}

'''
m = m.replace("const alanAdi = z\n", yardimci + "const alanAdi = z\n", 1)

eski = '''  .min(3)
  .max(191)
  .regex(/^[a-z0-9.-]+\\.[a-z]{2,}$/i, "geçerli bir alan adı yaz");'''
yeni = '''  .transform(host)
  .pipe(
    z
      .string()
      .min(3)
      .max(191)
      .regex(/^[a-z0-9.-]+\\.[a-z]{2,}$/i, "geçerli bir alan adı yaz"),
  );'''
if eski not in m:
    raise SystemExit("capa bulunamadi")
m = m.replace(eski, yeni, 1)
YOL.write_text(m, encoding="utf-8", newline="\n")
print("yazildi")