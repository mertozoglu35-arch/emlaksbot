# 30 Dakikalık Akıllı Fırsat Avcısı Otomasyon Planı (08:00–23:00 Delta Modu)

Bu mimari, `C:\Users\merto\Documents\emlak-avcisi` projesinin her gün **08:00–23:00 arası her 30 dakikada bir (Europe/Istanbul)** çalışarak rate-limit/ban riskini en aza indiren hızlı delta tarama ve anlık alarm akışıdır.

## 1. Zamanlama ve Bölge Odağı
- **Otomasyon Adı:** `İzmir-Manisa Fırsat Avcısı (30 Dk | 08:00-23:00)`
- **Cron Takvimi:** `CRON_TZ=Europe/Istanbul */30 8-23 * * *`
- **Çalışma Alanı:** `C:\Users\merto\Documents\emlak-avcisi`
- **Öncelik 1 (İzmir):** Buca, Konak, Karabağlar, Bayraklı, Bornova, Çiğli, Menemen, Torbalı, Kemalpaşa, Aliağa, Tire, Ödemiş
- **Öncelik 2 (Manisa — Salihli özel öncelikli):** **Salihli**, Turgutlu, Yunusemre, Şehzadeler, Akhisar, Ahmetli, Saruhanlı
- **Öncelik 3 (Aydın — İzmir'e yakın aks):** Efeler, İncirliova, Germencik, Söke, Kuşadası *(Nazilli, Didim vb. uzak ilçeler kapsam dışı)*
- **Portallar:** Sahibinden, Emlakjet, Hepsiemlak *(Zingat doğrudan Hepsiemlak'a yönlendiği için ayrı sorgu atılmaz)*

## 2. Puanlama Bonus / Ceza Kuralları
- **0–15 Yaş Genç Bina:** `+8 puan` (yüksek kredi oranı, C+ enerji sınıfı ve düşük masraf avantajı)
- **31+ Yaş Eski Bina:** `-10 puan` (deprem, banka ekspertiz ve tadilat riski)
- **Yakınlık Bonusu:** İzmir ile Manisa (Salihli, Turgutlu, Yunusemre, Şehzadeler) ilanlarına `+5 puan`

## 3. Rate-Limit Korumalı 30 Dk Delta Tarama Akışı
1. **İndeks Okuma:** `data/gecmis_tarama.json` içindeki `portal_ilan_indeksi` (hem uygun hem elenmiş tüm `portal:ilan_id -> fiyat_tl` kayıtları) okunur.
2. **Yerleşik Tarayıcı Kuralı (Sahibinden & Hepsiemlak):**
   - **Sahibinden ve Hepsiemlak** taramalarında **asla terminal/Python HTTP isteği (`curl`, `urllib`, `requests` vb.) kullanılmaz** (Cloudflare 403).
   - Bu iki portal her zaman **yerleşik tarayıcı (`/browser`)** ile aktif oturum üzerinden taranır.
   - Emlakjet normal akışla (veya yerleşik tarayıcıyla) yalnızca 1. sayfadan taranır.
3. **Sadece En Yeni 1. Sayfa:** Ban/429 riskini önlemek için her portalda yalnızca **"En Yeni İlanlar"** ilk sayfası (`max_liste_sayfa: 1`) taranır, istekler arasında kısa bekleme bırakılır.
4. **Sıfır Gereksiz Detay İsteği:**
   - İlan `portal_ilan_indeksi` içinde **aynı fiyatla** zaten varsa detay sayfasına **GİRİLMEZ**.
   - Yeni veya fiyatı düşen aday yoksa detay açmadan sessizce kapatılır.
   - Yalnızca **yeni düşen** veya **fiyatı düşen** hedef bölge + bütçe içi ilanların detay sayfası açılır ve `data/raw/delta_<portal>_<YYYYMMDD_HHMM>.json` olarak kaydedilir.
5. **Doğrulama / Hata Koruması (`data/tarama_log.json`):**
   - Yerleşik tarayıcıda Cloudflare doğrulaması, CAPTCHA veya oturum/giriş ekranı çıkarsa **aşmaya çalışmadan durakla** ve kullanıcıya bildir (arka plan/zamanlanmış turda kullanıcı müdahalesi mümkün değilse portalı o turda güvenle atlayıp `cloudflare_skipped` / `blocked_429` / `login_required` olarak `data/tarama_log.json` içine kaydet ve diğer portalları tamamla).
6. **Skorlama, Pano ve Anlık Alarm:**
   - `python C:\Users\merto\Documents\emlak-avcisi\scripts\puanla_ve_raporla.py --delta --log-portal ...` çalıştırılır.
   - Anti-yem + kırmızı çizgi filtreleri + yeni bina yaşı/yakınlık puanlaması uygulanır.
   - **75+ puanlı yeni veya fiyatı düşen** temiz fırsat varsa `output/anlik_alarmlar.md` dosyasına tarih/saat damgasıyla eklenir, Windows masaüstü bildirimi (Toast) tetiklenir ve `output/firsat_panosu.html` güncellenir.
   - Değişiklik yoksa pano yalnızca `son_kontrol_zamani` ile güncellenir ve tek satır sessiz durum notu üretilir.
