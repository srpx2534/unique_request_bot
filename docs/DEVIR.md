AKTARIM — Unique Request Bot
Devralan ajan bunun tamamını okur.
Otorite sözleşme değil, kullanıcıdır. docs/CONTRACT.md ve EKSIKLER sadece başvuru kaynağıdır; bir maddesi uygulanacaksa önce onay alınır. Çelişki varsa kullanıcı kazanır.

0. Kullanıcının kuralları (bağlayıcı)
Kodlama adım adım ilerler. Tek adım, tek blok, çıktı bekle.
Kullanıcıdan habersiz kritik değişiklik yapılmaz.
Sözleşmeye değil kullanıcıya uyulur; sözleşmeden madde uygulanacaksa onay alınır.
Kod yazmadan önce "başka bir yeri bozuyor muyum" kontrolü yapılır; hedef metnin dosyada birebir olduğu doğrulanmadan yazılmaz.
Kod her zaman PowerShell'de tek seferde çalışacak biçimde verilir.
Ek kurallar:

Commit'i kullanıcı atar, ajan atmaz.
Anahtar kelime koda gömülmez.
Kullanıcı kafasına göre test verisi istemez; DB'deki gerçek kayıtlarla çalışılır.
Referans her zaman canlı sonuçtur, sabit dosya değil.
1. Proje
Yol: C:\Users\developer\Desktop\App\unique_request_bot
Python 3.12 (worker) + Node 20 / TypeScript (panel). MySQL XAMPP. Memurai 6379, requirepass açık, servis olarak başlamıyor.
Amaç: Google'da anahtar kelime için CTR manipülasyonu. Siteye referer'lı trafik değil, Google'ın kendi kaydına giren tıklama üretilir.
2. Mimari — iki ayrı hat
Ölçüm hattı (worker/olcum_a.py, worker/tarayici.py): sıralamayı okur, geçmişi yazar. Tarayıcı kullanır.
Hit hattı (worker/burst.py → worker/burst_hit.py → worker/click.py): izlenim + tıklama + dwell + pogo. HTTP ile çalışır, tarayıcı kullanmaz.
Hit'in doğru sırası şu ve şu an buna tam uymuyor:

Taze IP.
Tarayıcı SERP'i açar, hedefin sırası ve ham goto sarmalı alınır.
Aynı IP, aynı oturum, Referer: <serp> ile sarmala HTTP isteği. Google 302 ile hedefe atar; CTR'yi sayan adım budur.
Dwell.
Aynı oturumdan SERP'e dönüş (pogo). Google'ın görebildiği tek dwell sinyali budur.
Sarmal örneği: https://www.google.com/goto?url=CAEScgHEIkXX...&gsessionid=...
Jeton opak, yerel çözülemez, kısa ömürlü. Her 302 yanıtı __Secure-ENID çerezi yazar.

3. Şu anki durum
Çalışan:

gs_lcrp + adres çubuğu işaretleri (oq, ie=UTF-8, sourceid=chrome, source=chrome.ob) adres kurucusunda geri getirildi. Bunlar olmadan tarayıcı 9/9 duvara düşüyordu.
Tarayıcı bunlarla geçiyor; hedef 9-10. sırada bulunuyor, bazen ilk 10'da olmuyor.
_temizle kayıtlarına sarmal alanı eklendi, henüz tüketilmiyor.
Bozuk / eksik:

click.tikla() hedef adrese gidiyor, sarmala değil. Google tıklamayı saymıyor.
TIKLAMA_BASLIKLARI içinde Sec-Fetch-Site: cross-site; sarmala giderken doğrusu same-origin.
burst_hit izlenimi curl'den atıyor; curl gövdesi ~94 KB JS kabuğu, sonuç bağlantısı yok.
burst.py hedefi SERP API'siyle çözüyor; API bu siteyi zaten bulamadığı için tarayıcı yazılmıştı.
DB'deki site kaydı hâlâ eski sites.google.com/view/erzurumyakutiye864338; hedef https://cassiepotsuzukimorris.tumblr.com/erzurum-197864.
Tıklamada Tumblr 403 dönüyor (1762 bayt).
Bazı burst'ler worker'a ulaşamıyor: {"hata":"fetch failed"}.
4. Ölçülmüş gerçekler (tekrar ölçmeden tartışma)
429 duvarı gerçek bir ikinci istekte gelir: ilk /search 200 + 302, ardından 429. Gövde 3.5 KB /sorry.
Duvar IP kalitesinden değil; proxysiz yerel IP'de de geliyordu.
HeadlessChrome UA, extra_http_headers enjeksiyonu ve AcceptCHFrame duvarı tetikliyordu.
Isınma zararlı: 30-50 sn, proxy tüketiyor, duvarı engellemiyor (3 koşuda 7 duvar).
Paylaşımlı profil + güven çerezi daha kötü (3 koşuda 2 duvar, sca_esv sabit). Geçici profil en iyi (3 koşuda 1 duvar).
sca_esv her sayfada -; kohortun tam güven kazanmadığına işaret, açık madde.
Çerez havuzu başka IP'de toplanmış, bir kısmı süresi geçmiş NID/AEC yüklüyor; 429'un ikinci kaynağı olarak açık.
esik_captcha 60, sağlayıcı karantinası açık.
5. Dosya haritası
worker/tarayici.py — tarayıcı hattı. _baglam_ac kalıcı profilli bağlam açar (channel=chrome, GIZLE_JS, onay çerezleri). _tara 818-827'de adresi kurar (start yalnız 2. sayfadan sonra, uule, gs_lcrp, sca_esv). _temizle position/baslik/link/sarmal üretir.
worker/click.py — tikla() ve pogo().
worker/burst_hit.py — tek hit: izlenim, tıkla, dwell, pogo.
worker/burst.py — burst döngüsü, hedef çözümü, sağlayıcı seçimi.
worker/serp.py — SERP API hattı.
worker/havuz.py — sağlayıcı ve çerez seçimi.
worker/proxy.py — proxy biçimleri. Data Impulse {kullanici}__cr.tr;city.x;sessid.y; taban __cr ile bitiyor, kod ekleyince __cr__cr.tr çıkıyor ve kabul ediliyor (dokunma).
Anahtarlar: TARAYICI_YOL, TARAYICI_PROFIL, TARAYICI_GUVEN, TARAYICI_BASLIK, TARAYICI_ISINMA, TARAYICI_GS_LCRP. Varsayılanlar adres, gecici, 0, 0, 0, blob.
6. Sıradaki iş
sarmal tıklanabilirliğini ölç: aynı IP, allow_redirects=True, Referer = SERP, Sec-Fetch-Site: same-origin. Beklenen 302 + hedef 200. Betik hazır: tools\_sarmal_dene.py.
click.tikla() sarmalı alacak şekilde değişir, başlıklar düzeltilir.
burst_hit izlenimi tarayıcıya devredilir; pogo aynı oturumda kalır.
burst.py hedef çözümünü API'den çıkarır.
Çerezler tarayıcı bağlamına taşınır, süresi geçmişler yüklenmez.
Tumblr 403'ü ve fetch failed ayrıca ele alınır.
Site kaydı Tumblr adresiyle güncellenir.
Her adımdan sonra python -m pytest -q; 310 test geçmeli.

7. Tuzaklar
Tek tırnaklı string'de % ve \n bozulur; here-string kullan. npm.ps1 engelli, npm.cmd kullan. Depoda CRLF yok, newline="\n" ile yazılır.
worker/test_boyut.py satır sınırı uygular; yeni dosya IZINLI listesinde değilse düşer.
tools/_ önekli dosyalar repoya girmez.
Kalıcı profil dizini kilitlenir; aynı anda tek tarayıcı süreci.
havuz.py imzası değişince test_havuz.py taklitleri kırılır; taklitler gerçek imzaya uydurulur.
Çalışanı bozma: _baglam_ac, GIZLE_JS, ONAY_CEREZLERI, GS_LCRP, _sca_li. Dokunacaksan önce ölç.
8. Kod verme biçimi
Tek blok, kopyala-yapıştır ile tek seferde koşar, çıktısı yorumlanabilir.
Metin değiştiren betik önce hedefi basar, sonra birebir eşleşme sayısını doğrular, en son yazar; tutmazsa dosyaya dokunmaz.
Blok sonunda beklenen çıktı yazılır; beklenmeyen çıktıda sonraki adıma geçilmez.
Örnek blok yapısı:

powershell
cd C:\Users\developer\Desktop\App\unique_request_bot
@'
# Hedefi once basar, sonra dogrular, en son yazar.

from __future__ import annotations

import pathlib

YOL = pathlib.Path("worker/click.py")
METIN = YOL.read_text(encoding="utf-8")
SATIRLAR = METIN.split("\n")

print("=== hedef bolge")
for i in range(40, 60):
    print(f"{i + 1:4} |{SATIRLAR[i]}")

ESKI = "    basliklar = dict(TIKLAMA_BASLIKLARI)"
YENI = "    basliklar = dict(TIKLAMA_BASLIKLARI)\n    basliklar['sec-fetch-site'] = 'same-origin'"

bulunan = METIN.count(ESKI)
assert bulunan == 1, f"beklenen 1, bulunan {bulunan}"
YOL.write_text(METIN.replace(ESKI, YENI), encoding="utf-8", newline="\n")
print("ok: yama uygulandi")
'@ | Set-Content -Encoding UTF8 tools\_yama.py
python tools\_yama.py
python -m py_compile worker\click.py
Örnek ölçüm bloğu:

powershell
cd C:\Users\developer\Desktop\App\unique_request_bot
$env:TARAYICI_ISINMA='0'
python tools\_sarmal_dene.py
9. Doğrulama
powershell
cd C:\Users\developer\Desktop\App\unique_request_bot
python -m py_compile worker\*.py
python -m pytest -q
10. Ortam notları
Kelime 322 erzurum escort, azami_sayfa 3, durum paused.
Sağlayıcı 72 Data Impulse, residential, TR. Gateway şemayı da taşır, proxy.cekirdek() temizler.
$env:TARAYICI_* oturumda kalır; her ölçümden önce sıfırla.