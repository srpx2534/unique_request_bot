"""Hedefin sarmalini ayni IP'den HTTP ile dener; pogo dahil."""

from __future__ import annotations

import pathlib
import sys
import urllib.parse

KOK = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from curl_cffi import requests  # noqa: E402

from worker import havuz, tarayici  # noqa: E402

KELIME = "erzurum escort"
DOMAIN = "cassiepotsuzukimorris.tumblr.com"
PROFIL = "chrome150"

secim = havuz.sec_mod(None, False, None)
if not secim:
    raise SystemExit("proxy yok")
PROXY = secim[1]
# Ayni IP'de kalinmasi icin secim sabitlenir: tarayici da bu proxy'yi kullanir.
havuz.sec_mod = lambda *a, **k: secim

bulunan = None
for deneme in range(1, 5):
    sonuc = tarayici.serp_oku(KELIME, DOMAIN, azami=1)
    print(f"deneme {deneme}: {sonuc['result']} bag={len(sonuc['organik'])}")
    for k in sonuc["organik"]:
        if DOMAIN in k["link"]:
            bulunan = (sonuc, k)
            break
    if bulunan:
        break

if not bulunan:
    raise SystemExit("hedef listede yok")
sonuc, kayit = bulunan
print("hedef sira:", kayit["position"], "sarmal:", kayit["sarmal"][:70] or "YOK")
if not kayit["sarmal"]:
    raise SystemExit("sarmal bos")

serp = sonuc["url"]
basliklar = {
    "referer": serp,
    "sec-fetch-site": "same-origin",
    "sec-fetch-mode": "navigate",
    "sec-fetch-user": "?1",
    "sec-fetch-dest": "document",
    "upgrade-insecure-requests": "1",
    "accept-language": "tr-TR,tr;q=0.9,en;q=0.8",
}
with requests.Session(impersonate=PROFIL) as oturum:
    r = oturum.get(kayit["sarmal"], proxy=PROXY, headers=basliklar,
                   allow_redirects=True, timeout=35)
    print("tik:", r.status_code, len(r.content), "son:", r.url[:90])
    print("zincir:", [h.status_code for h in r.history])
    p = oturum.get(serp, proxy=PROXY, headers={"referer": kayit["link"]},
                   allow_redirects=True, timeout=35)
    print("pogo:", p.status_code, len(p.content))
