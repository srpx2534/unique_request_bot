"""gs_lcrp: istemci baglami; gercek kohortu ve duvarsiz akisi veriyor."""
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
YOL = KOK / "worker" / "tarayici.py"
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
    '''UULE = os.environ.get("TARAYICI_UULE") or "0"''',
    '''UULE = os.environ.get("TARAYICI_UULE") or "0"
# Istemci baglami. Google bunu gorunce aramayi gercek Chrome kohortunda
# yapiyor: olculdu, 4/4 kosuda hedef listede ve hic duvar yok. Cok guncel bir
# deger degilse `TARAYICI_GS_LCRP` ile degistirilir, `0` ile kapatilir.
GS_LCRP = os.environ.get("TARAYICI_GS_LCRP") or "EgZjaHJvbWUyBggAEEUYOdIBCDMzODlqMGo3qAIAsAIA"''',
    "gs_lcrp sabiti",
)

degistir(
    '''        if uule:
            adres += f"&uule={uule}"''',
    '''        if uule:
            adres += f"&uule={uule}"
        if GS_LCRP and GS_LCRP != "0":
            adres += f"&gs_lcrp={GS_LCRP}"''',
    "gs_lcrp ekleme",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
