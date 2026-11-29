"""Kelime formuna maksimum sayfa alani."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "src" / "web" / "sayfa" / "kelimeler.tsx"
ham = open(YOL, encoding="utf-8", newline="").read()
crlf = "\r\n" in ham
metin = ham.replace("\r\n", "\n")


def degistir(eski, yeni, ad):
    global metin
    adet = metin.count(eski)
    if adet != 1:
        raise SystemExit(f"DURDU: {ad} -> {adet} eslesme (1 olmali)")
    metin = metin.replace(eski, yeni)
    print(f"ok: {ad}")


degistir(
    '''  mobil: number;
  state: string;''',
    '''  mobil: number;
  azami_sayfa: number;
  state: string;''',
    "tip",
)

degistir(
    '''  const [mobil, setMobil] = useState(false);''',
    '''  const [mobil, setMobil] = useState(false);
  // Kac sonuc sayfasi taransin; sunucu 1-10 arasina kirpar, varsayilan 3.
  const [sayfa, setSayfa] = useState("3");''',
    "durum",
)

degistir(
    '''          <label className="w-32 text-sm">
            <span className="text-solgun">Aylık hacim</span>''',
    '''          <label className="w-28 text-sm">
            <span className="text-solgun">Maks. sayfa</span>
            <Girdi value={sayfa} onChange={(o) => setSayfa(o.target.value)} className="mt-1" />
          </label>
          <label className="w-32 text-sm">
            <span className="text-solgun">Aylık hacim</span>''',
    "form alani",
)

degistir(
    '''volume: hacim ? Number(hacim) : null, mobil } },''',
    '''volume: hacim ? Number(hacim) : null, mobil, azami_sayfa: Math.min(10, Math.max(1, Number(sayfa) || 3)) } },''',
    "gonderim",
)

degistir(
    '''<th>Hacim</th><th>Mod</th><th>Durum</th>''',
    '''<th>Hacim</th><th>Mod</th><th>Sayfa</th><th>Durum</th>''',
    "tablo basligi",
)

degistir(
    '''                  <td>
                    <div className="flex flex-col items-start gap-1">''',
    '''                  <td className="text-solgun">{k.azami_sayfa}</td>
                  <td>
                    <div className="flex flex-col items-start gap-1">''',
    "tablo hucresi",
)

degistir(
    '''            <div className="flex gap-2">
              <Dugme disabled={islem.isPending}
                onClick={() => islem.mutate({ yol: `/kelime/${duzenlenen.id}`, yontem: "PATCH", govde: { kelime: duzenlenen.text, volume: duzenlenen.volume, mobil: duzenlenen.mobil === 1 } })}>''',
    '''            <label className="block text-sm">
              <span className="text-solgun">Maks. sayfa (1-10)</span>
              <Girdi value={duzenlenen.azami_sayfa} className="mt-1"
                onChange={(o) => setDuzenlenen({ ...duzenlenen, azami_sayfa: Math.min(10, Math.max(1, Number(o.target.value) || 3)) })} />
            </label>
            <div className="flex gap-2">
              <Dugme disabled={islem.isPending}
                onClick={() => islem.mutate({ yol: `/kelime/${duzenlenen.id}`, yontem: "PATCH", govde: { kelime: duzenlenen.text, volume: duzenlenen.volume, mobil: duzenlenen.mobil === 1, azami_sayfa: duzenlenen.azami_sayfa } })}>''',
    "duzenleme alani",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
