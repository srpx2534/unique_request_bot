"""Zehir dedektoru testleri.

Anahtar kelime koda gomulmez: `TEST_KELIME` ortam degiskeninden okunur, yoksa
testler atlanir.
"""

import os

import pytest

from worker import zehir


@pytest.fixture(scope="module")
def kelime():
    """Ortamdan gelen anahtar kelime."""
    deger = (os.environ.get("TEST_KELIME") or "").strip()
    if not deger:
        pytest.skip("TEST_KELIME tanimli degil")
    return deger


def _kayit(baslik="", link="https://ornek.com/"):
    return {"baslik": baslik, "link": link}


def test_uygun_liste_temiz(kelime):
    kayitlar = [
        _kayit(kelime.title()),
        _kayit("Baska sehir rehberi"),
    ]
    assert zehir.zehirli_mi(kelime, kayitlar) is False


def test_alakasiz_liste_zehirli(kelime):
    kayitlar = [
        _kayit("Spotify Premium indir"),
        _kayit("Instagram takipci"),
    ]
    assert zehir.zehirli_mi(kelime, kayitlar) is True


def test_adreste_gecmesi_yeter(kelime):
    kayitlar = [_kayit("Ana sayfa", "https://erzumescortr.com/")]
    assert zehir.zehirli_mi(kelime, kayitlar) is False


def test_turkce_buyuk_harf_eslesir():
    kayitlar = [_kayit("ISTANBUL ESKORT")]
    assert zehir.zehirli_mi("istanbul escort", kayitlar) is False


def test_parca_yoksa_temiz_sayilir(kelime):
    assert zehir.zehirli_mi("ve ile", [_kayit("alakasiz")]) is False
    assert zehir.zehirli_mi(kelime, []) is False


def test_durak_kelime_parca_olmaz(kelime):
    parcalar = zehir.parcalar(kelime)
    assert parcalar
    assert "ve" not in parcalar
    assert all(p in kelime.lower() for p in parcalar)


def test_ilk_on_disinda_kalan_bakilmaz(kelime):
    kayitlar = [_kayit("alakasiz") for _ in range(12)]
    kayitlar.append(_kayit(kelime))
    assert zehir.zehirli_mi(kelime, kayitlar) is True