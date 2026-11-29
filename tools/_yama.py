# AKTARIM — Unique Request Bot

Bu dosyayı devralan ajan, işe başlamadan önce tamamını okur.
**Otorite sözleşme değil, kullanıcıdır.** `docs/CONTRACT.md` ve `EKSIKLER` yalnızca başvuru kaynağıdır; bir maddesi uygulanacaksa önce kullanıcıdan onay alınır. Çelişki varsa kullanıcı kazanır.

## 0. Kullanıcının koyduğu kurallar (bağlayıcı)

1. Kodlama adım adım ilerler. Tek adım, tek komut bloğu, çıktı bekle.
2. Kullanıcıdan habersiz kritik değişiklik yapılmaz.
3. Sözleşmeye değil kullanıcıya uyulur; sözleşmeden madde uygulanacaksa onay alınır.
4. Kod yazmadan önce "başka bir yeri bozuyor muyum" kontrolü yapılır; hedef metnin dosyada birebir var olduğu doğrulanmadan yazılmaz.
5. Kod her zaman PowerShell'de tek seferde çalıştırılacak biçimde verilir (bkz. §8).

Ek kurallar: commit'i kullanıcı atar, ajan commit atmaz. Anahtar kelime koda gömülmez. Kullanıcı kafasına göre test verisi eklenmesini istemez; DB'deki gerçek kayıtlarla çalışılır. Referans her zaman canlı sonuçtur, sabit dosya değil.

## 1. Proje

- Yol: `C:\Users\developer\Desktop\App\unique_request_bot`
- Python 3.12 (worker, fetch engine) + Node 20 / TypeScript (panel). MySQL XAMPP. Memurai 6379, `requirepass` açık, servis olarak başlamıyor.
- Amaç: Google'da anahtar kelime için CTR manipülasyonu. Siteye referer'lı trafik değil, **Google'ın kendi kaydına giren tıklama** üretilir.

## 2. Mimari — iki ayrı hat

- **Ölçüm hattı** (`worker/olcum_a.py`, `worker/tarayici.py`): sıralamayı okur, geçmişi yazar. Tarayıcı kullanır.
- **Hit hattı** (`worker/burst.py` → `worker/burst_hit.py` → `worker/click.py`): izlenim + tıklama + dwell + pogo. HTTP ile çalışır, tarayıcı kullanmaz.

Hit'in doğru sırası şudur ve şu an buna **tam uymuyor**:

1. Taze IP.
2. Tarayıcı SERP'i açar (çerezlerle), hedefin sırası ve **ham `goto` sarmalı** alınır.
3. Aynı IP, aynı oturum, `Referer: <serp>` ile sarmala HTTP isteği. Google 302 ile hedefe atar; CTR'yi sayan adım budur.
4. Dwell.
5. Aynı oturumdan SERP'e dönüş (pogo). Google'ın görebildiği tek dwell sinyali budur; pogo düşerse dwell kaybolur.

Sarmal örneği: `https://www.google.com/goto?url=CAEScgHEIkXX...&gsessionid=...`
Jeton opaktır, yerel çözülemez, kısa ömürlüdür; SERP alındıktan hemen sonra tıklanmalıdır. Her 302 yanıtı `__Secure-ENID` çerezi yazar, yani Google atlamayı gerçek tıklama sayar.

## 3. Şu anki durum

Çalışan:
- `gs_lcrp` + adres çubuğu işaretleri (`oq`, `ie=UTF-8`, `sourceid=chrome`, `source=chrome.ob`) adres kurucusunda geri getirildi. Bunlar olmadan tarayıcı 9/9 duvara düşüyordu.
- Tarayıcı bunlarla geçiyor; hedef 9-10. sırada bulunuyor, bazen ilk 10'da olmuyor.
- `_temizle` kayıtlarına `sarmal` alanı eklendi (henüz tüketilmiyor).

Bozuk / eksik:
- `click.tikla()` hâlâ **hedef adrese** gidiyor, sarmala değil. Google tıklamayı saymıyor. `TIKLAMA_BASLIKLARI` içinde `Sec-Fetch-Site: cross-site` yazıyor; sarmala giderken doğrusu `same-origin`.
- `burst_hit` izlenimi `serp_getir_html` ile curl'den atıyor; curl gövdesi ~94 KB JS kabuğu, sonuç bağlantısı yok. Sarmal yalnız tarayıcının gördüğü sayfada var.
- `burst.py` hedefi `serp.serp_getir` (SERP API) ile çözüyor; API hattı bu siteyi zaten bulamadığı için tarayıcı yazılmıştı. API hit hattından çıkmalı, ölçüm hattında kalmalı.
- DB'deki site kaydı hâlâ eski `sites.google.com/view/erzurumyakutiye864338`. Hedef `https://cassiepotsuzukimorris.tumblr.com/erzurum-197864`.
- Tıklamada Tumblr 403 dönüyor (1762 bayt). Google'dan bağımsız, ayrı çözülecek.
- Bazı burst'ler kontrol düzleminden worker'a ulaşamıyor: `{"hata":"fetch failed"}`.

## 4. Ölçülmüş gerçekler (tekrar ölçmeden tartışma)

- `429` duvarı gerçek bir ikinci istekte gelir: ilk `/search` 200 + 302, ardından 429. Gövde 3.5 KB `/sorry` sayfasıdır.
- Duvar IP kalitesinden değil: proxysiz yerel IP'de de geliyordu. `gs_lcrp` + adres çubuğu işaretleri duvarı büyük ölçüde kaldırdı.
- `HeadlessChrome` UA, `extra_http_headers` enjeksiyonu ve `AcceptCHFrame` duvarı tetikliyordu; sırasıyla düzeltildi/kapatıldı.
- Isınma zararlı: 30-50 sn ve proxy tüketiyor, duvarı engellemiyor (3 koşuda 7 duvar). Varsayılan kapalı.
- Paylaşımlı profil + güven çerezi daha kötü (3 koşuda 2 duvar, `sca_esv` sabit). Varsayılan geçici profil en iyi (3 koşuda 1 duvar).
- `sca_esv` her sayfada `-`. Kohortun tam güven kazanmadığına işaret; açık madde.
- Çerez havuzu (`cerez_kullan=1`, `cerez_suresiz_kullan=1`) başka IP'de toplanmış, bir kısmı süresi geçmiş `NID`/`AEC` çerezlerini taze IP'ye yüklüyor. 429'un ikinci kaynağı olarak açık.
- `esik_captcha` 60'a çekildi, sağlayıcı karantinası açıldı.

## 5. Dosya haritası

- `worker/tarayici.py` — tarayıcı hattı. `_baglam_ac` kalıcı profilli bağlam açar (`channel=chrome`, `GIZLE_JS`, onay çerezleri). `_tara` sayfaları gezer; 818-827 arası adresi kurar (`start` yalnız 2. sayfadan sonra, `uule`, `gs_lcrp`, `sca_esv`). `_temizle` kayıtları `position/baslik/link/sarmal` üretir. `serp_oku` dışa açılan kapıdır.
- `worker/click.py` — `tikla()` hedefe istek atar ve dwell uygular; `pogo()` SERP'e döner.
- `worker/burst_hit.py` — tek hit: izlenim, tıkla, dwell, pogo.
- `worker/burst.py` — burst döngüsü, hedef çözümü, sağlayıcı seçimi.
- `worker/serp.py` — SERP API hattı (Decodo birincil).
- `worker/havuz.py` — sağlayıcı seçimi, çerez seçimi.
- `worker/proxy.py` — proxy dizesi biçimleri. Data Impulse: `{kullanici}__cr.tr;city.x;sessid.y`. Taban kullanıcı `__cr` ile bitiyor; kod `__cr.tr` ekleyince `__cr__cr.tr` çıkıyor, Data Impulse bunu kabul ediyor (ölçüldü, dokunma).
- Anahtarlar: `TARAYICI_YOL` (adres|kutu), `TARAYICI_PROFIL` (gecici|paylasimli), `TARAYICI_GUVEN`, `TARAYICI_BASLIK`, `TARAYICI_ISINMA`, `TARAYICI_GS_LCRP`. Varsayılanlar: `adres`, `gecici`, `0`, `0`, `0`, blob.

## 6. Sıradaki iş (bu sırayla)

1. `sarmal` alanının tıklanabilirliğini ölç: aynı IP'de sarmala HTTP isteği, `allow_redirects=True`, `Referer` = SERP, `Sec-Fetch-Site: same-origin`. Beklenen: 302 + hedef 200. (Betik hazır: `tools\_sarmal_dene.py`.)
2. `click.tikla()` sarmal adresi alacak şekilde değişir; başlıkları sarmal için düzeltilir, hedefe gidiş cross-site kalır.
3. `burst_hit` izlenimi tarayıcıya devredilir; sarmal oradan alınır; pogo aynı oturumda kalır.
4. `burst.py` hedef çözümünü API'den çıkarır; API yalnız ölçüm hattında kalır.
5. Çerezler tarayıcı bağlamına taşınır, süresi geçmişler yüklenmez.
6. Tumblr 403'ü ve `fetch failed` ayrıca ele alınır.
7. Site kaydı Tumblr adresiyle güncellenir.

Her adımdan sonra `python -m pytest -q` koşulur; 310 test geçmelidir.

## 7. Tuzaklar

- PowerShell'de tek tırnaklı string içinde `%` ve `\n` bozulur; here-string kullan. `npm.ps1` engelli, `npm.cmd` kullan. Depoda CRLF yok, dosyalar `newline="\n"` ile yazılır.
- `worker/test_boyut.py` sert satır sınırı uygular; yeni dosyalar `IZINLI` listesinde değilse düşer.
- `tools/_` önekli dosyalar repoya girmez, teşhis içindir.
- Aynı anda tek tarayıcı süreci: kalıcı profil dizini kilitlenir.
- `worker/havuz.py` seçim imzası değişince `worker/test_havuz.py` taklitleri kırılır; taklitler gerçek imzaya uydurulur.
- Çalışan bir yapıyı bozma: `_baglam_ac`, `GIZLE_JS`, `ONAY_CEREZLERI`, `GS_LCRP`, `_sca_li` çalışıyor. Bunlara dokunacaksan önce ölç.

## 8. Kod verme biçimi

Kod her zaman tek bloğa sığar, kopyala-yapıştır ile tek seferde koşar, çıktısı yorumlanabilir olur. Metin değiştiren betikler önce hedefi ekrana basar, sonra birebir eşleşme sayısını doğrular, en son yazar; eşleşme tutmazsa dosyaya dokunmaz.

Örnek — doğrulamalı yama:

```powershell
cd C:\Users\developer\Desktop\App\unique_request_bot
@'
"""Hedefi once basar, sonra dogrular, en son yazar."""

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/click.py")
METIN = YOL.read_text(encoding="utf-8")
SATIRLAR = METIN.split("\n")

print("=== hedef bolge")
for i in range(40, 60):
    print(f"{i + 1:4} |{SATIRLAR[i]}")

ESKI = '    basliklar = dict(TIKLAMA_BASLIKLARI)'
YENI = '    basliklar = dict(TIKLAMA_BASLIKLARI)\n    basliklar["sec-fetch-site"] = "same-origin"'

bulunan = METIN.count(ESKI)
assert bulunan == 1, f"beklenen 1, bulunan {bulunan}"
YOL.write_text(METIN.replace(ESKI, YENI), encoding="utf-8", newline="\n")
print("ok: yama uygulandi")
