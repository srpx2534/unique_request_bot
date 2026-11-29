"""UA: HeadlessChrome yerine kurulu Chrome'un gercek surumu."""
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
    '''# Markali Chrome kanali kullanilirsa UA ezilmez: tarayici kendi UA'sini ve
# tutarli client hint'lerini yazar. Chromium build'ine dusulurse UA ezilir,
# cunku headless UA'sinda "HeadlessChrome" yaziyor ve Google bunu goruyor.
MASUSTU_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36")''',
    '''# Headless UA'sinda "HeadlessChrome" yaziyor; markali Chrome kanali bunu
# degistirmiyor (olculdu). UA, kurulu Chrome'un gercek surumuyle ezilir.


def _surum() -> tuple[str, str]:
    """Kurulu Chrome surumunu verir.

    Returns:
        (tam surum, ana surum); okunamazsa ("", "").
    """
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\\\\Google\\\\Chrome\\\\BLBeacon") as anahtar:
            tam = str(winreg.QueryValueEx(anahtar, "version")[0]).strip()
    except Exception:  # noqa: BLE001
        return "", ""
    ana = tam.split(".")[0]
    return (tam, ana) if ana.isdigit() else ("", "")


TAM_SURUM, ANA_SURUM = _surum()
MASUSTU_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              f"(KHTML, like Gecko) Chrome/{ANA_SURUM or \'157\'}.0.0.0 Safari/537.36")''',
    "ua sabiti",
)

degistir(
    '''    if surum:
        basliklar["sec-ch-ua"] = (
            f\'"Chromium";v="{surum}", "Google Chrome";v="{surum}", "Not/A)Brand";v="8"\')
        basliklar["sec-ch-ua-mobile"] = "?1" if mobil else "?0"''',
    '''    if surum:
        tam = TAM_SURUM or f"{surum}.0.0.0"
        basliklar["sec-ch-ua"] = (
            f\'"Chromium";v="{surum}", "Google Chrome";v="{surum}", "Not/A)Brand";v="8"\')
        basliklar["sec-ch-ua-full-version"] = f\'"{tam}"\'
        basliklar["sec-ch-ua-full-version-list"] = (
            f\'"Chromium";v="{tam}", "Google Chrome";v="{tam}", "Not/A)Brand";v="8.0.0.0"\')
        basliklar["sec-ch-ua-mobile"] = "?1" if mobil else "?0"''',
    "tam surum ipuclari",
)

cikti = metin.replace("\n", "\r\n") if crlf else metin
open(YOL, "w", encoding="utf-8", newline="").write(cikti)
print("bitti")
