# İzmir, Ege & İstanbul Yatırımlık Konut Günlük Fırsat Özeti

- **Tarama Tarihi:** 01.01.2027 18:15
- **Bütçe Limiti (`config.json`):** Ege ≤ **2,250,000 TL** | İstanbul ≤ **2,500,000 TL** (Öncelikli eşik: ≤ 1,500,000 TL)
- **Canlı Veri Özeti:** 3 portal taraması → **412 canlı detay sayfası** → **349 tekilleştirilmiş ilan** → **102 kriter içi fırsat** | **247 elenen riskli/uygunsuz ilan**
- **Öne Çıkanlar:** **15 adet 75+ puanlı** ilan | **0 yeni düşen** | **1 fiyatı kırılan**

## Portal Durumu ve Veri Doğrulama Notları
- **Sahibinden (`sahibinden.com`):** Yerel hibrit tarayıcı + resmi e-posta bildirim köprüsü (son 3 gün, tekilleştirmeli) ile takip edilir.
- **Emlakjet (`emlakjet.com`):** 7/24 bulut Playwright motoru ile İzmir, Manisa, yakın Aydın ve İstanbul (15 ilçe, Esenyurt hariç) En Yeni sıralamada ilk 3 sayfa delta taraması yapılır.
- **Hepsiemlak (`hepsiemlak.com`):** Bulut Playwright taraması + resmi e-posta bildirim köprüsü ile takip edilir.
- **Tekilleştirme (Cross-Portal):** Aynı dairenin birden fazla portalda yayınlandığı kayıtlar otomatik olarak eşleştirilip tekilleştirilir.

## Fiyatı Kırılan İlanlar
- **Manisa/Turgutlu Yıldırım** — 1,999,999 TL (-49,001 TL düşüş) | Puan: **68.5** | [İlan Linki](https://www.emlakjet.com/ilan/agabey-den-mustafa-kemal-mahallesinde-satilik-kusursuz-daire-son-4-gun-pazarlik-yok-20230239)

## En Yüksek Puanlı İlk 10 Fırsat Karşılaştırma Tablosu

> **Anti-Yem ve Kalite Koruması:** Açıklamasında somut daire bilgisi yerine şablon pazarlama ifadeleri (*finans ekibimiz, firmamıza özel kredi, kira garantili, detaylı bilgi için arayın* vb.) içeren, genç binada piyasa ortalamasının %40+ altında çelişkili/boş açıklama sunan veya aynı emlak ofisinin piyasa ortalamasının %40+ altında 3+ ilan girdiği olta/vitrin kayıtları otomatik olarak elenerek `data/elenenler.csv` dosyasına taşınmıştır.

| # | Puan | Bölge | Fiyat (TL) | Oda / Net m² | Kat / Yaş | Tapu | Emsal Kira (Medyan) | Amort. | Azami Kredi / Min. Peşinat | Uyarı / Portal |
|---:|---:|---|---:|---|---|---|---:|---:|---|---|
| 1 | **86.7** | İstanbul/Küçükçekmece (Mehmet Akif) | **2,500,000** | 1+1 / 65 m² | Bahçe Katı / 6-10 | Kat Mülkiyeti | **21,500 TL** *(Medyan 21,500)* | 9.7 yıl | %75–%80 (2,000,000 / 500,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/11-yeni-yapi-satilik-genis-ferah-bahce-kat-daire-20261148) |
| 2 | **85.5** | Manisa/Salihli (Beşeylül) | **1,950,000** | 1+1 / 55 m² | Düz Giriş (Zemin) / 11-15 | Kat İrtifakı | **20,000 TL** *(Medyan 20,000)* | 8.1 yıl | %75–%80 (1,560,000 / 390,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/m-s-gayrumenkulden-11-dairemiz-satiliktir-19574848) |
| 3 | **85.1** | Manisa/Turgutlu (Albayrak) | **1,890,000** | 2+1 / 75 m² | 4. Kat (Son Kat) / 11-15 | Kat İrtifakı | **14,250 TL** *(Medyan 14,350)* | 11.1 yıl | %75–%80 (1,510,000 / 380,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/nova-dan-albayrak-mh-toki-de-satilik-21-20068903) |
| 4 | **83.5** | İzmir/Karabağlar (Gülyaka) | **2,250,000** | 1+1 / 60 m² | Bahçe Katı / 6-10 | Kat Mülkiyeti | **21,250 TL** *(Medyan 21,250)* | 8.8 yıl | %75–%80 (1,800,000 / 450,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/uzumcu-okulu-ve-bozyaka-hast-2-dk-yatirima-uygun-bahceli-daire-19231870) |
| 5 | **83.2** | Manisa/Turgutlu (Albayrak) | **1,350,000** | 1+1 / 55 m² | 2. Kat (Ara Kat) / 6-10 | Kat İrtifakı | **18,500 TL** *(Medyan 18,500)* | 6.1 yıl | %75–%80 (1,080,000 / 270,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/turgutlu-satilik-albayrak-mah-c-b-u-karsisi-11-oda-dukkan-ustu-2-kat-55-m2-daire-20242115) |
| 6 | **81.2** | İzmir/Karabağlar (Bozyaka) | **1,850,000** | 1+1 / 59 m² | 3. Kat (Son Kat) / 21-25 | Kat Mülkiyeti | **22,750 TL** *(Medyan 22,750)* | 6.8 yıl | %70–%75 (1,390,000 / 460,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/bozyakada-yatirimlik-kentsel-donusum-alaninda-11-terasli-daire-19831953) |
| 7 | **80.6** | Manisa/Turgutlu (Albayrak) | **1,700,000** | 2+1 / 75 m² | 2. Kat (Ara Kat) / 12 Yaşında | Kat Mülkiyeti | **14,250 TL** *(Medyan 14,350)* | 9.9 yıl | %75–%80 (1,360,000 / 340,000 TL) | ✅ Piyasa Uyumlu · [Hepsiemlak](https://www.hepsiemlak.com/manisa-turgutlu-albayrak-satilik/daire/165789-134) |
| 8 | **78.0** | İzmir/Karabağlar (İhsan Alyanak) | **1,780,000** | 1+1 / 65 m² | Bahçe Katı / 21-25 | Kat Mülkiyeti | **21,250 TL** *(Medyan 21,250)* | 7.0 yıl | %70–%75 (1,335,000 / 445,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/sehir-icinde-bahceli-11-satilik-daire-20004981) |
| 9 | **77.8** | Manisa/Turgutlu (Yıldırım) | **2,200,000** | 2+1 / 90 m² | 5. Kat (Son Kat) / 21-25 | Kat İrtifakı | **21,000 TL** *(Medyan 21,000)* | 8.7 yıl | %70–%75 (1,650,000 / 550,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/cumhuriyet-caddesinde-satilik-daire-20138761) |
| 10 | **77.4** | Manisa/Turgutlu (Mustafa Kemal) | **2,200,000** | 2+1 / 70 m² | 4. Kat (Son Kat) / 0 (Oturuma Hazır) | Kat İrtifakı | **19,750 TL** *(Medyan 19,750)* | 9.3 yıl | %80–%90 (1,980,000 / 220,000 TL) | ✅ Piyasa Uyumlu · [Emlakjet](https://www.emlakjet.com/ilan/eymen-emlaktan-mustafa-kemal-mh-satilik-21-sifir-firsat-daire-20091618) |

### Piyasa-Gerçekçi (Şüpheli Düşük Fiyat Uyarısız) Öne Çıkan İlk 5 Fırsat

1. **İstanbul / Küçükçekmece – Mehmet Akif** (1+1, 65 m² net, 2,500,000 TL) — **Puan: 86.7** | Emsal Kira: ~21,500 TL/ay (9.7 yıl) | Tapu: Kat Mülkiyeti | [İlana Git](https://www.emlakjet.com/ilan/11-yeni-yapi-satilik-genis-ferah-bahce-kat-daire-20261148)
2. **Manisa / Salihli – Beşeylül** (1+1, 55 m² net, 1,950,000 TL) — **Puan: 85.5** | Emsal Kira: ~20,000 TL/ay (8.1 yıl) | Tapu: Kat İrtifakı | [İlana Git](https://www.emlakjet.com/ilan/m-s-gayrumenkulden-11-dairemiz-satiliktir-19574848)
3. **Manisa / Turgutlu – Albayrak** (2+1, 75 m² net, 1,890,000 TL) — **Puan: 85.1** | Emsal Kira: ~14,250 TL/ay (11.1 yıl) | Tapu: Kat İrtifakı | [İlana Git](https://www.emlakjet.com/ilan/nova-dan-albayrak-mh-toki-de-satilik-21-20068903)
4. **İzmir / Karabağlar – Gülyaka** (1+1, 60 m² net, 2,250,000 TL) — **Puan: 83.5** | Emsal Kira: ~21,250 TL/ay (8.8 yıl) | Tapu: Kat Mülkiyeti | [İlana Git](https://www.emlakjet.com/ilan/uzumcu-okulu-ve-bozyaka-hast-2-dk-yatirima-uygun-bahceli-daire-19231870)
5. **Manisa / Turgutlu – Albayrak** (1+1, 55 m² net, 1,350,000 TL) — **Puan: 83.2** | Emsal Kira: ~18,500 TL/ay (6.1 yıl) | Tapu: Kat İrtifakı | [İlana Git](https://www.emlakjet.com/ilan/turgutlu-satilik-albayrak-mah-c-b-u-karsisi-11-oda-dukkan-ustu-2-kat-55-m2-daire-20242115)

## İlk 10 Fırsat İçin Satıcıya / Emlakçıya Sorulacak 5 Kritik Doğrulama Sorusu

### 1. İstanbul / Küçükçekmece (Mehmet Akif) — 2,500,000 TL | Puan: 86.7/100
- **İlan Başlığı:** 1+1 Yeni Yapı Satılık Geniş Ferah Bahçe Kat Daire
- **Ana Link:** https://www.emlakjet.com/ilan/11-yeni-yapi-satilik-genis-ferah-bahce-kat-daire-20261148
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **21,500 TL/ay** (Emlakjet — Mehmet Akif, 4 canlı kiralık ilan: min 17,000 / medyan 21,500 / max 27,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,875,000–2,000,000 TL** | Min. Peşinat: **500,000 TL** | Taksit (120 ay): ~59,757 TL/ay | **Aylık Net Cepten Çıkış:** 38,257 TL (Kira Karşılama: %36.0)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%43.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %53.3) · Deprem/Yaş: **Düşük Risk** (PGA 0.367g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat Mülkiyeti` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 2,500,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,875,000–2,000,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 2. Manisa / Salihli (Beşeylül) — 1,950,000 TL | Puan: 85.5/100
- **İlan Başlığı:** M/ş Gayrumenkulden 1+1 Dairemiz Satılıktır
- **Ana Link:** https://www.emlakjet.com/ilan/m-s-gayrumenkulden-11-dairemiz-satiliktir-19574848
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **20,000 TL/ay** (Emlakjet — Genel, 8 canlı kiralık ilan: min 13,000 / medyan 20,000 / max 32,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,460,000–1,560,000 TL** | Min. Peşinat: **390,000 TL** | Taksit (120 ay): ~46,611 TL/ay | **Aylık Net Cepten Çıkış:** 26,611 TL (Kira Karşılama: %42.9)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%35.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %47.3) · Deprem/Yaş: **Orta Risk** (PGA 0.435g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat İrtifakı` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,950,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,460,000–1,560,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 3. Manisa / Turgutlu (Albayrak) — 1,890,000 TL | Puan: 85.1/100
- **İlan Başlığı:** Nova'dan Albayrak Mh, Toki'de Satılık 2+1
- **Ana Link:** https://www.emlakjet.com/ilan/nova-dan-albayrak-mh-toki-de-satilik-21-20068903
- **Alternatif Portal Linkleri:** Emlakjet (1,930,000 TL): https://www.emlakjet.com/ilan/yoruk-emlaktan-albayrak-toki-de-satilik-daire-20138769, Emlakjet (2,100,000 TL): https://www.emlakjet.com/ilan/turgutlu-albayrak-toki-satilik-21-fullfull-daire-19958435
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **14,250 TL/ay** (Emlakjet — Albayrak, 6 canlı kiralık ilan: min 13,000 / medyan 14,350 / max 18,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,420,000–1,510,000 TL** | Min. Peşinat: **380,000 TL** | Taksit (120 ay): ~45,117 TL/ay | **Aylık Net Cepten Çıkış:** 30,867 TL (Kira Karşılama: %31.6)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%29.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %38.0) · Deprem/Yaş: **Orta Risk** (PGA 0.468g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat İrtifakı` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,890,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,420,000–1,510,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 4. İzmir / Karabağlar (Gülyaka) — 2,250,000 TL | Puan: 83.5/100
- **İlan Başlığı:** Üzümcü Okulu Ve Bozyaka Hast. 2 Dk Yatırıma Uygun Bahçeli Daire
- **Ana Link:** https://www.emlakjet.com/ilan/uzumcu-okulu-ve-bozyaka-hast-2-dk-yatirima-uygun-bahceli-daire-19231870
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **21,250 TL/ay** (Emlakjet — Genel, 40 canlı kiralık ilan: min 13,000 / medyan 21,250 / max 44,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,690,000–1,800,000 TL** | Min. Peşinat: **450,000 TL** | Taksit (120 ay): ~53,781 TL/ay | **Aylık Net Cepten Çıkış:** 32,531 TL (Kira Karşılama: %39.5)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%29.0** (Dengeli, Toplam Yatırım Gücü: %40.3) · Deprem/Yaş: **Düşük Risk** (PGA 0.446g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat Mülkiyeti` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 2,250,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,690,000–1,800,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 5. Manisa / Turgutlu (Albayrak) — 1,350,000 TL | Puan: 83.2/100
- **İlan Başlığı:** Turgutlu Satılık Albayrak Mah C.b.ü Karşısı 1+1 Oda Dükkan Üstü 2. Kat 55 M2 Daire
- **Ana Link:** https://www.emlakjet.com/ilan/turgutlu-satilik-albayrak-mah-c-b-u-karsisi-11-oda-dukkan-ustu-2-kat-55-m2-daire-20242115
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **18,500 TL/ay** (Emlakjet — Albayrak, 2 canlı kiralık ilan: min 16,000 / medyan 18,500 / max 21,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,010,000–1,080,000 TL** | Min. Peşinat: **270,000 TL** | Taksit (120 ay): ~32,269 TL/ay | **Aylık Net Cepten Çıkış:** 13,769 TL (Kira Karşılama: %57.3)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%29.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %45.4) · Deprem/Yaş: **Düşük Risk** (PGA 0.468g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat İrtifakı` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,350,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,010,000–1,080,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 6. İzmir / Karabağlar (Bozyaka) — 1,850,000 TL | Puan: 81.2/100
- **İlan Başlığı:** Bozyakada Yatırımlık Kentsel Dönüşüm Alanında 1+1 Teraslı Daire
- **Ana Link:** https://www.emlakjet.com/ilan/bozyakada-yatirimlik-kentsel-donusum-alaninda-11-terasli-daire-19831953
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **22,750 TL/ay** (Emlakjet — Bozyaka, 2 canlı kiralık ilan: min 18,000 / medyan 22,750 / max 27,500 TL)
- **Kredi & Nakit Akışı Özeti:** Orta Yaş Bina (%70–%75 Standart Kredi Bandı) → Azami Kredi: **1,295,000–1,390,000 TL** | Min. Peşinat: **460,000 TL** | Taksit (120 ay): ~41,531 TL/ay | **Aylık Net Cepten Çıkış:** 18,781 TL (Kira Karşılama: %54.8)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%24.0** (Dengeli, Toplam Yatırım Gücü: %38.8) · Deprem/Yaş: **Orta Risk** (PGA 0.44g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat Mülkiyeti` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,850,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %70–%75 kredi (1,295,000–1,390,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 7. Manisa / Turgutlu (Albayrak) — 1,700,000 TL | Puan: 80.6/100
- **İlan Başlığı:** TURGUTLU ALBAYRAK TOKİ’DE SATILIK 2 + 1 ACIL938112
- **Ana Link:** https://www.hepsiemlak.com/manisa-turgutlu-albayrak-satilik/daire/165789-134
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **14,250 TL/ay** (Emlakjet — Albayrak, 6 canlı kiralık ilan: min 13,000 / medyan 14,350 / max 18,000 TL)
- **Kredi & Nakit Akışı Özeti:** 2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı) → Azami Kredi: **1,275,000–1,360,000 TL** | Min. Peşinat: **340,000 TL** | Taksit (120 ay): ~40,635 TL/ay | **Aylık Net Cepten Çıkış:** 26,385 TL (Kira Karşılama: %35.1)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%33.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %43.1) · Deprem/Yaş: **Orta Risk** (PGA 0.46g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat Mülkiyeti` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,700,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %75–%80 kredi (1,275,000–1,360,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 8. İzmir / Karabağlar (İhsan Alyanak) — 1,780,000 TL | Puan: 78.0/100
- **İlan Başlığı:** Şehir İçinde Bahçeli 1+1 Satılık Daire
- **Ana Link:** https://www.emlakjet.com/ilan/sehir-icinde-bahceli-11-satilik-daire-20004981
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **21,250 TL/ay** (Emlakjet — Genel, 40 canlı kiralık ilan: min 13,000 / medyan 21,250 / max 44,000 TL)
- **Kredi & Nakit Akışı Özeti:** Orta Yaş Bina (%70–%75 Standart Kredi Bandı) → Azami Kredi: **1,245,000–1,335,000 TL** | Min. Peşinat: **445,000 TL** | Taksit (120 ay): ~39,888 TL/ay | **Aylık Net Cepten Çıkış:** 18,638 TL (Kira Karşılama: %53.3)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%24.0** (Dengeli, Toplam Yatırım Gücü: %38.3) · Deprem/Yaş: **Orta Risk** (PGA 0.446g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat Mülkiyeti` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 1,780,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %70–%75 kredi (1,245,000–1,335,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 9. Manisa / Turgutlu (Yıldırım) — 2,200,000 TL | Puan: 77.8/100
- **İlan Başlığı:** Cumhurıyet Caddesınde Satılık Daıre
- **Ana Link:** https://www.emlakjet.com/ilan/cumhuriyet-caddesinde-satilik-daire-20138761
- **Alternatif Portal Linkleri:** Emlakjet (2,200,000 TL): https://www.emlakjet.com/ilan/yildirim-mah-dutluyol-uzeri-satilik-daire-19885839, Emlakjet (2,250,000 TL): https://www.emlakjet.com/ilan/yildirim-mahallesinde-satilik-arakat-21-daire-20258239
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **21,000 TL/ay** (Emlakjet — Genel / Albayrak, Cumhuriyet, Şehitler, 22 canlı kiralık ilan: min 13,000 / medyan 21,000 / max 35,000 TL)
- **Kredi & Nakit Akışı Özeti:** Orta Yaş Bina (%70–%75 Standart Kredi Bandı) → Azami Kredi: **1,540,000–1,650,000 TL** | Min. Peşinat: **550,000 TL** | Taksit (120 ay): ~49,300 TL/ay | **Aylık Net Cepten Çıkış:** 28,300 TL (Kira Karşılama: %42.6)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%22.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %33.5) · Deprem/Yaş: **Orta Risk** (PGA 0.468g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat İrtifakı` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 2,200,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %70–%75 kredi (1,540,000–1,650,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

### 10. Manisa / Turgutlu (Mustafa Kemal) — 2,200,000 TL | Puan: 77.4/100
- **İlan Başlığı:** Eymen Emlaktan Mustafa Kemal Mh. Satılık 2+1 Sıfır Fırsat Daire
- **Ana Link:** https://www.emlakjet.com/ilan/eymen-emlaktan-mustafa-kemal-mh-satilik-21-sifir-firsat-daire-20091618
- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **19,750 TL/ay** (Emlakjet — Mustafa Kemal, 2 canlı kiralık ilan: min 18,500 / medyan 19,750 / max 21,000 TL)
- **Kredi & Nakit Akışı Özeti:** A/B/C Enerji Sınıfı Potansiyeli (%80–%90 BDDK Kredi Avantajı) → Azami Kredi: **1,760,000–1,980,000 TL** | Min. Peşinat: **220,000 TL** | Taksit (120 ay): ~59,160 TL/ay | **Aylık Net Cepten Çıkış:** 39,410 TL (Kira Karşılama: %33.4)
- **Bölge Primi & Deprem Riski:** 1Y Prim **+%12.0** (Yüksek Potansiyel, Toplam Yatırım Gücü: %22.8) · Deprem/Yaş: **Düşük Risk** (PGA 0.481g)

  1. **Tapu Niteliği (Mesken mi?):** İlanda `Kat İrtifakı` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?
  2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):** Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?
  3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli 2,200,000 TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen %80–%90 kredi (1,760,000–1,980,000 TL) sorunsuz çıkar mı?
  4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?
  5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?

## Otomatik Elenen Riskli / Kriter Dışı İlanlar Özeti (`data/elenenler.csv`)

| Portal | Bölge | Fiyat (TL) | Oda / Net m² | Tapu / Kat | Eleme Nedeni |
|---|---|---:|---|---|---|
| Sahibinden+Emlakjet | İzmir/Bayraklı (Alpaslan) | 1,950,000 | 2+1 / 60 m² | Kat Mülkiyeti / 1. Kat | Açıklamada 'imar barışı' geçiyor |
| Emlakjet | İzmir/Buca (Yaylacık) | 1,175,000 | 1+1 / 60 m² | Kat Mülkiyeti / 2.Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('hem yatırım yapmak isteyenler hem de kendine konforlu') ; Anti-yem: Genç bina (8 yaş) piyasa ort. %49 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İzmir/Buca (Atatürk) | 1,295,000 | 2+1 / 80 m² | Kat İrtifakı / 2.Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %60 altı) |
| Emlakjet | İzmir/Buca (Atatürk) | 1,120,000 | 1+1 / 63 m² | Kat İrtifakı / 2.Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %58 altı) ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Karabağlar (Günaltay) | 1,700,000 | 2+1 / 55 m² | Arsa Tapulu / 3.Kat | Tapu uygun değil (Arsa Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: arsa tapu |
| Sahibinden+Emlakjet | İzmir/Kemalpaşa (Bağyurdu Yeni) | 1,550,000 | 3+1 / 65 m² | Müstakil Tapulu / Zemin Kat | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Kaba inşaat / yapım aşamasında (oturuma hazır değil) ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | Manisa/Turgutlu (Albayrak) | 1,350,000 | 2+1 / 75 m² | Kat İrtifakı / 3.Kat | Konut kredisine uygun değil |
| Emlakjet | Aydın/Nazilli (Yıldıztepe) | 1,785,000 | 2+1 / 90 m² | Kat Mülkiyeti / 3.Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | İzmir/Bornova (Merkez) | 1,500,000 | 2+1 / 65 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu ; Hisseli tapu riski |
| Emlakjet | İzmir/Bornova (Zafer) | 1,650,000 | 2+1 / 95 m² | Hisseli Tapu / 3.Kat | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | İzmir/Bornova (Zafer) | 1,800,000 | 2+1 / 85 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | İzmir/Tire (Paşa) | 750,000 | 1+1 / 85 m² | Müstakil Tapulu / Bahçe Katı | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Aydın/Kuşadası (Davutlar) | 1,500,000 | 1+1 / 45 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (45 m² < 55 m²) ; Tapu niteliği depo (mesken değil) |
| Hepsiemlak | Aydın/Nazilli (İsabeyli) | 1,750,000 | 2+1 / 60 m² | Kat İrtifakı / 2. Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Sahibinden | İzmir/Buca (Yıldız) | 1,325,000 | 2+1 / 90 m² | Kat Mülkiyeti / 4. Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %61 altı) |
| Sahibinden | İzmir/Buca (Kozağaç) | 1,500,000 | 2+1 / 85 m² | Kat İrtifakı / 1. Kat | Anti-yem: Genç bina (0 yaş) piyasa ort. %56 altında ve somut daire bilgisi yetersiz/çelişkili |
| Sahibinden | İzmir/Torbalı (İnönü) | 1,600,000 | 2+1 / 96 m² | Kat İrtifakı / 2. Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili') ; Anti-yem: Genç bina (0 yaş) piyasa ort. %50 altında ve somut daire bilgisi yetersiz/çelişkili |
| Sahibinden | İzmir/Karabağlar (Yunus Emre) | 1,800,000 | 2+1 / 70 m² | Kat Mülkiyeti / Zemin Kat | Açıklamada 'yapı kayıt belgesi' geçiyor |
| Sahibinden+Emlakjet | İzmir/Bayraklı (Gümüşpala) | 1,900,000 | 2+1 / 38 m² | Kat İrtifakı / Giriş Altı Kot | Bodrum / Giriş Altı Kot kat elendi (Giriş Altı Kot) ; Açıklamada -1 / kot altı kat belirtiliyor ; Tapuda net 33 m² (1+1'den bölme küçük alan) |
| Sahibinden | İzmir/Torbalı (Muratbey) | 2,000,000 | 3+1 / 100 m² | Kat İrtifakı / 1. Kat | Tadilat gerektiriyor (oturuma/kiraya hazır değil) |
| Sahibinden | Manisa/Şehzadeler (Utku) | 1,450,000 | 2+1 / 60 m² | Kat Mülkiyeti / Giriş Altı Kot | Bodrum / Giriş Altı Kot kat elendi (Giriş Altı Kot) |
| Sahibinden+Emlakjet | Manisa/Akhisar (Kethüda) | 1,200,000 | 2+1 / 90 m² | Kat İrtifakı / 4. Kat | Komple/ağır tadilat gerektiriyor |
| Sahibinden | İzmir/Buca (Atatürk) | 1,020,000 | 1+1 / 55 m² | Kat İrtifakı / 3. Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %52 altı) |
| Sahibinden | İzmir/Buca (Atatürk) | 1,080,000 | 1+1 / 60 m² | Kat Mülkiyeti / 3. Kat | Anti-yem: Genç bina (2 yaş) piyasa ort. %53 altında ve somut daire bilgisi yetersiz/çelişkili |
| Sahibinden | İzmir/Buca (Atatürk) | 1,095,000 | 1+1 / 55 m² | Kat Mülkiyeti / 4. Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili') ; Anti-yem: Genç bina (1 yaş) piyasa ort. %49 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İzmir/Buca (Atatürk) | 1,990,000 | 2+1 / 85 m² | Kat Mülkiyeti / 2.Kat | Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 1,395,000 | 1+1 / 60 m² | Kat Mülkiyeti / 3.Kat | Anti-yem: Genç bina (5 yaş) piyasa ort. %40 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Atatürk) | 1,290,000 | 1+1 / 60 m² | Kat Mülkiyeti / 2.Kat | Anti-yem: Genç bina (3 yaş) piyasa ort. %44 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Yaylacık) | 1,850,000 | 2+1 / 90 m² | Kat Mülkiyeti / 3.Kat | Anti-yem: Genç bina (8 yaş) piyasa ort. %45 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Zeytinlik) | 1,950,000 | 2+1 / 81 m² | Tapu Kaydı Yok / 1.Kat | Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İzmir/Buca (Atatürk) | 1,090,000 | 1+1 / 52 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (52 m² < 55 m²) ; Anti-yem: Genç bina (3 yaş) piyasa ort. %46 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Ulubatlı) | 1,700,000 | 2+1 / 85 m² | Kat Mülkiyeti / Yüksek Giriş | Konut kredisine uygun değil |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 1,045,000 | 1+1 / 60 m² | Kat Mülkiyeti / 2.Kat | Anti-yem: Genç bina (4 yaş) piyasa ort. %55 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Adatepe) | 1,015,000 | 1+1 / 55 m² | Kat Mülkiyeti / 4.Kat | Konut kredisine uygun değil ; Anti-yem: Genç bina (2 yaş) piyasa ort. %53 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Murat) | 1,100,000 | 2+1 / 85 m² | Arsa Tapulu / 4.Kat | Tapu uygun değil (Arsa Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: arsa tapu |
| Emlakjet | Aydın/Nazilli (İsabeyli) | 1,850,000 | 2+0 / 50 m² | Kat İrtifakı / 4.Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (İsabeyli) | 1,400,000 | 2+1 / 50 m² | Kat İrtifakı / Kot 1 (-1).Kat | Hedef bölge dışı (Aydın/Nazilli) ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | Aydın/Nazilli (Şirinevler) | 1,500,000 | 1+1 / 65 m² | Kat İrtifakı / 3.Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (Sümer) | 1,400,000 | 2+0 / 55 m² | Kat İrtifakı / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) ; Konut kredisine uygun değil |
| Emlakjet | Aydın/Nazilli (Sümer) | 1,390,000 | 2+0 / 60 m² | Kat Mülkiyeti / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (İsabeyli) | 1,150,000 | 1+1 / 55 m² | Kat İrtifakı / Bahçe Katı | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (Cumhuriyet) | 1,950,000 | 3+1 / 90 m² | Kat Mülkiyeti / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (Sümer) | 1,550,000 | 1+1 / 50 m² | Kat İrtifakı / 3.Kat | Hedef bölge dışı (Aydın/Nazilli) ; 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Aydın/Nazilli (Sümer) | 1,450,000 | 1+1 / 50 m² | Kat Mülkiyeti / 1.Kat | Hedef bölge dışı (Aydın/Nazilli) ; 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Aydın/Nazilli (Yeni) | 1,700,000 | 2+1 / 90 m² | Kat Mülkiyeti / Bahçe Katı | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Aydın/Nazilli (Sümer) | 1,600,000 | 1+1 / 55 m² | Kat Mülkiyeti / Yüksek Giriş | Hedef bölge dışı (Aydın/Nazilli) |
| Emlakjet | Manisa/Salihli (Seyrantepe) | 1,350,000 | 1+1 / 45 m² | Müstakil Tapulu / Düz Giriş (Zemin) | 1+1 net alan yetersiz (45 m² < 55 m²) ; Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Manisa/Salihli (Seyrantepe) | 1,900,000 | 1+1 / 46 m² | Kat Mülkiyeti / Bodrum Kat | 1+1 net alan yetersiz (46 m² < 55 m²) ; Bodrum / Giriş Altı Kot kat elendi (Bodrum Kat) |
| Emlakjet | Manisa/Salihli (Şehitler) | 2,000,000 | Stüdyo(1+0) / 90 m² | Kat İrtifakı / 4.Kat | Stüdyo / 1+0 daire elendi |
| Emlakjet | Manisa/Salihli (Kocaçeşme) | 1,980,000 | 1+1 / 40 m² | Tapu Kaydı Yok / 1.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) ; Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Manisa/Ahmetli (Güldede) | 1,800,000 | 1+1 / 35 m² | Kat Mülkiyeti / 3.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) |
| Emlakjet | Manisa/Ahmetli (Altıeylül) | 1,800,000 | 1+1 / 40 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Manisa/Saruhanlı (Yılmaz) | 1,600,000 | 1+1 / 50 m² | Kat İrtifakı / 4.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Manisa/Saruhanlı (Saruhan) | 1,650,000 | 2+1 / 206 m² | Müstakil Tapulu / Bahçe Katı | Konut kredisine uygun değil ; Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Harabe / bakımsız |
| Emlakjet | Manisa/Soma (Turgutalp) | 1,900,000 | 2+1 / 100 m² | Kat İrtifakı / 4.Kat | Hedef bölge dışı (Manisa/Soma) |
| Emlakjet | Manisa/Soma (Cumhuriyet) | 1,800,000 | 2+1 / 90 m² | Kat Mülkiyeti / 4.Kat | Hedef bölge dışı (Manisa/Soma) |
| Emlakjet | Manisa/Alaşehir (Yenice) | 1,750,000 | 1+1 / 49 m² | Kat Mülkiyeti / Yüksek Giriş | Hedef bölge dışı (Manisa/Alaşehir) ; 1+1 net alan yetersiz (49 m² < 55 m²) |
| Emlakjet | Manisa/Alaşehir (İstasyon) | 1,800,000 | 1+1 / 45 m² | Kat İrtifakı / Yüksek Giriş | Hedef bölge dışı (Manisa/Alaşehir) ; 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Manisa/Alaşehir (Fatih) | 1,490,000 | 1+1 / 45 m² | Kat İrtifakı / Düz Giriş (Zemin) | Hedef bölge dışı (Manisa/Alaşehir) ; 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Manisa/Turgutlu (Albayrak) | 1,940,000 | 1+1 / 50 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Manisa/Soma (Namazgah) | 1,950,000 | 3+1 / 115 m² | Kat İrtifakı / 4.Kat | Hedef bölge dışı (Manisa/Soma) |
| Emlakjet | Manisa/Soma (Turgutalp) | 1,850,000 | 2+1 / 90 m² | Kat İrtifakı / 4.Kat | Hedef bölge dışı (Manisa/Soma) |
| Emlakjet | Manisa/Alaşehir (İstasyon) | 1,950,000 | 1+1 / 50 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Hedef bölge dışı (Manisa/Alaşehir) ; 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Manisa/Alaşehir (Sarısu) | 2,000,000 | 3+1 / 125 m² | Kat Mülkiyeti / 4.Kat | Hedef bölge dışı (Manisa/Alaşehir) |
| Emlakjet | Manisa/Alaşehir (Soğuksu) | 1,350,000 | 3+1 / 100 m² | Kat Mülkiyeti / 4.Kat | Hedef bölge dışı (Manisa/Alaşehir) |
| Emlakjet | Manisa/Alaşehir (Hacıbey) | 1,990,000 | 1+1 / 42 m² | Kat İrtifakı / 2.Kat | Hedef bölge dışı (Manisa/Alaşehir) ; 1+1 net alan yetersiz (42 m² < 55 m²) |
| Emlakjet | Manisa/Alaşehir (Beşeylül) | 1,900,000 | 2+1 / 90 m² | Kat Mülkiyeti / 2.Kat | Hedef bölge dışı (Manisa/Alaşehir) |
| Emlakjet | İzmir/Bergama (Zafer) | 2,000,000 | 2+1 / 75 m² | Kat Mülkiyeti / 4.Kat | Hedef bölge dışı (İzmir/Bergama) |
| Emlakjet | İzmir/Buca (Adatepe) | 1,700,000 | 1+1 / 45 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | İzmir/Konak (Barbaros) | 1,620,000 | 1+1 / 34 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (34 m² < 55 m²) ; Tapu niteliği dükkan (mesken değil) |
| Emlakjet | İzmir/Ödemiş (Umurbey) | 2,000,000 | 3+1 / 110 m² | Kat Mülkiyeti / Kot 3 (-3).Kat | Bodrum / Giriş Altı Kot kat elendi (Kot 3 (-3).Kat) |
| Emlakjet | İzmir/Konak (Göztepe) | 1,860,000 | Stüdyo(1+0) / 20 m² | Kat İrtifakı / Bahçe Katı | Stüdyo / 1+0 daire elendi ; Tapu niteliği dükkan (mesken değil) |
| Emlakjet | Aydın/Nazilli (İsabeyli) | 1,350,000 | 1+1 / 45 m² | Kat İrtifakı / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) ; 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Aydın/Nazilli (İsabeyli) | 1,400,000 | 1+1 / 45 m² | Kat İrtifakı / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) ; 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,830,000 | 1+1 / 50 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Aydın/Nazilli (Çapahasan) | 1,250,000 | 1+1 / 40 m² | Kat İrtifakı / 2.Kat | Hedef bölge dışı (Aydın/Nazilli) ; 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,350,000 | 1+1 / 35 m² | Kat Mülkiyeti / 5.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) |
| Emlakjet | Manisa/Turgutlu (Albayrak) | 1,800,000 | 1+1 / 45 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Manisa/Turgutlu (Yılmazlar) | 1,750,000 | 2+1 / 80 m² | Kat Mülkiyeti / 4.Kat | Konut kredisine uygun değil |
| Emlakjet | Manisa/Turgutlu (Akköy) | 2,000,000 | 2+1 / 90 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | Manisa/Turgutlu (Atatürk) | 1,700,000 | 1+1 / 50 m² | Kat İrtifakı / Yüksek Giriş | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,900,000 | 1+1 / 48 m² | Kat Mülkiyeti / 3.Kat | 1+1 net alan yetersiz (48 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,850,000 | 1+1 / 40 m² | Kat Mülkiyeti / 4.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Zafer) | 1,750,000 | 1+1 / 23 m² | Kat Mülkiyeti / 3.Kat | 1+1 net alan yetersiz (23 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,650,000 | 1+1 / 40 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Zafer) | 1,800,000 | 2+1 / 80 m² | Kat İrtifakı / 1.Kat | Konut kredisine uygun değil |
| Emlakjet | Aydın/Efeler (Ata) | 1,900,000 | 1+1 / 45 m² | Kat İrtifakı / 1.Kat | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 1,900,000 | 1+1 / 40 m² | Kat Mülkiyeti / 4.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Mesudiye) | 1,550,000 | 3+1 / 110 m² | Kat Mülkiyeti / Kot 1 (-1).Kat | Konut kredisine uygun değil ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | Aydın/Efeler (Zafer) | 2,000,000 | 1+1 / 50 m² | Kat Mülkiyeti / 4.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Zafer) | 1,750,000 | 1+1 / 35 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) |
| Emlakjet | Aydın/Söke (Kemalpaşa) | 1,500,000 | 2+1 / 90 m² | Arsa Tapulu / Müstakil | Konut kredisine uygun değil ; Tapu uygun değil (Arsa Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: arsa tapu |
| Emlakjet | Aydın/Söke (Kemalpaşa) | 1,750,000 | 2+1 / 93 m² | Bilinmiyor / Müstakil | Konut kredisine uygun değil ; Tapu uygun değil (Bilinmiyor — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Aydın/Söke (Çeltikçi) | 2,000,000 | 2+1 / 100 m² | Tapu Kaydı Yok / 2.Kat | Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Aydın/Kuşadası (Değirmendere) | 107,000 | 2+1 / 64 m² | Hisseli Tapu / 2.Kat | Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu ; Anti-yem: Genç bina (4 yaş) piyasa ort. %95 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | Aydın/Kuşadası (Hacıfeyzullah) | 110,000 | 2+1 / 52 m² | Hisseli Tapu / Yüksek Giriş | Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu ; Anti-yem: Genç bina (4 yaş) piyasa ort. %95 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 1,800,000 | Stüdyo(1+0) / 30 m² | Kat İrtifakı / Kot 1 (-1).Kat | Stüdyo / 1+0 daire elendi ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İzmir/Buca (Atatürk) | 1,090,000 | 2+0 / 50 m² | Kat İrtifakı / 2.Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili') ; Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %53 altı) ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 1,075,000 | 1+1 / 55 m² | Kat İrtifakı / 4.Kat | Anti-yem: Genç bina (2 yaş) piyasa ort. %54 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Atatürk) | 1,010,000 | 1+1 / 50 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) ; Anti-yem: Genç bina (1 yaş) piyasa ort. %48 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Selçuk) | 1,375,000 | 1+1 / 25 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (25 m² < 55 m²) |
| Emlakjet | İzmir/Buca (Atatürk) | 1,000,000 | Stüdyo(1+0) / 30 m² | Kat İrtifakı / 2.Kat | Stüdyo / 1+0 daire elendi ; Anti-yem: Genç bina (2 yaş) piyasa ort. %44 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 1,850,000 | Stüdyo(1+0) / 25 m² | Kat Mülkiyeti / 2.Kat | Stüdyo / 1+0 daire elendi |
| Emlakjet | İzmir/Konak (Murat Reis) | 1,625,000 | Stüdyo(1+0) / 25 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Stüdyo / 1+0 daire elendi |
| Emlakjet | İzmir/Ödemiş (Hürriyet) | 1,850,000 | 2+1 / 110 m² | Kat Mülkiyeti / 4.Kat | Konut kredisine uygun değil |
| Emlakjet | İzmir/Ödemiş (Atatürk) | 1,800,000 | 2+1 / 90 m² | Kat İrtifakı / 4.Kat | Konut kredisine uygun değil |
| Emlakjet | İzmir/Ödemiş (Hürriyet) | 1,500,000 | 3+1 / 88 m² | Kat İrtifakı / 6.Kat | Konut kredisine uygun değil ; Kaba inşaat / yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İzmir/Aliağa (Kurtuluş) | 1,250,000 | Stüdyo(1+0) / 25 m² | Bilinmiyor / Düz Giriş (Zemin) | Stüdyo / 1+0 daire elendi ; Konut kredisine uygun değil ; Tapu uygun değil (Bilinmiyor — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İzmir/Buca (İnkılap) | 2,000,000 | 1+1 / 40 m² | Kat İrtifakı / 4.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | İzmir/Buca (Yıldız) | 1,090,000 | 1+1 / 50 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) ; Anti-yem: Genç bina (2 yaş) piyasa ort. %44 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Turgut Reis) | 1,750,000 | 1+1 / 50 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | İzmir/Buca (Yıldız) | 1,450,000 | 1+1 / 48 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (48 m² < 55 m²) ; Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %26 altı) ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Atatürk) | 1,700,000 | 1+1 / 38 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (38 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (Kazımpaşa) | 1,900,000 | 1+1 / 38 m² | Kooperatiften Tapu / 3.Kat | 1+1 net alan yetersiz (38 m² < 55 m²) ; Konut kredisine uygun değil ; Tapu uygun değil (Kooperatiften Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: kooperatiften ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İzmir/Buca (Atatürk) | 1,035,000 | 1+1 / 60 m² | Kat Mülkiyeti / 4.Kat | Anti-yem: Genç bina (1 yaş) piyasa ort. %55 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Atatürk) | 1,750,000 | 2+1 / 90 m² | Kat İrtifakı / 2.Kat | Anti-yem: Genç bina (1 yaş) piyasa ort. %48 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | Manisa/Akhisar (Kethüda) | 1,900,000 | 2+1 / 90 m² | Müstakil Tapulu / Yüksek Giriş | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Manisa/Akhisar (Hacı İshak) | 1,775,000 | 4+2 / 145 m² | Müstakil Tapulu / Düz Giriş (Zemin) | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Manisa/Akhisar (Ragıp Bey) | 2,000,000 | 3+1 / 100 m² | Kat İrtifakı / 4.Kat | Konut kredisine uygun değil |
| Emlakjet | İzmir/Buca (Kuruçeşme) | 2,250,000 | 1+1 / 40 m² | Kat Mülkiyeti / 1.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | İzmir/Aliağa (Yeni) | 2,200,000 | Stüdyo(1+0) / 33 m² | Kat Mülkiyeti / 1.Kat | Stüdyo / 1+0 daire elendi |
| Emlakjet | İzmir/Buca (Kozağaç) | 2,100,000 | 1+1 / 40 m² | Kat Mülkiyeti / 3.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | İzmir/Buca (Adatepe) | 1,400,000 | 1+1 / 45 m² | Kat İrtifakı / Düz Giriş (Zemin) | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (İnönü) | 2,070,000 | 1+1 / 40 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İzmir/Menemen (85.yıl Cumhuriyet) | 2,250,000 | 1+1 / 40 m² | Kat Mülkiyeti / 2.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (İnönü) | 2,200,000 | 1+1 / 30 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (30 m² < 55 m²) ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | Manisa/Salihli (Gaziler) | 2,125,000 | 1+1 / 50 m² | Kat Mülkiyeti / 2.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Manisa/Salihli (Gaziler) | 2,050,000 | 1+1 / 45 m² | Kat Mülkiyeti / 2.Kat | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Manisa/Saruhanlı (Cengiz Topel) | 2,100,000 | 1+1 / 50 m² | Kat İrtifakı / Çatı Katı | 1+1 net alan yetersiz (50 m² < 55 m²) ; Konut kredisine uygun değil |
| Emlakjet | Manisa/Saruhanlı (Cengiz Topel) | 2,095,000 | 1+1 / 40 m² | Kat İrtifakı / 5.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (Yeşil Pınar) | 2,200,000 | 2+1 / 60 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Konut kredisine uygun değil |
| Emlakjet | İzmir/Buca (Yaylacık) | 2,200,000 | 2+1 / 90 m² | Kat Mülkiyeti / 2.Kat | Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Dicle) | 2,150,000 | 2+1 / 80 m² | Kat İrtifakı / Kot 1 (-1).Kat | Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İzmir/Torbalı (Yedi Eylül) | 2,250,000 | 1+1 / 45 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (Villakent) | 2,125,000 | 1+1 / 40 m² | Kat İrtifakı / 2.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İzmir/Menemen (85.yıl Cumhuriyet) | 2,200,000 | 1+1 / 30 m² | Kat Mülkiyeti / Yüksek Giriş | 1+1 net alan yetersiz (30 m² < 55 m²) |
| Emlakjet | İzmir/Buca (Hürriyet) | 2,100,000 | 1+1 / 40 m² | Kat İrtifakı / 5.Kat | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Manisa/Turgutlu (Turan) | 2,100,000 | 2+1 / 95 m² | Müstakil Tapulu / 3.Kat | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | Manisa/Yunusemre (Muradiye) | 2,150,000 | 1+1 / 38 m² | Kat Mülkiyeti / Yüksek Giriş | 1+1 net alan yetersiz (38 m² < 55 m²) |
| Emlakjet | Manisa/Akhisar (Efendi) | 2,080,000 | 1+1 / 45 m² | Kat Mülkiyeti / 3.Kat | 1+1 net alan yetersiz (45 m² < 55 m²) |
| Emlakjet | Manisa/Saruhanlı (Cengiz Topel) | 2,100,000 | 1+1 / 40 m² | Kat İrtifakı / Yüksek Giriş | 1+1 net alan yetersiz (40 m² < 55 m²) |
| Emlakjet | Aydın/Efeler (Orta) | 2,230,000 | 1+1 / 50 m² | Kat Mülkiyeti / 4.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | İzmir/Bornova (Merkez) | 1,250,000 | 1+1 / 65 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu ; Hisseli tapu riski |
| Emlakjet | İzmir/Bayraklı (R.şevket İnce) | 1,890,000 | 1+1 / 40 m² | Hisseli Tapu / Düz Giriş (Zemin) | 1+1 net alan yetersiz (40 m² < 55 m²) ; Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | Manisa/Turgutlu (Kurtuluş) | 2,200,000 | 2+1 / 85 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Konut kredisine uygun değil |
| Emlakjet | İzmir/Tire (Fatih) | 1,500,000 | 3+1 / 115 m² | Kat Mülkiyeti / Kot 1 (-1).Kat | Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İzmir/Menemen (Gazi Mustafa Kemal) | 1,950,000 | 1+1 / 40 m² | Tapu Kaydı Yok / Yüksek Giriş | 1+1 net alan yetersiz (40 m² < 55 m²) ; Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İzmir/Buca (Yıldız) | 2,250,000 | 1+1 / 50 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | Manisa/Salihli (Şehitler) | 1,800,000 | 2+1 / 90 m² | Hisseli Tapu / 1.Kat | Konut kredisine uygun değil ; Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | İzmir/Torbalı (Ertuğrul) | 2,200,000 | 3+1 / 109 m² | Kat İrtifakı / 3.Kat | Konut kredisine uygun değil |
| Emlakjet | İzmir/Karabağlar (Doğanay) | 2,250,000 | 3+1 / 100 m² | Kat İrtifakı / Kot 1 (-1).Kat | Konut kredisine uygun değil ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İzmir/Buca (Atatürk) | 2,000,000 | 1+1 / 30 m² | Kat Mülkiyeti / Kot 1 (-1).Kat | 1+1 net alan yetersiz (30 m² < 55 m²) ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Aliağa (Fatih) | 2,150,000 | 1+1 / 43 m² | Kat İrtifakı / Yüksek Giriş | 1+1 net alan yetersiz (43 m² < 55 m²) |
| Emlakjet | İzmir/Bayraklı (R.şevket İnce) | 2,000,000 | 3+1 / 90 m² | Arsa Tapulu / 1.Kat | Tapu uygun değil (Arsa Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: arsa tapu |
| Emlakjet | İzmir/Buca (Atatürk) | 2,150,000 | 1+1 / 40 m² | Kat İrtifakı / Kot 1 (-1).Kat | 1+1 net alan yetersiz (40 m² < 55 m²) ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İzmir/Konak (Kahramanlar) | 2,250,000 | 1+1 / 35 m² | Kat İrtifakı / Düz Giriş (Zemin) | 1+1 net alan yetersiz (35 m² < 55 m²) ; Konut kredisine uygun değil |
| Emlakjet | Aydın/Kuşadası (Yeniköy) | 1,950,000 | 1+1 / 50 m² | Kat Mülkiyeti / Bahçe Katı | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | İstanbul/Beylikdüzü (Beylikdüzü OSB) | 1,900,000 | 3+1 / 130 m² | Kat Mülkiyeti / Yüksek Giriş | Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Bahçelievler (Zafer) | 2,400,000 | 2+1 / 80 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; Komple/ağır tadilat gerektiriyor ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Sultangazi (Gazi) | 1,850,000 | 1+1 / 60 m² | Hisseli Tapu / Düz Giriş (Zemin) | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Sultangazi (50. Yıl) | 2,400,000 | 2+1 / 75 m² | Arsa Tapulu / 5.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; Hisseli tapu riski |
| Emlakjet | İstanbul/Gaziosmanpaşa (Bağlarbaşı) | 1,890,000 | 1+1 / 45 m² | Kat İrtifakı / Bodrum Kat | 1+1 net alan yetersiz (45 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kat İrtifakı) ; Bodrum / Giriş Altı Kot kat elendi (Bodrum Kat) ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Sultangazi (Zübeyde Hanım) | 1,890,000 | 1+1 / 50 m² | Arsa Tapulu / Bahçe Katı | 1+1 net alan yetersiz (50 m² < 55 m²) ; Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu |
| Emlakjet | İstanbul/Sultangazi (Cebeci) | 1,700,000 | 1+1 / 70 m² | Arsa Tapulu / Bahçe Katı | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Kartal (Yukarı) | 2,400,000 | 1+1 / 35 m² | Arsa Tapulu / 2.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; Arsa tapulu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Beylikdüzü OSB) | 2,000,000 | 2+1 / 82 m² | Kooperatiften Tapu / Düz Giriş (Zemin) | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kooperatiften Tapu) ; Yasaklı tapu türü: kooperatiften |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 2,010,000 | 2+1 / 82 m² | Kooperatiften Tapu / Düz Giriş (Zemin) | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kooperatiften Tapu) ; Yasaklı tapu türü: kooperatiften ; Yem / Peşinat Şüphesi (İstanbul 5 yaş bina m² ortalamasının %47 altında: 22,333 vs 41,958 TL/m²) |
| Emlakjet | İzmir/Bornova (Mevlana) | 2,025,000 | Stüdyo(1+0) / 22 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Stüdyo / 1+0 daire elendi |
| Emlakjet | İstanbul/Başakşehir (Güvercintepe) | 2,275,000 | 1+1 / 15 m² | Müstakil Tapulu / Bahçe Katı | 1+1 net alan yetersiz (15 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Müstakil Tapulu) ; Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 1,220,000 | 1+1 / 80 m² | Kat Mülkiyeti / 1.Kat | Yem / Peşinat Şüphesi (İstanbul 2 yaş bina m² ortalamasının %66 altında: 14,352 vs 41,958 TL/m²) ; Anti-yem: Genç bina (2 yaş) piyasa ort. %67 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu genel merkez) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Esenler (Fatih) | 1,350,000 | 1+1 / 75 m² | Hisseli Tapu / Çatı Katı | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İzmir/Buca (Adatepe) | 2,210,000 | 2+1 / 90 m² | Kat İrtifakı / 1.Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %35 altı) ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:cagan emlak) piyasa ortalamasının %40+ altında 14 adet ilan girmiş |
| Emlakjet | İzmir/Kemalpaşa (Bağyurdu Kazımpaşa) | 2,200,000 | 1+1 / 250 m² | Müstakil Tapulu / 1.Kat | Konut kredisine uygun değil ; Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İzmir/Konak (Ali Reis) | 1,600,000 | 2+1 / 100 m² | Müstakil Tapulu / Müstakil | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İstanbul/Bağcılar (15 Temmuz) | 1,850,000 | 2+1 / 80 m² | Hisseli Tapu / Bahçe Katı | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (Mehmet Akif) | 2,250,000 | 2+1 / 80 m² | Hisseli Tapu / 4.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (İnönü) | 1,999,999 | 2+1 / 85 m² | Hisseli Tapu / 6.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (İnönü) | 2,050,000 | 2+1 / 75 m² | Yabancıdan / Yüksek Giriş | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Yabancıdan) ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Güngören (Haznedar) | 2,250,000 | 2+1 / 80 m² | Kat Mülkiyeti / Bahçe Katı | İstanbul deprem kalkanı: 1999 öncesi (31 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Cumhuriyet) | 1,560,000 | 2+1 / 95 m² | Kat Mülkiyeti / 3.Kat | Yem / Peşinat Şüphesi (İstanbul 2 yaş bina m² ortalamasının %74 altında: 15,600 vs 60,083 TL/m²) ; Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Pendik (Esenyalı) | 1,750,000 | 2+1 / 85 m² | Arsa Tapulu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; Arsa tapulu |
| Emlakjet | İstanbul/Sancaktepe (Mevlana) | 2,250,000 | 3+1 / 85 m² | Hisseli Tapu / Düz Giriş (Zemin) | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | İzmir/Menemen (Gazi Mustafa Kemal) | 2,000,000 | 1+1 / 50 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | İstanbul/Kartal (Soğanlık Yeni) | 2,149,000 | 1+1 / 39 m² | Tapu Kaydı Yok / Yüksek Giriş | 1+1 net alan yetersiz (39 m² < 55 m²) ; Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İzmir/Menemen (85.yıl Cumhuriyet) | 2,250,000 | 1+1 / 35 m² | Kat İrtifakı / 3.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) ; Konut kredisine uygun değil |
| Emlakjet | İstanbul/Beylikdüzü (Kavaklı) | 2,200,000 | 2+1 / 140 m² | Tapu Kaydı Yok / Bahçe Katı | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; Anti-yem: Genç bina (8 yaş) piyasa ort. %65 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İstanbul/Bahçelievler (Fevzi Çakmak) | 1,855,000 | 2+1 / 80 m² | Hisseli Tapu / Bahçe Katı | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (31 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Cumhuriyet) | 1,400,000 | 1+1 / 75 m² | Kat Mülkiyeti / 3.Kat | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %71 altında: 17,500 vs 60,083 TL/m²) ; Anti-yem: Genç bina (1 yaş) piyasa ort. %60 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İzmir/Konak (Barbaros) | 1,950,000 | 2+1 / 70 m² | Kat Mülkiyeti / Kot 1 (-1).Kat | Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İstanbul/Beylikdüzü (Beylikdüzü OSB) | 1,560,000 | 2+1 / 95 m² | Kat Mülkiyeti / 1.Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 1,480,000 | 2+1 / 95 m² | Kat Mülkiyeti / 2.Kat | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %65 altında: 14,800 vs 41,958 TL/m²) ; Anti-yem: Genç bina (1 yaş) piyasa ort. %66 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Küçükçekmece (Mehmet Akif) | 950,000 | 1+1 / 60 m² | Arsa Tapulu / Yüksek Giriş | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi ; Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %68 altı) |
| Emlakjet | İstanbul/Avcılar (Mustafa Kemalpaşa) | 2,350,000 | 2+1 / 98 m² | Tapu Kaydı Yok / 5.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi ; Anti-yem: Şablon/yem ifadesi tespit edildi ('firmamıza özel kredi') |
| Emlakjet | İstanbul/Beylikdüzü (Barış) | 2,450,000 | 3+1 / 115 m² | Kat Mülkiyeti / Yüksek Giriş | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %59 altında: 20,416 vs 49,375 TL/m²) ; Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu genel merkez) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İzmir/Buca (Şirinkapı) | 3,600,000 | 1+1 / 48 m² | Kat İrtifakı / Yüksek Giriş | Bütçe üstü (3,600,000 TL > 2,250,000 TL) ; 1+1 net alan yetersiz (48 m² < 55 m²) |
| Emlakjet | İzmir/Menemen (İnönü) | 1,750,000 | 1+1 / 33 m² | Kat İrtifakı / Düz Giriş (Zemin) | 1+1 net alan yetersiz (33 m² < 55 m²) |
| Emlakjet | İstanbul/Başakşehir (Güvercintepe) | 2,050,000 | 3+1 / 110 m² | Hisseli Tapu / 1.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu |
| Emlakjet | İstanbul/Bahçelievler (Zafer) | 2,400,000 | 2+1 / 85 m² | Hisseli Tapu / 5.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Barış) | 1,800,000 | 2+1 / 80 m² | Kat Mülkiyeti / Düz Giriş (Zemin) | Yem / Peşinat Şüphesi (İstanbul 5 yaş bina m² ortalamasının %59 altında: 20,000 vs 49,375 TL/m²) |
| Emlakjet | İstanbul/Avcılar (Cihangir) | 1,890,000 | 3+1 / 100 m² | Kat Mülkiyeti / Bahçe Katı | İstanbul deprem kalkanı: 1999 öncesi (31 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (Mehmet Akif) | 1,629,000 | 1+1 / 70 m² | Arsa Tapulu / 4.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İzmir/Konak (Altıntaş) | 1,850,000 | 1+1 / 50 m² | Kat İrtifakı / Düz Giriş (Zemin) | 1+1 net alan yetersiz (50 m² < 55 m²) |
| Emlakjet | İstanbul/Bahçelievler (Zafer) | 487,000 | 2+1 / 69 m² | Kat İrtifakı / 3.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kat İrtifakı) |
| Emlakjet | İzmir/Menemen (Gazi) | 2,200,000 | Stüdyo(1+0) / 30 m² | Kat İrtifakı / 1.Kat | Stüdyo / 1+0 daire elendi ; Bina yapım aşamasında (oturuma hazır değil) |
| Emlakjet | İstanbul/Beylikdüzü (Cumhuriyet) | 1,995,000 | 1+1 / 100 m² | Kooperatiften Tapu / 12.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kooperatiften Tapu) ; Yasaklı tapu türü: kooperatiften ; Anti-yem: Genç bina (8 yaş) piyasa ort. %58 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 2,399,999 | 1+1 / 80 m² | Kat Mülkiyeti / 3.Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('firmamıza özel kredi') ; Anti-yem: Genç bina (0 yaş) piyasa ort. %42 altında ve somut daire bilgisi yetersiz/çelişkili |
| Emlakjet | İstanbul/Küçükçekmece (Mehmet Akif) | 2,200,000 | 2+1 / 80 m² | Arsa Tapulu / 2.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Barış) | 1,620,000 | 2+1 / 100 m² | Kat Mülkiyeti / 2.Kat | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %69 altında: 15,428 vs 49,375 TL/m²) ; Anti-yem: Şablon/yem ifadesi tespit edildi ('finans ekibimiz') ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu genel merkez) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Küçükçekmece (Yeşilova) | 2,200,000 | 2+1 / 80 m² | Hisseli Tapu / Bahçe Katı | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Bağcılar (Kazım Karabekir) | 1,850,000 | 2+1 / 85 m² | Kat İrtifakı / Çatı Katı | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kat İrtifakı) |
| Emlakjet | Aydın/Efeler (Zafer) | 1,950,000 | 2+1 / 90 m² | Kat Mülkiyeti / Kot 1 (-1).Kat | Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İstanbul/Pendik (Yayalar) | 1,450,000 | 1+1 / 35 m² | Tapu Kaydı Yok / 3.Kat | 1+1 net alan yetersiz (35 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; Bina yapım aşamasında (oturuma hazır değil) ; İstanbul anti-yem kalkanı: Yasaklı ifade ('peşinat') ; Yem / Peşinat Şüphesi (İstanbul 0 yaş bina m² ortalamasının %59 altında: 27,884 vs 67,668 TL/m²) |
| Emlakjet | İstanbul/Avcılar (Tahtakale) | 2,250,000 | 1+1 / 30 m² | Tapu Kaydı Yok / 5.Kat | 1+1 net alan yetersiz (30 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; Bina yapım aşamasında (oturuma hazır değil) ; İstanbul anti-yem kalkanı: Yasaklı ifade ('peşinat') |
| Emlakjet | İzmir/Buca (Kozağaç) | 2,235,000 | 1+1 / 40 m² | Kat İrtifakı / Kot 1 (-1).Kat | 1+1 net alan yetersiz (40 m² < 55 m²) ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) |
| Emlakjet | İstanbul/Küçükçekmece (Kanarya) | 2,475,000 | 2+1 / 80 m² | Arsa Tapulu / 3.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; İstanbul deprem kalkanı: 1999 öncesi (31 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (İnönü) | 2,450,000 | 2+1 / 90 m² | Hisseli Tapu / 4.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi ; İstanbul anti-yem kalkanı: Yasaklı ifade ('bodrum') |
| Emlakjet | İstanbul/Pendik (Kavakpınar) | 2,499,999 | 1+1 / 55 m² | Arsa Tapulu / Düz Giriş (Zemin) | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; Arsa tapulu ; Nem / rutubet riski ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İzmir/Menemen (İnönü) | 2,250,000 | 1+1 / 48 m² | Kat Mülkiyeti / Bahçe Katı | 1+1 net alan yetersiz (48 m² < 55 m²) |
| Emlakjet | İstanbul/Bağcılar (Fatih) | 2,500,000 | 2+1 / 100 m² | Hisseli Tapu / 5.Kat | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; Hisseli tapu riski ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Bahçelievler (Zafer) | 2,400,000 | 2+1 / 70 m² | Hisseli Tapu / Düz Giriş (Zemin) | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Hisseli Tapu) ; Yasaklı tapu türü: hisseli tapu ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Küçükçekmece (Cumhuriyet) | 1,980,000 | 2+1 / 90 m² | Kat İrtifakı / 2.Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kat İrtifakı) ; İstanbul deprem kalkanı: 1999 öncesi (31 yaş > 25) bina otomatik elendi |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 1,650,000 | 2+1 / 100 m² | Kat Mülkiyeti / 5.Kat | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %64 altında: 15,000 vs 41,958 TL/m²) ; Anti-yem: Genç bina (1 yaş) piyasa ort. %65 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu genel merkez) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | İstanbul/Beylikdüzü (Yakuplu) | 1,500,000 | 1+1 / 75 m² | Kat Mülkiyeti / 5.Kat | Yem / Peşinat Şüphesi (İstanbul 1 yaş bina m² ortalamasının %55 altında: 18,750 vs 41,958 TL/m²) ; Anti-yem: Genç bina (1 yaş) piyasa ort. %57 altında ve somut daire bilgisi yetersiz/çelişkili ; Anti-yem (Ofis): Aynı emlak ofisi (ofis:sahin insaat ve sirketler grubu genel merkez) piyasa ortalamasının %40+ altında 5 adet ilan girmiş |
| Emlakjet | Aydın/Kuşadası (Değirmendere) | 1,800,000 | Stüdyo(1+0) / 40 m² | Kat İrtifakı / Düz Giriş (Zemin) | Stüdyo / 1+0 daire elendi |
| Emlakjet | İzmir/Buca (Çamlıkule) | 2,199,000 | 2+0 / 50 m² | Kat İrtifakı / 2.Kat | Açıklamada 'imar barışı' geçiyor |
| Emlakjet | İzmir/Tire (Ketenci) | 2,100,000 | 3+1 / 100 m² | Müstakil Tapulu / 4.Kat | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) ; Komple/ağır tadilat gerektiriyor |
| Emlakjet | İzmir/Karabağlar (Şehitler) | 1,049,000 | Stüdyo(1+0) / 22 m² | Kat Mülkiyeti / Yüksek Giriş | Stüdyo / 1+0 daire elendi ; Konut kredisine uygun değil |
| Emlakjet | İzmir/Konak (Mehmet Akif) | 2,090,000 | 2+1 / 92 m² | Müstakil Tapulu / Düz Giriş (Zemin) | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İzmir/Karabağlar (Vatan) | 1,740,000 | 2+1 / 75 m² | Kat Mülkiyeti / Bodrum Kat | Bodrum / Giriş Altı Kot kat elendi (Bodrum Kat) |
| Emlakjet | İzmir/Buca (Mustafa Kemal) | 1,650,000 | 3+1 / 150 m² | Kat Mülkiyeti / 4.Kat | Açıklamada 'imar barışı' geçiyor |
| Emlakjet | İzmir/Konak (Cengiz Topel) | 2,070,000 | 2+1 / 75 m² | Kat Mülkiyeti / 3.Kat | Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %23 altı) |
| Emlakjet | İzmir/Karabağlar (Selvili) | 1,600,000 | Stüdyo(1+0) / 35 m² | Kat Mülkiyeti / Yüksek Giriş | Stüdyo / 1+0 daire elendi |
| Emlakjet | İzmir/Konak (Duatepe) | 2,200,000 | 2+1 / 68 m² | Müstakil Tapulu / Müstakil | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İstanbul/Sultangazi (Yunus Emre) | 1,900,000 | 2+1 / 80 m² | Arsa Tapulu / Kot 1 (-1).Kat | İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Arsa Tapulu) ; Yasaklı tapu türü: arsa tapu ; Bodrum / Giriş Altı Kot kat elendi (Kot 1 (-1).Kat) ; İstanbul deprem kalkanı: 1999 öncesi (28 yaş > 25) bina otomatik elendi |
| Emlakjet | İzmir/Konak (Ulubatlı) | 2,250,000 | 2+1 / 100 m² | Müstakil Tapulu / Müstakil | Tapu uygun değil (Müstakil Tapulu — Kat Mülkiyeti/Kat İrtifakı şart) |
| Emlakjet | İstanbul/Esenler (Fatih) | 1,990,000 | 1+1 / 50 m² | Kat İrtifakı / Bodrum Kat | 1+1 net alan yetersiz (50 m² < 55 m²) ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Kat İrtifakı) ; Bodrum / Giriş Altı Kot kat elendi (Bodrum Kat) |
| Emlakjet | İstanbul/Sultangazi (Cebeci) | 1,650,000 | 2+1 / 70 m² | Tapu Kaydı Yok / Bahçe Katı | Konut kredisine uygun değil ; İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir (Tapu Kaydı Yok) ; Yem / Peşinat Şüphesi (İstanbul 0 yaş bina m² ortalamasının %60 altında: 22,000 vs 54,874 TL/m²) ; Anti-yem: Genç bina (0 yaş) piyasa ort. %42 altında ve somut daire bilgisi yetersiz/çelişkili |
| Hepsiemlak | Manisa/Salihli (Sağlık) | 1,450,000 | 2+1 / 70 m² | Hisseli Tapu / 5. Kat | Tapu uygun değil (Hisseli Tapu — Kat Mülkiyeti/Kat İrtifakı şart) ; Yasaklı tapu türü: hisseli tapu |
| Hepsiemlak | Manisa/Turgutlu (Atatürk) | 1,750,000 | 2+1 / 67 m² | Kat Mülkiyeti / Yüksek Giriş | Komple/ağır tadilat gerektiriyor |
| Hepsiemlak | İzmir/Buca (Adatepe) | 1,510,000 | 2+1 / 87 m² | Yabancıdan / 1. Kat | Tapu uygun değil (Yabancıdan — Kat Mülkiyeti/Kat İrtifakı şart) ; Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili daire seçenekleri') ; Anti-yem: Genç bina (1 yaş) piyasa ort. %54 altında ve somut daire bilgisi yetersiz/çelişkili |
| Hepsiemlak | İzmir/Buca (Kozağaç) | 1,420,000 | 2+1 / 75 m² | Kat Mülkiyeti / 3. Kat | Anti-yem: Genç bina (3 yaş) piyasa ort. %50 altında ve somut daire bilgisi yetersiz/çelişkili |
| Hepsiemlak | İzmir/Buca (Kuruçeşme) | 1,545,000 | 2+1 / 75 m² | Kat İrtifakı / 3. Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili daire seçenekleri') ; Anti-yem: Genç bina (0 yaş) piyasa ort. %46 altında ve somut daire bilgisi yetersiz/çelişkili |
| Sahibinden | Manisa/Şehzadeler (Sancaklıbozköy) | 1,560,000 | 3+1 / 96 m² | Tapu Kaydı Yok / 2. Kat | Konut kredisine uygun değil ; Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) |
| Sahibinden | Manisa/Şehzadeler (Sancaklıbozköy) | 1,800,000 | 2+1 / 87 m² | Tapu Kaydı Yok / 1. Kat | Konut kredisine uygun değil ; Tapu uygun değil (Tapu Kaydı Yok — Kat Mülkiyeti/Kat İrtifakı şart) |
| Sahibinden | Manisa/Ahmetli (Altıeylül) | 1,700,000 | 3+1 / 149 m² | Kat İrtifakı / 2. Kat | Kaba inşaat / yapım aşamasında (oturuma hazır değil) ; Bina yapım aşamasında (oturuma hazır değil) |
| Sahibinden | İzmir/Buca (Adatepe) | 1,510,000 | 2+1 / 90 m² | Kat İrtifakı / 2. Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili') ; Anti-yem: Genç bina (0 yaş) piyasa ort. %61 altında ve somut daire bilgisi yetersiz/çelişkili |
| Sahibinden | İzmir/Buca (Atatürk) | 1,750,000 | 2+1 / 70 m² | Kat Mülkiyeti / 2. Kat | Anti-yem: Şablon/yem ifadesi tespit edildi ('kira garantili') |
