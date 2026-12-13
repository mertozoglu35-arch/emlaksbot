# Emlak Avcısı — Çalışma Alanı Kuralları (`AGENTS.md`)

## Zorunlu Senkronizasyon ve Yayın Sırası
Bu projede GitHub Actions 7/24 bulut taraması (`data/raw/delta_*.json`) ürettiği için, yerel herhangi bir skorlama, pano güncelleme veya yayın işleminde **her zaman** şu sıra izlenir:

1. **Önce `git pull`:**
   `git pull --no-rebase -X ours origin main` ile bulutta toplanan en güncel ham verileri (`data/raw/`), geçmişi ve raporları çek.
2. **Sonra `puanla_ve_raporla.py`:**
   `python scripts/puanla_ve_raporla.py --no-toast` (veya delta taramasında `--delta`) çalıştırarak yeni gelen tüm verileri skorla ve `output/firsat_panosu.html` + `docs/index.html` dosyalarını üret.
3. **En son `git push`:**
   `git add` → `git commit` → `git push origin main` ile güncel verileri ve canlı GitHub Pages panosunu gönder.

> Hiçbir zaman `git pull` yapmadan `puanla_ve_raporla.py` çalıştırıp `git push` atma; aksi hâlde buluttan yeni düşen ham delta ilanları panoya işlenmeden ezilebilir.
