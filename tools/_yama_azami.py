"""azami_sayfa: sema dogrulamasi, ekleme, guncelleme, liste."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def yama(dosya, eski, yeni, ad):
    yol = KOK / dosya
    ham = open(yol, encoding="utf-8", newline="").read()
    crlf = "\r\n" in ham
    metin = ham.replace("\r\n", "\n")
    adet = metin.count(eski)
    if adet != 1:
        raise SystemExit(f"DURDU: {ad} -> {adet} eslesme (1 olmali)")
    metin = metin.replace(eski, yeni)
    open(yol, "w", encoding="utf-8", newline="").write(
        metin.replace("\n", "\r\n") if crlf else metin)
    print(f"ok: {ad}")


yama(
    "src/server/kelime_ortak.ts",
    '''export const SAYFA_UST = 200;''',
    '''export const SAYFA_UST = 200;
// Kelime basina taranacak azami sonuc sayfasi (1 sayfa = 10 sonuc).
export const SAYFA_SAYISI_VARSAYILAN = 3;
export const SAYFA_SAYISI_UST = 10;''',
    "sabitler",
)

yama(
    "src/server/kelime_ortak.ts",
    '''    volume: z.number().int().positive().nullable().optional(),
    mobil: z.boolean().optional(),
  })''',
    '''    volume: z.number().int().positive().nullable().optional(),
    mobil: z.boolean().optional(),
    azami_sayfa: z.number().int().min(1).max(SAYFA_SAYISI_UST).optional(),
  })''',
    "ekleme semasi",
)

yama(
    "src/server/kelime_ortak.ts",
    '''  volume: z.number().int().positive().nullable().optional(),
  mobil: z.boolean().optional(),
});''',
    '''  volume: z.number().int().positive().nullable().optional(),
  mobil: z.boolean().optional(),
  azami_sayfa: z.number().int().min(1).max(SAYFA_SAYISI_UST).optional(),
});''',
    "guncelleme semasi",
)

yama(
    "src/server/kelime.ts",
    '''  SAYFA_UST, SAYFA_VARSAYILAN, eklemeSemasi, geoUret, guncellemeSemasi, kimlik,
} from "./kelime_ortak.js";''',
    '''  SAYFA_SAYISI_VARSAYILAN, SAYFA_UST, SAYFA_VARSAYILAN,
  eklemeSemasi, geoUret, guncellemeSemasi, kimlik,
} from "./kelime_ortak.js";''',
    "import",
)

yama(
    "src/server/kelime.ts",
    '''        "INSERT INTO keyword (site_id, text, geo_scope, home_geo, tier, volume, mobil) VALUES (?, ?, ?, ?, ?, ?, ?)",
        [govde.site_id, govde.kelime, govde.kapsam, govde.il ?? null, govde.tier ?? null, govde.volume ?? null, govde.mobil ? 1 : 0],''',
    '''        "INSERT INTO keyword (site_id, text, geo_scope, home_geo, tier, volume, mobil, azami_sayfa) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [govde.site_id, govde.kelime, govde.kapsam, govde.il ?? null, govde.tier ?? null,
         govde.volume ?? null, govde.mobil ? 1 : 0,
         govde.azami_sayfa ?? SAYFA_SAYISI_VARSAYILAN],''',
    "ekleme sorgusu",
)

yama(
    "src/server/kelime.ts",
    '''  if (govde.mobil !== undefined) {
    alanlar.push("mobil = ?");
    degerler.push(govde.mobil ? 1 : 0);
  }''',
    '''  if (govde.mobil !== undefined) {
    alanlar.push("mobil = ?");
    degerler.push(govde.mobil ? 1 : 0);
  }
  if (govde.azami_sayfa !== undefined) {
    alanlar.push("azami_sayfa = ?");
    degerler.push(govde.azami_sayfa);
  }''',
    "guncelleme alani",
)

yama(
    "src/server/kelime.ts",
    '''"SELECT id, site_id, text, tier, volume, mobil, state FROM keyword WHERE id = ?"''',
    '''"SELECT id, site_id, text, tier, volume, mobil, azami_sayfa, state FROM keyword WHERE id = ?"''',
    "guncelleme yaniti",
)

yama(
    "src/server/kelime_liste.ts",
    '''`SELECT k.id, k.site_id, s.domain, k.text, k.geo_scope, k.home_geo, k.tier, k.mobil, k.state,''',
    '''`SELECT k.id, k.site_id, s.domain, k.text, k.geo_scope, k.home_geo, k.tier, k.mobil,
            k.azami_sayfa, k.state,''',
    "liste sorgusu",
)

print("bitti")
