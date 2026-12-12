# Emlak Avcısı — 7/24 Bağımsız Kurulum Rehberi (Sıfır AI Kotası)

Bu rehberle proje **Antigravity kapalıyken ve bilgisayarınız kapalıyken bile** GitHub Actions üzerinde her 30 dakikada bir (TSİ 08:00–23:00) çalışır, **75+ puanlı** yeni veya fiyatı düşen fırsatları anında **Telegram’dan telefonunuza** bildirir ve canlı panoyu **GitHub Pages** üzerinde günceller.

---

## Adım 1: 1 Dakikada Telegram Botu Açıp Token ve Chat ID Alma
1. Telegram’da **`@BotFather`** hesabını açın ve `/newbot` yazın.
2. Botunuza bir ad (örn. `Emlak Firsat Avcisi`) ve `bot` ile biten kullanıcı adı (örn. `mert_emlak_avcisi_bot`) verin.
3. `@BotFather` size **`TELEGRAM_BOT_TOKEN`** değerini verecek (örn. `123456789:ABCdef...`) — kopyalayın.
4. Oluşturduğunuz bota tıklayıp **Start / Başlat** deyin ve bir mesaj (örn. `merhaba`) gönderin.
5. Tarayıcıda şu adresi açın (`<TOKEN>` yerine kendi token’ınızı yazın):
   `https://api.telegram.org/bot<TOKEN>/getUpdates`
   Açılan JSON içindeki `"chat":{"id": 987654321 ...}` sayısını **`TELEGRAM_CHAT_ID`** olarak kopyalayın.

---

## Adım 2: Projeyi GitHub’a (Private Repo) Yükleme
1. GitHub’da yeni bir depo oluşturun (örn. `emlak-avcisi`, **Private** seçin — *README eklemeyin*).
2. `C:\Users\merto\Documents\emlak-avcisi` klasöründe PowerShell açıp çalıştırın (`<KULLANICI>` yerine GitHub kullanıcı adınızı yazın):

```powershell
git init
git branch -M main
git add .
git commit -m "ilk kurulum: 7/24 bagimsiz emlak avcisi"
git remote add origin https://github.com/<KULLANICI>/emlak-avcisi.git
git push -u origin main
```

---

## Adım 3: GitHub’a 2 Gizli Anahtarı (Secrets) Girme
1. GitHub deponuzda **Settings → Secrets and variables → Actions** menüsüne girin.
2. **New repository secret** butonuna tıklayarak şu 2 anahtarı ekleyin:
   - `TELEGRAM_BOT_TOKEN` → Adım 1’de aldığınız bot token’ı
   - `TELEGRAM_CHAT_ID` → Adım 1’de aldığınız sayısal Chat ID

---

## Adım 4: Canlı Mobil Panoyu (GitHub Pages) Tek Tıkla Açma
1. GitHub deponuzda **Settings → Pages** menüsüne girin.
2. **Build and deployment → Source** altında **Deploy from a branch** seçin.
3. **Branch** olarak **`main`**, klasör olarak **`/docs`** seçip **Save**’e tıklayın.
4. 1–2 dakika içinde canlı panonuz **`https://<KULLANICI>.github.io/emlak-avcisi/`** adresinde yayına girer (Telegram mesajlarındaki *"Canlı Fırsat Panosu"* linki otomatik buraya yönlenir).
   > **Not:** GitHub Free hesaplarında GitHub Pages yalnızca **Public** repolarda ücretsizdir (Private repoda Pages için GitHub Pro gerekir). Panoyu telefonunuzdan ücretsiz yayınlamak isterseniz repoyu Public yapabilir veya lokaldeki `output/firsat_panosu.html` dosyasını kullanabilirsiniz.
5. İlk bulut taramasını hemen denemek için **Actions → Emlak Avcısı — 7/24 Bulut Delta Tarama → Run workflow** butonuna basın.

---

## Adım 5 (İsteğe Bağlı): Bilgisayar Açıkken Sahibinden’i de Yakalama
Bilgisayarınız açıkken Sahibinden ilanlarını da saatte 1 kez arka planda yakalamak için:

```powershell
# 1) Bağımlılıkları kur (ilk seferde bir kez)
pip install -r requirements.txt
playwright install chromium

# 2) Yerel Telegram için .env dosyasını oluştur (.env.example kopyalayıp içine token ve chat id yaz)
Copy-Item .env.example .env

# 3) (İsteğe bağlı) Sahibinden çerezini 1 kez kalıcı profile kaydet
powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -ProfilHazirla

# 4) Windows Görev Zamanlayıcı servisini tek tıkla kur
powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1
```

- Görevi kaldırmak isterseniz:
  `powershell -ExecutionPolicy Bypass -File .\scripts\windows_servis_kur.ps1 -Kaldir`
- Telegram bağlantısını test etmek için:
  `python scripts/telegram_bildir.py --test`
