#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Emlak Avcısı — Sahibinden & Hepsiemlak Resmi E-posta Bildirim Köprüsü (IMAP).

Cloudflare engellerine takılmadan, kullanıcının Sahibinden ve Hepsiemlak'ta oluşturduğu
resmi "Kayıtlı Arama / Yeni İlan / Fiyatı Düşen" e-posta bildirimlerini IMAP (Gmail App Password)
üzerinden okur, yeni ilan başlıklarını/fiyatlarını/linklerini ayrıştırır,
output/anlik_alarmlar.md dosyasına ekler ve Telegram'a anında bildirir.

IMAP_EMAIL veya IMAP_APP_PASSWORD tanımlı değilse hata vermeden sessizce atlar.
"""

from __future__ import annotations

import argparse
import email
import html as html_lib
import imaplib
import json
import os
import re
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from email.header import decode_header
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import telegram_bildir

CONFIG_PATH = BASE_DIR / "config.json"
ALARMLAR_PATH = BASE_DIR / "output" / "anlik_alarmlar.md"
MAIL_HIST_PATH = BASE_DIR / "data" / "mail_bildirim_gecmisi.json"
TR_TZ = timezone(timedelta(hours=3))


def now_tr() -> datetime:
    return datetime.now(TR_TZ).replace(tzinfo=None)


def load_budget_limits() -> Tuple[int, int]:
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        butce = cfg.get("butce", {})
        return int(butce.get("max_fiyat_tl", 2250000)), int(butce.get("hedef_max_fiyat_tl", 2000000))
    except Exception:
        return 2250000, 2000000


def decode_mime_header(raw_val: Optional[str]) -> str:
    if not raw_val:
        return ""
    parts: List[str] = []
    for chunk, enc in decode_header(raw_val):
        if isinstance(chunk, bytes):
            try:
                parts.append(chunk.decode(enc or "utf-8", errors="ignore"))
            except Exception:
                parts.append(chunk.decode("utf-8", errors="ignore"))
        else:
            parts.append(str(chunk))
    return " ".join("".join(parts).split()).strip()


def clean_html_to_text(raw_html: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.I | re.S)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</(p|div|tr|li|td|h[1-6])>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_lib.unescape(text)
    lines = [" ".join(ln.split()) for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def parse_price_from_text(text: str) -> Optional[int]:
    if not text:
        return None
    matches = re.findall(r"(\d{1,3}(?:\.\d{3}){1,3})\s*(?:TL|₺)", text, flags=re.I)
    for m in matches:
        val = int(m.replace(".", ""))
        if 200000 <= val <= 50000000:
            return val
    return None


def extract_canonical_portal_url(raw_href: str) -> Optional[Tuple[str, str, str]]:
    """
    Ham href (veya yönlendirme/tracking linki) içinden Sahibinden veya Hepsiemlak
    ilan URL'si ve ilan_id çıkarır.
    Dönüş: (portal, ilan_id, clean_url) veya None
    """
    if not raw_href:
        return None
    href = html_lib.unescape(raw_href).strip()

    # Tracking / redirect parametreleri içinde gömülü URL varsa çöz
    candidates = [href]
    unquoted = urllib.parse.unquote(href)
    if unquoted != href:
        candidates.append(unquoted)
    for m_inner in re.findall(r"https?://[^\s\"'<>]+", unquoted):
        candidates.append(m_inner)

    for c in candidates:
        c_clean = c.split("#")[0].split("?")[0].rstrip("/")
        # Sahibinden ilan linki: https://www.sahibinden.com/ilan/...-1325293630/detay
        ms = re.search(r"(https?://(?:www\.|m\.)?sahibinden\.com/ilan/[^\s\"'<>]*?(\d{8,12})(?:/detay)?)", c_clean, re.I)
        if ms:
            url_norm = ms.group(1)
            if not url_norm.lower().endswith("/detay"):
                url_norm += "/detay"
            url_norm = re.sub(r"^https?://m\.", "https://www.", url_norm, flags=re.I)
            return "sahibinden", ms.group(2), url_norm

        # Hepsiemlak ilan linki: https://www.hepsiemlak.com/...-satilik/daire/133609-19
        mh = re.search(
            r"(https?://(?:www\.|m\.)?hepsiemlak\.com/[^\s\"'<>]*?(?:satilik|daire)/[^\s\"'<>]*?(\d{4,9}-\d{1,7}))",
            c_clean,
            re.I,
        )
        if mh:
            url_norm = re.sub(r"^https?://m\.", "https://www.", mh.group(1), flags=re.I)
            return "hepsiemlak", mh.group(2), url_norm

    return None


def parse_alert_email_listings(
    sender: str,
    subject: str,
    html_body: str,
    text_body: str,
) -> List[Dict[str, Any]]:
    """
    Sahibinden veya Hepsiemlak kayıtlı arama bildirim e-postasından tüm ilan
    başlıklarını, fiyatlarını, fiyat düşüşü etiketlerini ve linklerini çıkarır.
    """
    sender_low = (sender or "").lower()
    subj_low = (subject or "").lower()
    is_drop_mail = any(k in subj_low for k in ["fiyatı düşen", "fiyati dusen", "fiyat düşüş", "indirim"])

    found_by_key: Dict[Tuple[str, str], Dict[str, Any]] = {}

    # 1) HTML içindeki <a href="..."> bloklarını ve çevreleyen metni tara
    if html_body:
        for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_body, flags=re.I | re.S):
            parsed = extract_canonical_portal_url(m.group(1))
            if not parsed:
                continue
            portal, ilan_id, clean_url = parsed
            anchor_text = " ".join(clean_html_to_text(m.group(2)).split())

            # Linkin etrafındaki kart penceresinden fiyat, oda ve konum ipuçları çıkar
            win_start = max(0, m.start() - 350)
            win_end = min(len(html_body), m.end() + 750)
            win_text = clean_html_to_text(html_body[win_start:win_end])
            fiyat_tl = parse_price_from_text(anchor_text) or parse_price_from_text(win_text)

            room_m = re.search(r"\b(\d+(?:\.\d+)?\s*\+\s*\d+)\b", anchor_text + " " + win_text)
            oda = re.sub(r"\s+", "", room_m.group(1)) if room_m else ""

            key = (portal, ilan_id)
            prev = found_by_key.get(key)
            # Başlık olarak en anlamlı (buton metni olmayan) anchor metnini tercih et
            generic_labels = {"ilana git", "ilanı gör", "ilani gor", "detay", "incele", "görüntüle", "goruntule", ""}
            good_title = anchor_text if anchor_text.lower() not in generic_labels and len(anchor_text) >= 6 else ""

            if prev is None:
                found_by_key[key] = {
                    "portal": portal,
                    "ilan_id": ilan_id,
                    "baslik": good_title or subject or f"{portal.title()} İlan #{ilan_id}",
                    "fiyat_tl": fiyat_tl,
                    "oda_sayisi": oda,
                    "url": clean_url,
                    "fiyat_dustu": is_drop_mail or ("fiyatı düştü" in win_text.lower()),
                    "kaynak_konu": subject,
                }
            else:
                if good_title and (len(good_title) > len(prev["baslik"]) or prev["baslik"] == subject):
                    prev["baslik"] = good_title
                if not prev["fiyat_tl"] and fiyat_tl:
                    prev["fiyat_tl"] = fiyat_tl
                if not prev["oda_sayisi"] and oda:
                    prev["oda_sayisi"] = oda

    # 2) Düz metin (text/plain) fallback
    if text_body:
        for m in re.finditer(r"https?://[^\s<>\"']+", text_body):
            parsed = extract_canonical_portal_url(m.group(0))
            if not parsed:
                continue
            portal, ilan_id, clean_url = parsed
            key = (portal, ilan_id)
            if key in found_by_key:
                continue
            win_start = max(0, m.start() - 250)
            win_end = min(len(text_body), m.end() + 250)
            win_txt = text_body[win_start:win_end]
            fiyat_tl = parse_price_from_text(win_txt)
            room_m = re.search(r"\b(\d+(?:\.\d+)?\s*\+\s*\d+)\b", win_txt)
            oda = re.sub(r"\s+", "", room_m.group(1)) if room_m else ""
            found_by_key[key] = {
                "portal": portal,
                "ilan_id": ilan_id,
                "baslik": subject or f"{portal.title()} İlan #{ilan_id}",
                "fiyat_tl": fiyat_tl,
                "oda_sayisi": oda,
                "url": clean_url,
                "fiyat_dustu": is_drop_mail,
                "kaynak_konu": subject,
            }

    # Gönderen yalnızca sahibinden/hepsiemlak değilse bile ilan linki eşleşmişse al
    _ = sender_low
    return list(found_by_key.values())


def extract_email_bodies(msg: email.message.Message) -> Tuple[str, str]:
    html_parts: List[str] = []
    text_parts: List[str] = []
    if msg.is_multipart():
        for part in msg.walk():
            ctype = (part.get_content_type() or "").lower()
            disp = str(part.get("Content-Disposition") or "").lower()
            if "attachment" in disp:
                continue
            payload = part.get_payload(decode=True)
            if not payload:
                continue
            charset = part.get_content_charset() or "utf-8"
            try:
                decoded = payload.decode(charset, errors="ignore")
            except Exception:
                decoded = payload.decode("utf-8", errors="ignore")
            if ctype == "text/html":
                html_parts.append(decoded)
            elif ctype == "text/plain":
                text_parts.append(decoded)
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            try:
                decoded = payload.decode(charset, errors="ignore")
            except Exception:
                decoded = payload.decode("utf-8", errors="ignore")
            if (msg.get_content_type() or "").lower() == "text/html":
                html_parts.append(decoded)
            else:
                text_parts.append(decoded)
    return "\n".join(html_parts), "\n".join(text_parts)


def load_mail_history() -> Dict[str, Any]:
    if MAIL_HIST_PATH.exists():
        try:
            with open(MAIL_HIST_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"gonderilen_anahtarlar": [], "son_kontrol": None}


def save_mail_history(hist: Dict[str, Any]) -> None:
    MAIL_HIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    hist["gonderilen_anahtarlar"] = hist.get("gonderilen_anahtarlar", [])[-1000:]
    hist["son_kontrol"] = now_tr().strftime("%Y-%m-%dT%H:%M:%S")
    with open(MAIL_HIST_PATH, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=2)


def append_to_alarms_md(items: List[Dict[str, Any]], now_str: str, hedef_max: int) -> None:
    if not items:
        return
    ALARMLAR_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not ALARMLAR_PATH.exists():
        with open(ALARMLAR_PATH, "w", encoding="utf-8") as f:
            f.write("# Anlık Fırsat Alarmları (75+ Puan · Yeni veya Fiyatı Düşen)\n\n")

    lines = ["", f"## [{now_str}] — E-posta Bildirim Köprüsü ({len(items)} Yeni İlan)", ""]
    for x in items:
        portal_lbl = x["portal"].title()
        tag = "FİYAT DÜŞTÜ (Mail)" if x.get("fiyat_dustu") else "YENİ İLAN (Mail)"
        fiyat = x.get("fiyat_tl")
        fiyat_s = f"**{fiyat:,} TL**".replace(",", ".") if fiyat else "Fiyat ilanda"
        if fiyat and fiyat > hedef_max:
            fiyat_s += " *(Pazarlık Paylı ≤ 2M Hedef)*"
        oda_s = f" · {x['oda_sayisi']}" if x.get("oda_sayisi") else ""
        lines.append(
            f"- **[{tag} · {portal_lbl}]** {x['baslik']} — {fiyat_s}{oda_s} | [İlana Git]({x['url']})"
        )
    lines.append("")
    with open(ALARMLAR_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))


def send_mail_items_to_telegram(items: List[Dict[str, Any]], hedef_max: int) -> int:
    token, chat_id, dash = telegram_bildir.get_telegram_credentials()
    if not token or not chat_id:
        return 0
    sent = 0
    safe_dash = html_lib.escape(dash, quote=True) if dash else ""
    for x in items:
        portal_up = html_lib.escape(x["portal"].upper())
        baslik = html_lib.escape(x.get("baslik", "")[:140])
        fiyat = x.get("fiyat_tl")
        if fiyat:
            fiyat_s = f"{fiyat:,} TL".replace(",", ".")
            if fiyat > hedef_max:
                fiyat_s += " 🤝 <i>(Pazarlık Paylı ≤ 2M Hedef)</i>"
        else:
            fiyat_s = "İlan sayfasında kontrol edin"
        oda_line = f"\n🏠 <b>Oda:</b> {html_lib.escape(x['oda_sayisi'])}" if x.get("oda_sayisi") else ""
        header = (
            f"📉 <b>{portal_up} FİYAT DÜŞTÜ (E-posta)</b>"
            if x.get("fiyat_dustu")
            else f"📬 <b>{portal_up} YENİ İLAN (E-posta)</b>"
        )
        safe_url = html_lib.escape(x["url"], quote=True)
        links = f'🔗 <a href="{safe_url}">İlana Git</a>'
        if safe_dash:
            links += f'  |  📊 <a href="{safe_dash}">Canlı Fırsat Panosu</a>'
        msg = (
            f"{header}\n"
            f"🏷 <b>{baslik}</b>\n"
            f"💰 <b>Fiyat:</b> {fiyat_s}{oda_line}\n\n"
            f"{links}"
        )
        if telegram_bildir.send_telegram_html(msg, token, chat_id):
            sent += 1
    return sent


def run_imap_bridge(days_back: int = 2, dry_run: bool = False) -> int:
    telegram_bildir.load_dotenv_file()
    imap_email = (os.environ.get("IMAP_EMAIL") or "").strip()
    imap_pass = (os.environ.get("IMAP_APP_PASSWORD") or "").strip()
    imap_host = (os.environ.get("IMAP_HOST") or "imap.gmail.com").strip()
    imap_port = int((os.environ.get("IMAP_PORT") or "993").strip())
    imap_folder = (os.environ.get("IMAP_FOLDER") or "INBOX").strip()

    if not imap_email or not imap_pass:
        print("MAIL_KOPRUSU_PASIF | IMAP_EMAIL veya IMAP_APP_PASSWORD tanımlı değil (sessizce atlandı).")
        return 0

    max_fiyat, hedef_max = load_budget_limits()
    hist = load_mail_history()
    seen_keys: Set[str] = set(hist.get("gonderilen_anahtarlar", []))

    since_date = (datetime.now(TR_TZ) - timedelta(days=max(1, days_back))).strftime("%d-%b-%Y")
    discovered: List[Dict[str, Any]] = []
    mail_count = 0

    try:
        with imaplib.IMAP4_SSL(imap_host, imap_port) as imap:
            imap.login(imap_email, imap_pass)
            imap.select(imap_folder, readonly=True)

            msg_ids: Set[bytes] = set()
            for domain in ("sahibinden.com", "hepsiemlak.com"):
                typ, data = imap.search(None, "SINCE", since_date, "FROM", domain)
                if typ == "OK" and data and data[0]:
                    msg_ids.update(data[0].split())

            sorted_ids = sorted(msg_ids, key=lambda x: int(x))[-40:]
            mail_count = len(sorted_ids)

            for mid in sorted_ids:
                typ, msg_data = imap.fetch(mid, "(RFC822)")
                if typ != "OK" or not msg_data or not msg_data[0]:
                    continue
                raw_bytes = msg_data[0][1]
                if not isinstance(raw_bytes, bytes):
                    continue
                msg = email.message_from_bytes(raw_bytes)
                sender = decode_mime_header(msg.get("From"))
                subject = decode_mime_header(msg.get("Subject"))
                html_body, text_body = extract_email_bodies(msg)

                items = parse_alert_email_listings(sender, subject, html_body, text_body)
                for item in items:
                    fiyat = item.get("fiyat_tl")
                    if fiyat and fiyat > max_fiyat:
                        continue
                    dedup_key = f"{item['portal']}:{item['ilan_id']}|{fiyat or 0}"
                    if dedup_key in seen_keys:
                        continue
                    seen_keys.add(dedup_key)
                    item["_dedup_key"] = dedup_key
                    discovered.append(item)
    except Exception as exc:
        print(f"MAIL_KOPRUSU_UYARI | IMAP bağlantı/okuma hatası (akış kesilmedi): {exc}")
        return 0

    print(
        f"MAIL_KOPRUSU | host={imap_host} | taranan_mail={mail_count} | "
        f"yeni_butce_ici_ilan={len(discovered)}{' | DRY-RUN' if dry_run else ''}"
    )
    if dry_run:
        for d in discovered[:10]:
            print(f"  • [{d['portal']}:{d['ilan_id']}] {d['baslik']} | {d.get('fiyat_tl')} TL | {d['url']}")
        return 0

    if discovered:
        now_str = now_tr().strftime("%d.%m.%Y %H:%M")
        append_to_alarms_md(discovered, now_str, hedef_max)
        tg_sent = send_mail_items_to_telegram(discovered, hedef_max)
        hist.setdefault("gonderilen_anahtarlar", []).extend([x["_dedup_key"] for x in discovered])
        save_mail_history(hist)
        print(f"MAIL_KOPRUSU_OK | anlik_alarmlar.md güncellendi | telegram_gonderilen={tg_sent}")
    else:
        save_mail_history(hist)

    return 0


def run_self_test() -> int:
    sample_sh = """
    <html><body>
      <table><tr><td>
        <a href="https://www.sahibinden.com/ilan/emlak-konut-satilik-salihli-merkezde-krediye-uygun-2-plus1-daire-1325998877/detay?utm_source=email">
          Salihli Merkezde Krediye Uygun 2+1 Daire
        </a>
        <div>1.950.000 TL</div>
      </td></tr></table>
    </body></html>
    """
    sample_he = """
    <html><body>
      <div>
        <a href="https://www.hepsiemlak.com/izmir-buca-ataturk-satilik/daire/133609-99?utm_medium=alert">
          Buca Atatürk Mah. Metro Yakını Geniş 2+1
        </a>
        <span>2.150.000 TL</span>
      </div>
    </body></html>
    """
    r1 = parse_alert_email_listings("bildirim@sahibinden.com", "Kayıtlı Aramanıza Yeni İlan Eklendi", sample_sh, "")
    r2 = parse_alert_email_listings("bildirim@hepsiemlak.com", "Fiyatı Düşen İlanlar", sample_he, "")
    assert len(r1) == 1 and r1[0]["portal"] == "sahibinden" and r1[0]["ilan_id"] == "1325998877" and r1[0]["fiyat_tl"] == 1950000
    assert len(r2) == 1 and r2[0]["portal"] == "hepsiemlak" and r2[0]["ilan_id"] == "133609-99" and r2[0]["fiyat_tl"] == 2150000 and r2[0]["fiyat_dustu"]
    print("MAIL_OKUYUCU_SELF_TEST_OK |", r1[0]["ilan_id"], r2[0]["ilan_id"])
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Emlak Avcısı — Sahibinden & Hepsiemlak IMAP E-posta Bildirim Köprüsü")
    parser.add_argument("--days", type=int, default=2, help="Son kaç günlük bildirim mailleri kontrol edilsin")
    parser.add_argument("--dry-run", action="store_true", help="Diske yazmadan ve Telegram atmadan test et")
    parser.add_argument("--test-parse", action="store_true", help="Örnek HTML maillerle ayrıştırıcı testi çalıştır")
    args = parser.parse_args()

    if args.test_parse:
        sys.exit(run_self_test())
    sys.exit(run_imap_bridge(days_back=args.days, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
