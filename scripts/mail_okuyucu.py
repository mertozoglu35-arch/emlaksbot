#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Emlak Avcısı — Sahibinden & Hepsiemlak Resmi E-posta Bildirim Köprüsü (IMAP).

Cloudflare engellerine takılmadan, kullanıcının Sahibinden ve Hepsiemlak'ta oluşturduğu
resmi "Kayıtlı Arama / Yeni İlan / Fiyatı Düşen" e-posta bildirimlerini IMAP (Gmail App Password)
üzerinden son 3 gün (UNSEEN'e takılmadan) okur; gecmis_tarama.json + mail_bildirim_gecmisi.json
ile tekilleştirir, İstanbul (Esenyurt hariç) + İzmir/Manisa/Aydın kurallarını uygular,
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
GECMIS_PATH = BASE_DIR / "data" / "gecmis_tarama.json"
MAIL_HIST_PATH = BASE_DIR / "data" / "mail_bildirim_gecmisi.json"
TR_TZ = timezone(timedelta(hours=3))


def now_tr() -> datetime:
    return datetime.now(TR_TZ).replace(tzinfo=None)


def ascii_key(text: Optional[str]) -> str:
    if not text:
        return ""
    s = str(text).replace("İ", "i").replace("I", "ı").lower().strip()
    for src, dst in [("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u"), ("-", " "), ("_", " ")]:
        s = s.replace(src, dst)
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", s).split())


def load_config_rules() -> Dict[str, Any]:
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def load_portal_index() -> Dict[str, Dict[str, Any]]:
    if not GECMIS_PATH.exists():
        return {}
    try:
        with open(GECMIS_PATH, "r", encoding="utf-8") as f:
            return (json.load(f) or {}).get("portal_ilan_indeksi", {}) or {}
    except Exception:
        return {}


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
    text = html_lib.unescape(text).replace("\xa0", " ")
    lines = [" ".join(ln.split()) for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def parse_price_from_text(text: str) -> Optional[int]:
    """Sahibinden/Hepsiemlak mail HTML/metninden TL veya ₺ fiyatını güçlü şekilde ayrıştırır."""
    if not text:
        return None
    norm = html_lib.unescape(text).replace("\xa0", " ")
    # 1) "1.950.000 TL", "2.350.000₺", "₺ 1.850.000", "1,950,000 TL"
    patterns = [
        r"(\d{1,2}[.,]\d{3}[.,]\d{3})\s*(?:(?:TL|TRY)\b|₺)",
        r"(?:TL\b|TRY\b|₺)\s*(\d{1,2}[.,]\d{3}[.,]\d{3})\b",
        r"(\d{3}[.,]\d{3})\s*(?:(?:TL|TRY)\b|₺)",
    ]
    for pat in patterns:
        for m in re.findall(pat, norm, flags=re.I):
            digits = re.sub(r"[^\d]", "", m)
            if digits.isdigit():
                val = int(digits)
                if 300000 <= val <= 50000000:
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

    candidates = [href]
    unquoted = urllib.parse.unquote(href)
    if unquoted != href:
        candidates.append(unquoted)
    unquoted2 = urllib.parse.unquote(unquoted)
    if unquoted2 != unquoted:
        candidates.append(unquoted2)
    for m_inner in re.findall(r"https?://[^\s\"'<>]+", unquoted2):
        candidates.append(m_inner)

    for c in candidates:
        c_clean = c.split("#")[0].split("?")[0].rstrip("/")
        # Sahibinden ilan linki: https://www.sahibinden.com/ilan/...-1325293630/detay
        ms = re.search(
            r"(https?://(?:www\.|m\.)?sahibinden\.com/ilan/[^\s\"'<>]*?(\d{8,12})(?:/detay)?)",
            c_clean,
            re.I,
        )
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


def _extract_enclosing_tr_or_window(html_body: str, start: int, end: int) -> str:
    """Sahibinden mail tablolarında fiyat çoğunlukla aynı <tr> içindeki komşu <td> hücresindedir."""
    tr_start = html_body.lower().rfind("<tr", max(0, start - 1500), start)
    tr_end = html_body.lower().find("</tr>", end, min(len(html_body), end + 2600))
    if tr_start != -1 and tr_end != -1 and (tr_end - tr_start) <= 4500:
        return clean_html_to_text(html_body[tr_start: tr_end + 5])
    return clean_html_to_text(html_body[max(0, start - 600): min(len(html_body), end + 2200)])


def detect_istanbul_context(text: str, cfg: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """Metin/URL İstanbul'a ait mi ve hangi ilçeye denk geliyor tespit eder."""
    k = ascii_key(text)
    if "esenyurt" in k:
        return True, "esenyurt"
    ist_districts = []
    for grp in cfg.get("bolgeler", {}).values():
        for il, dlist in grp.items():
            if ascii_key(il) == "istanbul":
                ist_districts = [ascii_key(d) for d in dlist]
    for d in ist_districts:
        if re.search(rf"\b{re.escape(d)}\b", k):
            return True, d
    if "istanbul" in k:
        return True, None
    return False, None


def should_reject_mail_item(item: Dict[str, Any], cfg: Dict[str, Any]) -> Optional[str]:
    """Esenyurt, bütçe aşımı ve İstanbul sert anti-yem kelimelerini eler."""
    butce = cfg.get("butce", {})
    ege_max = int(butce.get("max_fiyat_tl", 2250000))
    ist_max = int(butce.get("istanbul_max_fiyat_tl", 2500000))

    haystack = f"{item.get('baslik', '')} {item.get('url', '')} {item.get('kart_metni', '')} {item.get('kaynak_konu', '')}"
    hay_k = ascii_key(haystack)

    # Esenyurt KESİNLİKLE HARİÇ
    if "esenyurt" in hay_k:
        return "Esenyurt hariç tutuldu"

    is_ist, ist_dist = detect_istanbul_context(haystack, cfg)
    item["is_istanbul"] = is_ist
    if ist_dist:
        item["ilce_ipucu"] = ist_dist

    max_lim = ist_max if is_ist else ege_max
    fiyat = item.get("fiyat_tl")
    if fiyat and fiyat > max_lim:
        return f"Bütçe üstü ({fiyat:,} > {max_lim:,})"

    if is_ist:
        kalkan = cfg.get("istanbul_kalkan_kurallari", {})
        hay_l = haystack.replace("İ", "i").replace("I", "ı").lower()
        for kw in kalkan.get("yasakli_kelimeler", []):
            kw_l = str(kw).replace("İ", "i").replace("I", "ı").lower()
            if "-" in kw_l:
                if kw_l in hay_l or kw_l.replace(" ", "") in hay_l.replace(" ", ""):
                    return f"İstanbul anti-yem ({kw})"
            elif ascii_key(kw) in hay_k:
                return f"İstanbul anti-yem ({kw})"
        for tapu_bad in ("arsa tapu", "hisseli", "kooperatif"):
            if tapu_bad in hay_k:
                return f"İstanbul tapu filtresi ({tapu_bad})"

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
    subj_low = (subject or "").lower()
    is_drop_mail = any(k in subj_low for k in ["fiyatı düşen", "fiyati dusen", "fiyat düşüş", "indirim"])

    found_by_key: Dict[Tuple[str, str], Dict[str, Any]] = {}

    if html_body:
        for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_body, flags=re.I | re.S):
            parsed = extract_canonical_portal_url(m.group(1))
            if not parsed:
                continue
            portal, ilan_id, clean_url = parsed
            anchor_text = " ".join(clean_html_to_text(m.group(2)).split())
            win_text = _extract_enclosing_tr_or_window(html_body, m.start(), m.end())
            fiyat_tl = parse_price_from_text(anchor_text) or parse_price_from_text(win_text)

            room_m = re.search(r"\b(\d+(?:\.\d+)?\s*\+\s*\d+)\b", anchor_text + " " + win_text)
            oda = re.sub(r"\s+", "", room_m.group(1)) if room_m else ""

            key = (portal, ilan_id)
            prev = found_by_key.get(key)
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
                    "kart_metni": win_text[:400],
                }
            else:
                if good_title and (len(good_title) > len(prev["baslik"]) or prev["baslik"] == subject):
                    prev["baslik"] = good_title
                if not prev["fiyat_tl"] and fiyat_tl:
                    prev["fiyat_tl"] = fiyat_tl
                if not prev["oda_sayisi"] and oda:
                    prev["oda_sayisi"] = oda
                if len(win_text) > len(prev.get("kart_metni", "")):
                    prev["kart_metni"] = win_text[:400]

    if text_body:
        for m in re.finditer(r"https?://[^\s<>\"']+", text_body):
            parsed = extract_canonical_portal_url(m.group(0))
            if not parsed:
                continue
            portal, ilan_id, clean_url = parsed
            key = (portal, ilan_id)
            win_txt = text_body[max(0, m.start() - 350): min(len(text_body), m.end() + 450)]
            fiyat_tl = parse_price_from_text(win_txt)
            if key in found_by_key:
                if not found_by_key[key]["fiyat_tl"] and fiyat_tl:
                    found_by_key[key]["fiyat_tl"] = fiyat_tl
                continue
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
                "kart_metni": win_txt[:400],
            }

    _ = sender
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
    hist["gonderilen_anahtarlar"] = hist.get("gonderilen_anahtarlar", [])[-1500:]
    hist["son_kontrol"] = now_tr().strftime("%Y-%m-%dT%H:%M:%S")
    with open(MAIL_HIST_PATH, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=2)


def append_to_alarms_md(items: List[Dict[str, Any]], now_str: str, cfg: Dict[str, Any]) -> None:
    if not items:
        return
    butce = cfg.get("butce", {})
    ege_hedef = int(butce.get("hedef_max_fiyat_tl", 2000000))
    ist_hedef = int(butce.get("istanbul_hedef_max_fiyat_tl", 2250000))

    ALARMLAR_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not ALARMLAR_PATH.exists():
        with open(ALARMLAR_PATH, "w", encoding="utf-8") as f:
            f.write("# Anlık Fırsat Alarmları (75+ Puan · Yeni veya Fiyatı Düşen)\n\n")

    lines = ["", f"## [{now_str}] — E-posta Bildirim Köprüsü ({len(items)} Yeni İlan)", ""]
    for x in items:
        portal_lbl = x["portal"].title()
        bolge_tag = " · İstanbul" if x.get("is_istanbul") else ""
        tag = "FİYAT DÜŞTÜ (Mail)" if x.get("fiyat_dustu") else "YENİ İLAN (Mail)"
        fiyat = x.get("fiyat_tl")
        fiyat_s = f"**{fiyat:,} TL**".replace(",", ".") if fiyat else "Fiyat ilanda"
        if fiyat:
            if x.get("is_istanbul") and fiyat > ist_hedef:
                fiyat_s += " *(🤝 İstanbul Pazarlık Paylı)*"
            elif (not x.get("is_istanbul")) and fiyat > ege_hedef:
                fiyat_s += " *(🤝 Pazarlık Paylı ≤ 2M Hedef)*"
        oda_s = f" · {x['oda_sayisi']}" if x.get("oda_sayisi") else ""
        lines.append(
            f"- **[{tag} · {portal_lbl}{bolge_tag}]** {x['baslik']} — {fiyat_s}{oda_s} | [İlana Git]({x['url']})"
        )
    lines.append("")
    with open(ALARMLAR_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))


def send_mail_items_to_telegram(items: List[Dict[str, Any]], cfg: Dict[str, Any]) -> int:
    token, chat_id, dash = telegram_bildir.get_telegram_credentials()
    if not token or not chat_id:
        return 0
    butce = cfg.get("butce", {})
    ege_hedef = int(butce.get("hedef_max_fiyat_tl", 2000000))
    ist_hedef = int(butce.get("istanbul_hedef_max_fiyat_tl", 2250000))

    sent = 0
    safe_dash = html_lib.escape(dash, quote=True) if dash else ""
    for x in items:
        portal_up = html_lib.escape(x["portal"].upper())
        bolge_s = " · İSTANBUL" if x.get("is_istanbul") else ""
        baslik = html_lib.escape(x.get("baslik", "")[:140])
        fiyat = x.get("fiyat_tl")
        if fiyat:
            fiyat_s = f"{fiyat:,} TL".replace(",", ".")
            if x.get("is_istanbul") and fiyat > ist_hedef:
                fiyat_s += " 🤝 <i>(İstanbul Pazarlık Paylı)</i>"
            elif (not x.get("is_istanbul")) and fiyat > ege_hedef:
                fiyat_s += " 🤝 <i>(Pazarlık Paylı ≤ 2M Hedef)</i>"
        else:
            fiyat_s = "İlan sayfasında kontrol edin"
        oda_line = f"\n🏠 <b>Oda:</b> {html_lib.escape(x['oda_sayisi'])}" if x.get("oda_sayisi") else ""
        header = (
            f"📉 <b>{portal_up}{bolge_s} FİYAT DÜŞTÜ (E-posta)</b>"
            if x.get("fiyat_dustu")
            else f"📬 <b>{portal_up}{bolge_s} YENİ İLAN (E-posta)</b>"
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


def run_imap_bridge(days_back: int = 3, dry_run: bool = False) -> int:
    telegram_bildir.load_dotenv_file()
    imap_email = (os.environ.get("IMAP_EMAIL") or "").strip()
    imap_pass = (os.environ.get("IMAP_APP_PASSWORD") or "").strip()
    imap_host = (os.environ.get("IMAP_HOST") or "imap.gmail.com").strip()
    imap_port = int((os.environ.get("IMAP_PORT") or "993").strip())
    imap_folder = (os.environ.get("IMAP_FOLDER") or "INBOX").strip()

    if not imap_email or not imap_pass:
        print("MAIL_KOPRUSU_PASIF | IMAP_EMAIL veya IMAP_APP_PASSWORD tanımlı değil (sessizce atlandı).")
        return 0

    cfg = load_config_rules()
    portal_idx = load_portal_index()
    hist = load_mail_history()
    seen_keys: Set[str] = set(hist.get("gonderilen_anahtarlar", []))
    seen_portal_ids: Set[str] = {k.split("|", 1)[0] for k in seen_keys}

    # Sadece UNSEEN'e takılmadan son 3 günün tüm Sahibinden & Hepsiemlak bildirimlerini tara
    since_date = (datetime.now(TR_TZ) - timedelta(days=max(1, days_back))).strftime("%d-%b-%Y")
    discovered: List[Dict[str, Any]] = []
    mail_count = 0
    rejected_count = 0

    try:
        with imaplib.IMAP4_SSL(imap_host, imap_port) as imap:
            imap.login(imap_email, imap_pass)
            imap.select(imap_folder, readonly=True)

            msg_ids: Set[bytes] = set()
            for domain in ("sahibinden.com", "hepsiemlak.com"):
                typ, data = imap.search(None, "SINCE", since_date, "FROM", domain)
                if typ == "OK" and data and data[0]:
                    msg_ids.update(data[0].split())

            sorted_ids = sorted(msg_ids, key=lambda x: int(x))[-60:]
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
                    rej = should_reject_mail_item(item, cfg)
                    if rej:
                        rejected_count += 1
                        continue

                    pid = f"{item['portal']}:{item['ilan_id']}"
                    fiyat = item.get("fiyat_tl") or 0
                    dedup_key = f"{pid}|{fiyat}"

                    # 1) gecmis_tarama.json portal_ilan_indeksi ile tekilleştirme
                    if pid in portal_idx:
                        old_p = int(portal_idx[pid].get("fiyat_tl") or 0)
                        if fiyat == 0 or fiyat >= old_p:
                            continue

                    # 2) mail_bildirim_gecmisi.json ile tekilleştirme
                    if dedup_key in seen_keys or (fiyat == 0 and pid in seen_portal_ids):
                        continue

                    seen_keys.add(dedup_key)
                    seen_portal_ids.add(pid)
                    item["_dedup_key"] = dedup_key
                    discovered.append(item)
    except Exception as exc:
        print(f"MAIL_KOPRUSU_UYARI | IMAP bağlantı/okuma hatası (akış kesilmedi): {exc}")
        return 0

    print(
        f"MAIL_KOPRUSU | host={imap_host} | gun={days_back} | taranan_mail={mail_count} | "
        f"elenen={rejected_count} | yeni_ilan={len(discovered)}{' | DRY-RUN' if dry_run else ''}"
    )
    if dry_run:
        for d in discovered[:10]:
            print(f"  • [{d['portal']}:{d['ilan_id']}] {d['baslik']} | {d.get('fiyat_tl')} TL | {d['url']}")
        return 0

    if discovered:
        now_str = now_tr().strftime("%d.%m.%Y %H:%M")
        append_to_alarms_md(discovered, now_str, cfg)
        tg_sent = send_mail_items_to_telegram(discovered, cfg)
        hist.setdefault("gonderilen_anahtarlar", []).extend([x["_dedup_key"] for x in discovered])
        save_mail_history(hist)
        print(f"MAIL_KOPRUSU_OK | anlik_alarmlar.md güncellendi | telegram_gonderilen={tg_sent}")
    else:
        save_mail_history(hist)

    return 0


def run_self_test() -> int:
    cfg = load_config_rules()
    sample_sh = """
    <html><body>
      <table><tr>
        <td><a href="https://www.sahibinden.com/ilan/emlak-konut-satilik-gungoren-merkezde-kat-mulkiyetli-2-plus1-1325998877/detay?utm_source=email">
          Güngören Merkezde Kat Mülkiyetli 2+1 Daire
        </a></td>
        <td style="font-weight:bold;">2.350.000&nbsp;TL</td>
      </tr>
      <tr>
        <td><a href="https://www.sahibinden.com/ilan/emlak-konut-satilik-esenyurt-cumhuriyet-2-plus1-1325998899/detay">
          Esenyurt Cumhuriyet 2+1
        </a></td>
        <td>1.650.000 TL</td>
      </tr></table>
    </body></html>
    """
    sample_he = """
    <html><body>
      <div>
        <a href="https://www.hepsiemlak.com/istanbul-pendik-kavakpinar-satilik/daire/133609-99?utm_medium=alert">
          Pendik Kavakpınar Metro Yakını 2+1
        </a>
        <span>2.200.000 ₺</span>
      </div>
    </body></html>
    """
    r1 = parse_alert_email_listings("bildirim@sahibinden.com", "Kayıtlı Aramanıza Yeni İlan Eklendi", sample_sh, "")
    r2 = parse_alert_email_listings("bildirim@hepsiemlak.com", "Fiyatı Düşen İlanlar", sample_he, "")
    assert len(r1) == 2
    assert r1[0]["fiyat_tl"] == 2350000 and should_reject_mail_item(r1[0], cfg) is None and r1[0]["is_istanbul"]
    assert should_reject_mail_item(r1[1], cfg) is not None  # Esenyurt reddedilmeli
    assert len(r2) == 1 and r2[0]["fiyat_tl"] == 2200000 and should_reject_mail_item(r2[0], cfg) is None
    print("MAIL_OKUYUCU_SELF_TEST_OK |", r1[0]["ilan_id"], r1[0]["fiyat_tl"], "| esenyurt_red=OK |", r2[0]["ilan_id"], r2[0]["fiyat_tl"])
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Emlak Avcısı — Sahibinden & Hepsiemlak IMAP E-posta Bildirim Köprüsü")
    parser.add_argument("--days", type=int, default=3, help="Son kaç günlük bildirim mailleri kontrol edilsin (varsayılan: 3)")
    parser.add_argument("--dry-run", action="store_true", help="Diske yazmadan ve Telegram atmadan test et")
    parser.add_argument("--test-parse", action="store_true", help="Örnek HTML maillerle ayrıştırıcı testi çalıştır")
    args = parser.parse_args()

    if args.test_parse:
        sys.exit(run_self_test())
    sys.exit(run_imap_bridge(days_back=args.days, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
