#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Emlak Avcısı — Bağımsız 7/24 Playwright Tarama Motoru (Sıfır AI Kotası).

Özellikler:
- Bulut Modu (--mode cloud): GitHub Actions / headless ortamda Emlakjet + Hepsiemlak
  "En Yeni" ilk 1-2 sayfasını delta modunda tarar; yeni/fiyatı düşen ilan detayları
  ve eksik mahalle emsal kiralarını toplar.
- Yerel Hibrit Modu (--mode local): Windows'ta kalıcı tarayıcı profili (.browser_profile)
  kullanarak Sahibinden + Emlakjet + Hepsiemlak taraması yapar (çerezleri korur).
- Anti-Ban Koruması: Gerçekçi tarayıcı profili, rastgele bekleme, Cloudflare/CAPTCHA/429/
  giriş ekranı tespitinde güvenli portal atlama (asla aşmaya çalışmaz, sahte veri üretmez).
- Skorlama & Bildirim Bağlantısı: Çekilen verileri mevcut scripts/puanla_ve_raporla.py --delta
  akışına ileterek puanlar, HTML/CSV/MD/GitHub Pages çıktıları ve Telegram/Windows alarmları üretir.
"""

from __future__ import annotations

import argparse
import asyncio
import html as html_lib
import json
import os
import random
import re
import statistics
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

CONFIG_PATH = BASE_DIR / "config.json"
RAW_DIR = BASE_DIR / "data" / "raw"
GECMIS_PATH = BASE_DIR / "data" / "gecmis_tarama.json"
DEFAULT_PROFILE_DIR = BASE_DIR / ".browser_profile"
SCORING_SCRIPT = SCRIPTS_DIR / "puanla_ve_raporla.py"

TR_TZ = timezone(timedelta(hours=3))

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

STEALTH_INIT_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
Object.defineProperty(navigator, 'languages', { get: () => ['tr-TR', 'tr', 'en-US', 'en'] });
Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
window.chrome = window.chrome || { runtime: {} };
"""


def now_tr() -> datetime:
    return datetime.now(TR_TZ).replace(tzinfo=None)


def tr_lower(text: Optional[str]) -> str:
    if not text:
        return ""
    return str(text).replace("İ", "i").replace("I", "ı").lower().strip()


def ascii_key(text: Optional[str]) -> str:
    s = tr_lower(text)
    for src, dst in [
        ("ç", "c"),
        ("ğ", "g"),
        ("ı", "i"),
        ("ö", "o"),
        ("ş", "s"),
        ("ü", "u"),
        ("-", " "),
        ("_", " "),
    ]:
        s = s.replace(src, dst)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return " ".join(s.split())


def slugify_tr(text: str) -> str:
    return ascii_key(text).replace(" ", "-")


def parse_price_int(raw: Any) -> int:
    if isinstance(raw, (int, float)):
        return int(round(raw))
    digits = re.sub(r"[^\d]", "", str(raw or ""))
    return int(digits) if digits else 0


def parse_number(raw: Any) -> Optional[int]:
    if raw is None:
        return None
    m = re.search(r"(\d+(?:[.,]\d+)?)", str(raw))
    if not m:
        return None
    try:
        return int(round(float(m.group(1).replace(",", "."))))
    except Exception:
        return None


def clean_html_text(raw_html: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", raw_html, flags=re.I)
    text = re.sub(r"</p>|</div>|</li>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html_lib.unescape(text)
    lines = [" ".join(ln.split()) for ln in text.splitlines()]
    return " ".join(ln for ln in lines if ln).strip()


def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_portal_index() -> Dict[str, Dict[str, Any]]:
    if not GECMIS_PATH.exists():
        return {}
    try:
        with open(GECMIS_PATH, "r", encoding="utf-8") as f:
            hist = json.load(f)
        return hist.get("portal_ilan_indeksi", {}) or {}
    except Exception:
        return {}


def build_target_map(
    cfg: Dict[str, Any],
    city_filter: Optional[str] = None,
    district_filter: Optional[str] = None,
) -> Tuple[List[Tuple[str, str, List[str]]], Set[Tuple[str, str]]]:
    """
    config.json içindeki hedef il ve ilçeleri döner:
    - targets: [(il_slug, il_display, [ilce_display, ...]), ...]
    - allowed_pairs: {(ascii_il, ascii_ilce), ...}
    """
    city_k_filter = ascii_key(city_filter) if city_filter else None
    dist_k_filter = ascii_key(district_filter) if district_filter else None

    targets: List[Tuple[str, str, List[str]]] = []
    allowed_pairs: Set[Tuple[str, str]] = set()

    for grp in cfg.get("bolgeler", {}).values():
        for il_name, ilce_list in grp.items():
            il_k = ascii_key(il_name)
            if city_k_filter and il_k != city_k_filter:
                continue
            kept_ilceler: List[str] = []
            for ilce in ilce_list:
                ilce_k = ascii_key(ilce)
                if dist_k_filter and ilce_k != dist_k_filter:
                    continue
                kept_ilceler.append(ilce)
                allowed_pairs.add((il_k, ilce_k))
            if kept_ilceler:
                targets.append((slugify_tr(il_name), il_name, kept_ilceler))
    return targets, allowed_pairs


def is_eliminated_room_hint(room_or_title: str) -> bool:
    t = ascii_key(room_or_title)
    if any(k in t for k in ["1+0", "studyo", "stüdyo"]):
        return True
    if re.search(r"\b1\s*0\b", t) and "daire" in t:
        return True
    return False


async def human_delay(base_sec: float = 2.5) -> None:
    lo = max(1.0, base_sec * 0.75)
    hi = max(lo + 0.5, base_sec * 1.45)
    await asyncio.sleep(random.uniform(lo, hi))


def detect_block(status: Optional[int], url: str, page_html: str) -> Optional[str]:
    """
    Cloudflare, CAPTCHA, HTTP 429 veya zorunlu giriş ekranı tespiti.
    Hiçbir engeli aşmaya çalışmaz; yalnızca durum kodunu döner.
    """
    if status == 429:
        return "blocked_429"

    low_url = (url or "").lower()
    if any(k in low_url for k in ["secure.sahibinden.com/giris", "/giris-yap", "/uye-girisi", "/login"]):
        return "login_required"

    head_sample = (page_html or "")[:30000].lower()
    cf_markers = [
        "just a moment...",
        "checking your browser",
        "cf-turnstile",
        "challenges.cloudflare.com",
        "challenge-platform",
        "olağandışı erişim",
        "olagandisi erisim",
        "verify you are human",
        "attention required! | cloudflare",
        "enable javascript and cookies to continue",
        "__cf_chl_",
    ]
    if status == 403 or any(m in head_sample for m in cf_markers):
        return "cloudflare_skipped"

    captcha_markers = ["g-recaptcha", "h-captcha", "arkoselabs", "funcaptcha", "datadome"]
    if any(m in head_sample for m in captcha_markers) and len(page_html or "") < 60000:
        return "cloudflare_skipped"

    return None


async def safe_goto(page: Any, url: str, timeout_ms: int = 25000) -> Tuple[Optional[int], str, str, Optional[str]]:
    """Sayfaya güvenli şekilde gider, engel kontrolü yapar ve (status, final_url, html, block_reason) döner."""
    try:
        resp = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        status = resp.status if resp else None
        await asyncio.sleep(random.uniform(1.8, 2.5))
        final_url = page.url
        content = await page.content()
        block = detect_block(status, final_url, content)
        return status, final_url, content, block
    except Exception as exc:
        err_str = str(exc).lower()
        if "429" in err_str:
            return 429, url, "", "blocked_429"
        if "403" in err_str:
            return 403, url, "", "cloudflare_skipped"
        print(f"  [UYARI] Sayfa yükleme hatası ({url}): {exc}")
        return None, url, "", None


# ---------------------------------------------------------------------------
# EMLAKJET TARAYICI + PARSER + EMSAL KİRA
# ---------------------------------------------------------------------------

def _extract_nextf_text(page_html: str) -> str:
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', page_html, re.S)
    parts: List[str] = []
    for c in chunks:
        try:
            parts.append(json.loads('"' + c + '"'))
        except Exception:
            pass
    return "".join(parts)


def parse_emlakjet_list_html(page_html: str, il_name: str, default_ilce_slug: str = "") -> List[Dict[str, Any]]:
    tx = _extract_nextf_text(page_html)
    cards: List[Dict[str, Any]] = []
    seen_ids: Set[str] = set()
    ir = tx.find('"rows":[[')
    if ir != -1:
        ish = tx.rfind('"shared":{', 0, ir)
        st = tx.rfind("{", 0, ish)
        if st != -1:
            try:
                obj, _ = json.JSONDecoder().raw_decode(tx[st:])
                shared = obj.get("shared", {}) or {}
                shapes = obj.get("shapes", []) or []
                for r in obj.get("rows", []):
                    if not r or (r[0] is not None and str(r[0]).startswith("listing-search-project")):
                        continue
                    ilan_id = str(r[2]) if len(r) > 2 else ""
                    if not ilan_id.isdigit() or ilan_id in seen_ids:
                        continue
                    # Dinamik shapes + shared sütun eşleştirmesi (İstanbul / proje karışık listelerde kayma yapmaz)
                    rec: Dict[str, Any] = dict(shared)
                    shape_idx = r[3] if len(r) > 3 and isinstance(r[3], int) else 0
                    if shapes and 0 <= shape_idx < len(shapes):
                        non_shared_cols = [col for col in shapes[shape_idx] if col not in shared]
                        for col_name, val in zip(non_shared_cols, r[4:]):
                            rec[col_name] = val
                    if str(rec.get("item_brand") or "ilan").lower() == "proje":
                        continue
                    fiyat = parse_price_int(rec.get("item_price") or (r[4] if len(r) > 4 else 0))
                    slug = str(rec.get("item_name") or (r[6] if len(r) > 6 else ""))
                    ilce_slug = str(rec.get("item_category4") or default_ilce_slug or "")
                    mah_slug = str(rec.get("item_category5") or "")
                    um = re.search(rf'href="(/ilan/[^"]*-{ilan_id})"', page_html)
                    full_url = (
                        "https://www.emlakjet.com" + um.group(1)
                        if um
                        else f"https://www.emlakjet.com/ilan/{slug}-{ilan_id}"
                    )
                    seen_ids.add(ilan_id)
                    cards.append(
                        {
                            "portal": "emlakjet",
                            "ilan_id": ilan_id,
                            "fiyat_tl": fiyat,
                            "il": il_name,
                            "ilce_slug": ilce_slug,
                            "mah_slug": mah_slug,
                            "slug": slug,
                            "url": full_url,
                        }
                    )
            except Exception:
                pass
    return cards


def get_city_max_budget(il_name: str, cfg: Dict[str, Any]) -> int:
    butce = cfg.get("butce", {})
    if ascii_key(il_name) == "istanbul":
        return int(butce.get("istanbul_max_fiyat_tl", 2500000))
    return int(butce.get("max_fiyat_tl", 2250000))


def is_istanbul_raw_bait_slug(slug: str) -> bool:
    s = ascii_key(slug)
    bait_hints = [
        "arsa tapu",
        "hisseli",
        "pesinat",
        "senet",
        "firma ici taksit",
        "ofis tapu",
        "home office",
        "ticari tapu",
        "ters dubleks",
        "giris alti",
        "kot 1",
        "kot 2",
        "bodrum",
        "studyo",
    ]
    return any(b in s for b in bait_hints)


def parse_emlakjet_detail_html(page_html: str, fallback_url: str) -> Optional[Dict[str, Any]]:
    tx = _extract_nextf_text(page_html)
    ix = tx.find('"initialListing":{')
    if ix == -1:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(tx[ix + len('"initialListing":'):])
    except Exception:
        return None

    qi = {item.get("name"): item.get("value") for item in (obj.get("quickInfos") or [])}
    props_by_key = {item.get("key"): item.get("value") for item in (obj.get("properties") or [])}
    props_by_name = {item.get("name"): item.get("value") for item in (obj.get("properties") or [])}

    brut_m2 = None
    net_m2 = None
    bn = re.sub(r"m\s*2\b", "m²", qi.get("Brüt / Net") or "", flags=re.I)
    nums = re.findall(r"(\d+(?:[.,]\d+)?)", bn)
    if len(nums) >= 1:
        brut_m2 = int(round(float(nums[0].replace(",", "."))))
    if len(nums) >= 2:
        net_m2 = int(round(float(nums[1].replace(",", "."))))
    if brut_m2 is None and (obj.get("features") or {}).get("grossArea"):
        brut_m2 = int(obj["features"]["grossArea"])

    kat_sayisi = parse_number(qi.get("Binanın Kat Sayısı"))

    loc = obj.get("location") or {}
    il = (loc.get("city") or {}).get("name") or ""
    ilce = (loc.get("district") or {}).get("name") or ""
    mah_raw = (loc.get("neighborhood") or {}).get("name") or ""
    mahalle = re.sub(r"\s+Mahallesi$", "", mah_raw, flags=re.I).strip()

    kredi_raw = props_by_key.get("suitability_for_credit") or props_by_name.get("Krediye Uygunluk") or ""
    if kredi_raw == "Krediye Uygun":
        krediye_uygun = "Evet"
    elif "Uygun Değil" in kredi_raw:
        krediye_uygun = "Hayır"
    else:
        krediye_uygun = kredi_raw or None

    aciklama = ""
    m_desc = re.search(r'<div class="user-content">(.*?)</div>\s*</div>', page_html, re.S)
    if not m_desc:
        m_desc = re.search(r'<div class="user-content">(.*?)</div>', page_html, re.S)
    if m_desc:
        aciklama = clean_html_text(m_desc.group(1))
    if not aciklama:
        desc_raw = obj.get("description") or ""
        if isinstance(desc_raw, str) and not desc_raw.startswith("$"):
            aciklama = clean_html_text(desc_raw)

    aidat = props_by_key.get("dues") or props_by_name.get("Aidat") or None
    ilan_url = obj.get("url") or ""
    if ilan_url.startswith("/"):
        ilan_url = "https://www.emlakjet.com" + ilan_url
    elif not ilan_url:
        ilan_url = fallback_url

    agent = obj.get("agent") or {}
    ofis_adi = agent.get("companyName") or agent.get("name") or None

    raw_pga = obj.get("earthquakeRiskScore")
    deprem_pga: Optional[float] = None
    if isinstance(raw_pga, (int, float)) and 0.01 <= float(raw_pga) <= 2.0:
        deprem_pga = round(float(raw_pga), 3)

    return {
        "portal": "emlakjet",
        "ilan_id": str(obj.get("id")),
        "baslik": obj.get("title") or "",
        "fiyat_tl": int((obj.get("price") or {}).get("amount") or 0),
        "il": il,
        "ilce": ilce,
        "mahalle": mahalle,
        "oda_sayisi": qi.get("Oda Sayısı") or (obj.get("features") or {}).get("rooms") or "",
        "brut_m2": brut_m2,
        "net_m2": net_m2,
        "bulundugu_kat": qi.get("Bulunduğu Kat") or "",
        "kat_sayisi": kat_sayisi,
        "bina_yasi": qi.get("Binanın Yaşı") or "",
        "isitma": props_by_key.get("heating_type") or props_by_name.get("Isıtma Tipi") or "",
        "tapu_durumu": props_by_key.get("deed_status") or props_by_name.get("Tapu Durumu") or "",
        "krediye_uygun": krediye_uygun,
        "esyali": props_by_key.get("furniture_status") or props_by_name.get("Eşya Durumu") or "",
        "kullanim_durumu": props_by_key.get("usability") or props_by_name.get("Kullanım Durumu") or "",
        "aidat": aidat,
        "ilan_tarihi": props_by_key.get("updated_at") or props_by_name.get("İlan Güncelleme Tarihi") or "",
        "aciklama": aciklama,
        "url": ilan_url,
        "ofis_adi": ofis_adi,
        "deprem_pga": deprem_pga,
        "endeksa_1y_prim_yuzde": None,
        "mahalle_m2_ort_tl": None,
        "ilce_m2_ort_tl": None,
        "bolge_iskonto_yuzde": None,
    }


def parse_emlakjet_endeksa_and_pga_text(body_text: str) -> Dict[str, Any]:
    """
    Emlakjet detay sayfasındaki canlı Endeksa Fiyat Değişimi + Bölge Ortalaması +
    Bölgesel Yer İvmesi (PGA) bloklarını metinden ayrıştırır.
    """
    res: Dict[str, Any] = {
        "deprem_pga": None,
        "endeksa_1y_prim_yuzde": None,
        "mahalle_m2_ort_tl": None,
        "ilce_m2_ort_tl": None,
        "bolge_iskonto_yuzde": None,
    }
    if not body_text:
        return res

    # 1) Bölgesel Yer İvmesi (PGA) örn: "Bölgesel Yer İvmesi (PGA) ... 0.435g"
    m_pga = re.search(r"(?:Yer\s+İvmesi\s*\(PGA\)|PGA)[\s\S]{0,180}?(\d+[.,]\d+)\s*g\b", body_text, re.I)
    if m_pga:
        try:
            val = float(m_pga.group(1).replace(",", "."))
            if 0.01 <= val <= 2.0:
                res["deprem_pga"] = round(val, 3)
        except Exception:
            pass

    # 2) Endeksa son 1 yıllık m² değer artış oranı örn: "son 1 yılda +%39 arttı" veya "+%6,7 arttı"
    m_1y = re.search(
        r"son\s+1\s+y[ıi]lda[\s\n]*([+-])?\s*%\s*(\d+(?:[.,]\d+)?)[\s\n]*(artt[ıi]|azald[ıi]|de[ğg]i[şs]ti)",
        body_text,
        re.I,
    )
    if m_1y:
        try:
            sign_ch, num_s, verb = m_1y.group(1) or "+", m_1y.group(2), m_1y.group(3).lower()
            val = float(num_s.replace(",", "."))
            if sign_ch == "-" or "azal" in verb:
                val = -abs(val)
            res["endeksa_1y_prim_yuzde"] = round(val, 1)
        except Exception:
            pass

    # 3) Bölge ortalamasına göre iskonto örn: "ortalamasından %36 daha uygun"
    m_disc = re.search(
        r"ortalamas[ıi]ndan\s*%\s*(\d+(?:[.,]\d+)?)\s*daha\s*(uygun|pahal[ıi])",
        body_text,
        re.I,
    )
    if m_disc:
        try:
            val = float(m_disc.group(1).replace(",", "."))
            if "pahal" in m_disc.group(2).lower():
                val = -abs(val)
            res["bolge_iskonto_yuzde"] = round(val, 1)
        except Exception:
            pass

    # 4) Mahalle ve ilçe m² ortalamaları: "Bu ilan | 30.000 TL/m² | Beşeylül Mahallesi | 46.811 TL/m² | Salihli | 40.092 TL/m²"
    idx_bu = body_text.find("Bu ilan")
    if idx_bu != -1:
        snippet = body_text[idx_bu: idx_bu + 420]
        m2_vals = [parse_price_int(x) for x in re.findall(r"(\d{1,3}(?:\.\d{3})+)\s*TL/m²", snippet)]
        # m2_vals[0] = Bu ilan, m2_vals[1] = Mahalle ort., m2_vals[2] = İlçe ort.
        if len(m2_vals) >= 2 and 5000 <= m2_vals[1] <= 500000:
            res["mahalle_m2_ort_tl"] = m2_vals[1]
        if len(m2_vals) >= 3 and 5000 <= m2_vals[2] <= 500000:
            res["ilce_m2_ort_tl"] = m2_vals[2]

    return res


async def extract_emlakjet_live_widgets(page: Any) -> Dict[str, Any]:
    """Endeksa ve Deprem PGA bileşenlerinin yüklenmesi için sayfayı kaydırır ve metni ayrıştırır."""
    try:
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.55)")
        await asyncio.sleep(1.3)
        body_text = await page.evaluate("() => document.body ? document.body.innerText : ''")
        return parse_emlakjet_endeksa_and_pga_text(body_text or "")
    except Exception:
        return {}


async def scan_emlakjet(
    page: Any,
    targets: List[Tuple[str, str, List[str]]],
    allowed_pairs: Set[Tuple[str, str]],
    portal_idx: Dict[str, Dict[str, Any]],
    cfg: Dict[str, Any],
    max_pages: int,
    max_details: int,
    base_delay: float,
    single_district_mode: bool = False,
) -> Dict[str, Any]:
    liste_taranan = 0
    detay_acilan = 0
    same_price_skipped = 0
    esenyurt_skipped = 0
    seen_cards: Dict[str, Dict[str, Any]] = {}
    status = "ok"
    zero_card_pages = 0

    for il_slug, il_name, ilce_list in targets:
        city_max_fiyat = get_city_max_budget(il_name, cfg)
        is_istanbul = ascii_key(il_name) == "istanbul"
        search_scopes = (
            [(f"{il_slug}-{slugify_tr(ilce_list[0])}", slugify_tr(ilce_list[0]))]
            if single_district_mode and len(ilce_list) == 1
            else [(il_slug, "")]
        )
        for loc_path, default_ilce_slug in search_scopes:
            for p_num in range(1, max_pages + 1):
                if is_istanbul:
                    # İstanbul: en yeni sıralama + krediye uygun + kat mülkiyeti + max 2.5M TL
                    url = (
                        f"https://www.emlakjet.com/satilik-daire/{loc_path}"
                        f"?filtreler=max-fiyat={city_max_fiyat}&kredi-uygunluk=evet"
                        f"&tapu-durumu=kat-mulkiyeti&siralama=guncel-ilan"
                    )
                else:
                    # Emlakjet'te gerçek kronolojik "En Yeni Tarihli" sıralama parametresi: siralama=guncel-ilan
                    url = (
                        f"https://www.emlakjet.com/satilik-daire/{loc_path}"
                        f"?filtreler=max-fiyat={city_max_fiyat}&siralama=guncel-ilan"
                    )
                if p_num > 1:
                    url += f"&sayfa={p_num}"
                status_code, _, page_html, block = await safe_goto(page, url)
                if block:
                    status = block
                    print(f"[emlakjet] Engel algılandı ({block}), portal güvenle atlanıyor.")
                    return {
                        "portal": "emlakjet",
                        "status": status,
                        "liste_taranan": liste_taranan,
                        "detay_acilan": detay_acilan,
                        "same_price_skipped": same_price_skipped,
                        "listings": [],
                    }
                if status_code is None or not page_html:
                    if liste_taranan == 0:
                        status = "network_error"
                    break
                cards = parse_emlakjet_list_html(page_html, il_name, default_ilce_slug)
                if not cards:
                    zero_card_pages += 1
                liste_taranan += len(cards)
                for c in cards:
                    c["city_max_fiyat"] = city_max_fiyat
                    seen_cards.setdefault(c["ilan_id"], c)
                print(f"[emlakjet] {loc_path} s{p_num}: {len(cards)} ilan kartı kontrol edildi (tavan={city_max_fiyat:,} TL)")
                has_next = f"sayfa={p_num + 1}" in page_html
                await human_delay(base_delay)
                if not has_next or not cards:
                    break

    if liste_taranan == 0 and status == "ok":
        status = "parse_error_0_cards"
        print("[emlakjet] UYARI: 0 ilan kartı ayrıştırıldı (seçici/şema değişimi olabilir) -> durum=parse_error_0_cards")

    candidates: List[Dict[str, Any]] = []
    for iid, c in seen_cards.items():
        city_max_fiyat = int(c.get("city_max_fiyat") or get_city_max_budget(c["il"], cfg))
        if c["fiyat_tl"] <= 0 or c["fiyat_tl"] > city_max_fiyat:
            continue
        il_k = ascii_key(c["il"])
        ilce_k = ascii_key(c["ilce_slug"])
        if il_k == "istanbul" and ilce_k == "esenyurt":
            esenyurt_skipped += 1
            continue
        if (il_k, ilce_k) not in allowed_pairs:
            continue
        if il_k == "istanbul" and is_istanbul_raw_bait_slug(c.get("slug", "")):
            continue
        key = f"emlakjet:{iid}"
        if key in portal_idx:
            old_p = int(portal_idx[key].get("fiyat_tl") or 0)
            if c["fiyat_tl"] >= old_p:
                same_price_skipped += 1
                continue
            c["delta_reason"] = f"FIYAT_DUSTU ({old_p}->{c['fiyat_tl']})"
        else:
            c["delta_reason"] = "YENI"
        candidates.append(c)

    print(
        f"[emlakjet] Liste özeti: taranan={liste_taranan} | tekil={len(seen_cards)} | "
        f"ayni_fiyat_atlanan={same_price_skipped} | esenyurt_atlanan={esenyurt_skipped} | "
        f"yeni_veya_indirimli_aday={len(candidates)}"
    )

    listings: List[Dict[str, Any]] = []
    for cand in candidates[:max_details]:
        d_code, _, d_html, block = await safe_goto(page, cand["url"])
        detay_acilan += 1
        if block:
            status = block
            print(f"[emlakjet] Detay sayfasında engel ({block}), kalan detaylar atlandı.")
            break
        if d_code is None or not d_html:
            continue
        item = parse_emlakjet_detail_html(d_html, cand["url"])
        if item and item.get("fiyat_tl", 0) > 0:
            live_w = await extract_emlakjet_live_widgets(page)
            if item.get("deprem_pga") is None and live_w.get("deprem_pga") is not None:
                item["deprem_pga"] = live_w["deprem_pga"]
            for wk in ("endeksa_1y_prim_yuzde", "mahalle_m2_ort_tl", "ilce_m2_ort_tl", "bolge_iskonto_yuzde"):
                if live_w.get(wk) is not None:
                    item[wk] = live_w[wk]
            listings.append(item)
            extra_info = []
            if item.get("endeksa_1y_prim_yuzde") is not None:
                extra_info.append(f"1Y:+%{item['endeksa_1y_prim_yuzde']}")
            if item.get("deprem_pga") is not None:
                extra_info.append(f"PGA:{item['deprem_pga']}g")
            extra_s = f" | {' · '.join(extra_info)}" if extra_info else ""
            print(
                f"  [emlakjet] + {cand['delta_reason']} | {item['ilan_id']} | "
                f"{item['il']}/{item['ilce']} ({item['mahalle']}) | {item['oda_sayisi']} | "
                f"{item['fiyat_tl']:,} TL{extra_s}"
            )
        await human_delay(base_delay)

    return {
        "portal": "emlakjet",
        "status": status,
        "liste_taranan": liste_taranan,
        "detay_acilan": detay_acilan,
        "same_price_skipped": same_price_skipped,
        "listings": listings,
    }


async def collect_missing_rents_emlakjet(
    page: Any,
    new_listings: List[Dict[str, Any]],
    cfg: Dict[str, Any],
    base_delay: float,
) -> List[Dict[str, Any]]:
    """
    Yalnızca ön elemeyi geçen yeni ilanlar arasında mevcut emsal kira tablosunda
    olmayan mahalle/oda kombinasyonları için canlı Emlakjet kiralık emsali çeker.
    """
    if not new_listings:
        return []

    import puanla_ve_raporla as pvr

    _, existing_rents = pvr.load_raw_data()
    allowed_districts, _ = pvr.build_allowed_districts(cfg)
    office_bait = pvr.compute_office_bait_counts(new_listings, cfg)

    exact_keys = {
        (
            ascii_key(r.get("il")),
            ascii_key(r.get("ilce")),
            ascii_key(r.get("mahalle")),
            pvr.normalize_room(r.get("oda_tipi")),
        )
        for r in existing_rents
    }

    missing: Set[Tuple[str, str, str, str]] = set()
    for item in new_listings:
        if pvr.check_elimination(item, cfg, allowed_districts, office_bait):
            continue
        oda_norm = pvr.normalize_room(item.get("oda_sayisi"))
        if oda_norm not in {"1+1", "2+1", "3+1"}:
            oda_norm = "3+1" if "3" in oda_norm or "4" in oda_norm else "2+1"
        ek = (ascii_key(item.get("il")), ascii_key(item.get("ilce")), ascii_key(item.get("mahalle")), oda_norm)
        if ek not in exact_keys and item.get("mahalle"):
            missing.add((item["il"], item["ilce"], item["mahalle"], oda_norm))

    if not missing:
        return []

    print(f"[emsal_kira] Yeni mahalle/oda emsali aranacak: {len(missing)} kombinasyon")
    collected: List[Dict[str, Any]] = []
    seen_district_gen: Set[Tuple[str, str, str]] = set()

    for il, ilce, mah, oda in sorted(missing)[:15]:
        oda_slug = oda.replace("+", "-")
        mah_slug = slugify_tr(mah)
        if not mah_slug.endswith("mahallesi"):
            mah_slug += "-mahallesi"
        url = (
            f"https://www.emlakjet.com/kiralik-daire/"
            f"{slugify_tr(il)}-{slugify_tr(ilce)}-{mah_slug}?filtreler=oda-sayisi={oda_slug}"
        )
        _, _, r_html, block = await safe_goto(page, url)
        if block:
            break
        rows = parse_emlakjet_list_html(r_html, il, slugify_tr(ilce))
        prices = sorted({r["fiyat_tl"] for r in rows if 3000 <= r["fiyat_tl"] <= 150000})
        if len(prices) >= 2:
            collected.append(
                {
                    "il": il,
                    "ilce": ilce,
                    "mahalle": mah,
                    "oda_tipi": oda,
                    "min_kira_tl": min(prices),
                    "medyan_kira_tl": int(round(statistics.median(prices))),
                    "max_kira_tl": max(prices),
                    "ornek_sayisi": len(prices),
                    "kaynak": "emlakjet",
                    "not": f"{ilce} {mah} {oda} canlı kiralık taraması ({len(prices)} örnek)",
                }
            )
            print(f"  [emsal_kira] {il}/{ilce}/{mah} {oda}: n={len(prices)} medyan={int(round(statistics.median(prices))):,} TL")
        elif (il, ilce, oda) not in seen_district_gen:
            # Mahallede <2 örnek varsa ilçe geneli emsalini yedek olarak al
            seen_district_gen.add((il, ilce, oda))
            g_url = f"https://www.emlakjet.com/kiralik-daire/{slugify_tr(il)}-{slugify_tr(ilce)}?filtreler=oda-sayisi={oda_slug}"
            await human_delay(base_delay * 0.7)
            _, _, g_html, g_block = await safe_goto(page, g_url)
            if not g_block:
                g_rows = parse_emlakjet_list_html(g_html, il, slugify_tr(ilce))
                g_prices = sorted({r["fiyat_tl"] for r in g_rows if 3000 <= r["fiyat_tl"] <= 150000})
                if len(g_prices) >= 2:
                    collected.append(
                        {
                            "il": il,
                            "ilce": ilce,
                            "mahalle": "Genel",
                            "oda_tipi": oda,
                            "min_kira_tl": min(g_prices),
                            "medyan_kira_tl": int(round(statistics.median(g_prices))),
                            "max_kira_tl": max(g_prices),
                            "ornek_sayisi": len(g_prices),
                            "kaynak": "emlakjet",
                            "not": f"{ilce} ilçe geneli {oda} canlı kiralık taraması ({len(g_prices)} örnek)",
                        }
                    )
        await human_delay(base_delay * 0.75)

    return collected


# ---------------------------------------------------------------------------
# HEPSİEMLAK TARAYICI + PARSER
# ---------------------------------------------------------------------------

async def _extract_hepsiemlak_cards(page: Any, il_name: str) -> List[Dict[str, Any]]:
    raw_cards = await page.evaluate(
        """() => {
            const out = [];
            const items = document.querySelectorAll('.listingCard__box, li.listing-item, article.listing-item');
            for (const el of items) {
                const a = el.querySelector('a.listingCard__content-link, a.card-link, a[href*="-satilik/daire/"]');
                if (!a) continue;
                const href = a.getAttribute('href') || '';
                const m = href.match(/\\/(\\d+-\\d+)(?:\\?|$)/) || href.match(/-(\\d+)(?:\\?|$)/);
                if (!m) continue;
                const fullText = (el.innerText || '').replace(/\\s+/g, ' ').trim();
                const priceEl = el.querySelector('.list-view-price, [class*="price"]');
                const locEl = el.querySelector('.list-view-location, [class*="location"]');
                const roomEl = el.querySelector('.houseRoomCount, [class*="room"]');
                const titleEl = el.querySelector('h3, .card-title, [class*="title"]');
                out.push({
                    ilan_id: m[1],
                    href: href,
                    price_text: priceEl ? priceEl.innerText : fullText,
                    loc_text: locEl ? locEl.innerText : '',
                    room_text: roomEl ? roomEl.innerText : fullText,
                    title: titleEl ? titleEl.innerText.trim() : '',
                    full_text: fullText
                });
            }
            return out;
        }"""
    )
    cards: List[Dict[str, Any]] = []
    seen_ids: Set[str] = set()
    for r in raw_cards or []:
        iid = str(r["ilan_id"])
        if iid in seen_ids:
            continue
        seen_ids.add(iid)
        # Fiyatı önce belirgin TL kalıbından çıkar
        ptxt = r.get("price_text") or r.get("full_text") or ""
        pm = re.search(r"(\d{1,3}(?:\.\d{3})+)\s*TL", ptxt)
        fiyat = parse_price_int(pm.group(1)) if pm else parse_price_int(ptxt)
        href = r.get("href") or ""
        url = ("https://www.hepsiemlak.com" + href) if href.startswith("/") else href

        # URL yolundan ilce çıkarımı: /izmir-buca-ataturk-satilik/daire/133609-19
        ilce_guess = ""
        um = re.match(r"^/([a-z0-9-]+)-satilik/", href.lower())
        if um:
            slug_parts = um.group(1).split("-")
            il_slug = slugify_tr(il_name)
            if slug_parts and slug_parts[0] == il_slug and len(slug_parts) >= 2:
                ilce_guess = slug_parts[1]
        if not ilce_guess and r.get("loc_text"):
            loc_parts = [p.strip() for p in re.split(r"[,/\n-]", r["loc_text"]) if p.strip()]
            ilce_guess = loc_parts[0] if loc_parts else ""
            if ascii_key(ilce_guess) == ascii_key(il_name) and len(loc_parts) > 1:
                ilce_guess = loc_parts[1]

        rm = re.search(r"(\d+(?:\.\d+)?)\s*\+\s*(\d+)|Stüdyo", r.get("room_text") or r.get("full_text") or "", re.I)
        room_clean = re.sub(r"\s+", "", rm.group(0)) if rm else ""

        cards.append(
            {
                "portal": "hepsiemlak",
                "ilan_id": iid,
                "fiyat_tl": fiyat,
                "il": il_name,
                "ilce_guess": ilce_guess,
                "room_text": room_clean,
                "title": r.get("title") or "",
                "url": url,
            }
        )
    return cards


async def _extract_hepsiemlak_detail(page: Any, cand: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    data = await page.evaluate(
        """() => {
            const specs = {};
            document.querySelectorAll('.spec-item, .adv-info-list li').forEach(el => {
                const parts = (el.innerText || '').split('\\n').map(s => s.trim()).filter(Boolean);
                if (parts.length >= 2) {
                    specs[parts[0]] = parts.slice(1).join(' ');
                }
            });
            const h1 = document.querySelector('h1');
            const priceEl = document.querySelector('.fz24-text.price, .price, [class*="price-value"], [class*="detail-price"]');
            const descEl = document.querySelector('.ql-editor.description-content, .description-content, .ql-editor, #description');
            const firmEl = document.querySelector('.firm-link, .firm-name, .consultant-info__firm-name, [class*="firm-name"]');
            const locItems = Array.from(document.querySelectorAll('.detail-info-location li, ul.short-info-list li'))
                .map(x => x.innerText.trim()).filter(Boolean);
            const crumbs = Array.from(document.querySelectorAll('[class*="breadcrumb"] a'))
                .map(x => x.innerText.trim()).filter(Boolean);
            return {
                title: h1 ? h1.innerText.trim() : '',
                price_text: priceEl ? priceEl.innerText.trim() : '',
                description: descEl ? descEl.innerText.trim() : '',
                ofis_adi: firmEl ? firmEl.innerText.trim() : '',
                loc_items: locItems,
                crumbs: crumbs,
                specs: specs
            };
        }"""
    )
    if not data:
        return None
    specs = data.get("specs") or {}
    pm = re.search(r"(\d{1,3}(?:\.\d{3})+)", data.get("price_text") or "")
    fiyat = parse_price_int(pm.group(1)) if pm else (parse_price_int(data.get("price_text")) or cand.get("fiyat_tl", 0))
    if fiyat <= 0:
        return None

    loc_items = data.get("loc_items") or []
    crumbs = [re.sub(r"\s+Satılık$", "", c, flags=re.I).strip() for c in (data.get("crumbs") or [])]
    # crumbs örn: ['Ana Sayfa', 'Satılık', 'İzmir', 'Buca', 'Atatürk', 'Daire']
    if len(loc_items) >= 3:
        il, ilce, mah_raw = loc_items[0], loc_items[1], loc_items[2]
    elif len(crumbs) >= 5:
        il, ilce, mah_raw = crumbs[2], crumbs[3], crumbs[4]
    else:
        il = cand["il"]
        ilce = cand.get("ilce_guess", "")
        mah_raw = ""
    mahalle = re.sub(r"\s+Mah(?:allesi)?\.?$", "", mah_raw, flags=re.I).strip()

    brut_net = re.sub(r"m\s*2\b", "m²", specs.get("Brüt / Net M2") or specs.get("Brüt / Net m²") or "", flags=re.I)
    bn_nums = re.findall(r"(\d+(?:[.,]\d+)?)", brut_net)
    brut_m2 = int(round(float(bn_nums[0].replace(",", ".")))) if len(bn_nums) >= 1 else parse_number(specs.get("Brüt M2"))
    net_m2 = int(round(float(bn_nums[1].replace(",", ".")))) if len(bn_nums) >= 2 else parse_number(specs.get("Net M2"))

    oda_raw = specs.get("Oda Sayısı") or specs.get("Oda + Salon Sayısı") or cand.get("room_text") or ""
    oda_clean = re.sub(r"\s*\+\s*", "+", oda_raw).strip()

    kredi_raw = specs.get("Krediye Uygunluk") or ""
    krediye_uygun = (
        "Evet"
        if ("Uygun" in kredi_raw and "Değil" not in kredi_raw)
        else ("Hayır" if "Değil" in kredi_raw else (kredi_raw or None))
    )

    return {
        "portal": "hepsiemlak",
        "ilan_id": cand["ilan_id"],
        "baslik": data.get("title") or cand.get("title") or "",
        "fiyat_tl": fiyat,
        "il": il,
        "ilce": ilce,
        "mahalle": mahalle,
        "oda_sayisi": oda_clean,
        "brut_m2": brut_m2,
        "net_m2": net_m2,
        "bulundugu_kat": specs.get("Bulunduğu Kat") or "",
        "kat_sayisi": parse_number(specs.get("Kat Sayısı")),
        "bina_yasi": specs.get("Bina Yaşı") or "",
        "isitma": specs.get("Isınma Tipi") or "",
        "tapu_durumu": specs.get("Tapu Durumu") or "",
        "krediye_uygun": krediye_uygun,
        "esyali": specs.get("Eşya Durumu") or "",
        "kullanim_durumu": specs.get("Kullanım Durumu") or "",
        "aidat": specs.get("Aidat") or None,
        "ilan_tarihi": specs.get("Son Güncelleme") or specs.get("Son Güncelleme Tarihi") or specs.get("İlan Tarihi") or "",
        "aciklama": " ".join((data.get("description") or "").split()),
        "url": cand["url"],
        "ofis_adi": data.get("ofis_adi") or None,
    }


async def scan_hepsiemlak(
    page: Any,
    targets: List[Tuple[str, str, List[str]]],
    allowed_pairs: Set[Tuple[str, str]],
    portal_idx: Dict[str, Dict[str, Any]],
    cfg: Dict[str, Any],
    max_pages: int,
    max_details: int,
    base_delay: float,
    single_district_mode: bool = False,
) -> Dict[str, Any]:
    liste_taranan = 0
    detay_acilan = 0
    same_price_skipped = 0
    seen_cards: Dict[str, Dict[str, Any]] = {}
    status = "ok"

    for il_slug, il_name, ilce_list in targets:
        city_max_fiyat = get_city_max_budget(il_name, cfg)
        loc_slug = (
            slugify_tr(ilce_list[0])
            if single_district_mode and len(ilce_list) == 1
            else il_slug
        )
        for p_num in range(1, max_pages + 1):
            # Hepsiemlak resmi parametreleri: p33=1 (En Yeni), p32=<max_fiyat>
            url = f"https://www.hepsiemlak.com/{loc_slug}-satilik/daire?p33=1&p32={city_max_fiyat}"
            if p_num > 1:
                url += f"&page={p_num}"
            status_code, _, page_html, block = await safe_goto(page, url)
            if block:
                status = block
                print(f"[hepsiemlak] Engel algılandı ({block}), portal güvenle atlanıyor.")
                return {
                    "portal": "hepsiemlak",
                    "status": status,
                    "liste_taranan": liste_taranan,
                    "detay_acilan": detay_acilan,
                    "same_price_skipped": same_price_skipped,
                    "listings": [],
                }
            if status_code is None or not page_html:
                if liste_taranan == 0:
                    status = "network_error"
                break
            cards = await _extract_hepsiemlak_cards(page, il_name)
            liste_taranan += len(cards)
            for c in cards:
                c["city_max_fiyat"] = city_max_fiyat
                seen_cards.setdefault(c["ilan_id"], c)
            print(f"[hepsiemlak] {loc_slug} s{p_num}: {len(cards)} ilan kartı kontrol edildi")
            await human_delay(base_delay)
            if not cards:
                break

    if liste_taranan == 0 and status == "ok":
        status = "parse_error_0_cards"
        print("[hepsiemlak] UYARI: 0 ilan kartı ayrıştırıldı -> durum=parse_error_0_cards")

    candidates: List[Dict[str, Any]] = []
    for iid, c in seen_cards.items():
        city_max_fiyat = int(c.get("city_max_fiyat") or get_city_max_budget(c["il"], cfg))
        if c["fiyat_tl"] <= 0 or c["fiyat_tl"] > city_max_fiyat:
            continue
        if is_eliminated_room_hint(c.get("room_text", "") or c.get("title", "")):
            continue
        if ascii_key(c["il"]) == "istanbul" and ascii_key(c.get("ilce_guess", "")) == "esenyurt":
            continue
        if c.get("ilce_guess") and (ascii_key(c["il"]), ascii_key(c["ilce_guess"])) not in allowed_pairs:
            continue
        key = f"hepsiemlak:{iid}"
        if key in portal_idx:
            old_p = int(portal_idx[key].get("fiyat_tl") or 0)
            if c["fiyat_tl"] >= old_p:
                same_price_skipped += 1
                continue
            c["delta_reason"] = f"FIYAT_DUSTU ({old_p}->{c['fiyat_tl']})"
        else:
            c["delta_reason"] = "YENI"
        candidates.append(c)

    listings: List[Dict[str, Any]] = []
    for cand in candidates[:max_details]:
        d_code, _, d_html, block = await safe_goto(page, cand["url"])
        detay_acilan += 1
        if block:
            status = block
            print(f"[hepsiemlak] Detay sayfasında engel ({block}), kalan detaylar atlandı.")
            break
        if d_code is None or not d_html:
            continue
        item = await _extract_hepsiemlak_detail(page, cand)
        if item and (ascii_key(item["il"]), ascii_key(item["ilce"])) in allowed_pairs:
            listings.append(item)
            print(
                f"  [hepsiemlak] + {cand['delta_reason']} | {item['ilan_id']} | "
                f"{item['il']}/{item['ilce']} ({item['mahalle']}) | {item['oda_sayisi']} | {item['fiyat_tl']:,} TL"
            )
        await human_delay(base_delay)

    return {
        "portal": "hepsiemlak",
        "status": status,
        "liste_taranan": liste_taranan,
        "detay_acilan": detay_acilan,
        "same_price_skipped": same_price_skipped,
        "listings": listings,
    }


# ---------------------------------------------------------------------------
# SAHİBİNDEN TARAYICI + PARSER (YEREL HİBRİT MOD)
# ---------------------------------------------------------------------------

async def _extract_sahibinden_cards(page: Any, il_name: str) -> List[Dict[str, Any]]:
    raw_rows = await page.evaluate(
        """() => {
            const out = [];
            document.querySelectorAll('tr.searchResultsItem[data-id]').forEach(tr => {
                const id = tr.getAttribute('data-id');
                if (!id) return;
                const link = tr.querySelector('a.classifiedTitle');
                const priceEl = tr.querySelector('td.searchResultsPriceValue');
                const locEl = tr.querySelector('td.searchResultsLocationValue');
                const attrs = Array.from(tr.querySelectorAll('td.searchResultsAttributeValue'))
                    .map(td => td.innerText.trim());
                out.push({
                    ilan_id: id,
                    href: link ? (link.getAttribute('href') || '') : '',
                    title: link ? link.innerText.trim() : '',
                    price_text: priceEl ? priceEl.innerText.trim() : '',
                    loc_text: locEl ? locEl.innerText.trim() : '',
                    attrs: attrs
                });
            });
            return out;
        }"""
    )
    cards: List[Dict[str, Any]] = []
    for r in raw_rows or []:
        fiyat = parse_price_int(r.get("price_text"))
        href = r.get("href") or ""
        url = ("https://www.sahibinden.com" + href) if href.startswith("/") else href
        loc_lines = [x.strip() for x in (r.get("loc_text") or "").splitlines() if x.strip()]
        ilce_guess = loc_lines[0] if loc_lines else ""
        if ascii_key(ilce_guess) == ascii_key(il_name) and len(loc_lines) > 1:
            ilce_guess = loc_lines[1]
        room_guess = next((a for a in (r.get("attrs") or []) if "+" in a or "Stüdyo" in a), "")
        cards.append(
            {
                "portal": "sahibinden",
                "ilan_id": str(r["ilan_id"]),
                "fiyat_tl": fiyat,
                "il": il_name,
                "ilce_guess": ilce_guess,
                "room_text": room_guess,
                "title": r.get("title") or "",
                "url": url,
            }
        )
    return cards


async def _extract_sahibinden_detail(page: Any, cand: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    data = await page.evaluate(
        """() => {
            const specs = {};
            document.querySelectorAll('ul.classifiedInfoList li').forEach(li => {
                const k = li.querySelector('strong');
                const v = li.querySelector('span');
                if (k && v) {
                    specs[k.innerText.trim()] = v.innerText.trim();
                }
            });
            const h1 = document.querySelector('.classifiedDetailTitle h1, h1');
            const priceEl = document.querySelector('.classifiedInfo h3, .classified-price-wrapper');
            const descEl = document.querySelector('#classifiedDescription');
            const storeEl = document.querySelector('.user-info-store-name, .storeInfo h2, .username-info-area h5');
            const locLinks = Array.from(document.querySelectorAll('.classifiedInfo h2 a'))
                .map(a => a.innerText.trim()).filter(Boolean);
            return {
                title: h1 ? h1.innerText.trim() : '',
                price_text: priceEl ? priceEl.innerText.trim() : '',
                description: descEl ? descEl.innerText.trim() : '',
                ofis_adi: storeEl ? storeEl.innerText.trim() : '',
                loc_links: locLinks,
                specs: specs
            };
        }"""
    )
    if not data:
        return None
    specs = data.get("specs") or {}
    fiyat = parse_price_int(data.get("price_text")) or cand.get("fiyat_tl", 0)
    if fiyat <= 0:
        return None

    locs = data.get("loc_links") or []
    il = locs[0] if len(locs) >= 1 else cand["il"]
    ilce = locs[1] if len(locs) >= 2 else cand.get("ilce_guess", "")
    mahalle = re.sub(r"\s+Mah(?:allesi)?\.?$", "", locs[-1] if len(locs) >= 3 else "", flags=re.I).strip()

    return {
        "portal": "sahibinden",
        "ilan_id": cand["ilan_id"],
        "baslik": data.get("title") or cand.get("title") or "",
        "fiyat_tl": fiyat,
        "il": il,
        "ilce": ilce,
        "mahalle": mahalle,
        "oda_sayisi": specs.get("Oda Sayısı") or cand.get("room_text") or "",
        "brut_m2": parse_number(specs.get("m² (Brüt)")),
        "net_m2": parse_number(specs.get("m² (Net)")),
        "bulundugu_kat": specs.get("Bulunduğu Kat") or "",
        "kat_sayisi": parse_number(specs.get("Kat Sayısı")),
        "bina_yasi": specs.get("Bina Yaşı") or "",
        "isitma": specs.get("Isıtma") or "",
        "tapu_durumu": specs.get("Tapu Durumu") or "",
        "krediye_uygun": specs.get("Krediye Uygun") or None,
        "esyali": specs.get("Eşyalı") or "",
        "kullanim_durumu": specs.get("Kullanım Durumu") or "",
        "aidat": specs.get("Aidat (TL)") or None,
        "ilan_tarihi": specs.get("İlan Tarihi") or "",
        "aciklama": " ".join((data.get("description") or "").split()),
        "url": cand["url"],
        "ofis_adi": data.get("ofis_adi") or None,
    }


async def sahibinden_delay() -> None:
    """Sahibinden için insan benzeri 3-6 saniye rastgele hız limiti."""
    await asyncio.sleep(random.uniform(3.0, 6.0))


async def natural_scroll(page: Any) -> None:
    """Sayfada doğal insan benzeri kademeli kaydırma yapar."""
    try:
        steps = random.randint(2, 4)
        for i in range(1, steps + 1):
            frac = min(0.85, (i / (steps + 0.5)) * random.uniform(0.85, 1.05))
            await page.evaluate(f"window.scrollTo({{top: Math.floor(document.body.scrollHeight * {frac:.2f}), behavior: 'smooth'}})")
            await asyncio.sleep(random.uniform(0.45, 1.1))
    except Exception:
        pass


async def scan_sahibinden(
    page: Any,
    targets: List[Tuple[str, str, List[str]]],
    allowed_pairs: Set[Tuple[str, str]],
    portal_idx: Dict[str, Dict[str, Any]],
    cfg: Dict[str, Any],
    max_pages: int,
    max_details: int,
    base_delay: float,
    single_district_mode: bool = False,
) -> Dict[str, Any]:
    liste_taranan = 0
    detay_acilan = 0
    same_price_skipped = 0
    seen_cards: Dict[str, Dict[str, Any]] = {}
    status = "ok"
    # Sahibinden ban koruması: yalnızca "En Yeni İlanlar" 1. sayfa (varsayılan)
    sh_pages = max(1, min(max_pages, 1))

    for il_slug, il_name, ilce_list in targets:
        city_max_fiyat = get_city_max_budget(il_name, cfg)
        loc_slug = (
            f"{il_slug}-{slugify_tr(ilce_list[0])}"
            if single_district_mode and len(ilce_list) == 1
            else il_slug
        )
        for p_num in range(1, sh_pages + 1):
            url = f"https://www.sahibinden.com/satilik-daire/{loc_slug}?price_max={city_max_fiyat}&sorting=date_desc"
            if p_num > 1:
                url += f"&pagingOffset={(p_num - 1) * 20}"
            status_code, _, page_html, block = await safe_goto(page, url)
            if block:
                status = block
                print(f"[sahibinden] Engel algılandı ({block}), portal güvenle atlanıyor.")
                return {
                    "portal": "sahibinden",
                    "status": status,
                    "liste_taranan": liste_taranan,
                    "detay_acilan": detay_acilan,
                    "same_price_skipped": same_price_skipped,
                    "listings": [],
                }
            if status_code is None or not page_html:
                if liste_taranan == 0:
                    status = "network_error"
                break
            await natural_scroll(page)
            cards = await _extract_sahibinden_cards(page, il_name)
            liste_taranan += len(cards)
            for c in cards:
                c["city_max_fiyat"] = city_max_fiyat
                seen_cards.setdefault(c["ilan_id"], c)
            print(f"[sahibinden] {loc_slug} s{p_num}: {len(cards)} ilan satırı kontrol edildi")
            await sahibinden_delay()
            if not cards:
                break

    if liste_taranan == 0 and status == "ok":
        status = "parse_error_0_cards"
        print("[sahibinden] UYARI: 0 ilan satırı ayrıştırıldı -> durum=parse_error_0_cards")

    candidates: List[Dict[str, Any]] = []
    for iid, c in seen_cards.items():
        city_max_fiyat = int(c.get("city_max_fiyat") or get_city_max_budget(c["il"], cfg))
        if c["fiyat_tl"] <= 0 or c["fiyat_tl"] > city_max_fiyat:
            continue
        if is_eliminated_room_hint(c.get("room_text", "") or c.get("title", "")):
            continue
        if ascii_key(c["il"]) == "istanbul" and ascii_key(c.get("ilce_guess", "")) == "esenyurt":
            continue
        if c.get("ilce_guess") and (ascii_key(c["il"]), ascii_key(c["ilce_guess"])) not in allowed_pairs:
            continue
        key = f"sahibinden:{iid}"
        if key in portal_idx:
            old_p = int(portal_idx[key].get("fiyat_tl") or 0)
            if c["fiyat_tl"] >= old_p:
                same_price_skipped += 1
                continue
            c["delta_reason"] = f"FIYAT_DUSTU ({old_p}->{c['fiyat_tl']})"
        else:
            c["delta_reason"] = "YENI"
        candidates.append(c)

    print(
        f"[sahibinden] Liste özeti: taranan={liste_taranan} | tekil={len(seen_cards)} | "
        f"ayni_fiyat_atlanan={same_price_skipped} | yeni_veya_indirimli_aday={len(candidates)}"
    )

    listings: List[Dict[str, Any]] = []
    for cand in candidates[:max_details]:
        d_code, _, d_html, block = await safe_goto(page, cand["url"])
        detay_acilan += 1
        if block:
            status = block
            print(f"[sahibinden] Detay sayfasında engel ({block}), kalan detaylar atlandı.")
            break
        if d_code is None or not d_html:
            continue
        await natural_scroll(page)
        item = await _extract_sahibinden_detail(page, cand)
        if item and (ascii_key(item["il"]), ascii_key(item["ilce"])) in allowed_pairs:
            listings.append(item)
            print(
                f"  [sahibinden] + {cand['delta_reason']} | {item['ilan_id']} | "
                f"{item['il']}/{item['ilce']} ({item['mahalle']}) | {item['oda_sayisi']} | {item['fiyat_tl']:,} TL"
            )
        await sahibinden_delay()

    return {
        "portal": "sahibinden",
        "status": status,
        "liste_taranan": liste_taranan,
        "detay_acilan": detay_acilan,
        "same_price_skipped": same_price_skipped,
        "listings": listings,
    }


def sync_git_changes(commit_label: str = "sahibinden yerel delta") -> bool:
    """
    Yerel tarama sonrası data/, output/, docs/ değişikliklerini canlı GitHub Pages
    reposu ile senkronize eder. Değişiklik yoksa push atmaz.
    """
    try:
        st = subprocess.run(
            ["git", "status", "--porcelain", "data/", "output/", "docs/"],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            timeout=20,
        )
        if st.returncode != 0:
            print(f"[sync-git] Git deposu hazır değil (kod={st.returncode}): {st.stderr.strip()}")
            return False
        if not st.stdout.strip():
            print("[sync-git] data/output/docs içinde değişiklik yok — git push atlandı.")
            return True

        ts = now_tr().strftime("%d.%m.%Y %H:%M")
        steps = [
            ["git", "add", "data/", "output/", "docs/"],
            ["git", "commit", "-m", f"auto(local): {commit_label} ({ts} TSİ) [skip ci]"],
            ["git", "pull", "--no-rebase", "-X", "ours", "origin", "main"],
            ["git", "push", "origin", "main"],
        ]
        for cmd in steps:
            r = subprocess.run(cmd, cwd=str(BASE_DIR), capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                print(f"[sync-git] Komut uyarısı ({' '.join(cmd)}): {(r.stderr or r.stdout).strip()[:300]}")
                return False
        print("[sync-git] Canlı GitHub Pages panosu (data/ + output/ + docs/) başarıyla senkronize edildi.")
        return True
    except Exception as exc:
        print(f"[sync-git] Senkronizasyon hatası: {exc}")
        return False


async def run_prep_profile(profile_dir: Path) -> int:
    """
    Gerçek Google Chrome (yoksa Chromium) ile .browser_profile profilinde Sahibinden'i
    görünür açar ve kullanıcının giriş/doğrulama yapıp tarayıcıyı kapatmasını bekler.
    """
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("HATA: 'playwright' paketi kurulu değil. Kurmak için: pip install -r requirements.txt")
        return 1

    print("=== SAHİBİNDEN KALICI PROFİL HAZIRLAMA ===")
    print(f"Profil dizini: {profile_dir}")
    print("1) Açılan gerçek Chrome penceresinde Sahibinden'e giriş yapın / doğrulamayı tamamlayın.")
    print("2) İlan listesinin açıldığını gördükten sonra Chrome penceresini kapatın.")
    print("   Çerezler otomatik olarak .browser_profile klasörüne kaydedilecektir.\n")

    async with async_playwright() as pw:
        _, context, page = await create_browser_session(
            pw,
            mode="local",
            headed=True,
            profile_dir=profile_dir,
        )
        closed_evt = asyncio.Event()
        context.on("close", lambda: closed_evt.set())
        try:
            await page.goto(
                "https://www.sahibinden.com/satilik-daire/manisa-salihli?sorting=date_desc",
                wait_until="domcontentloaded",
                timeout=30000,
            )
        except Exception:
            pass

        # Kullanıcı tarayıcıyı kapatana kadar bekle
        while not closed_evt.is_set():
            try:
                if len(context.pages) == 0:
                    break
            except Exception:
                break
            await asyncio.sleep(1.0)
        try:
            await context.close()
        except Exception:
            pass

    print("[OK] Tarayıcı kapatıldı, Sahibinden oturum profili kaydedildi.")
    return 0


# ---------------------------------------------------------------------------
# PLAYWRIGHT YAŞAM DÖNGÜSÜ VE ANA AKIŞ
# ---------------------------------------------------------------------------

async def create_browser_session(
    pw: Any,
    mode: str,
    headed: bool,
    profile_dir: Path,
) -> Tuple[Any, Any, Any]:
    """
    Bulut modunda geçici headless Chromium; yerel modda kalıcı kullanıcı profili
    (user_data_dir) ile tarayıcı bağlamı açar.
    """
    launch_args = [
        "--disable-blink-features=AutomationControlled",
        "--no-sandbox",
        "--disable-dev-shm-usage",
    ]
    context_kwargs = {
        "user_agent": USER_AGENT,
        "locale": "tr-TR",
        "timezone_id": "Europe/Istanbul",
        "viewport": {"width": 1366, "height": 768},
        "extra_http_headers": {
            "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    }

    if mode == "local":
        profile_dir.mkdir(parents=True, exist_ok=True)
        context = None
        # Windows'ta kurulu Google Chrome varsa öncelikle onu dene, yoksa Playwright Chromium kullan
        for channel in ("chrome", None):
            try:
                kw = dict(
                    user_data_dir=str(profile_dir),
                    headless=(not headed),
                    args=launch_args,
                    **context_kwargs,
                )
                if channel:
                    kw["channel"] = channel
                context = await pw.chromium.launch_persistent_context(**kw)
                print(f"[tarayici] Yerel kalıcı profil açıldı (channel={channel or 'chromium'}, profil={profile_dir})")
                break
            except Exception:
                continue
        if context is None:
            raise RuntimeError("Yerel Playwright tarayıcı profili başlatılamadı.")
        await context.add_init_script(STEALTH_INIT_SCRIPT)
        page = context.pages[0] if context.pages else await context.new_page()
        return None, context, page

    # Bulut modu (headless): önce Playwright Chromium, yoksa sistem Chrome yedeği
    browser = None
    last_err: Optional[Exception] = None
    for channel in (None, "chrome"):
        try:
            kw: Dict[str, Any] = {"headless": (not headed), "args": launch_args}
            if channel:
                kw["channel"] = channel
            browser = await pw.chromium.launch(**kw)
            break
        except Exception as exc:
            last_err = exc
            continue
    if browser is None:
        raise RuntimeError(f"Playwright Chromium/Chrome başlatılamadı: {last_err}")
    context = await browser.new_context(**context_kwargs)
    await context.add_init_script(STEALTH_INIT_SCRIPT)
    page = await context.new_page()
    return browser, context, page


async def run_crawler(args: argparse.Namespace) -> int:
    if args.prep_profile:
        return await run_prep_profile(Path(args.profile_dir))

    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print(
            "HATA: 'playwright' paketi kurulu değil.\n"
            "Kurmak için:\n"
            "  pip install -r requirements.txt\n"
            "  playwright install chromium"
        )
        return 1

    # --only-sahibinden yerel kalıcı gerçek Chrome profilini zorunlu kılar
    effective_mode = "local" if args.only_sahibinden else args.mode

    cfg = load_config()
    portal_idx = load_portal_index()
    max_fiyat = int(cfg["butce"]["max_fiyat_tl"])
    base_delay = float(cfg.get("otomasyon", {}).get("istek_arasi_bekleme_sn", 3))
    if args.dry_run:
        base_delay = min(base_delay, 1.8)

    default_max_pages = max(3, int(cfg.get("otomasyon", {}).get("max_liste_sayfa", 3)))
    max_pages = args.max_pages if args.max_pages is not None else default_max_pages
    max_details = args.max_details

    targets, allowed_pairs = build_target_map(cfg, city_filter=args.city, district_filter=args.district)
    if not targets:
        print(f"HATA: Belirtilen bölge filtresi (il={args.city}, ilce={args.district}) config.json ile eşleşmedi.")
        return 1

    if args.only_sahibinden:
        active_portals = ["sahibinden"]
    elif args.portals:
        active_portals = [p.strip().lower() for p in args.portals.split(",") if p.strip()]
    elif effective_mode == "cloud":
        active_portals = ["emlakjet", "hepsiemlak"]
    else:
        active_portals = ["sahibinden", "emlakjet", "hepsiemlak"]

    single_district_mode = bool(args.district)
    portal_statuses: Dict[str, str] = {}
    if effective_mode == "cloud" and "sahibinden" not in active_portals:
        portal_statuses["sahibinden"] = "cloud_skipped"

    total_liste = 0
    total_detay = 0
    collected_by_portal: Dict[str, List[Dict[str, Any]]] = {}
    portal_telemetry: List[str] = []
    new_rents: List[Dict[str, Any]] = []

    ts_tag = now_tr().strftime("%Y%m%d_%H%M")
    ist_max_fiyat = int(cfg["butce"].get("istanbul_max_fiyat_tl", 2500000))
    print(
        f"=== EMLAK AVCISI TARAYICI ({effective_mode.upper()}"
        f"{' | ONLY-SAHIBINDEN' if args.only_sahibinden else ''}"
        f"{' | DRY-RUN' if args.dry_run else ''}) | {now_tr().strftime('%d.%m.%Y %H:%M')} TSİ ==="
    )
    print(
        f"Portallar: {', '.join(active_portals)} | Bütçe <= {max_fiyat:,} TL (İstanbul <= {ist_max_fiyat:,} TL) | "
        f"Sayfa Limiti: {max_pages} | İndeks Kaydı: {len(portal_idx)}"
    )

    async with async_playwright() as pw:
        browser, context, page = await create_browser_session(
            pw,
            mode=effective_mode,
            headed=args.headed,
            profile_dir=Path(args.profile_dir),
        )
        try:
            for portal in active_portals:
                if portal == "emlakjet":
                    res = await scan_emlakjet(
                        page,
                        targets,
                        allowed_pairs,
                        portal_idx,
                        cfg,
                        max_pages,
                        max_details,
                        base_delay,
                        single_district_mode=single_district_mode,
                    )
                elif portal == "hepsiemlak":
                    res = await scan_hepsiemlak(
                        page,
                        targets,
                        allowed_pairs,
                        portal_idx,
                        cfg,
                        max_pages,
                        max_details,
                        base_delay,
                        single_district_mode=single_district_mode,
                    )
                elif portal == "sahibinden":
                    res = await scan_sahibinden(
                        page,
                        targets,
                        allowed_pairs,
                        portal_idx,
                        cfg,
                        max_pages,
                        max_details,
                        base_delay,
                        single_district_mode=single_district_mode,
                    )
                else:
                    continue

                portal_statuses[portal] = res["status"]
                total_liste += res["liste_taranan"]
                total_detay += res["detay_acilan"]
                portal_telemetry.append(
                    f"{portal}:{res['status']}(kart={res['liste_taranan']},yeni={len(res['listings'])},atlanan={res['same_price_skipped']})"
                )
                if res["listings"]:
                    collected_by_portal[portal] = res["listings"]

            # Yalnızca yeni temiz adaylarda eksik mahalle varsa canlı Emlakjet emsal kirası çek
            all_new_listings = [item for rows in collected_by_portal.values() for item in rows]
            if all_new_listings and portal_statuses.get("emlakjet") == "ok" and not args.dry_run:
                new_rents = await collect_missing_rents_emlakjet(page, all_new_listings, cfg, base_delay)
        finally:
            await context.close()
            if browser is not None:
                await browser.close()

    if args.dry_run:
        all_new = [item for rows in collected_by_portal.values() for item in rows]
        print("\n--- DRY-RUN DOĞRULAMA ÖZETİ (Dosya yazılmadı / Bildirim gönderilmedi) ---")
        print(f"Portal Durumları : {portal_statuses}")
        print(f"Liste Taranan    : {total_liste}")
        print(f"Detay Açılan     : {total_detay}")
        print(f"Çekilen Yeni/İnd : {len(all_new)}")
        for sample in all_new[:5]:
            print(
                f"  • [{sample['portal']}:{sample['ilan_id']}] {sample['il']}/{sample['ilce']} "
                f"({sample['mahalle']}) | {sample['oda_sayisi']} {sample.get('net_m2')}m² | "
                f"{sample['fiyat_tl']:,} TL | Tapu: {sample['tapu_durumu']}"
            )
        return 0

    # Sahibinden oturum düşmesi / Cloudflare alarmı (günde en fazla 1 kez Telegram)
    sh_status = portal_statuses.get("sahibinden")
    if "sahibinden" in active_portals and sh_status in {"cloudflare_skipped", "login_required", "blocked_429"}:
        try:
            import telegram_bildir

            warned = telegram_bildir.send_session_warning_once_per_day("sahibinden", sh_status)
            if warned:
                print("[telegram] Sahibinden oturum yenileme uyarısı gönderildi (günlük 1/1).")
        except Exception as exc:
            print(f"[telegram] Oturum uyarısı gönderilemedi: {exc}")

    # Doğrulanmış delta dosyalarını kaydet
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for portal, rows in collected_by_portal.items():
        if not rows:
            continue
        out_file = RAW_DIR / f"delta_{portal}_{ts_tag}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        print(f"[kayit] {len(rows)} doğrulanmış ilan kaydedildi -> {out_file}")

    if new_rents:
        rent_file = RAW_DIR / f"emsal_kira_delta_{ts_tag}.json"
        with open(rent_file, "w", encoding="utf-8") as f:
            json.dump(new_rents, f, ensure_ascii=False, indent=2)
        print(f"[kayit] {len(new_rents)} emsal kira kaydı kaydedildi -> {rent_file}")

    if args.skip_scoring:
        return 0

    # Skorlama, tekilleştirme, pano, GitHub Pages ve Telegram/Windows bildirim motorunu çalıştır
    cmd = [
        sys.executable,
        str(SCORING_SCRIPT),
        "--delta",
    ]
    for p_name, p_st in portal_statuses.items():
        cmd.extend(["--log-portal", f"{p_name}={p_st}"])
    mode_note = "sahibinden yerel hibrit" if args.only_sahibinden else f"{effective_mode} modu"
    telem_str = " | ".join(portal_telemetry)
    cmd.extend(
        [
            "--liste-taranan",
            str(total_liste),
            "--detay-acilan",
            str(total_detay),
            "--not",
            f"Playwright ({mode_note}) · {telem_str}",
        ]
    )
    if effective_mode == "cloud":
        cmd.append("--no-toast")

    print(f"[skorlama] Çalıştırılıyor: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(BASE_DIR))

    if proc.returncode == 0 and args.sync_git:
        sync_git_changes(commit_label=mode_note)

    return proc.returncode


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Emlak Avcısı — Sıfır AI Kotalı Bağımsız Playwright Tarama Motoru"
    )
    parser.add_argument(
        "--mode",
        choices=["cloud", "local"],
        default="cloud",
        help="cloud: headless Emlakjet+Hepsiemlak | local: kalıcı Chrome profiliyle yerel tarama",
    )
    parser.add_argument(
        "--only-sahibinden",
        action="store_true",
        help="Yalnızca Sahibinden.com'u gerçek Chrome + kalıcı profil ile tara (yerel PC modu)",
    )
    parser.add_argument(
        "--sync-git",
        action="store_true",
        help="Yeni/güncel veri varsa data/, output/, docs/ değişikliklerini canlı GitHub Pages'e push et",
    )
    parser.add_argument(
        "--prep-profile",
        action="store_true",
        help="Gerçek Chrome ile .browser_profile profilinde Sahibinden'i aç ve giriş/kapatma bekle",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Canlı test modu: verileri çeker ama diske yazmaz, rapor/bildirim tetiklemez",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Tarayıcıyı görünür pencerede aç (yerel modda Cloudflare/oturum ısındırmak için)",
    )
    parser.add_argument(
        "--portals",
        type=str,
        default=None,
        help="Yalnızca belirtilen portalları tara (virgülle ayır: emlakjet,hepsiemlak,sahibinden)",
    )
    parser.add_argument("--city", type=str, default=None, help="Tek il filtresi (örn. Manisa, İzmir)")
    parser.add_argument("--district", type=str, default=None, help="Tek ilçe filtresi (örn. Salihli)")
    parser.add_argument("--max-pages", type=int, default=None, help="İl/ilçe başına en fazla liste sayfası (varsayılan: 3)")
    parser.add_argument("--max-details", type=int, default=45, help="Portal başına en fazla açılacak detay sayısı")
    parser.add_argument(
        "--profile-dir",
        type=str,
        default=str(DEFAULT_PROFILE_DIR),
        help="Yerel mod kalıcı Chromium kullanıcı profili dizini",
    )
    parser.add_argument("--skip-scoring", action="store_true", help="puanla_ve_raporla.py adımını atla")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rc = asyncio.run(run_crawler(args))
    sys.exit(rc)


if __name__ == "__main__":
    main()
