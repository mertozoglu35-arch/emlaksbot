#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İzmir ve Yakın Çevresi Yatırımlık Konut Fırsat Avcısı
Veri Temizleme, Tekilleştirme, Emsal Kira Çapraz Doğrulama,
100 Puanlık Skorlama ve Raporlama Motoru.
"""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import html
import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

CONFIG_PATH = BASE_DIR / "config.json"
RAW_DIR = BASE_DIR / "data" / "raw"
ILANLAR_PATH = BASE_DIR / "data" / "ilanlar.json"
GECMIS_PATH = BASE_DIR / "data" / "gecmis_tarama.json"
TARAMA_LOG_PATH = BASE_DIR / "data" / "tarama_log.json"
ELENENLER_PATH = BASE_DIR / "data" / "elenenler.csv"
OUT_DIR = BASE_DIR / "output"
DOCS_DIR = BASE_DIR / "docs"
HTML_PATH = OUT_DIR / "firsat_panosu.html"
DOCS_INDEX_PATH = DOCS_DIR / "index.html"
CSV_PATH = OUT_DIR / "firsatlar.csv"
MD_PATH = OUT_DIR / "gunluk_ozet.md"
ALARMLAR_PATH = OUT_DIR / "anlik_alarmlar.md"

TR_TZ = timezone(timedelta(hours=3))


def now_tr_naive() -> datetime:
    """Türkiye saatini (UTC+3) naive datetime olarak döndürür (GitHub Actions UTC uyumlu)."""
    return datetime.now(TR_TZ).replace(tzinfo=None)

# Bölgesel muhafazakar piyasa m² referansları (TL / brüt m² - 2026 sonu Ege & İstanbul piyasası).
# Aşırı düşük/olta ilan tespiti için kullanılır.
BOLGE_M2_REFERANS = {
    ("izmir", "buca"): 36000,
    ("izmir", "konak"): 34000,
    ("izmir", "karabaglar"): 32000,
    ("izmir", "bayrakli"): 38000,
    ("izmir", "bornova"): 42000,
    ("izmir", "cigli"): 38000,
    ("izmir", "menemen"): 31000,
    ("izmir", "torbali"): 30000,
    ("izmir", "aliaga"): 35000,
    ("izmir", "kemalpasa"): 30000,
    ("izmir", "odemis"): 24000,
    ("izmir", "tire"): 26000,
    ("manisa", "yunusemre"): 28000,
    ("manisa", "sehzadeler"): 25000,
    ("manisa", "turgutlu"): 24000,
    ("manisa", "akhisar"): 23000,
    ("manisa", "salihli"): 23000,
    ("manisa", "ahmetli"): 22000,
    ("manisa", "saruhanli"): 23000,
    ("aydin", "efeler"): 28000,
    ("aydin", "incirliova"): 26000,
    ("aydin", "germencik"): 25000,
    ("aydin", "soke"): 26000,
    ("aydin", "kusadasi"): 40000,
    ("aydin", "nazilli"): 24000,
    # İstanbul izinli 15 ilçe (Endeksa Kas 2026 bazlı; Esenyurt hariç)
    ("istanbul", "gungoren"): 44000,
    ("istanbul", "bahcelievler"): 48000,
    ("istanbul", "kucukcekmece"): 46000,
    ("istanbul", "bagcilar"): 42000,
    ("istanbul", "avcilar"): 43000,
    ("istanbul", "gaziosmanpasa"): 42000,
    ("istanbul", "beylikduzu"): 44000,
    ("istanbul", "basaksehir"): 50000,
    ("istanbul", "esenler"): 40000,
    ("istanbul", "sultangazi"): 38000,
    ("istanbul", "pendik"): 46000,
    ("istanbul", "tuzla"): 45000,
    ("istanbul", "sancaktepe"): 44000,
    ("istanbul", "kartal"): 52000,
    ("istanbul", "cekmekoy"): 48000,
}

# İzmir'in içi heterojen ilçelerindeki alt-segment / eski dokulu mahalleler.
# İlçe genel medyanı kullanıldığında ekstra 0.75 gerçekçilik düzeltmesi uygulanır.
IZMIR_ALT_SEGMENT_MAHALLELER = {
    ("izmir", "bayrakli"): {
        "gumuspala", "emek", "nafiz gurman", "dogancay", "cicek",
        "postacilar", "75 yil", "cengizhan", "fuat edip baksi",
    },
    ("izmir", "bornova"): {
        "doganlar", "mevlana", "naldoken", "altindag", "camdibi",
    },
    ("izmir", "konak"): {
        "gultepe", "kadifekale", "ballikuyu", "bogazici", "cimentepe", "gurcesme",
    },
    ("izmir", "buca"): {
        "gediz", "kurucesme", "goksu", "caldiran",
    },
    ("izmir", "karabaglar"): {
        "limontepe", "yurdoglu", "uzundere", "devrim",
    },
}


def tr_lower(text: Optional[str]) -> str:
    if not text:
        return ""
    s = str(text)
    s = s.replace("İ", "i").replace("I", "ı")
    return s.lower().strip()


def ascii_key(text: Optional[str]) -> str:
    s = tr_lower(text)
    repl = {
        "ç": "c",
        "ğ": "g",
        "ı": "i",
        "ö": "o",
        "ş": "s",
        "ü": "u",
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"\b(mh\.?|mah\.?|mahallesi)\b", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


def normalize_room(room: Optional[str]) -> str:
    if not room:
        return "Bilinmiyor"
    s = re.sub(r"\s+", "", str(room))
    return s


def parse_age_years(age_str: Optional[str]) -> Optional[int]:
    if not age_str:
        return None
    s = tr_lower(age_str)
    if s.startswith("0"):
        return 0
    nums = re.findall(r"\d+", s)
    if not nums:
        return None
    if len(nums) >= 2 and ("-" in s or "arasi" in ascii_key(s)):
        return int(round((int(nums[0]) + int(nums[1])) / 2))
    return int(nums[0])


def parse_floor_info(kat_str: Optional[str], kat_sayisi: Optional[Any]) -> Tuple[str, str]:
    """Döndürür: (kat_sinifi, temiz_kat_etiketi)"""
    s = tr_lower(kat_str)
    ak = ascii_key(kat_str)
    total = None
    if kat_sayisi is not None:
        m = re.search(r"\d+", str(kat_sayisi))
        if m:
            total = int(m.group(0))

    if any(k in ak for k in ["bodrum", "kot -1", "kot -2", "kot 2", "kot -3", "kot 3", "kot -4", "kot 4", "giris alti", "yari bodrum", "zemin alti"]) or "(-1)" in s:
        return "kot_bodrum", str(kat_str or "")
    if "yuksek giris" in ak:
        return "yuksek_giris", "Yüksek Giriş"
    if "ara kat" in ak:
        return "ara_kat", "Ara Kat"
    if any(k in ak for k in ["zemin", "duz giris", "bahce kati", "giris kati"]):
        return "zemin", str(kat_str or "Zemin Kat")

    m = re.search(r"(-?\d+)", s)
    if m:
        fl = int(m.group(1))
        if fl < 0:
            return "kot_bodrum", str(kat_str or "")
        if total and fl >= total:
            return "son_kat", f"{fl}. Kat (Son Kat)"
        if fl >= 1:
            return "ara_kat", f"{fl}. Kat (Ara Kat)"
    return "diger", str(kat_str or "Belirtilmemiş")


def extract_seller_rent_claim(baslik: str, aciklama: str) -> Optional[int]:
    text = f"{baslik} {aciklama}"
    patterns = [
        r"(\d{1,2}[.,]\d{3})\s*(?:tl|₺)?\s*(?:kira|kiraci|kiracili|memur\s*kiracili)",
        r"kira\s*(?:getirisi|bedeli|garantili)?\s*[:\-]?\s*(\d{1,2}[.,]\d{3})",
        r"(\d{1,2}[.,]\d{3})\s*(?:tl|₺)\s*kira",
    ]
    found = []
    for pat in patterns:
        for m in re.finditer(pat, tr_lower(text)):
            val = int(m.group(1).replace(".", "").replace(",", ""))
            if 5000 <= val <= 100000:
                found.append(val)
    if not found:
        return None
    return max(found)


def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_raw_data() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Ham ilan ve emsal kira dosyalarını okur.
    Aynı (portal, ilan_id) birden fazla ham/delta dosyasında geçiyorsa en güncel dosya kaydını esas alır.
    """
    by_portal_id: Dict[Tuple[str, str], Dict[str, Any]] = {}
    no_id_listings: List[Dict[str, Any]] = []
    rents: List[Dict[str, Any]] = []

    raw_files = sorted(
        glob.glob(str(RAW_DIR / "*.json")),
        key=lambda p: (os.path.basename(p).startswith("delta_"), os.path.getmtime(p), os.path.basename(p)),
    )
    for path in raw_files:
        fname = os.path.basename(path)
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        if fname.startswith("emsal_kira"):
            if isinstance(payload, list):
                rents.extend(payload)
            elif isinstance(payload, dict) and "emsal_kiralar" in payload:
                rents.extend(payload["emsal_kiralar"])
        else:
            rows = payload if isinstance(payload, list) else payload.get("ilanlar", [])
            for item in rows:
                portal = str(item.get("portal") or "").lower().strip()
                ilan_id = str(item.get("ilan_id") or "").strip()
                if portal and ilan_id:
                    by_portal_id[(portal, ilan_id)] = item
                else:
                    no_id_listings.append(item)

    listings = list(by_portal_id.values()) + no_id_listings
    return listings, rents


def deduplicate_listings(raw_listings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Aynı daireyi birden fazla portalda tespit edip tekilleştirir.
    En düşük fiyatlı ilanı ana kayıt olarak seçer, diğer portal linklerini alternatiflere ekler.
    """
    clusters: List[List[Dict[str, Any]]] = []

    for item in raw_listings:
        il_k = ascii_key(item.get("il"))
        ilce_k = ascii_key(item.get("ilce"))
        mah_k = ascii_key(item.get("mahalle"))
        oda_k = normalize_room(item.get("oda_sayisi"))
        fiyat = int(item.get("fiyat_tl") or 0)
        net_m2 = item.get("net_m2") or 0
        title_k = ascii_key(item.get("baslik"))
        desc_tokens = set(ascii_key(item.get("aciklama")).split())

        matched_cluster = None
        for cl in clusters:
            rep = cl[0]
            # Aynı portalda aynı ilan_id
            if any(
                x.get("portal") == item.get("portal") and str(x.get("ilan_id")) == str(item.get("ilan_id"))
                for x in cl
            ):
                matched_cluster = cl
                break

            if ascii_key(rep.get("il")) != il_k or ascii_key(rep.get("ilce")) != ilce_k:
                continue
            if normalize_room(rep.get("oda_sayisi")) != oda_k:
                continue

            rep_mah = ascii_key(rep.get("mahalle"))
            mah_match = (rep_mah == mah_k) or (rep_mah in mah_k) or (mah_k in rep_mah)
            if not mah_match:
                continue

            rep_fiyat = int(rep.get("fiyat_tl") or 0)
            rep_m2 = rep.get("net_m2") or 0
            price_ratio = abs(fiyat - rep_fiyat) / max(rep_fiyat, 1)
            m2_diff = abs((net_m2 or 0) - (rep_m2 or 0))

            if price_ratio <= 0.10 and m2_diff <= 6:
                title_sim = SequenceMatcher(None, title_k, ascii_key(rep.get("baslik"))).ratio()
                rep_tokens = set(ascii_key(rep.get("aciklama")).split())
                union_len = max(len(desc_tokens | rep_tokens), 1)
                jaccard = len(desc_tokens & rep_tokens) / union_len
                same_floor = ascii_key(item.get("bulundugu_kat")) == ascii_key(rep.get("bulundugu_kat"))

                if title_sim >= 0.55 or jaccard >= 0.42 or (price_ratio == 0 and m2_diff <= 2 and same_floor):
                    matched_cluster = cl
                    break

        if matched_cluster is not None:
            matched_cluster.append(item)
        else:
            clusters.append([item])

    merged: List[Dict[str, Any]] = []
    for cl in clusters:
        # En düşük fiyatlıyı (eşitlikte Sahibinden > Emlakjet > Hepsiemlak önceliğiyle) seç
        portal_prio = {"sahibinden": 0, "emlakjet": 1, "hepsiemlak": 2}
        cl_sorted = sorted(
            cl,
            key=lambda x: (int(x.get("fiyat_tl") or 999999999), portal_prio.get(x.get("portal", ""), 9)),
        )
        primary = dict(cl_sorted[0])
        primary["oda_sayisi"] = normalize_room(primary.get("oda_sayisi"))

        # En zengin açıklamayı ve Endeksa/PGA telemetrisini birleştir
        best_desc = max((str(x.get("aciklama") or "") for x in cl_sorted), key=len)
        primary["aciklama"] = best_desc
        for v2_key in ("deprem_pga", "endeksa_1y_prim_yuzde", "mahalle_m2_ort_tl", "ilce_m2_ort_tl", "bolge_iskonto_yuzde"):
            if primary.get(v2_key) is None:
                for x in cl_sorted:
                    if x.get(v2_key) is not None:
                        primary[v2_key] = x[v2_key]
                        break

        portallar = []
        alt_linkler = []
        for x in cl_sorted:
            p = x.get("portal", "bilinmiyor")
            if p not in portallar:
                portallar.append(p)
            if x.get("url") and x.get("url") != primary.get("url"):
                alt_linkler.append(
                    {
                        "portal": p,
                        "ilan_id": str(x.get("ilan_id", "")),
                        "fiyat_tl": int(x.get("fiyat_tl") or 0),
                        "url": x.get("url"),
                    }
                )
        primary["portallar"] = portallar
        primary["alternatif_linkler"] = alt_linkler
        primary["tekil_anahtar"] = hashlib.md5(
            f"{ascii_key(primary.get('il'))}|{ascii_key(primary.get('ilce'))}|{ascii_key(primary.get('mahalle'))}|{primary['oda_sayisi']}|{primary.get('net_m2')}|{primary.get('ilan_id')}".encode("utf-8")
        ).hexdigest()[:10]
        merged.append(primary)

    return merged


def build_allowed_districts(cfg: Dict[str, Any]) -> Tuple[Dict[str, set], Dict[str, int]]:
    allowed: Dict[str, set] = {}
    city_priority: Dict[str, int] = {}
    for prio_key, prio_val in [("oncelik_1", 1), ("oncelik_2", 2), ("oncelik_3", 3), ("oncelik_4", 4)]:
        for city, districts in cfg["bolgeler"].get(prio_key, {}).items():
            ck = ascii_key(city)
            city_priority[ck] = prio_val
            allowed.setdefault(ck, set())
            for d in districts:
                allowed[ck].add(ascii_key(d))
    return allowed, city_priority


def extract_office_id(item: Dict[str, Any]) -> Optional[str]:
    """İlandan emlak ofisi / yetki belgesi / telefon kimliği çıkarır (anti-yem ofis analizi için)."""
    for field in ("ofis_adi", "emlak_ofisi", "satici_adi"):
        val = item.get(field)
        if val and str(val).strip():
            return f"ofis:{ascii_key(str(val))}"

    desc = f"{item.get('baslik', '')} {item.get('aciklama', '')}"
    desc_l = tr_lower(desc)

    # Yetki belgesi / TTYB / EİDS numarası
    m_yetki = re.search(r"(?:ttyb|yetki|belge)\s*no\s*[:\-]?\s*([a-z0-9/\-]{5,})", desc_l)
    if m_yetki:
        return f"yetki:{m_yetki.group(1)}"

    # Telefon numarası (aynı ofisin çoklu yem ilanlarını yakalamak için)
    m_tel = re.search(r"(0\s*5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2})", desc)
    if m_tel:
        digits = re.sub(r"\D", "", m_tel.group(1))
        if len(digits) == 11:
            return f"tel:{digits}"

    # Açıklamadaki bilinen emlak ofisi / danışman imzası
    m_office = re.search(
        r"([a-zçğıöşü0-9/&.\-]{2,25}(?:\s+[a-zçğıöşü0-9/&.\-]{2,20})?\s+(?:emlak|gayrimenkul|class|ritim))",
        desc_l,
    )
    if m_office:
        name_k = ascii_key(m_office.group(1))
        if name_k and name_k not in {"emlak", "gayrimenkul", "sahibinden emlak"}:
            return f"ofis:{name_k}"

    return None


def compute_office_bait_counts(items: List[Dict[str, Any]], cfg: Dict[str, Any]) -> Dict[str, int]:
    """Her emlak ofisinin piyasa ortalamasının %40+ altında girdiği ilan sayısını hesaplar."""
    anti_cfg = cfg.get("anti_yem_kurallari", {})
    iskonto_esigi = float(anti_cfg.get("piyasa_alti_iskonto_esigi", 0.40))
    counts: Dict[str, int] = {}

    for item in items:
        office_id = extract_office_id(item)
        item["ofis_kimligi"] = office_id
        if not office_id:
            continue
        fiyat = int(item.get("fiyat_tl") or 0)
        net_m2 = float(item.get("net_m2") or item.get("brut_m2") or 65)
        brut_m2 = float(item.get("brut_m2") or net_m2 * 1.12)
        fiyat_m2 = fiyat / max(brut_m2, 1)
        ref_m2 = BOLGE_M2_REFERANS.get((ascii_key(item.get("il")), ascii_key(item.get("ilce"))), 28000)
        iskonto = 1.0 - (fiyat_m2 / max(ref_m2, 1))
        if iskonto >= iskonto_esigi:
            counts[office_id] = counts.get(office_id, 0) + 1
    return counts


def check_elimination(
    item: Dict[str, Any],
    cfg: Dict[str, Any],
    allowed_districts: Dict[str, set],
    office_bait_counts: Optional[Dict[str, int]] = None,
) -> List[str]:
    reasons: List[str] = []
    il_k = ascii_key(item.get("il"))
    ilce_k = ascii_key(item.get("ilce"))
    is_istanbul = il_k == "istanbul"

    fiyat = int(item.get("fiyat_tl") or 0)
    max_fiyat = int(
        cfg["butce"].get("istanbul_max_fiyat_tl", 2500000)
        if is_istanbul
        else cfg["butce"]["max_fiyat_tl"]
    )
    if fiyat <= 0 or fiyat > max_fiyat:
        reasons.append(f"Bütçe üstü ({fiyat:,} TL > {max_fiyat:,} TL)")

    ist_cfg = cfg.get("istanbul_kalkan_kurallari", {})
    ist_yasak_ilceler = {ascii_key(x) for x in ist_cfg.get("yasakli_ilceler", ["Esenyurt"])}
    if is_istanbul and ilce_k in ist_yasak_ilceler:
        reasons.append(f"İstanbul kalkanı: Yasaklı ilçe elendi ({item.get('ilce')})")
    elif il_k not in allowed_districts or ilce_k not in allowed_districts[il_k]:
        reasons.append(f"Hedef bölge dışı ({item.get('il')}/{item.get('ilce')})")

    oda = normalize_room(item.get("oda_sayisi"))
    net_m2 = item.get("net_m2") or 0
    if oda in {"1+0", "Stüdyo", "Stüdyo(1+0)"}:
        reasons.append("Stüdyo / 1+0 daire elendi")
    elif oda == "1+1":
        min_11 = int(cfg["oda_ve_buyukluk"]["izinli_1_1_min_net_m2"])
        if net_m2 < min_11:
            reasons.append(f"1+1 net alan yetersiz ({net_m2} m² < {min_11} m²)")

    # Kredi uygunluğu
    kredi_k = ascii_key(item.get("krediye_uygun"))
    if any(x in kredi_k for x in ["hayir", "uygun degil"]):
        reasons.append("Konut kredisine uygun değil")

    # Tapu kontrolü (Kırmızı çizgi)
    tapu_raw = str(item.get("tapu_durumu") or "")
    tapu_k = ascii_key(tapu_raw)
    desc_all = f"{item.get('baslik', '')} {item.get('aciklama', '')}"
    desc_l = tr_lower(desc_all)
    desc_k = ascii_key(desc_all)

    if is_istanbul:
        # İstanbul kalkanı #1: Yalnızca Kat Mülkiyeti (iskanlı)
        if "kat mulkiyet" not in tapu_k:
            reasons.append(
                f"İstanbul kalkanı: Yalnızca Kat Mülkiyeti (iskanlı) kabul edilir ({tapu_raw or 'Belirsiz'})"
            )
    else:
        izinli_tapu = any(k in tapu_k for k in ["kat mulkiyet", "kat irtifak"])
        if not izinli_tapu:
            reasons.append(f"Tapu uygun değil ({tapu_raw or 'Belirsiz'} — Kat Mülkiyeti/Kat İrtifakı şart)")

    for kw in cfg["tapu_ve_eleme_kurallari"]["yasakli_tapu_kelimeleri"]:
        kw_k = ascii_key(kw)
        if kw_k and kw_k in tapu_k:
            reasons.append(f"Yasaklı tapu türü: {kw}")
            break

    # Açıklamada kırmızı çizgi anahtar kelimeler
    red_flag_checks = [
        ("imar barisi", "Açıklamada 'imar barışı' geçiyor"),
        ("yapi kayit belgesi", "Açıklamada 'yapı kayıt belgesi' geçiyor"),
        ("hacizli", "Açıklamada 'hacizli' geçiyor"),
        ("icralik", "Açıklamada 'icralık' geçiyor"),
        ("icradan", "Açıklamada 'icradan' geçiyor"),
        ("depo tapulu", "Tapu niteliği depo (mesken değil)"),
        ("ofis tapulu", "Tapu niteliği ofis/büro (mesken değil)"),
        ("dukkan tapulu", "Tapu niteliği dükkan (mesken değil)"),
        ("hisseli tapu", "Hisseli tapu riski"),
        ("arsa tapulu", "Arsa tapulu"),
        ("kaba insaat", "Kaba inşaat / yapım aşamasında (oturuma hazır değil)"),
        ("komple tadilat", "Komple/ağır tadilat gerektiriyor"),
        ("agir tadilat", "Ağır tadilat gerektiriyor"),
        ("tadilat istemektedir", "Tadilat gerektiriyor (oturuma/kiraya hazır değil)"),
        ("harabe", "Harabe / bakımsız"),
        ("rutubet", "Nem / rutubet riski"),
    ]
    for needle, msg in red_flag_checks:
        if needle in desc_k:
            reasons.append(msg)

    # Yapım aşamasında
    age_k = ascii_key(item.get("bina_yasi"))
    if "yapim asamasinda" in age_k:
        reasons.append("Bina yapım aşamasında (oturuma hazır değil)")

    # Kat kontrolü (Bodrum / Giriş Altı Kot / Kot -2+)
    kat_cls, _ = parse_floor_info(item.get("bulundugu_kat"), item.get("kat_sayisi"))
    if kat_cls == "kot_bodrum":
        reasons.append(f"Bodrum / Giriş Altı Kot kat elendi ({item.get('bulundugu_kat')})")
    if "-1 kat" in desc_l or "kot -2" in desc_l or "kot -3" in desc_l:
        reasons.append("Açıklamada -1 / kot altı kat belirtiliyor")

    # 1+1'den bölme çok küçük tapu net m²
    if "tapuda" in desc_k and "33 m2" in desc_k:
        reasons.append("Tapuda net 33 m² (1+1'den bölme küçük alan)")

    # --- ANTİ-YEM (OLTA İLAN) FİLTRESİ ---
    anti_cfg = cfg.get("anti_yem_kurallari", {})
    sablon_kws = anti_cfg.get("sablon_yem_kelimeleri", [])
    bilgi_yok_kws = anti_cfg.get("bilgi_yok_sablonlari", [])
    iskonto_esigi = float(anti_cfg.get("piyasa_alti_iskonto_esigi", 0.40))
    ofis_min_sayi = int(anti_cfg.get("ofis_yem_min_ilan_sayisi", 3))

    net_m2_f = float(item.get("net_m2") or item.get("brut_m2") or 65)
    brut_m2_f = float(item.get("brut_m2") or net_m2_f * 1.12)
    fiyat_m2 = fiyat / max(brut_m2_f, 1)
    ref_m2 = BOLGE_M2_REFERANS.get((il_k, ilce_k), 28000)
    iskonto_orani = 1.0 - (fiyat_m2 / max(ref_m2, 1))
    age_yr_check = parse_age_years(item.get("bina_yasi"))

    # --- İSTANBUL SERT ANTİ-YEM & DEPREM KALKANI ---
    if is_istanbul:
        # 2) Marmara depremi: >25 yaş (1999 öncesi) binalar otomatik elenir
        ist_max_age = int(ist_cfg.get("max_bina_yasi", 25))
        if age_yr_check is not None and age_yr_check > ist_max_age:
            reasons.append(
                f"İstanbul deprem kalkanı: 1999 öncesi ({age_yr_check} yaş > {ist_max_age}) bina otomatik elendi"
            )

        # 3) İstanbul yasaklı yem / peşinat / ofis / bodrum kelimeleri
        ist_banned_kws = ist_cfg.get(
            "yasakli_kelimeler",
            [
                "peşinat", "senet", "firma içi taksit", "aynı gün kredi",
                "ofis tapulu", "home office", "ticari tapu", "ters dubleks",
                "giriş altı", "kot -1", "kot -2", "bodrum",
            ],
        )
        for kw in ist_banned_kws:
            kw_l = tr_lower(kw)
            if "-" in kw_l:
                kw_compact = kw_l.replace(" ", "")
                if kw_l in desc_l or kw_compact in desc_l.replace(" ", ""):
                    reasons.append(f"İstanbul anti-yem kalkanı: Yasaklı ifade ('{kw}')")
                    break
            else:
                kw_k = ascii_key(kw)
                if kw_k and kw_k in desc_k:
                    reasons.append(f"İstanbul anti-yem kalkanı: Yasaklı ifade ('{kw}')")
                    break

        # 4) Sıfır/genç bina (0-5 yaş) ilçe/mahalle m² medyanının %45+ altında ise Yem / Peşinat Şüphesi
        ist_young_max_age = int(ist_cfg.get("genc_bina_yem_max_yas", 5))
        ist_young_disc_thr = float(ist_cfg.get("genc_bina_yem_iskonto_esigi", 0.45))
        ist_ref_m2 = float(item.get("mahalle_m2_ort_tl") or item.get("ilce_m2_ort_tl") or ref_m2)
        ist_iskonto = 1.0 - (fiyat_m2 / max(ist_ref_m2, 1.0))
        if age_yr_check is not None and 0 <= age_yr_check <= ist_young_max_age and ist_iskonto >= ist_young_disc_thr:
            reasons.append(
                f"Yem / Peşinat Şüphesi (İstanbul {age_yr_check} yaş bina m² ortalamasının %{int(round(ist_iskonto * 100))} altında: {int(fiyat_m2):,} vs {int(ist_ref_m2):,} TL/m²)"
            )

    # 1) Şablon/yem pazarlama ifadeleri
    for kw in sablon_kws:
        kw_k = ascii_key(kw)
        if kw_k and kw_k in desc_k:
            reasons.append(f"Anti-yem: Şablon/yem ifadesi tespit edildi ('{kw}')")
            break

    # 2) Somut daire bilgisi yerine "detaylı bilgi için arayın" şablonu veya genç binada >=%40 piyasa altı jenerik vitrin ilanı
    raw_desc_k = ascii_key(item.get("aciklama", ""))
    has_no_info_template = any(ascii_key(p) in raw_desc_k for p in bilgi_yok_kws)
    if has_no_info_template and (len(raw_desc_k) < 180 or iskonto_orani >= iskonto_esigi):
        reasons.append(
            f"Anti-yem: Somut daire bilgisi yok (yalnızca arama şablonu; piyasa ort. %{int(iskonto_orani*100)} altı)"
        )
    elif iskonto_orani >= iskonto_esigi and age_yr_check is not None and age_yr_check <= 10:
        # Genç binada (<=10 yaş) piyasa ortalamasının %40+ altında olup somut detay içermeyen/çelişkili vitrin ilanları
        somut_isaretler = ["cephe", "kapali mutfak", "ayri mutfak", "iskan", "oturma raporu", "tapu", "kiler", "bahce", "teras", "pazarlik"]
        has_contradiction = ("ayri mutfak" in raw_desc_k and "acik amerikan" in raw_desc_k) or (
            "2 kat" in ascii_key(item.get("bulundugu_kat", "")) and "3 katinda" in raw_desc_k
        )
        somut_sayisi = sum(1 for s in somut_isaretler if s in raw_desc_k)
        if has_contradiction or somut_sayisi < 2 or len(raw_desc_k) < 220:
            reasons.append(
                f"Anti-yem: Genç bina ({age_yr_check} yaş) piyasa ort. %{int(iskonto_orani*100)} altında ve somut daire bilgisi yetersiz/çelişkili"
            )

    # 3) Aynı emlak ofisinin piyasa ortalamasının %40+ altında 3 veya daha fazla ilan girmesi
    office_id = item.get("ofis_kimligi") or extract_office_id(item)
    if office_bait_counts and office_id and office_bait_counts.get(office_id, 0) >= ofis_min_sayi:
        reasons.append(
            f"Anti-yem (Ofis): Aynı emlak ofisi ({office_id}) piyasa ortalamasının %40+ altında {office_bait_counts[office_id]} adet ilan girmiş"
        )

    # Tekilleştirilmiş nedenler
    dedup_reasons = []
    for r in reasons:
        if r not in dedup_reasons:
            dedup_reasons.append(r)
    return dedup_reasons


def _is_izmir_alt_segment_mahalle(il_k: str, ilce_k: str, mah_k: str) -> bool:
    sub_set = IZMIR_ALT_SEGMENT_MAHALLELER.get((il_k, ilce_k))
    if not sub_set or not mah_k:
        return False
    mah_tokens = set(mah_k.split())
    for sm in sub_set:
        if mah_k == sm:
            return True
        if " " in sm:
            if sm in mah_k:
                return True
        elif sm in mah_tokens:
            return True
    return False


def find_comparable_rent(
    item: Dict[str, Any],
    rents: List[Dict[str, Any]],
    cfg: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    il_k = ascii_key(item.get("il"))
    ilce_k = ascii_key(item.get("ilce"))
    mah_k = ascii_key(item.get("mahalle"))
    oda = normalize_room(item.get("oda_sayisi"))
    net_m2_hint = float(item.get("net_m2") or item.get("brut_m2") or 65)
    if oda in {"1+1", "2+1", "3+1"}:
        target_oda = oda
    elif oda in {"1.5+1", "2+0"}:
        target_oda = "1+1" if net_m2_hint <= 65 else "2+1"
    elif oda in {"2.5+1", "2+2", "3+0"}:
        target_oda = "2+1"
    else:
        target_oda = "3+1"

    # 1) Önce (ilçe + mahalle + oda_sayisi) grubunda >=2 kayıt varsa onu kullan
    best = None
    best_level = 99
    best_ornek = -1
    for r in rents:
        if ascii_key(r.get("il")) != il_k or ascii_key(r.get("ilce")) != ilce_k:
            continue
        r_oda = normalize_room(r.get("oda_tipi"))
        r_mah = ascii_key(r.get("mahalle"))
        r_ornek = int(r.get("ornek_sayisi") or 0)
        oda_exact = r_oda == target_oda
        is_genel = ("genel" in r_mah) or (not r_mah)
        mah_exact = bool(mah_k) and (not is_genel) and (
            mah_k == r_mah or mah_k in r_mah.split() or r_mah in mah_k.split()
        )

        if mah_exact and oda_exact and r_ornek >= 2:
            level = 1
        elif is_genel and oda_exact:
            level = 2
        elif oda_exact and not is_genel:
            level = 3
        elif is_genel:
            level = 4
        elif mah_exact and r_ornek >= 2:
            level = 5
        else:
            level = 6

        if level < best_level or (level == best_level and r_ornek > best_ornek):
            best_level = level
            best_ornek = r_ornek
            best = r

    if best:
        min_k = float(best["min_kira_tl"])
        med_k = float(best["medyan_kira_tl"])
        max_k = float(best["max_kira_tl"])
        not_txt = str(best.get("not", "") or "")
        best_r_oda = normalize_room(best.get("oda_tipi"))
        mahalle_eslesme = best_level == 1
        mahalle_duzeltmeli = False
        oda_duzeltmeli = False

        if not mahalle_eslesme:
            # Mahallede >=2 kayıt yok → ilçe medyanı kullanılıyor
            # 1+1 ilanında ilçe medyanı tüm/farklı oda tiplerinden geliyorsa 0.78 katsayısı uygula
            if target_oda == "1+1" and best_r_oda != "1+1":
                min_k *= 0.78
                med_k *= 0.78
                max_k *= 0.78
                oda_duzeltmeli = True
                not_txt = (not_txt + " | 1+1 ilçe medyan katsayısı (x0.78)").strip(" |")

            # İzmir'in heterojen ilçelerindeki alt-segment mahallelerde ilçe genel medyanı için 0.75 düzeltmesi
            if _is_izmir_alt_segment_mahalle(il_k, ilce_k, mah_k):
                min_k *= 0.75
                med_k *= 0.75
                max_k *= 0.75
                mahalle_duzeltmeli = True
                if "(mahalle düzeltmeli)" not in not_txt:
                    not_txt = (not_txt + " (mahalle düzeltmeli)").strip()

        return {
            "min_kira_tl": int(round(min_k)),
            "medyan_kira_tl": int(round(med_k)),
            "max_kira_tl": int(round(max_k)),
            "ornek_sayisi": int(best.get("ornek_sayisi") or 0),
            "kaynak": best.get("kaynak", "portal"),
            "eslesme_mahalle": best.get("mahalle", ""),
            "not": not_txt,
            "eslesme_seviyesi": "Mahalle" if mahalle_eslesme else "İlçe",
            "mahalle_duzeltmeli": mahalle_duzeltmeli,
            "oda_duzeltmeli": oda_duzeltmeli,
        }

    # Canlı emsal bulunamazsa config'deki ilçe Endeksa referans kirasını (örn. İstanbul 15 ilçe) kullan
    ref_kira = None
    if cfg:
        for k, v in cfg.get("bolge_buyume_katalizorleri", {}).items():
            if "/" not in k:
                continue
            ck, dk = k.split("/", 1)
            if ascii_key(ck) == il_k and ascii_key(dk) == ilce_k and v.get("ref_kira_2_1_tl"):
                ref_kira = float(v["ref_kira_2_1_tl"])
                break

    if ref_kira is not None:
        oda_duzeltmeli = False
        if target_oda == "1+1":
            ref_kira *= 0.78
            oda_duzeltmeli = True
        elif target_oda == "3+1":
            ref_kira *= 1.18
        med_val = int(round(ref_kira / 250.0) * 250)
        return {
            "min_kira_tl": int(round(med_val * 0.85)),
            "medyan_kira_tl": med_val,
            "max_kira_tl": int(round(med_val * 1.20)),
            "ornek_sayisi": 0,
            "kaynak": "Endeksa Kas 2026",
            "eslesme_mahalle": f"{item.get('ilce', '')} Geneli",
            "not": "Endeksa Kasım 2026 ilçe referans kirası",
            "eslesme_seviyesi": "İlçe",
            "mahalle_duzeltmeli": False,
            "oda_duzeltmeli": oda_duzeltmeli,
        }

    base_med = 18000.0 * (0.78 if target_oda == "1+1" else 1.0)
    mah_adj = _is_izmir_alt_segment_mahalle(il_k, ilce_k, mah_k)
    if mah_adj:
        base_med *= 0.75
    return {
        "min_kira_tl": int(round(base_med * 0.83)),
        "medyan_kira_tl": int(round(base_med)),
        "max_kira_tl": int(round(base_med * 1.22)),
        "ornek_sayisi": 0,
        "kaynak": "varsayilan",
        "eslesme_mahalle": "Bulunamadı",
        "not": "Emsal bulunamadı" + (" (mahalle düzeltmeli)" if mah_adj else ""),
        "eslesme_seviyesi": "Yok",
        "mahalle_duzeltmeli": mah_adj,
        "oda_duzeltmeli": target_oda == "1+1",
    }


def calc_monthly_installment(principal: float, monthly_rate: float, months: int) -> int:
    if principal <= 0:
        return 0
    r = monthly_rate
    factor = (r * (1 + r) ** months) / ((1 + r) ** months - 1)
    return int(round(principal * factor))


def score_listing(
    item: Dict[str, Any],
    rent_info: Dict[str, Any],
    cfg: Dict[str, Any],
    city_priority: Dict[str, int],
) -> Dict[str, Any]:
    fiyat = int(item["fiyat_tl"])
    net_m2 = float(item.get("net_m2") or item.get("brut_m2") or 65)
    brut_m2 = float(item.get("brut_m2") or net_m2 * 1.12)
    il_k = ascii_key(item.get("il"))
    ilce_k = ascii_key(item.get("ilce"))
    desc_all = f"{item.get('baslik', '')} {item.get('aciklama', '')}"
    desc_k = ascii_key(desc_all)

    artilar: List[str] = []
    eksiler: List[str] = []
    uyarilar: List[str] = []

    # Gerçekçi kira tahmini (bölge medyanı temel alınır; eşyalı/sıfır ise üst çeyreğe yaklaştırılır, ısıtmasız/eski ise alt çeyreğe)
    medyan_kira = rent_info["medyan_kira_tl"]
    min_kira = rent_info["min_kira_tl"]
    max_kira = rent_info["max_kira_tl"]
    age_yr = parse_age_years(item.get("bina_yasi"))
    isitma_k = ascii_key(item.get("isitma"))
    esyali_k = ascii_key(item.get("esyali"))
    is_esyali = "esyali" in esyali_k and "degil" not in esyali_k and "esyasiz" not in esyali_k
    has_dogalgaz = any(x in isitma_k for x in ["kombi", "dogalgaz", "yerden", "kalorifer"])

    gercekci_kira = float(medyan_kira)
    if is_esyali and (age_yr is not None and age_yr <= 10):
        gercekci_kira = min(max_kira, medyan_kira * 1.08)
    elif "yok" in isitma_k or "soba" in isitma_k:
        gercekci_kira = max(min_kira, medyan_kira * 0.88)
    if net_m2 < 50:
        gercekci_kira = max(min_kira, gercekci_kira * 0.85)
    gercekci_kira_tl = int(round(gercekci_kira / 250.0) * 250)

    # Satıcı kira iddiası kontrolü
    satici_kira_iddiasi = extract_seller_rent_claim(item.get("baslik", ""), item.get("aciklama", ""))
    if satici_kira_iddiasi:
        if satici_kira_iddiasi > medyan_kira * 1.25:
            uyarilar.append(
                f"Kira İddiası Abartılı: Satıcı {satici_kira_iddiasi:,} TL yazmış; bölge emsal medyanı {medyan_kira:,} TL ({rent_info['ornek_sayisi']} canlı ilan)."
            )
        elif satici_kira_iddiasi < medyan_kira * 0.85 and "kiraci" in ascii_key(item.get("kullanim_durumu")):
            eksiler.append(
                f"Mevcut kiracı ({satici_kira_iddiasi:,} TL) bölge emsalinin ({medyan_kira:,} TL) altında ödüyor; tahliye/kira güncelleme süreci incelenmeli."
            )

    amortisman_yil = round(fiyat / max(gercekci_kira_tl * 12, 1), 1)
    yillik_brut_getiri_pct = round((gercekci_kira_tl * 12 / max(fiyat, 1)) * 100, 1)

    # --- 1) KİRA GETİRİSİ VE AMORTİSMAN (30 PUAN) ---
    w_kira = cfg["skor_agirliklari"]["kira_amortisman"]
    kira_min_hedef = cfg["kira_ve_getiri"]["hedef_aylik_kira_min_tl"]
    kira_ideal = cfg["kira_ve_getiri"]["hedef_aylik_kira_ideal_tl"]

    if gercekci_kira_tl >= kira_ideal:
        p_kira_seviye = 15.0
        artilar.append(f"Güçlü emsal kira potansiyeli (~{gercekci_kira_tl:,} TL/ay, medyan {medyan_kira:,} TL)")
    elif gercekci_kira_tl >= kira_min_hedef:
        p_kira_seviye = 11.0 + 4.0 * ((gercekci_kira_tl - kira_min_hedef) / max(kira_ideal - kira_min_hedef, 1))
        artilar.append(f"Hedef bandında emsal kira (~{gercekci_kira_tl:,} TL/ay)")
    else:
        p_kira_seviye = max(3.0, 10.0 * (gercekci_kira_tl / max(kira_min_hedef, 1)))
        eksiler.append(f"Bölge emsal kirası ({gercekci_kira_tl:,} TL) 20.000 TL hedefinin altında")

    if amortisman_yil <= 10.0:
        p_amort = 15.0
        artilar.append(f"Çok hızlı brüt amortisman ({amortisman_yil} yıl / %{yillik_brut_getiri_pct} getiri)")
    elif amortisman_yil <= 15.0:
        p_amort = 15.0 - ((amortisman_yil - 10.0) / 5.0) * 9.0
    else:
        p_amort = max(2.0, 6.0 - (amortisman_yil - 15.0))
        eksiler.append(f"Amortisman süresi uzun ({amortisman_yil} yıl)")

    skor_kira = round(min(w_kira, (p_kira_seviye + p_amort) * (w_kira / 30.0)), 1)

    # --- 2) KONUM VE KİRAYA VERİLME HIZI (25 PUAN) ---
    w_konum = cfg["skor_agirliklari"]["konum_kiralama_hizi"]
    prio = city_priority.get(il_k, 3)
    is_istanbul = il_k == "istanbul"
    p_konum = 11.0 if (prio == 1 or is_istanbul) else (9.0 if prio == 2 else 7.5)
    konum_etiketleri = []

    loc_signals = [
        (["universite", "kampus", "hasanaga", "deu", "ege", "cerrahpasa", "ytu"], 5.0, "Üniversite/kampüs yakını"),
        (["metro", "metrobus", "marmaray", "izban", "tren", "tramvay"], 4.0, "Raylı sistem/Metro/Metrobüs/İZBAN yakını"),
        (["hastane", "saglik", "sehir hastanesi"], 3.0, "Hastane/sağlık kurumu yakını"),
        (["osb", "sanayi", "teknopark", "basin ekspres"], 3.0, "OSB/sanayi/iş aksı"),
        (["ana cadde", "cadde uzeri", "caddeustu", "bulvar", "meydan", "sabiha gokcen"], 3.0, "Ana cadde/meydan/ulaşım lokasyonu"),
        (["merkezi", "carsi", "merkez", "otobus", "dolmus", "eshot", "iett", "ulasim"], 2.5, "Merkezi / toplu ulaşım kolay"),
    ]
    for kws, pts, label in loc_signals:
        if any(kw in desc_k for kw in kws):
            p_konum += pts
            konum_etiketleri.append(label)

    # Yüksek talep üniversite/merkez mahalle + Salihli özel öncelik bonusu
    if (ilce_k == "buca" and ascii_key(item.get("mahalle")) in {"ataturk", "kozagac", "yaylacik", "yildiz"}) or (
        ilce_k == "efeler" and ascii_key(item.get("mahalle")) in {"zafer", "cumhuriyet", "koprulu veysipasa", "hasanefendi ramazan pasa"}
    ) or (il_k == "manisa" and ilce_k == "salihli"):
        p_konum += 2.5
        lbl_mah = "Salihli özel öncelikli aks" if ilce_k == "salihli" else "Yüksek kiracı talebi olan mahalle"
        if lbl_mah not in konum_etiketleri:
            konum_etiketleri.append(lbl_mah)

    if konum_etiketleri:
        artilar.append("Konum avantajı: " + ", ".join(konum_etiketleri[:3]))
    skor_konum = round(min(w_konum, p_konum * (w_konum / 25.0)), 1)

    # --- 3) TAPU, KREDİ VE ENERJİ SINIFI AVANTAJI (20 PUAN) ---
    w_tapu = cfg["skor_agirliklari"]["tapu_kredi_enerji"]
    tapu_k = ascii_key(item.get("tapu_durumu"))
    kredi_k = ascii_key(item.get("krediye_uygun"))
    p_tapu = 0.0

    if "kat mulkiyet" in tapu_k:
        p_tapu += 8.0
        artilar.append("Kat Mülkiyeti tapulu (iskanlı/güvenli)")
    else:
        p_tapu += 5.0
        eksiler.append("Kat İrtifakı tapulu — iskan ve mesken niteliği mutlaka teyit edilmeli")

    if "evet" in kredi_k or "uygun" in kredi_k:
        p_tapu += 5.0
    else:
        p_tapu += 1.0
        uyarilar.append("Kredi uygunluğu ilanda 'Bilinmiyor' — bankadan ekspertiz/kredi uygunluğu teyit edilmeli")

    # BDDK 19 Kasım 2026: 5M TL altı 2. ev, 2010+ / C-B-A enerji sınıfı %80-%90 LTV avantajı
    kredi_cfg = cfg["kredi_parametreleri"]
    if age_yr is not None and age_yr <= 5:
        p_tapu += 7.0
        ltv_min, ltv_max = kredi_cfg["ltv_enerji_avantajli_oran"], kredi_cfg["ltv_maksimum_a_b_sinifi_oran"]
        enerji_notu = "A/B/C Enerji Sınıfı Potansiyeli (%80–%90 BDDK Kredi Avantajı)"
        artilar.append(f"Genç bina ({age_yr} yaş) — BDDK 2. ev %80–%90 kredi avantajı potansiyeli")
    elif age_yr is not None and age_yr <= 16:
        p_tapu += 5.5
        ltv_min, ltv_max = 0.75, kredi_cfg["ltv_enerji_avantajli_oran"]
        enerji_notu = "2010+ Bina / C Enerji Sınıfı Potansiyeli (%75–%80 Kredi Bandı)"
        artilar.append(f"2010 sonrası bina ({item.get('bina_yasi')}) — yüksek kredi oranı potansiyeli")
    elif age_yr is not None and age_yr <= 25:
        p_tapu += 2.5
        ltv_min, ltv_max = kredi_cfg["ltv_standart_oran"], 0.75
        enerji_notu = "Orta Yaş Bina (%70–%75 Standart Kredi Bandı)"
    else:
        p_tapu += 1.0
        ltv_min, ltv_max = 0.65, kredi_cfg["ltv_standart_oran"]
        enerji_notu = "Eski Bina (30+ yaş / %65–%70 Ekspertiz Riski)"
        eksiler.append(f"Bina yaşı yüksek ({item.get('bina_yasi')}) — banka ekspertiz ve enerji sınıfı sınırı kontrol edilmeli")

    skor_tapu = round(min(w_tapu, p_tapu * (w_tapu / 20.0)), 1)

    # Kredi, Peşinat & Gerçekçi Nakit Akışı Hesabı (BDDK 19 Kasım 2026 kuralı)
    faiz_orani = float(kredi_cfg.get("kredi_aylik_faiz_orani", kredi_cfg.get("tahmini_aylik_faiz_orani", 0.0289)))
    vade_ay = int(kredi_cfg.get("kredi_vade_ay", kredi_cfg.get("vade_ay", 120)))
    azami_kredi_min = int(round(fiyat * ltv_min / 5000.0) * 5000)
    azami_kredi_max = int(round(fiyat * ltv_max / 5000.0) * 5000)
    pesinat_min = fiyat - azami_kredi_max
    pesinat_max = fiyat - azami_kredi_min
    taksit_max_kredi = calc_monthly_installment(azami_kredi_max, faiz_orani, vade_ay)
    kira_karsilama_orani_pct = round((gercekci_kira_tl / max(taksit_max_kredi, 1)) * 100.0, 1)
    aylik_net_cepten_cikis_tl = int(taksit_max_kredi - gercekci_kira_tl)

    # --- 4) FİZİKSEL DURUM VE KAT (15 PUAN) ---
    w_fizik = cfg["skor_agirliklari"]["fiziksel_durum_kat"]
    kat_cls, kat_etiket = parse_floor_info(item.get("bulundugu_kat"), item.get("kat_sayisi"))
    p_fizik = 0.0

    if kat_cls == "ara_kat":
        p_fizik += 5.0
        artilar.append(f"Tercih edilen kat ({kat_etiket})")
    elif kat_cls == "yuksek_giris":
        p_fizik += 4.0
        artilar.append("Yüksek giriş (rahat erişim, bodrum riski yok)")
    elif kat_cls == "son_kat":
        p_fizik += 2.0
        eksiler.append(f"En üst/son kat ({kat_etiket}) — çatı yalıtımı/akıntı kontrolü yapılmalı")
    else:
        p_fizik += 1.5
        eksiler.append(f"Zemin kat ({kat_etiket}) — nem/güvenlik/ışık kontrolü gerekir")

    if has_dogalgaz:
        p_fizik += 4.0
        artilar.append(f"Isıtma avantajı ({item.get('isitma')})")
    elif "klima" in isitma_k:
        p_fizik += 2.0
        if "dogalgaz kapida" in desc_k or "dogalgaz tesisat" in desc_k:
            p_fizik += 0.5
            artilar.append("Doğalgaz hattı kapıda/binada")
    else:
        p_fizik += 0.5
        eksiler.append(f"Doğalgaz/kombi aktif değil ({item.get('isitma')})")

    if is_esyali:
        p_fizik += 2.5
        artilar.append("Eşyalı — hızlı ve yüksek bedelle kiralama avantajı")
    elif any(k in desc_k for k in ["yenilenmis", "masrafsiz", "masraf bulunmamaktadir", "oturuma hazir", "sifir"]):
        p_fizik += 2.0
        artilar.append("Bakımlı / masrafsız / oturuma hazır")

    extra_pts = 0.0
    if "asansor" in desc_k and "asansor yok" not in desc_k and "asansorsuz" not in desc_k:
        extra_pts += 1.5
    elif "asansor yok" in desc_k or "asansorsuz" in desc_k:
        eksiler.append("Binada asansör yok")
    if "balkon" in desc_k and "balkon yok" not in desc_k:
        extra_pts += 1.0
    if any(k in desc_k for k in ["otopark", "site icinde", "site ici"]):
        extra_pts += 1.0
    p_fizik += min(3.5, extra_pts)

    if any(k in desc_k for k in ["masraf istiyor", "bakim yapilip"]):
        p_fizik = max(2.0, p_fizik - 2.0)
        eksiler.append("Açıklamada küçük/orta bakım ihtiyacı belirtiliyor")
    if net_m2 < 50:
        p_fizik = max(2.0, p_fizik - 2.5)
        eksiler.append(f"Net metrekare çok küçük ({int(net_m2)} m²)")

    skor_fizik = round(min(w_fizik, p_fizik * (w_fizik / 15.0)), 1)

    # --- 5) FİYAT / PİYASA AVANTAJI (10 PUAN) ---
    w_fiyat = cfg["skor_agirliklari"]["fiyat_piyasa_avantaji"]
    fiyat_m2 = round(fiyat / max(brut_m2, 1))
    ref_m2 = BOLGE_M2_REFERANS.get((il_k, ilce_k), 28000)
    m2_orani = round(fiyat_m2 / ref_m2, 2)
    supheli_dusuk = False

    # Aşırı düşük fiyat / olta ilan tespiti (bina yaşına duyarlı eşik)
    base_thr = float(cfg["butce"].get("supheli_dusuk_m2_orani", 0.65))
    eff_thr = base_thr if (age_yr is None or age_yr <= 15) else min(0.50, base_thr - 0.15)
    if m2_orani < eff_thr:
        supheli_dusuk = True
        uyarilar.append(
            f"Tapu/İskan Teyit Gerekli: {fiyat_m2:,} TL/m² bölge ortalamasının (~{ref_m2:,} TL/m²) çok altında (%{int(m2_orani*100)}). Olta ilan, düşük kredi limiti, iskan/tapu şerhi veya eksik fiyat riski kontrol edilmeli!"
        )

    if is_istanbul:
        hedef_max_fiyat = int(cfg["butce"].get("istanbul_hedef_max_fiyat_tl", 2250000))
        istanbul_pazarlik_payli = fiyat > hedef_max_fiyat
        pazarlik_payli = istanbul_pazarlik_payli
    else:
        hedef_max_fiyat = int(cfg["butce"].get("hedef_max_fiyat_tl", 2000000))
        istanbul_pazarlik_payli = False
        pazarlik_payli = fiyat > hedef_max_fiyat

    if fiyat <= int(cfg["butce"]["oncelikli_max_fiyat_tl"]):
        p_fiyat = 8.5 if not supheli_dusuk else 7.0
        artilar.append(f"Öncelikli bütçe bandında (≤ 1.500.000 TL: {fiyat:,} TL)")
    elif pazarlik_payli:
        pazarlik_pct = round(((fiyat - hedef_max_fiyat) / max(hedef_max_fiyat, 1)) * 100.0, 1)
        p_fiyat = 5.0 if m2_orani <= 0.85 else 4.0
        bant_etiket = "İstanbul pazarlık paylı bant (2.25M–2.5M TL)" if is_istanbul else "Pazarlık paylı bant (2M–2.25M TL)"
        eksiler.append(
            f"{bant_etiket}: {hedef_max_fiyat:,} TL hedefi için ~%{pazarlik_pct} pazarlık gerekli"
        )
    elif m2_orani <= 0.80:
        p_fiyat = 8.5 if not supheli_dusuk else 7.0
        artilar.append(f"Bölge m² ortalamasına göre iskontolu ({fiyat_m2:,} TL/m² vs ~{ref_m2:,} TL/m²)")
    elif m2_orani <= 0.95:
        p_fiyat = 7.0
    else:
        p_fiyat = 5.5

    if len(item.get("portallar", [])) >= 2:
        p_fiyat = min(10.0, p_fiyat + 1.0)
        artilar.append(f"Çoklu portalda doğrulandı ({', '.join(p.title() for p in item['portallar'])})")

    skor_fiyat = round(min(w_fiyat, p_fiyat * (w_fiyat / 10.0)), 1)

    # --- 6) BİNA YAŞI & YAKINLIK BONUS / CEZALARI ---
    bc_cfg = cfg.get("puanlama_bonus_ceza", {})
    genc_max_yas = int(bc_cfg.get("genc_bina_max_yas", 15))
    genc_bonus = float(bc_cfg.get("genc_bina_bonus_puan", 8.0))
    eski_min_yas = int(bc_cfg.get("eski_bina_min_yas", 31))
    eski_ceza = float(bc_cfg.get("eski_bina_ceza_puan", -10.0))
    yakinlik_bonus_val = float(bc_cfg.get("yakinlik_bonus_puan", 5.0))

    bina_yasi_duzeltme = 0.0
    if age_yr is not None and age_yr <= genc_max_yas:
        bina_yasi_duzeltme = genc_bonus
        artilar.insert(
            0,
            f"Genç bina bonusu (+{genc_bonus:g} puan · 0–{genc_max_yas} yaş: yüksek kredi, C+ enerji sınıfı ve düşük masraf)",
        )
    elif age_yr is not None and age_yr >= eski_min_yas:
        bina_yasi_duzeltme = eski_ceza
        eksiler.insert(
            0,
            f"31+ yaş eski bina cezası ({eski_ceza:g} puan · deprem, ekspertiz ve tadilat riski)",
        )

    yakinlik_iller = {ascii_key(c) for c in bc_cfg.get("yakinlik_bonus_iller", ["İzmir"])}
    yakinlik_ilceler = {
        (ascii_key(x.get("il")), ascii_key(x.get("ilce")))
        for x in bc_cfg.get(
            "yakinlik_bonus_ilceler",
            [
                {"il": "Manisa", "ilce": "Salihli"},
                {"il": "Manisa", "ilce": "Turgutlu"},
                {"il": "Manisa", "ilce": "Yunusemre"},
                {"il": "Manisa", "ilce": "Şehzadeler"},
            ],
        )
    }
    yakinlik_bonusu = 0.0
    if il_k in yakinlik_iller or (il_k, ilce_k) in yakinlik_ilceler or (il_k == "manisa" and ilce_k == "merkez"):
        yakinlik_bonusu = yakinlik_bonus_val
        artilar.append(f"İzmir / Salihli–Turgutlu–Manisa Merkez yakınlık bonusu (+{yakinlik_bonus_val:g} puan)")

    # --- 7) V2: BÖLGE DEĞER ARTIŞ POTANSİYELİ (SERMAYE KAZANCI KATMANI) ---
    kat_map_raw = cfg.get("bolge_buyume_katalizorleri", {})
    kat_lookup = {
        (ascii_key(k.split("/", 1)[0]), ascii_key(k.split("/", 1)[1])): v
        for k, v in kat_map_raw.items()
        if "/" in k
    }
    kat_info = kat_lookup.get(
        (il_k, ilce_k),
        {
            "varsayilan_1y_prim_yuzde": 25.0,
            "potansiyel_seviye": "Dengeli",
            "katalizor": "Bölgesel konut piyasası standart büyüme eğilimi",
        },
    )
    canli_1y_prim = item.get("endeksa_1y_prim_yuzde")
    if canli_1y_prim is not None:
        yillik_prim_yuzde = round(float(canli_1y_prim), 1)
        prim_kaynagi = "Endeksa Canlı"
    else:
        yillik_prim_yuzde = round(float(kat_info.get("varsayilan_1y_prim_yuzde", 25.0)), 1)
        prim_kaynagi = "İlçe Katalizör Tahmini"

    potansiyel_rozeti = str(kat_info.get("potansiyel_seviye", "Dengeli"))
    if canli_1y_prim is not None:
        if yillik_prim_yuzde >= 32.0:
            potansiyel_rozeti = "Yüksek Potansiyel"
        elif yillik_prim_yuzde <= 15.0 and potansiyel_rozeti != "Yüksek Potansiyel":
            potansiyel_rozeti = "Sınırlı"

    mahalle_m2_ort_tl = item.get("mahalle_m2_ort_tl") or item.get("ilce_m2_ort_tl") or ref_m2
    if item.get("bolge_iskonto_yuzde") is not None:
        bolge_iskonto_yuzde = round(float(item["bolge_iskonto_yuzde"]), 1)
        iskonto_kaynagi = "Endeksa Canlı"
    else:
        bolge_iskonto_yuzde = round((1.0 - (fiyat_m2 / max(float(mahalle_m2_ort_tl), 1.0))) * 100.0, 1)
        iskonto_kaynagi = "İlçe m² Referansı"

    toplam_yatirim_gucu_pct = round(yillik_brut_getiri_pct + yillik_prim_yuzde, 1)
    bolge_potansiyel = {
        "yillik_prim_yuzde": yillik_prim_yuzde,
        "prim_kaynagi": prim_kaynagi,
        "potansiyel_rozeti": potansiyel_rozeti,
        "katalizor": str(kat_info.get("katalizor", "")),
        "mahalle_m2_ort_tl": int(mahalle_m2_ort_tl),
        "bolge_iskonto_yuzde": bolge_iskonto_yuzde,
        "iskonto_kaynagi": iskonto_kaynagi,
        "toplam_yatirim_gucu_pct": toplam_yatirim_gucu_pct,
    }

    # --- 8) V2: DEPREM & YAPISAL RİSK MATRİSİ (AFAD PGA × BİNA YAŞI) ---
    dep_cfg = cfg.get("deprem_risk_ayarlari", {})
    pga_lookup = {
        (ascii_key(k.split("/", 1)[0]), ascii_key(k.split("/", 1)[1])): float(v)
        for k, v in dep_cfg.get("ilce_pga_tablosu", {}).items()
        if "/" in k
    }
    canli_pga = item.get("deprem_pga")
    if canli_pga is not None:
        pga_g = round(float(canli_pga), 3)
        pga_kaynagi = "Emlakjet AFAD/PGA"
    else:
        pga_g = round(pga_lookup.get((il_k, ilce_k), 0.450), 3)
        pga_kaynagi = "AFAD İlçe Ortalaması"

    dusuk_max_yas = int(dep_cfg.get("dusuk_risk_max_yas", 10))
    orta_max_yas = int(dep_cfg.get("orta_risk_max_yas", 25))
    yuksek_min_yas = int(dep_cfg.get("yuksek_risk_min_yas", 26))
    yuksek_min_pga = float(dep_cfg.get("yuksek_risk_min_pga", 0.40))
    yuksek_ceza_cfg = float(dep_cfg.get("yuksek_risk_ceza_puan", -6.0))

    deprem_risk_cezasi = 0.0
    if age_yr is not None and age_yr <= dusuk_max_yas:
        dep_seviye, dep_etiket, dep_renk = "dusuk", "Düşük Risk", "green"
        dep_not = f"0–{dusuk_max_yas} yaş yeni yönetmelik binası (PGA {pga_g:.3f}g)"
    elif age_yr is not None and age_yr >= yuksek_min_yas and pga_g >= yuksek_min_pga:
        dep_seviye, dep_etiket, dep_renk = "yuksek", "Yüksek Risk", "red"
        deprem_risk_cezasi = yuksek_ceza_cfg
        dep_not = f"1999 öncesi ({age_yr}+ yaş) ve yüksek yer ivmesi (PGA {pga_g:.3f}g ≥ {yuksek_min_pga:.2f}g)"
        uyarilar.insert(
            0,
            f"Yüksek Deprem / Yapısal Risk: {dep_not}. Kentsel dönüşüm, karot/zemin raporu ve DASK/ekspertiz riski mutlaka incelenmeli ({deprem_risk_cezasi:g} puan).",
        )
    elif age_yr is not None and age_yr <= orta_max_yas:
        dep_seviye, dep_etiket, dep_renk = "orta", "Orta Risk", "amber"
        dep_not = f"11–{orta_max_yas} yaş (2000–2015 arası, PGA {pga_g:.3f}g)"
    else:
        dep_seviye, dep_etiket, dep_renk = "orta", "Orta Risk", "amber"
        dep_not = f"Bina yaşı teyit edilmeli (PGA {pga_g:.3f}g)"

    deprem_riski = {
        "seviye": dep_seviye,
        "etiket": dep_etiket,
        "renk": dep_renk,
        "pga_g": pga_g,
        "pga_kaynagi": pga_kaynagi,
        "aciklama": dep_not,
        "ceza_puan": deprem_risk_cezasi,
    }

    # --- 9) KİRACILI İLAN UYARISI VE PUAN KIRIMI ---
    kullanim_k = ascii_key(item.get("kullanim_durumu"))
    kiracili = ("kiraci" in kullanim_k) or any(
        k in desc_k for k in ("kiracili", "kiraci oturuyor", "icinde kiraci")
    )
    tahliye_guvencesi = any(
        k in desc_k for k in ("tahliye taahhutnamesi", "tahliye taahhutname", "bos teslim", "cikacak")
    )
    kiracili_cezasi = -5.0 if (kiracili and not tahliye_guvencesi) else 0.0
    if kiracili:
        if kiracili_cezasi < 0:
            eksiler.append(
                "Kiracılı daire (-5 puan): Açıklamada tahliye taahhütnamesi / boş teslim ibaresi yok; mevcut kira ve tahliye şartları sorulmalı."
            )
        else:
            artilar.append("Kiracılı daire — açıklamada tahliye taahhütnamesi / boş teslim güvencesi belirtilmiş")

    ham_toplam = (
        skor_kira
        + skor_konum
        + skor_tapu
        + skor_fizik
        + skor_fiyat
        + bina_yasi_duzeltme
        + yakinlik_bonusu
        + deprem_risk_cezasi
        + kiracili_cezasi
    )
    toplam_puan = round(max(0.0, min(100.0, ham_toplam)), 1)

    return {
        **item,
        "bolge_oncelik": prio,
        "kat_sinifi": kat_cls,
        "kat_etiketi": kat_etiket,
        "bina_yasi_sayisal": age_yr,
        "fiyat_m2_brut": fiyat_m2,
        "bolge_ref_m2": ref_m2,
        "supheli_dusuk_fiyat": supheli_dusuk,
        "pazarlik_payli": pazarlik_payli,
        "istanbul_pazarlik_payli": istanbul_pazarlik_payli,
        "kiracili": kiracili,
        "tahliye_guvencesi": tahliye_guvencesi,
        "emsal_kira": rent_info,
        "gercekci_aylik_kira_tl": gercekci_kira_tl,
        "satici_kira_iddiasi_tl": satici_kira_iddiasi,
        "amortisman_yil": amortisman_yil,
        "yillik_brut_getiri_pct": yillik_brut_getiri_pct,
        "bolge_potansiyel": bolge_potansiyel,
        "deprem_riski": deprem_riski,
        "kredi_ozeti": {
            "ltv_band": f"%{int(ltv_min*100)}–%{int(ltv_max*100)}",
            "azami_kredi_min_tl": azami_kredi_min,
            "azami_kredi_max_tl": azami_kredi_max,
            "gereken_pesinat_min_tl": pesinat_min,
            "gereken_pesinat_max_tl": pesinat_max,
            "tahmini_aylik_taksit_tl": taksit_max_kredi,
            "kredi_aylik_faiz_orani": faiz_orani,
            "kredi_vade_ay": vade_ay,
            "kira_karsilama_orani_pct": kira_karsilama_orani_pct,
            "aylik_net_cepten_cikis_tl": aylik_net_cepten_cikis_tl,
            "enerji_notu": enerji_notu,
        },
        "skor_detay": {
            "kira_amortisman": skor_kira,
            "konum_kiralama_hizi": skor_konum,
            "tapu_kredi_enerji": skor_tapu,
            "fiziksel_durum_kat": skor_fizik,
            "fiyat_piyasa_avantaji": skor_fiyat,
            "bina_yasi_duzeltme": bina_yasi_duzeltme,
            "yakinlik_bonusu": yakinlik_bonusu,
            "deprem_risk_cezasi": deprem_risk_cezasi,
            "kiracili_cezasi": kiracili_cezasi,
        },
        "toplam_puan": toplam_puan,
        "artilar": artilar,
        "eksiler": eksiler,
        "uyarilar": uyarilar,
    }


def _is_within_24h(ts_iso: Optional[str], now_dt: datetime) -> bool:
    if not ts_iso:
        return False
    try:
        dt = datetime.fromisoformat(ts_iso)
        return (now_dt - dt) <= timedelta(hours=24)
    except Exception:
        return False


def update_history(
    scored_listings: List[Dict[str, Any]],
    eliminated_listings: List[Dict[str, Any]],
    now_dt: datetime,
    now_iso: str,
) -> Tuple[Dict[str, Any], int, int]:
    if GECMIS_PATH.exists():
        with open(GECMIS_PATH, "r", encoding="utf-8") as f:
            hist = json.load(f)
    else:
        hist = {"taramalar": [], "ilan_fiyat_gecmisi": {}, "portal_ilan_indeksi": {}, "gonderilen_alarmlar": []}

    fiyat_gecmisi = hist.setdefault("ilan_fiyat_gecmisi", {})
    portal_indeks = hist.setdefault("portal_ilan_indeksi", {})
    hist.setdefault("gonderilen_alarmlar", [])

    yeni_sayisi = 0
    fiyat_dusen_sayisi = 0

    for item in scored_listings:
        key = item["tekil_anahtar"]
        fiyat = int(item["fiyat_tl"])
        if key not in fiyat_gecmisi:
            item["durum_degisimi"] = "YENI"
            item["fiyat_degisimi_tl"] = 0
            item["fiyat_degisimi_yuzde"] = 0.0
            item["onceki_fiyat_tl"] = None
            item["ilk_gorulme"] = now_iso
            item["son_fiyat_dususu_tarihi"] = None
            item["son_24_saatte_yeni"] = True
            item["son_24_saatte_fiyat_dustu"] = False
            fiyat_gecmisi[key] = {
                "baslik": item["baslik"],
                "ilce": f"{item['il']}/{item['ilce']}",
                "ilk_gorulme": now_iso,
                "son_gorulme": now_iso,
                "son_fiyat_dususu_tarihi": None,
                "son_fiyat_dususu_tl": 0,
                "son_fiyat_dususu_yuzde": 0.0,
                "onceki_fiyat_tl": None,
                "gecmis": [{"tarih": now_iso, "fiyat_tl": fiyat}],
            }
            yeni_sayisi += 1
        else:
            rec = fiyat_gecmisi[key]
            son_fiyat = int(rec["gecmis"][-1]["fiyat_tl"])
            diff = fiyat - son_fiyat
            item["ilk_gorulme"] = rec.get("ilk_gorulme", now_iso)
            item["fiyat_degisimi_tl"] = diff
            if diff < 0:
                pct = round((abs(diff) / max(son_fiyat, 1)) * 100.0, 1)
                item["durum_degisimi"] = "FIYAT_DUSTU"
                item["fiyat_degisimi_yuzde"] = pct
                item["onceki_fiyat_tl"] = son_fiyat
                item["son_fiyat_dususu_tarihi"] = now_iso
                rec["son_fiyat_dususu_tarihi"] = now_iso
                rec["son_fiyat_dususu_tl"] = diff
                rec["son_fiyat_dususu_yuzde"] = pct
                rec["onceki_fiyat_tl"] = son_fiyat
                fiyat_dusen_sayisi += 1
            elif diff > 0:
                item["durum_degisimi"] = "FIYAT_ARTTI"
                item["fiyat_degisimi_yuzde"] = round((diff / max(son_fiyat, 1)) * 100.0, 1)
                item["onceki_fiyat_tl"] = son_fiyat
                item["son_fiyat_dususu_tarihi"] = rec.get("son_fiyat_dususu_tarihi")
            else:
                item["durum_degisimi"] = "MEVCUT"
                item["fiyat_degisimi_tl"] = int(rec.get("son_fiyat_dususu_tl") or 0) if _is_within_24h(rec.get("son_fiyat_dususu_tarihi"), now_dt) else 0
                item["fiyat_degisimi_yuzde"] = float(rec.get("son_fiyat_dususu_yuzde") or 0.0) if _is_within_24h(rec.get("son_fiyat_dususu_tarihi"), now_dt) else 0.0
                item["onceki_fiyat_tl"] = rec.get("onceki_fiyat_tl") if _is_within_24h(rec.get("son_fiyat_dususu_tarihi"), now_dt) else None
                item["son_fiyat_dususu_tarihi"] = rec.get("son_fiyat_dususu_tarihi")

            item["son_24_saatte_yeni"] = _is_within_24h(item["ilk_gorulme"], now_dt)
            item["son_24_saatte_fiyat_dustu"] = _is_within_24h(item.get("son_fiyat_dususu_tarihi"), now_dt)
            rec["son_gorulme"] = now_iso
            if diff != 0:
                rec["gecmis"].append({"tarih": now_iso, "fiyat_tl": fiyat})

        # Hızlı saatlik delta kontrolü için portal:ilan_id indeksi (uygun ilanlar + alternatif portallar)
        p_main = str(item.get("portal") or "").lower()
        id_main = str(item.get("ilan_id") or "")
        if p_main and id_main:
            portal_indeks[f"{p_main}:{id_main}"] = {
                "fiyat_tl": fiyat,
                "son_gorulme": now_iso,
                "durum": "uygun",
                "tekil_anahtar": key,
            }
        for alt in item.get("alternatif_linkler", []):
            ap = str(alt.get("portal") or "").lower()
            aid = str(alt.get("ilan_id") or "")
            if ap and aid:
                portal_indeks[f"{ap}:{aid}"] = {
                    "fiyat_tl": int(alt.get("fiyat_tl") or fiyat),
                    "son_gorulme": now_iso,
                    "durum": "uygun",
                    "tekil_anahtar": key,
                }

    # Elenen ilanları da portal_ilan_indeksi'ne yaz ki saatlik delta taramasında aynı yem/riskli ilanın detayına tekrar girilmesin
    for e in eliminated_listings:
        efiyat = int(e.get("fiyat_tl") or 0)
        ep = str(e.get("portal") or "").lower()
        eid = str(e.get("ilan_id") or "")
        if ep and eid:
            portal_indeks[f"{ep}:{eid}"] = {
                "fiyat_tl": efiyat,
                "son_gorulme": now_iso,
                "durum": "elendi",
                "tekil_anahtar": e.get("tekil_anahtar", ""),
            }
        for alt in e.get("alternatif_linkler", []):
            ap = str(alt.get("portal") or "").lower()
            aid = str(alt.get("ilan_id") or "")
            if ap and aid:
                portal_indeks[f"{ap}:{aid}"] = {
                    "fiyat_tl": int(alt.get("fiyat_tl") or efiyat),
                    "son_gorulme": now_iso,
                    "durum": "elendi",
                    "tekil_anahtar": e.get("tekil_anahtar", ""),
                }

    hist["son_kontrol_zamani"] = now_iso
    if yeni_sayisi > 0 or fiyat_dusen_sayisi > 0 or not hist.get("son_degisiklik_zamani"):
        hist["son_degisiklik_zamani"] = now_iso

    hist.setdefault("taramalar", []).append(
        {
            "tarih": now_iso,
            "uygun_ilan_sayisi": len(scored_listings),
            "yeni_ilan_sayisi": yeni_sayisi,
            "fiyat_dusen_sayisi": fiyat_dusen_sayisi,
            "puan_75_ustu_sayisi": sum(1 for x in scored_listings if x["toplam_puan"] >= 75),
        }
    )
    # Son 300 taramayı sakla
    hist["taramalar"] = hist["taramalar"][-300:]

    with open(GECMIS_PATH, "w", encoding="utf-8") as f:
        json.dump(hist, f, ensure_ascii=False, indent=2)
    return hist, yeni_sayisi, fiyat_dusen_sayisi


def update_scan_log(
    now_iso: str,
    delta_mode: bool,
    portal_statuses: Dict[str, str],
    liste_taranan: int,
    detay_acilan: int,
    yeni_sayisi: int,
    fiyat_dusen_sayisi: int,
    alarm_sayisi: int,
    not_metni: str = "",
) -> Dict[str, Any]:
    if TARAMA_LOG_PATH.exists():
        with open(TARAMA_LOG_PATH, "r", encoding="utf-8") as f:
            log_data = json.load(f)
    else:
        log_data = {
            "son_kontrol_zamani": now_iso,
            "son_portal_durumlari": {
                "sahibinden": {"durum": "ok", "tarih": now_iso},
                "emlakjet": {"durum": "ok", "tarih": now_iso},
                "hepsiemlak": {"durum": "ok", "tarih": now_iso},
            },
            "loglar": [],
        }

    son_durumlar = log_data.setdefault("son_portal_durumlari", {})
    son_durumlar.pop("zingat", None)
    for p, st in portal_statuses.items():
        son_durumlar[p.lower()] = {"durum": st, "tarih": now_iso}

    log_data["son_kontrol_zamani"] = now_iso
    log_data.setdefault("loglar", []).append(
        {
            "tarih": now_iso,
            "mod": "30dk_delta" if delta_mode else "tam_tarama",
            "portal_durumlari": portal_statuses or {k: v["durum"] for k, v in son_durumlar.items()},
            "taranan_liste_sayisi": liste_taranan,
            "detay_acilan_sayisi": detay_acilan,
            "yeni_ilan": yeni_sayisi,
            "fiyat_dusen": fiyat_dusen_sayisi,
            "alarm_sayisi": alarm_sayisi,
            "not": not_metni,
        }
    )
    log_data["loglar"] = log_data["loglar"][-200:]

    with open(TARAMA_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log_data, f, ensure_ascii=False, indent=2)
    return log_data


def trigger_windows_notification(title: str, body: str) -> bool:
    """Windows masaüstü bildirimi (Toast + NotifyIcon BalloonTip yedekli) tetikler."""
    if sys.platform != "win32":
        return False
    safe_title = title.replace("'", "''").replace("\n", " ")[:120]
    safe_body = body.replace("'", "''").replace("\n", " ")[:220]
    ps_script = f"""
try {{
  [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
  [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
  $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
  $xml.LoadXml('<toast><visual><binding template="ToastText02"><text id="1">' + [System.Security.SecurityElement]::Escape('{safe_title}') + '</text><text id="2">' + [System.Security.SecurityElement]::Escape('{safe_body}') + '</text></binding></visual></toast>')
  $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
  $notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Emlak Firsat Avcisi')
  $notifier.Show($toast)
}} catch {{
  try {{
    Add-Type -AssemblyName System.Windows.Forms
    $n = New-Object System.Windows.Forms.NotifyIcon
    $n.Icon = [System.Drawing.SystemIcons]::Information
    $n.BalloonTipTitle = '{safe_title}'
    $n.BalloonTipText = '{safe_body}'
    $n.Visible = $true
    $n.ShowBalloonTip(6000)
    Start-Sleep -Milliseconds 1200
    $n.Dispose()
  }} catch {{}}
}}
"""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
            timeout=10,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False


def process_instant_alerts(
    scored: List[Dict[str, Any]],
    hist: Dict[str, Any],
    cfg: Dict[str, Any],
    now_str: str,
    allow_toast: bool = True,
) -> List[Dict[str, Any]]:
    min_puan = float(cfg.get("otomasyon", {}).get("min_bildirim_puani", 75))
    sent_keys = set(hist.get("gonderilen_alarmlar", []))
    triggered: List[Dict[str, Any]] = []

    for x in scored:
        if x["toplam_puan"] < min_puan:
            continue
        durum = x.get("durum_degisimi", "MEVCUT")
        if durum not in {"YENI", "FIYAT_DUSTU"}:
            continue
        alarm_key = f"{x['tekil_anahtar']}|{durum}|{x['fiyat_tl']}"
        if alarm_key in sent_keys:
            continue
        triggered.append(x)
        sent_keys.add(alarm_key)

    if not ALARMLAR_PATH.exists():
        with open(ALARMLAR_PATH, "w", encoding="utf-8") as f:
            f.write("# Anlık Fırsat Alarmları (75+ Puan · Yeni veya Fiyatı Düşen)\n\n")
            f.write("> Saatlik delta taramasında yakalanan **75+ puanlı temiz** yeni ilanlar ve fiyat düşüşleri kronolojik olarak buraya eklenir.\n\n")

    if triggered:
        lines: List[str] = ["", f"## [{now_str}] — {len(triggered)} Yeni Alarm Yakalandı", ""]
        for x in triggered:
            if x.get("durum_degisimi") == "FIYAT_DUSTU":
                etiket = f"FİYAT DÜŞTÜ (-%{x.get('fiyat_degisimi_yuzde', 0)} | {x.get('fiyat_degisimi_tl', 0):,} TL)"
            else:
                etiket = "YENİ İLAN"
            lines.append(
                f"- **[{etiket}] {x['il']}/{x['ilce']} ({x['mahalle']})** — **{x['fiyat_tl']:,} TL** | **Puan: {x['toplam_puan']}/100** | {x['oda_sayisi']}, {x.get('net_m2', '-')} m² net, {x['tapu_durumu']} | Emsal Kira: ~{x['gercekci_aylik_kira_tl']:,} TL ({x['amortisman_yil']} yıl) | [İlana Git]({x['url']})"
            )
        lines.append("")
        with open(ALARMLAR_PATH, "a", encoding="utf-8") as f:
            f.write("\n".join(lines))

        hist["gonderilen_alarmlar"] = sorted(sent_keys)[-500:]
        with open(GECMIS_PATH, "w", encoding="utf-8") as f:
            json.dump(hist, f, ensure_ascii=False, indent=2)

        telegram_sent = False
        try:
            import telegram_bildir

            tg_res = telegram_bildir.send_opportunity_alerts(triggered)
            if tg_res.get("configured"):
                telegram_sent = tg_res.get("sent", 0) > 0
                print(
                    f"TELEGRAM_BILDIRIM | gonderilen={tg_res.get('sent', 0)} | hatali={tg_res.get('failed', 0)}"
                )
        except Exception as exc:
            print(f"TELEGRAM_UYARI | Modül hatası (sessizce atlandı): {exc}")

        if (not telegram_sent) and allow_toast and cfg.get("otomasyon", {}).get("windows_bildirim_aktif", True):
            top = triggered[0]
            etiket_kisa = f"FİYAT DÜŞTÜ (-%{top.get('fiyat_degisimi_yuzde', 0)})" if top.get("durum_degisimi") == "FIYAT_DUSTU" else "YENİ 75+ FIRSAT"
            title = f"Emlak Avcısı: {etiket_kisa} ({len(triggered)} ilan)"
            body = f"{top['il']}/{top['ilce']} {top['mahalle']} - {top['fiyat_tl']:,} TL | {top['toplam_puan']} puan | Kira ~{top['gercekci_aylik_kira_tl']:,} TL"
            trigger_windows_notification(title, body)

    return triggered


def write_eliminated_csv(eliminated: List[Dict[str, Any]]) -> None:
    fields = [
        "portal",
        "ilan_id",
        "baslik",
        "il",
        "ilce",
        "mahalle",
        "fiyat_tl",
        "oda_sayisi",
        "net_m2",
        "kat",
        "tapu_durumu",
        "kredi_uygun",
        "eleme_nedeni",
        "url",
    ]
    with open(ELENENLER_PATH, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for x in eliminated:
            w.writerow(
                {
                    "portal": "+".join(x.get("portallar", [x.get("portal", "")])),
                    "ilan_id": x.get("ilan_id", ""),
                    "baslik": x.get("baslik", ""),
                    "il": x.get("il", ""),
                    "ilce": x.get("ilce", ""),
                    "mahalle": x.get("mahalle", ""),
                    "fiyat_tl": x.get("fiyat_tl", ""),
                    "oda_sayisi": x.get("oda_sayisi", ""),
                    "net_m2": x.get("net_m2", ""),
                    "kat": x.get("bulundugu_kat", ""),
                    "tapu_durumu": x.get("tapu_durumu", ""),
                    "kredi_uygun": x.get("krediye_uygun", ""),
                    "eleme_nedeni": " | ".join(x.get("eleme_nedenleri", [])),
                    "url": x.get("url", ""),
                }
            )


def write_opportunities_csv(scored: List[Dict[str, Any]]) -> None:
    fields = [
        "sira",
        "toplam_puan",
        "durum",
        "il",
        "ilce",
        "mahalle",
        "fiyat_tl",
        "fiyat_m2_brut",
        "oda_sayisi",
        "net_m2",
        "kat",
        "bina_yasi",
        "isitma",
        "tapu_durumu",
        "esyali",
        "emsal_kira_medyan_tl",
        "gercekci_kira_tl",
        "amortisman_yil",
        "bolge_1y_prim_pct",
        "bolge_potansiyel",
        "toplam_yatirim_gucu_pct",
        "deprem_riski",
        "deprem_pga_g",
        "kredi_bandi",
        "azami_kredi_max_tl",
        "min_pesinat_tl",
        "aylik_taksit_tl",
        "kira_karsilama_pct",
        "aylik_net_cepten_cikis_tl",
        "supheli_fiyat_uyarisi",
        "portallar",
        "baslik",
        "url",
    ]
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for idx, x in enumerate(scored, 1):
            w.writerow(
                {
                    "sira": idx,
                    "toplam_puan": x["toplam_puan"],
                    "durum": x.get("durum_degisimi", "YENI"),
                    "il": x["il"],
                    "ilce": x["ilce"],
                    "mahalle": x["mahalle"],
                    "fiyat_tl": x["fiyat_tl"],
                    "fiyat_m2_brut": x["fiyat_m2_brut"],
                    "oda_sayisi": x["oda_sayisi"],
                    "net_m2": x.get("net_m2", ""),
                    "kat": x["kat_etiketi"],
                    "bina_yasi": x.get("bina_yasi", ""),
                    "isitma": x.get("isitma", ""),
                    "tapu_durumu": x.get("tapu_durumu", ""),
                    "esyali": x.get("esyali", ""),
                    "emsal_kira_medyan_tl": x["emsal_kira"]["medyan_kira_tl"],
                    "gercekci_kira_tl": x["gercekci_aylik_kira_tl"],
                    "amortisman_yil": x["amortisman_yil"],
                    "bolge_1y_prim_pct": x["bolge_potansiyel"]["yillik_prim_yuzde"],
                    "bolge_potansiyel": x["bolge_potansiyel"]["potansiyel_rozeti"],
                    "toplam_yatirim_gucu_pct": x["bolge_potansiyel"]["toplam_yatirim_gucu_pct"],
                    "deprem_riski": x["deprem_riski"]["etiket"],
                    "deprem_pga_g": x["deprem_riski"]["pga_g"],
                    "kredi_bandi": x["kredi_ozeti"]["ltv_band"],
                    "azami_kredi_max_tl": x["kredi_ozeti"]["azami_kredi_max_tl"],
                    "min_pesinat_tl": x["kredi_ozeti"]["gereken_pesinat_min_tl"],
                    "aylik_taksit_tl": x["kredi_ozeti"]["tahmini_aylik_taksit_tl"],
                    "kira_karsilama_pct": x["kredi_ozeti"]["kira_karsilama_orani_pct"],
                    "aylik_net_cepten_cikis_tl": x["kredi_ozeti"]["aylik_net_cepten_cikis_tl"],
                    "supheli_fiyat_uyarisi": "EVET - Tapu/İskan Teyit Gerekli" if x["supheli_dusuk_fiyat"] else "Hayır",
                    "portallar": ", ".join(x.get("portallar", [])),
                    "baslik": x["baslik"],
                    "url": x["url"],
                }
            )


def generate_5_questions(item: Dict[str, Any]) -> List[str]:
    tapu_q = (
        f"1. **Tapu Niteliği (Mesken mi?):** İlanda `{item.get('tapu_durumu')}` yazıyor; tapuda bağımsız bölüm niteliği kesin olarak **'Mesken'** mi, yoksa depo/ofis/dükkan/bodrum ibaresi var mı?"
    )
    iskan_extra = (
        " Fiyat bölge m² ortalamasının oldukça altında olduğu için yapı kullanma izin belgesini (iskan) ve güncel tapu fotokopisini paylaşabilir misiniz?"
        if item["supheli_dusuk_fiyat"]
        else " Binanın yapı kullanma izin belgesi (iskan) ve enerji kimlik belgesi (EKB) sınıfı nedir?"
    )
    iskan_q = f"2. **İskan ve Enerji Sınıfı (BDDK Kredi Avantajı):**{iskan_extra}"
    kredi_q = (
        f"3. **Gerçek Kredi / Ekspertiz Limiti:** İlan bedeli {item['fiyat_tl']:,} TL; bu dairede tam satış bedeli üzerinden mi gösterim yapılıyor ve banka ekspertizinde öngörülen {item['kredi_ozeti']['ltv_band']} kredi ({item['kredi_ozeti']['azami_kredi_min_tl']:,}–{item['kredi_ozeti']['azami_kredi_max_tl']:,} TL) sorunsuz çıkar mı?"
    )
    takyidat_q = (
        "4. **İmar Barışı / Takyidat / Haciz Kontrolü:** Taşınmazda imar barışı/yapı kayıt belgesi, belediye yıkım/ceza kaydı, ipotek, haciz, intifa veya tapu şerhi var mı? Web-Tapu güncel takyidat belgesi görebilir miyiz?"
    )
    if item.get("kiracili") or "kiraci" in ascii_key(item.get("kullanim_durumu")):
        kiraci_q = (
            "5. **Mevcut Kiracı, Sözleşme ve Tahliye Taahhütnamesi:** Mevcut kiracının kontrat başlangıç tarihi, net ödediği aylık kira bedeli, düzenli ödeme geçmişi ve noter/ıslak imzalı geçerli **tahliye taahhütnamesi** var mı?"
        )
    else:
        kiraci_q = (
            "5. **Teslim Durumu ve Gerçek Kira Piyasası:** Daire boş görünüyor; abonelikler (doğalgaz/elektrik/su) aktif mi, aidat/bina borcu var mı ve aynı binadaki güncel kira kontratları kaç TL bandında?"
        )
    return [tapu_q, iskan_q, kredi_q, takyidat_q, kiraci_q]


def write_daily_summary_md(
    scored: List[Dict[str, Any]],
    eliminated: List[Dict[str, Any]],
    raw_count: int,
    dedup_count: int,
    cfg: Dict[str, Any],
    now_str: str,
) -> None:
    top10 = scored[:10]
    yeni_list = [x for x in scored if x.get("durum_degisimi") == "YENI"]
    dusen_list = [x for x in scored if x.get("durum_degisimi") == "FIYAT_DUSTU"]
    p75_list = [x for x in scored if x["toplam_puan"] >= cfg["otomasyon"]["min_bildirim_puani"]]
    guvenli_piyasa = [x for x in scored if not x["supheli_dusuk_fiyat"]]

    lines: List[str] = []
    lines.append("# İzmir, Ege & İstanbul Yatırımlık Konut Günlük Fırsat Özeti")
    lines.append("")
    lines.append(f"- **Tarama Tarihi:** {now_str}")
    lines.append(f"- **Bütçe Limiti (`config.json`):** Ege ≤ **{cfg['butce']['max_fiyat_tl']:,} TL** | İstanbul ≤ **{cfg['butce'].get('istanbul_max_fiyat_tl', 2500000):,} TL** (Öncelikli eşik: ≤ {cfg['butce']['oncelikli_max_fiyat_tl']:,} TL)")
    lines.append(f"- **Canlı Veri Özeti:** 3 portal taraması → **{raw_count} canlı detay sayfası** → **{dedup_count} tekilleştirilmiş ilan** → **{len(scored)} kriter içi fırsat** | **{len(eliminated)} elenen riskli/uygunsuz ilan**")
    lines.append(f"- **Öne Çıkanlar:** **{len(p75_list)} adet 75+ puanlı** ilan | **{len(yeni_list)} yeni düşen** | **{len(dusen_list)} fiyatı kırılan**")
    lines.append("")
    lines.append("## Portal Durumu ve Veri Doğrulama Notları")
    lines.append("- **Sahibinden (`sahibinden.com`):** Yerel hibrit tarayıcı + resmi e-posta bildirim köprüsü (son 3 gün, tekilleştirmeli) ile takip edilir.")
    lines.append("- **Emlakjet (`emlakjet.com`):** 7/24 bulut Playwright motoru ile İzmir, Manisa, yakın Aydın ve İstanbul (15 ilçe, Esenyurt hariç) En Yeni sıralamada ilk 3 sayfa delta taraması yapılır.")
    lines.append("- **Hepsiemlak (`hepsiemlak.com`):** Bulut Playwright taraması + resmi e-posta bildirim köprüsü ile takip edilir.")
    lines.append("- **Tekilleştirme (Cross-Portal):** Aynı dairenin birden fazla portalda yayınlandığı kayıtlar otomatik olarak eşleştirilip tekilleştirilir.")
    lines.append("")

    if dusen_list:
        lines.append("## Fiyatı Kırılan İlanlar")
        for x in dusen_list:
            lines.append(f"- **{x['il']}/{x['ilce']} {x['mahalle']}** — {x['fiyat_tl']:,} TL ({x['fiyat_degisimi_tl']:,} TL düşüş) | Puan: **{x['toplam_puan']}** | [İlan Linki]({x['url']})")
        lines.append("")

    lines.append("## En Yüksek Puanlı İlk 10 Fırsat Karşılaştırma Tablosu")
    lines.append("")
    lines.append("> **Anti-Yem ve Kalite Koruması:** Açıklamasında somut daire bilgisi yerine şablon pazarlama ifadeleri (*finans ekibimiz, firmamıza özel kredi, kira garantili, detaylı bilgi için arayın* vb.) içeren, genç binada piyasa ortalamasının %40+ altında çelişkili/boş açıklama sunan veya aynı emlak ofisinin piyasa ortalamasının %40+ altında 3+ ilan girdiği olta/vitrin kayıtları otomatik olarak elenerek `data/elenenler.csv` dosyasına taşınmıştır.")
    lines.append("")
    lines.append("| # | Puan | Bölge | Fiyat (TL) | Oda / Net m² | Kat / Yaş | Tapu | Emsal Kira (Medyan) | Amort. | Azami Kredi / Min. Peşinat | Uyarı / Portal |")
    lines.append("|---:|---:|---|---:|---|---|---|---:|---:|---|---|")

    for idx, x in enumerate(top10, 1):
        uyari_badge = "⚠️ Tapu/İskan Teyit" if x["supheli_dusuk_fiyat"] else "✅ Piyasa Uyumlu"
        portals = "+".join(p.title() for p in x["portallar"])
        lines.append(
            f"| {idx} | **{x['toplam_puan']}** | {x['il']}/{x['ilce']} ({x['mahalle']}) | **{x['fiyat_tl']:,}** | {x['oda_sayisi']} / {x.get('net_m2', '-')} m² | {x['kat_etiketi']} / {x.get('bina_yasi', '-')} | {x['tapu_durumu']} | **{x['gercekci_aylik_kira_tl']:,} TL** *(Medyan {x['emsal_kira']['medyan_kira_tl']:,})* | {x['amortisman_yil']} yıl | {x['kredi_ozeti']['ltv_band']} ({x['kredi_ozeti']['azami_kredi_max_tl']:,} / {x['kredi_ozeti']['gereken_pesinat_min_tl']:,} TL) | {uyari_badge} · [{portals}]({x['url']}) |"
        )
    lines.append("")

    if guvenli_piyasa:
        lines.append("### Piyasa-Gerçekçi (Şüpheli Düşük Fiyat Uyarısız) Öne Çıkan İlk 5 Fırsat")
        lines.append("")
        for i, x in enumerate(guvenli_piyasa[:5], 1):
            lines.append(
                f"{i}. **{x['il']} / {x['ilce']} – {x['mahalle']}** ({x['oda_sayisi']}, {x.get('net_m2')} m² net, {x['fiyat_tl']:,} TL) — **Puan: {x['toplam_puan']}** | Emsal Kira: ~{x['gercekci_aylik_kira_tl']:,} TL/ay ({x['amortisman_yil']} yıl) | Tapu: {x['tapu_durumu']} | [İlana Git]({x['url']})"
            )
        lines.append("")

    lines.append("## İlk 10 Fırsat İçin Satıcıya / Emlakçıya Sorulacak 5 Kritik Doğrulama Sorusu")
    lines.append("")
    for idx, x in enumerate(top10, 1):
        lines.append(f"### {idx}. {x['il']} / {x['ilce']} ({x['mahalle']}) — {x['fiyat_tl']:,} TL | Puan: {x['toplam_puan']}/100")
        lines.append(f"- **İlan Başlığı:** {x['baslik']}")
        lines.append(f"- **Ana Link:** {x['url']}")
        if x.get("alternatif_linkler"):
            alts = ", ".join(f"{a['portal'].title()} ({a['fiyat_tl']:,} TL): {a['url']}" for a in x["alternatif_linkler"])
            lines.append(f"- **Alternatif Portal Linkleri:** {alts}")
        lines.append(f"- **Emsal Kira Çapraz Doğrulama:** Gerçekçi tahmin **{x['gercekci_aylik_kira_tl']:,} TL/ay** ({x['emsal_kira']['kaynak'].title()} — {x['emsal_kira']['eslesme_mahalle']}, {x['emsal_kira']['ornek_sayisi']} canlı kiralık ilan: min {x['emsal_kira']['min_kira_tl']:,} / medyan {x['emsal_kira']['medyan_kira_tl']:,} / max {x['emsal_kira']['max_kira_tl']:,} TL)")
        lines.append(f"- **Kredi & Nakit Akışı Özeti:** {x['kredi_ozeti']['enerji_notu']} → Azami Kredi: **{x['kredi_ozeti']['azami_kredi_min_tl']:,}–{x['kredi_ozeti']['azami_kredi_max_tl']:,} TL** | Min. Peşinat: **{x['kredi_ozeti']['gereken_pesinat_min_tl']:,} TL** | Taksit ({x['kredi_ozeti']['kredi_vade_ay']} ay): ~{x['kredi_ozeti']['tahmini_aylik_taksit_tl']:,} TL/ay | **Aylık Net Cepten Çıkış:** {x['kredi_ozeti']['aylik_net_cepten_cikis_tl']:,} TL (Kira Karşılama: %{x['kredi_ozeti']['kira_karsilama_orani_pct']})")
        lines.append(f"- **Bölge Primi & Deprem Riski:** 1Y Prim **+%{x['bolge_potansiyel']['yillik_prim_yuzde']}** ({x['bolge_potansiyel']['potansiyel_rozeti']}, Toplam Yatırım Gücü: %{x['bolge_potansiyel']['toplam_yatirim_gucu_pct']}) · Deprem/Yaş: **{x['deprem_riski']['etiket']}** (PGA {x['deprem_riski']['pga_g']}g)")
        if x["uyarilar"]:
            lines.append("- **Risk Uyarıları:** " + " ; ".join(x["uyarilar"]))
        lines.append("")
        for q in generate_5_questions(x):
            lines.append(f"  {q}")
        lines.append("")

    lines.append("## Otomatik Elenen Riskli / Kriter Dışı İlanlar Özeti (`data/elenenler.csv`)")
    lines.append("")
    lines.append("| Portal | Bölge | Fiyat (TL) | Oda / Net m² | Tapu / Kat | Eleme Nedeni |")
    lines.append("|---|---|---:|---|---|---|")
    for e in eliminated:
        p_str = "+".join(p.title() for p in e.get("portallar", [e.get("portal", "")]))
        lines.append(
            f"| {p_str} | {e.get('il')}/{e.get('ilce')} ({e.get('mahalle')}) | {int(e.get('fiyat_tl') or 0):,} | {e.get('oda_sayisi')} / {e.get('net_m2', '-')} m² | {e.get('tapu_durumu')} / {e.get('bulundugu_kat')} | {' ; '.join(e.get('eleme_nedenleri', []))} |"
        )
    lines.append("")

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_dashboard_html(
    scored: List[Dict[str, Any]],
    eliminated: List[Dict[str, Any]],
    raw_count: int,
    dedup_count: int,
    cfg: Dict[str, Any],
    now_str: str,
    last_change_str: str,
    portal_statuses: Dict[str, Any],
    last_scan_summary: Optional[Dict[str, Any]] = None,
) -> None:
    slim_eliminated = [
        {
            "portal": e.get("portal", ""),
            "portallar": e.get("portallar", [e.get("portal", "")]),
            "ilan_id": e.get("ilan_id", ""),
            "il": e.get("il", ""),
            "ilce": e.get("ilce", ""),
            "mahalle": e.get("mahalle", ""),
            "fiyat_tl": e.get("fiyat_tl", 0),
            "oda_sayisi": e.get("oda_sayisi", ""),
            "net_m2": e.get("net_m2"),
            "tapu_durumu": e.get("tapu_durumu", ""),
            "bulundugu_kat": e.get("bulundugu_kat", ""),
            "eleme_nedenleri": e.get("eleme_nedenleri", []),
            "url": e.get("url", ""),
        }
        for e in eliminated
    ]
    ui_max_budget = max(
        int(cfg["butce"]["max_fiyat_tl"]),
        int(cfg["butce"].get("istanbul_max_fiyat_tl", 2500000)),
    )
    data_blob = json.dumps(
        {
            "generated_at": now_str,
            "son_kontrol_zamani": now_str,
            "son_degisiklik_zamani": last_change_str,
            "portal_durumlari": portal_statuses,
            "son_tarama_ozeti": last_scan_summary or {},
            "config_max_budget": cfg["butce"]["max_fiyat_tl"],
            "config_istanbul_max_budget": cfg["butce"].get("istanbul_max_fiyat_tl", 2500000),
            "config_ui_max_budget": ui_max_budget,
            "config_target_budget": cfg["butce"].get("hedef_max_fiyat_tl", 2000000),
            "config_istanbul_target_budget": cfg["butce"].get("istanbul_hedef_max_fiyat_tl", 2250000),
            "config_priority_budget": cfg["butce"]["oncelikli_max_fiyat_tl"],
            "raw_count": raw_count,
            "dedup_count": dedup_count,
            "listings": scored,
            "eliminated": slim_eliminated,
        },
        ensure_ascii=False,
    )
    # Güvenli script gömme
    data_blob = data_blob.replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
  <meta http-equiv="Pragma" content="no-cache" />
  <meta http-equiv="Expires" content="0" />
  <title>İzmir, Ege &amp; İstanbul Yatırımlık Konut Fırsat Panosu</title>
  <style>
    :root {{
      --bg: #0b1120;
      --surface: #111827;
      --card: #162033;
      --card-border: #25334d;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --green: #22c55e;
      --amber: #f59e0b;
      --red: #ef4444;
      --purple: #a855f7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top right, #172554 0%, var(--bg) 52%);
      color: var(--text);
      line-height: 1.5;
    }}
    .container {{ max-width: 1400px; margin: 0 auto; padding: 24px 20px 60px; }}
    header {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
      gap: 16px; border-bottom: 1px solid var(--card-border); padding-bottom: 18px; margin-bottom: 22px;
    }}
    h1 {{ margin: 0; font-size: 1.7rem; letter-spacing: -0.02em; }}
    .subtitle {{ color: var(--muted); font-size: 0.92rem; margin-top: 4px; }}
    .portal-pills {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .pill {{
      font-size: 0.78rem; padding: 4px 10px; border-radius: 999px;
      background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(56, 189, 248, 0.3); color: #bae6fd;
    }}
    .pill.warn {{ background: rgba(245, 158, 11, 0.14); border-color: rgba(245, 158, 11, 0.35); color: #fde68a; }}
    .pill.ok {{ background: rgba(34, 197, 94, 0.14); border-color: rgba(34, 197, 94, 0.38); color: #86efac; }}

    .recent-strip {{
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.14), rgba(34, 197, 94, 0.12));
      border: 1px solid rgba(168, 85, 247, 0.42);
      border-radius: 16px;
      padding: 14px 18px;
      margin-bottom: 20px;
    }}
    .recent-head {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
      margin-bottom: 10px;
    }}
    .recent-head h2 {{ margin: 0; font-size: 1.02rem; color: #f8fafc; }}
    .recent-meta {{ font-size: 0.8rem; color: #cbd5e1; }}
    .recent-grid {{
      display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 10px;
    }}
    .recent-card {{
      background: rgba(15, 23, 42, 0.86); border: 1px solid #334155; border-radius: 11px;
      padding: 10px 12px; display: flex; flex-direction: column; gap: 5px; font-size: 0.82rem;
    }}
    .recent-card.drop {{ border-color: rgba(34, 197, 94, 0.65); }}
    .recent-card a {{ color: var(--accent); text-decoration: none; font-weight: 600; }}
    .badge.drop {{ background: rgba(239, 68, 68, 0.2); border-color: rgba(239, 68, 68, 0.6); color: #fecaca; }}
    .old-price {{ text-decoration: line-through; color: #94a3b8; font-size: 0.74rem; margin-right: 5px; font-weight: 400; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 22px;
    }}
    .kpi {{
      background: var(--surface); border: 1px solid var(--card-border); border-radius: 14px; padding: 14px 16px;
    }}
    .kpi .label {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi .val {{ font-size: 1.55rem; font-weight: 700; margin-top: 4px; }}
    .kpi .sub {{ font-size: 0.78rem; color: var(--muted); margin-top: 2px; }}

    .filters {{
      background: var(--surface); border: 1px solid var(--card-border); border-radius: 16px;
      padding: 16px; margin-bottom: 22px; display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; align-items: end;
    }}
    .field label {{ display: block; font-size: 0.76rem; color: var(--muted); margin-bottom: 5px; font-weight: 600; }}
    .field select, .field input[type="text"], .field input[type="number"] {{
      width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--card-border);
      background: #0f172a; color: var(--text); font-size: 0.88rem;
    }}
    .toggles {{ display: flex; flex-wrap: wrap; gap: 12px; grid-column: 1 / -1; padding-top: 4px; align-items: center; }}
    .toggle-lbl {{ display: inline-flex; align-items: center; gap: 6px; font-size: 0.85rem; color: #cbd5e1; cursor: pointer; }}
    .btn-reset {{
      margin-left: auto; background: #1e293b; color: var(--text); border: 1px solid var(--card-border);
      border-radius: 8px; padding: 7px 14px; cursor: pointer; font-size: 0.84rem;
    }}
    .btn-reset:hover {{ background: #334155; }}

    .results-bar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; color: var(--muted); font-size: 0.9rem; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(410px, 1fr)); gap: 18px; }}
    @media (max-width: 500px) {{ .cards {{ grid-template-columns: 1fr; }} }}

    .card {{
      background: var(--card); border: 1px solid var(--card-border); border-radius: 16px;
      padding: 18px; display: flex; flex-direction: column; gap: 12px; position: relative;
      transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--accent); }}
    .card.suspicious {{ border-color: rgba(245, 158, 11, 0.55); }}
    .card.high-quake {{ border-color: rgba(239, 68, 68, 0.65); }}

    .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }}
    .entry-ts {{
      display: inline-block; font-size: 0.7rem; color: #94a3b8; background: rgba(15, 23, 42, 0.75);
      border: 1px solid #26354d; border-radius: 6px; padding: 2px 7px; margin-bottom: 5px;
      font-weight: 600; letter-spacing: 0.01em;
    }}
    .loc {{ font-size: 0.8rem; color: var(--accent); font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }}
    .title {{ font-size: 1.02rem; font-weight: 700; margin: 3px 0 0; color: #fff; }}
    .score-box {{
      min-width: 68px; text-align: center; padding: 8px 10px; border-radius: 12px; font-weight: 800;
      font-size: 1.25rem; line-height: 1.1; flex-shrink: 0;
    }}
    .score-high {{ background: rgba(34, 197, 94, 0.16); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.4); }}
    .score-mid {{ background: rgba(56, 189, 248, 0.16); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); }}
    .score-low {{ background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.35); }}
    .score-box span {{ display: block; font-size: 0.65rem; font-weight: 600; opacity: 0.85; }}

    .badges {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .badge {{
      font-size: 0.74rem; padding: 3px 8px; border-radius: 6px; font-weight: 600;
      background: #0f172a; border: 1px solid #334155; color: #e2e8f0;
    }}
    .badge.new {{ background: rgba(168, 85, 247, 0.18); border-color: rgba(168, 85, 247, 0.45); color: #e9d5ff; }}
    .badge.prio {{ background: rgba(34, 197, 94, 0.15); border-color: rgba(34, 197, 94, 0.4); color: #86efac; }}
    .badge.warn {{ background: rgba(245, 158, 11, 0.18); border-color: rgba(245, 158, 11, 0.55); color: #fde68a; }}
    .badge.multi {{ background: rgba(56, 189, 248, 0.18); border-color: rgba(56, 189, 248, 0.5); color: #7dd3fc; }}
    .badge.risk-low {{ background: rgba(34, 197, 94, 0.16); border-color: rgba(34, 197, 94, 0.45); color: #86efac; }}
    .badge.risk-mid {{ background: rgba(245, 158, 11, 0.16); border-color: rgba(245, 158, 11, 0.45); color: #fde68a; }}
    .badge.risk-high {{ background: rgba(239, 68, 68, 0.22); border-color: rgba(239, 68, 68, 0.68); color: #fecaca; }}
    .badge.pot-high {{ background: rgba(16, 185, 129, 0.18); border-color: rgba(16, 185, 129, 0.5); color: #6ee7b7; }}
    .badge.pot-mid {{ background: rgba(56, 189, 248, 0.14); border-color: rgba(56, 189, 248, 0.4); color: #bae6fd; }}
    .badge.pot-low {{ background: rgba(148, 163, 184, 0.14); border-color: rgba(148, 163, 184, 0.35); color: #cbd5e1; }}
    .badge.pazarlik {{ background: rgba(251, 146, 60, 0.18); border-color: rgba(251, 146, 60, 0.55); color: #fed7aa; }}

    .v2-strip {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
      background: rgba(15, 23, 42, 0.65); border: 1px solid #26354d; border-radius: 10px; padding: 9px 11px;
      font-size: 0.78rem;
    }}
    .v2-cell .v2-lbl {{ font-size: 0.68rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
    .v2-cell .v2-val {{ font-weight: 700; margin-top: 2px; font-size: 0.85rem; }}
    .v2-cell .v2-sub {{ font-size: 0.7rem; color: #94a3b8; margin-top: 2px; }}
    .cashflow-row {{
      margin-top: 7px; padding-top: 7px; border-top: 1px dashed #334155;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px;
      font-size: 0.8rem;
    }}
    .cf-out {{ font-weight: 800; color: #fbbf24; }}
    .cf-out.good {{ color: #4ade80; }}
    .cf-cov {{ font-weight: 700; color: #7dd3fc; }}

    .metrics {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
      background: rgba(15, 23, 42, 0.75); border-radius: 10px; padding: 10px;
    }}
    .m-item .m-lbl {{ font-size: 0.7rem; color: var(--muted); }}
    .m-item .m-val {{ font-size: 0.98rem; font-weight: 700; margin-top: 2px; }}
    .m-item .m-sub {{ font-size: 0.7rem; color: var(--muted); }}

    .credit-box {{
      background: rgba(30, 41, 59, 0.6); border: 1px solid #2b3c58; border-radius: 10px; padding: 10px 12px;
      font-size: 0.81rem;
    }}
    .credit-box strong {{ color: #e2e8f0; }}

    .score-bars {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(60px, 1fr)); gap: 6px; font-size: 0.7rem; text-align: center; }}
    .sb {{ background: #0f172a; border-radius: 6px; padding: 5px 4px; border: 1px solid #223047; }}
    .sb .sb-v {{ font-weight: 700; color: var(--accent); font-size: 0.8rem; }}
    .sb .sb-l {{ color: var(--muted); font-size: 0.66rem; }}

    .lists {{ font-size: 0.8rem; display: flex; flex-direction: column; gap: 5px; }}
    .lists ul {{ margin: 0; padding-left: 16px; }}
    .lists li {{ margin-bottom: 2px; }}
    .pros li {{ color: #86efac; }}
    .cons li {{ color: #fca5a5; }}
    .warns {{
      background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.4);
      border-radius: 8px; padding: 8px 10px; font-size: 0.78rem; color: #fde68a;
    }}

    .card-footer {{
      margin-top: auto; padding-top: 10px; border-top: 1px solid var(--card-border);
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between;
    }}
    .btn-link {{
      display: inline-flex; align-items: center; gap: 5px; text-decoration: none;
      background: var(--accent); color: #082f49; font-weight: 700; font-size: 0.82rem;
      padding: 7px 12px; border-radius: 8px;
    }}
    .btn-link.alt {{ background: #1e293b; color: #bae6fd; border: 1px solid #334155; font-weight: 600; }}
    .btn-link:hover {{ opacity: 0.9; }}

    details.elim-section {{
      margin-top: 34px; background: var(--surface); border: 1px solid var(--card-border);
      border-radius: 14px; padding: 14px 18px;
    }}
    details.elim-section summary {{ cursor: pointer; font-weight: 700; font-size: 1rem; color: #fca5a5; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 14px; font-size: 0.82rem; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--card-border); }}
    th {{ color: var(--muted); font-weight: 600; }}
    td a {{ color: var(--accent); text-decoration: none; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>İzmir, Ege &amp; İstanbul Yatırımlık Konut Fırsat Panosu</h1>
        <div class="subtitle" id="metaSubtitle">Canlı portal taraması · Emsal kira çapraz doğrulamalı · BDDK 2. ev kredi analizi</div>
      </div>
      <div class="portal-pills" id="portalPills"></div>
    </header>

    <section class="recent-strip" id="recentStrip"></section>

    <section class="kpi-grid" id="kpiGrid"></section>

    <section class="filters">
      <div class="field">
        <label for="fIl">İl</label>
        <select id="fIl"><option value="">Tümü</option></select>
      </div>
      <div class="field">
        <label for="fIlce">İlçe</label>
        <select id="fIlce"><option value="">Tümü</option></select>
      </div>
      <div class="field">
        <label for="fOda">Oda Sayısı</label>
        <select id="fOda"><option value="">Tümü</option></select>
      </div>
      <div class="field">
        <label for="fMaxFiyat">Maksimum Fiyat (TL)</label>
        <input id="fMaxFiyat" type="number" step="50000" value="{ui_max_budget}" />
      </div>
      <div class="field">
        <label for="fMinPuan">Minimum Puan</label>
        <input id="fMinPuan" type="number" min="0" max="100" step="5" value="0" />
      </div>
      <div class="field">
        <label for="fSort">Sıralama</label>
        <select id="fSort">
          <option value="puan_desc">Yatırım Puanı (Yüksek → Düşük)</option>
          <option value="yeni_desc">En Son Eklenenler (Yeni → Eski)</option>
          <option value="cepten_asc">En Düşük Cepten Çıkış</option>
          <option value="fiyat_asc">Fiyat (Düşük → Yüksek)</option>
          <option value="amort_asc">Amortisman Süresi (En Kısa)</option>
          <option value="kira_desc">Emsal Kira (Yüksek → Düşük)</option>
        </select>
      </div>
      <div class="field">
        <label for="fSearch">Arama (Mahalle / Başlık)</label>
        <input id="fSearch" type="text" placeholder="Örn: Buca, Efeler, doğalgaz..." />
      </div>
      <div class="toggles">
        <label class="toggle-lbl"><input type="checkbox" id="tOnlyToday" /> Sadece Son Turda / Bugün Eklenenler</label>
        <label class="toggle-lbl"><input type="checkbox" id="tOnly24h" /> Sadece Son 24 Saat (Yeni / Fiyatı Düşen)</label>
        <label class="toggle-lbl"><input type="checkbox" id="tOnlyVacant" /> Sadece Boş (Kiracısız)</label>
        <label class="toggle-lbl"><input type="checkbox" id="tHideHighQuake" /> Yüksek Deprem Risklileri (1999 Öncesi) Gizle</label>
        <label class="toggle-lbl"><input type="checkbox" id="tPrioBudget" /> Sadece ≤ 1.500.000 TL</label>
        <label class="toggle-lbl"><input type="checkbox" id="tHideSuspicious" /> Şüpheli Düşük Fiyatlıları Gizle</label>
        <label class="toggle-lbl"><input type="checkbox" id="tOnlyKatMulkiyet" /> Sadece Kat Mülkiyeti</label>
        <label class="toggle-lbl"><input type="checkbox" id="tOnly75" /> Sadece 75+ Puan</label>
        <button class="btn-reset" id="btnReset">Filtreleri Sıfırla</button>
      </div>
    </section>

    <div class="results-bar">
      <div id="resultsCount">Yükleniyor...</div>
      <div>Not: Amortisman hesaplamalarında satıcı iddiası değil <strong>doğrulanmış bölge emsal kirası</strong> esas alınmıştır.</div>
    </div>

    <section class="cards" id="cardsContainer"></section>

    <details class="elim-section">
      <summary id="elimSummary">Otomatik Elenen Riskli / Kriter Dışı İlanlar (data/elenenler.csv)</summary>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>Portal</th>
              <th>Bölge</th>
              <th>Fiyat</th>
              <th>Oda / Net m²</th>
              <th>Tapu / Kat</th>
              <th>Eleme Nedeni</th>
              <th>Link</th>
            </tr>
          </thead>
          <tbody id="elimBody"></tbody>
        </table>
      </div>
    </details>
  </div>

  <script>
    const DATA = {data_blob};
    const fmtTL = (n) => new Intl.NumberFormat('tr-TR').format(Math.round(n || 0)) + ' TL';

    const TR_MONTHS = {{
      ocak: 0, subat: 1, şubat: 1, mart: 2, nisan: 3, mayis: 4, mayıs: 4, haziran: 5,
      temmuz: 6, agustos: 7, ağustos: 7, eylul: 8, eylül: 8, ekim: 9, kasim: 10, kasım: 10, aralik: 11, aralık: 11
    }};
    function parseListingEpoch(x) {{
      if (x.ilk_gorulme) {{
        const t = Date.parse(x.ilk_gorulme);
        if (!Number.isNaN(t)) return t;
      }}
      const raw = String(x.ilan_tarihi || '').trim();
      if (raw) {{
        const mSlash = raw.match(/(\\d{{1,2}})[./-](\\d{{1,2}})[./-](\\d{{4}})/);
        if (mSlash) return new Date(Number(mSlash[3]), Number(mSlash[2]) - 1, Number(mSlash[1])).getTime();
        const mTr = raw.toLocaleLowerCase('tr-TR').match(/(\\d{{1,2}})\\s+([a-zçğıöşü]+)\\s+(\\d{{4}})/);
        if (mTr && TR_MONTHS[mTr[2]] !== undefined) {{
          return new Date(Number(mTr[3]), TR_MONTHS[mTr[2]], Number(mTr[1])).getTime();
        }}
      }}
      return 0;
    }}
    function fmtEntryDate(x) {{
      if (x.ilk_gorulme) {{
        const m = String(x.ilk_gorulme).match(/^(\\d{{4}})-(\\d{{2}})-(\\d{{2}})T(\\d{{2}}):(\\d{{2}})/);
        if (m) return `${{m[3]}}.${{m[2]}}.${{m[1]}} ${{m[4]}}:${{m[5]}}`;
      }}
      return x.ilan_tarihi || '-';
    }}
    function getTodayIsoPrefix() {{
      const m = String(DATA.son_kontrol_zamani || '').match(/^(\\d{{2}})\\.(\\d{{2}})\\.(\\d{{4}})/);
      if (m) return `${{m[3]}}-${{m[2]}}-${{m[1]}}`;
      return new Date().toISOString().slice(0, 10);
    }}
    const TODAY_ISO_PREFIX = getTodayIsoPrefix();

    document.getElementById('metaSubtitle').textContent =
      `Son Kontrol: ${{DATA.son_kontrol_zamani}} · Son Veri Değişikliği: ${{DATA.son_degisiklik_zamani}} · Bütçe: Ege ≤ ${{fmtTL(DATA.config_max_budget)}} / İstanbul ≤ ${{fmtTL(DATA.config_istanbul_max_budget || 2500000)}}`;

    // Portal durum rozetleri
    const portalLabels = {{
      ok: ['Canlı OK', 'ok'],
      parse_error_0_cards: ['Seçici Hatası (0 Kart)', 'warn'],
      network_error: ['Ağ Hatası', 'warn'],
      cloud_skipped: ['Bulut Modu (Yerel/Mail)', 'warn'],
      cloudflare_skipped: ['Cloudflare (Turda Atlandı)', 'warn'],
      blocked_429: ['HTTP 429 (Turda Atlandı)', 'warn'],
      login_required: ['Giriş Gerekli (Atlandı)', 'warn']
    }};
    const pd = DATA.portal_durumlari || {{}};
    const portalOrder = [['sahibinden', 'Sahibinden'], ['emlakjet', 'Emlakjet'], ['hepsiemlak', 'Hepsiemlak']];
    const pillsHtml = portalOrder.map(([k, name]) => {{
      const info = pd[k] || {{ durum: 'ok' }};
      const [lbl, cls] = portalLabels[info.durum] || [info.durum || 'OK', 'warn'];
      return `<span class="pill ${{cls}}">${{name}}: ${{lbl}}</span>`;
    }});
    const scanSum = DATA.son_tarama_ozeti || {{}};
    if (scanSum.taranan_liste_sayisi != null || scanSum.not) {{
      const hasErr = String(scanSum.not || '').includes('parse_error') || Object.values(pd).some(v => v && v.durum === 'parse_error_0_cards');
      const sumTxt = `Son Tur: ${{scanSum.taranan_liste_sayisi || 0}} kart · ${{scanSum.detay_acilan_sayisi || 0}} detay · ${{scanSum.yeni_ilan || 0}} yeni`;
      pillsHtml.push(`<span class="pill ${{hasErr ? 'warn' : ''}}" title="${{String(scanSum.not || '').replace(/"/g, '&quot;')}}">${{sumTxt}}</span>`);
    }}
    document.getElementById('portalPills').innerHTML = pillsHtml.join('');

    const allListings = DATA.listings;
    const eliminated = DATA.eliminated;

    // Son 24 Saatte Yeni Eklenenler / Fiyatı Düşenler Şeridi
    const recentItems = allListings.filter(x => x.son_24_saatte_fiyat_dustu || x.son_24_saatte_yeni || x.durum_degisimi === 'YENI' || x.durum_degisimi === 'FIYAT_DUSTU');
    const recentDrops = recentItems.filter(x => x.son_24_saatte_fiyat_dustu || x.durum_degisimi === 'FIYAT_DUSTU');
    const recentNews = recentItems.filter(x => !(x.son_24_saatte_fiyat_dustu || x.durum_degisimi === 'FIYAT_DUSTU'));
    const recentStrip = document.getElementById('recentStrip');
    if (recentItems.length === 0) {{
      recentStrip.innerHTML = `<div class="recent-head" style="margin-bottom:0;">
        <h2>⚡ Son 24 Saatte Yeni Eklenenler / Fiyatı Düşenler</h2>
        <div class="recent-meta">Son 24 saatte yeni fırsat veya fiyat düşüşü yok · Son kontrol: <strong>${{DATA.son_kontrol_zamani}}</strong></div>
      </div>`;
    }} else {{
      const topRecent = [...recentDrops, ...recentNews].slice(0, 8);
      recentStrip.innerHTML = `
        <div class="recent-head">
          <h2>⚡ Son 24 Saatte Yeni Eklenenler (${{recentNews.length}}) &amp; Fiyatı Düşenler (${{recentDrops.length}})</h2>
          <div class="recent-meta">Son kontrol: <strong>${{DATA.son_kontrol_zamani}}</strong> · Toplam ${{recentItems.length}} hareket</div>
        </div>
        <div class="recent-grid">
          ${{topRecent.map(x => {{
            const isDrop = x.son_24_saatte_fiyat_dustu || x.durum_degisimi === 'FIYAT_DUSTU';
            const tag = isDrop
              ? `<span class="badge drop">FİYAT DÜŞTÜ (-%${{x.fiyat_degisimi_yuzde || 0}})</span>`
              : `<span class="badge new">YENİ</span>`;
            const oldP = (isDrop && x.onceki_fiyat_tl) ? `<span class="old-price">${{fmtTL(x.onceki_fiyat_tl)}}</span>` : '';
            return `<div class="recent-card ${{isDrop ? 'drop' : ''}}">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                ${{tag}}
                <strong style="color:#4ade80;">${{x.toplam_puan}} / 100</strong>
              </div>
              <div><strong>${{x.il}}/${{x.ilce}}</strong> · ${{x.mahalle}} (${{x.oda_sayisi}})</div>
              <div>${{oldP}}<strong>${{fmtTL(x.fiyat_tl)}}</strong> · Emsal Kira ~${{fmtTL(x.gercekci_aylik_kira_tl)}}</div>
              <a href="${{x.url}}" target="_blank" rel="noopener">İlana Git (${{x.portal}}) ↗</a>
            </div>`;
          }}).join('')}}
        </div>`;
    }}

    // KPI Cards
    const p75 = allListings.filter(x => x.toplam_puan >= 75).length;
    const under15 = allListings.filter(x => x.fiyat_tl <= DATA.config_priority_budget).length;
    const cleanMarket = allListings.filter(x => !x.supheli_dusuk_fiyat).length;
    const multiPortal = allListings.filter(x => (x.portallar || []).length >= 2).length;

    document.getElementById('kpiGrid').innerHTML = [
      ['Canlı Detay Taranan', DATA.raw_count, `${{DATA.dedup_count}} tekilleştirilmiş kayıt`],
      ['Kriter İçi Fırsat', allListings.length, `${{cleanMarket}} piyasa-uyumlu · ${{allListings.length - cleanMarket}} teyit uyarılı`],
      ['75+ Puanlı Fırsat', p75, 'Yüksek yatırım skoru'],
      ['≤ 1.5M TL Fırsat', under15, 'Öncelikli bütçe bandı'],
      ['Elenen Riskli İlan', eliminated.length, 'İmar barışı, hisse, arsa, depo, tadilat'],
      ['Çoklu Portal Eşleşme', multiPortal, 'Tekilleştirilen çapraz ilan']
    ].map(([l, v, s]) => `<div class="kpi"><div class="label">${{l}}</div><div class="val">${{v}}</div><div class="sub">${{s}}</div></div>`).join('');

    // Populate filters
    const fIl = document.getElementById('fIl');
    const fIlce = document.getElementById('fIlce');
    const fOda = document.getElementById('fOda');

    const cities = [...new Set(allListings.map(x => x.il))].sort();
    cities.forEach(c => fIl.innerHTML += `<option value="${{c}}">${{c}}</option>`);

    const rooms = [...new Set(allListings.map(x => x.oda_sayisi))].sort();
    rooms.forEach(r => fOda.innerHTML += `<option value="${{r}}">${{r}}</option>`);

    function updateDistrictDropdown() {{
      const selCity = fIl.value;
      const prev = fIlce.value;
      const dists = [...new Set(allListings.filter(x => !selCity || x.il === selCity).map(x => x.ilce))].sort();
      fIlce.innerHTML = '<option value="">Tümü</option>' + dists.map(d => `<option value="${{d}}">${{d}}</option>`).join('');
      if (dists.includes(prev)) fIlce.value = prev;
    }}
    updateDistrictDropdown();

    function render() {{
      const il = fIl.value;
      const ilce = fIlce.value;
      const oda = fOda.value;
      const maxFiyat = Number(document.getElementById('fMaxFiyat').value) || 99999999;
      const minPuan = Number(document.getElementById('fMinPuan').value) || 0;
      const sort = document.getElementById('fSort').value;
      const q = document.getElementById('fSearch').value.trim().toLocaleLowerCase('tr-TR');
      const onlyToday = document.getElementById('tOnlyToday').checked;
      const only24h = document.getElementById('tOnly24h').checked;
      const onlyVacant = document.getElementById('tOnlyVacant').checked;
      const hideHighQuake = document.getElementById('tHideHighQuake').checked;
      const onlyPrio = document.getElementById('tPrioBudget').checked;
      const hideSusp = document.getElementById('tHideSuspicious').checked;
      const onlyKM = document.getElementById('tOnlyKatMulkiyet').checked;
      const only75 = document.getElementById('tOnly75').checked;

      let rows = allListings.filter(x => {{
        if (il && x.il !== il) return false;
        if (ilce && x.ilce !== ilce) return false;
        if (oda && x.oda_sayisi !== oda) return false;
        if (x.fiyat_tl > maxFiyat) return false;
        if (x.toplam_puan < minPuan) return false;
        if (onlyToday) {{
          const isThisRun = x.durum_degisimi === 'YENI' || x.durum_degisimi === 'FIYAT_DUSTU';
          const isTodayEntry = String(x.ilk_gorulme || '').startsWith(TODAY_ISO_PREFIX) || String(x.son_fiyat_dususu_tarihi || '').startsWith(TODAY_ISO_PREFIX);
          if (!(isThisRun || isTodayEntry)) return false;
        }}
        if (only24h && !(x.son_24_saatte_yeni || x.son_24_saatte_fiyat_dustu || x.durum_degisimi === 'YENI' || x.durum_degisimi === 'FIYAT_DUSTU')) return false;
        if (onlyVacant && x.kiracili) return false;
        if (hideHighQuake && ((x.deprem_riski && x.deprem_riski.seviye === 'yuksek') || (x.bina_yasi_sayisal !== null && x.bina_yasi_sayisal >= 26))) return false;
        if (onlyPrio && x.fiyat_tl > DATA.config_priority_budget) return false;
        if (hideSusp && x.supheli_dusuk_fiyat) return false;
        if (onlyKM && !String(x.tapu_durumu || '').toLocaleLowerCase('tr-TR').includes('mülkiyet')) return false;
        if (only75 && x.toplam_puan < 75) return false;
        if (q) {{
          const hay = `${{x.il}} ${{x.ilce}} ${{x.mahalle}} ${{x.baslik}} ${{x.aciklama}}`.toLocaleLowerCase('tr-TR');
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});

      rows.sort((a, b) => {{
        if (sort === 'yeni_desc') {{
          const diff = parseListingEpoch(b) - parseListingEpoch(a);
          return diff !== 0 ? diff : (b.toplam_puan - a.toplam_puan);
        }}
        if (sort === 'cepten_asc') {{
          const ca = (a.kredi_ozeti && a.kredi_ozeti.aylik_net_cepten_cikis_tl != null) ? a.kredi_ozeti.aylik_net_cepten_cikis_tl : 9999999;
          const cb = (b.kredi_ozeti && b.kredi_ozeti.aylik_net_cepten_cikis_tl != null) ? b.kredi_ozeti.aylik_net_cepten_cikis_tl : 9999999;
          return ca - cb;
        }}
        if (sort === 'fiyat_asc') return a.fiyat_tl - b.fiyat_tl;
        if (sort === 'amort_asc') return a.amortisman_yil - b.amortisman_yil;
        if (sort === 'kira_desc') return b.gercekci_aylik_kira_tl - a.gercekci_aylik_kira_tl;
        return b.toplam_puan - a.toplam_puan;
      }});

      document.getElementById('resultsCount').textContent = `Gösterilen: ${{rows.length}} / ${{allListings.length}} uygun fırsat`;

      const container = document.getElementById('cardsContainer');
      if (!rows.length) {{
        container.innerHTML = '<div style="grid-column:1/-1;text-align:center;padding:40px;color:#94a3b8;">Seçili filtrelere uyan ilan bulunamadı.</div>';
        return;
      }}

      container.innerHTML = rows.map(x => {{
        const scClass = x.toplam_puan >= 75 ? 'score-high' : (x.toplam_puan >= 62 ? 'score-mid' : 'score-low');
        const sd = x.skor_detay;
        const kr = x.kredi_ozeti;
        const em = x.emsal_kira;
        const bp = x.bolge_potansiyel || {{}};
        const dr = x.deprem_riski || {{ seviye: 'orta', etiket: 'Orta Risk', pga_g: 0.45 }};
        const riskCls = dr.seviye === 'dusuk' ? 'risk-low' : (dr.seviye === 'yuksek' ? 'risk-high' : 'risk-mid');
        const riskDot = dr.seviye === 'dusuk' ? '🟢' : (dr.seviye === 'yuksek' ? '🔴' : '🟡');
        const potCls = bp.potansiyel_rozeti === 'Yüksek Potansiyel' ? 'pot-high' : (bp.potansiyel_rozeti === 'Sınırlı' ? 'pot-low' : 'pot-mid');
        const badges = [
          `<span class="badge">${{x.oda_sayisi}} · ${{x.net_m2 || '?'}} m² net</span>`,
          `<span class="badge">${{x.kat_etiketi}}</span>`,
          `<span class="badge">${{x.tapu_durumu}}</span>`,
          `<span class="badge">${{x.isitma}}</span>`,
          `<span class="badge">${{x.bina_yasi}} yaş</span>`,
          `<span class="badge ${{potCls}}">📈 1Y +%${{bp.yillik_prim_yuzde ?? '-'}} · ${{bp.potansiyel_rozeti || 'Dengeli'}}</span>`,
          `<span class="badge ${{riskCls}}">${{riskDot}} Deprem: ${{dr.etiket}} (${{dr.pga_g}}g)</span>`,
        ];
        if (x.fiyat_tl <= DATA.config_priority_budget) badges.unshift('<span class="badge prio">≤ 1.5M Öncelikli</span>');
        if (x.istanbul_pazarlik_payli) badges.unshift('<span class="badge pazarlik">🤝 İstanbul Pazarlık Paylı</span>');
        else if (x.pazarlik_payli || (x.il !== 'İstanbul' && x.fiyat_tl > (DATA.config_target_budget || 2000000))) badges.unshift('<span class="badge pazarlik">🤝 Pazarlık Paylı (≤ 2M Hedef)</span>');
        if (x.kiracili) badges.push('<span class="badge pazarlik">🔑 Kiracılı (Mevcut Kirayı &amp; Tahliyeyi Sor)</span>');
        if ((sd.bina_yasi_duzeltme || 0) > 0) badges.push(`<span class="badge prio">+${{sd.bina_yasi_duzeltme}} Genç Bina</span>`);
        if ((sd.bina_yasi_duzeltme || 0) < 0) badges.push(`<span class="badge drop">${{sd.bina_yasi_duzeltme}} Eski Bina (31+)</span>`);
        if ((sd.deprem_risk_cezasi || 0) < 0) badges.push(`<span class="badge risk-high">${{sd.deprem_risk_cezasi}} Deprem/1999 Öncesi</span>`);
        if ((sd.yakinlik_bonusu || 0) > 0) badges.push(`<span class="badge multi">+${{sd.yakinlik_bonusu}} Yakın Aks</span>`);
        if (x.supheli_dusuk_fiyat) badges.unshift('<span class="badge warn">⚠️ Tapu/İskan Teyit Gerekli</span>');
        if ((x.portallar || []).length >= 2) badges.push(`<span class="badge multi">Çoklu Portal: ${{x.portallar.join(' + ')}}</span>`);
        const isDrop = x.son_24_saatte_fiyat_dustu || x.durum_degisimi === 'FIYAT_DUSTU';
        const isNew = x.son_24_saatte_yeni || x.durum_degisimi === 'YENI';
        if (isDrop) badges.unshift(`<span class="badge drop">FİYAT DÜŞTÜ (-%${{x.fiyat_degisimi_yuzde || 0}})</span>`);
        else if (isNew) badges.unshift('<span class="badge new">YENİ</span>');

        const netCikis = kr.aylik_net_cepten_cikis_tl != null ? kr.aylik_net_cepten_cikis_tl : (kr.tahmini_aylik_taksit_tl - x.gercekci_aylik_kira_tl);
        const kiraKars = kr.kira_karsilama_orani_pct != null ? kr.kira_karsilama_orani_pct : Math.round((x.gercekci_aylik_kira_tl / Math.max(kr.tahmini_aylik_taksit_tl, 1)) * 1000) / 10;
        const cfLabel = netCikis <= 0 ? `+${{fmtTL(Math.abs(netCikis))}}/ay (Artı Nakit)` : `${{fmtTL(netCikis)}}/ay`;
        const iskontoText = (bp.bolge_iskonto_yuzde != null && bp.bolge_iskonto_yuzde > 0)
          ? `Bölge ort. %${{bp.bolge_iskonto_yuzde}} uygun`
          : (bp.bolge_iskonto_yuzde != null && bp.bolge_iskonto_yuzde < 0 ? `Bölge ort. %${{Math.abs(bp.bolge_iskonto_yuzde)}} üzeri` : 'Piyasa bandında');

        const warnHtml = (x.uyarilar && x.uyarilar.length)
          ? `<div class="warns"><strong>⚠️ Kritik Uyarılar:</strong><br/>${{x.uyarilar.join('<br/>')}}</div>`
          : '';

        const prosHtml = (x.artilar && x.artilar.length)
          ? `<div class="lists pros"><ul>${{x.artilar.slice(0, 4).map(a => `<li>+ ${{a}}</li>`).join('')}}</ul></div>` : '';
        const consHtml = (x.eksiler && x.eksiler.length)
          ? `<div class="lists cons"><ul>${{x.eksiler.slice(0, 3).map(e => `<li>− ${{e}}</li>`).join('')}}</ul></div>` : '';

        const altLinks = (x.alternatif_linkler || []).map(a =>
          `<a class="btn-link alt" href="${{a.url}}" target="_blank" rel="noopener">${{a.portal}} (${{fmtTL(a.fiyat_tl)}}) ↗</a>`
        ).join('');

        return `
          <article class="card ${{x.supheli_dusuk_fiyat ? 'suspicious' : ''}} ${{dr.seviye === 'yuksek' ? 'high-quake' : ''}}">
            <div class="card-top">
              <div>
                <div class="entry-ts">🕒 Sisteme Giriş: ${{fmtEntryDate(x)}}</div>
                <div class="loc">${{x.il}} / ${{x.ilce}} · ${{x.mahalle}} (Öncelik ${{x.bolge_oncelik}})</div>
                <div class="title">${{x.baslik}}</div>
              </div>
              <div class="score-box ${{scClass}}">${{x.toplam_puan}}<span>/ 100 PUAN</span></div>
            </div>

            <div class="badges">${{badges.join('')}}</div>

            <div class="metrics">
              <div class="m-item">
                <div class="m-lbl">Satış Fiyatı</div>
                <div class="m-val">${{(isDrop && x.onceki_fiyat_tl) ? `<span class="old-price">${{fmtTL(x.onceki_fiyat_tl)}}</span>` : ''}}${{fmtTL(x.fiyat_tl)}}</div>
                <div class="m-sub">${{new Intl.NumberFormat('tr-TR').format(x.fiyat_m2_brut)}} TL/m² · ${{iskontoText}}</div>
              </div>
              <div class="m-item">
                <div class="m-lbl">Bölge Emsal Kirası</div>
                <div class="m-val" style="color:#4ade80;">${{fmtTL(x.gercekci_aylik_kira_tl)}}</div>
                <div class="m-sub">Medyan ${{fmtTL(em.medyan_kira_tl)}} (${{em.ornek_sayisi}} ilan, ${{em.kaynak}}${{em.mahalle_duzeltmeli ? ' · (mahalle düzeltmeli)' : ''}})</div>
              </div>
              <div class="m-item">
                <div class="m-lbl">Amortisman / Getiri</div>
                <div class="m-val">${{x.amortisman_yil}} yıl</div>
                <div class="m-sub">Brüt %${{x.yillik_brut_getiri_pct}} / yıl</div>
              </div>
            </div>

            <div class="v2-strip">
              <div class="v2-cell">
                <div class="v2-lbl">Bölge 1Y Primi &amp; Yatırım Gücü</div>
                <div class="v2-val" style="color:#6ee7b7;">+%${{bp.yillik_prim_yuzde ?? '-'}} · Toplam Güç %${{bp.toplam_yatirim_gucu_pct ?? '-'}}</div>
                <div class="v2-sub">${{bp.prim_kaynagi || ''}} · ${{bp.katalizor || ''}}</div>
              </div>
              <div class="v2-cell">
                <div class="v2-lbl">Deprem &amp; Yapısal Risk (AFAD PGA)</div>
                <div class="v2-val" style="color:${{dr.seviye === 'dusuk' ? '#4ade80' : (dr.seviye === 'yuksek' ? '#f87171' : '#fbbf24')}};">${{riskDot}} ${{dr.etiket}} · ${{dr.pga_g}}g</div>
                <div class="v2-sub">${{dr.aciklama || ''}}</div>
              </div>
            </div>

            <div class="credit-box">
              <strong>Kredi Özeti (${{kr.ltv_band}} · ${{kr.kredi_vade_ay || 120}} ay):</strong> Azami ${{fmtTL(kr.azami_kredi_min_tl)}} – ${{fmtTL(kr.azami_kredi_max_tl)}}<br/>
              <strong>Gereken Peşinat:</strong> ${{fmtTL(kr.gereken_pesinat_min_tl)}} – ${{fmtTL(kr.gereken_pesinat_max_tl)}} · <span style="color:#94a3b8;">Taksit: ~${{fmtTL(kr.tahmini_aylik_taksit_tl)}}/ay</span><br/>
              <span style="color:#7dd3fc;font-size:0.74rem;">${{kr.enerji_notu}}</span>
              <div class="cashflow-row">
                <span>💸 <strong>Aylık Net Cepten Çıkış:</strong> <span class="cf-out ${{netCikis <= 15000 ? 'good' : ''}}">${{cfLabel}}</span></span>
                <span>📊 <strong>Kira Karşılama:</strong> <span class="cf-cov">%${{kiraKars}}</span></span>
              </div>
            </div>

            <div class="score-bars">
              <div class="sb"><div class="sb-v">${{sd.kira_amortisman}}/30</div><div class="sb-l">Kira/Amort.</div></div>
              <div class="sb"><div class="sb-v">${{sd.konum_kiralama_hizi}}/25</div><div class="sb-l">Konum</div></div>
              <div class="sb"><div class="sb-v">${{sd.tapu_kredi_enerji}}/20</div><div class="sb-l">Tapu/Kredi</div></div>
              <div class="sb"><div class="sb-v">${{sd.fiziksel_durum_kat}}/15</div><div class="sb-l">Fizik/Kat</div></div>
              <div class="sb"><div class="sb-v">${{sd.fiyat_piyasa_avantaji}}/10</div><div class="sb-l">Fiyat</div></div>
              <div class="sb"><div class="sb-v" style="color:${{(sd.bina_yasi_duzeltme||0)>0?'#4ade80':((sd.bina_yasi_duzeltme||0)<0?'#fca5a5':'#94a3b8')}}">${{(sd.bina_yasi_duzeltme||0)>0?'+':''}}${{sd.bina_yasi_duzeltme||0}}</div><div class="sb-l">Yaş Etki</div></div>
              <div class="sb"><div class="sb-v" style="color:${{(sd.yakinlik_bonusu||0)>0?'#7dd3fc':'#94a3b8'}}">${{(sd.yakinlik_bonusu||0)>0?'+':''}}${{sd.yakinlik_bonusu||0}}</div><div class="sb-l">Yakınlık</div></div>
              <div class="sb"><div class="sb-v" style="color:${{(sd.deprem_risk_cezasi||0)<0?'#f87171':'#4ade80'}}">${{sd.deprem_risk_cezasi||0}}</div><div class="sb-l">Deprem</div></div>
              ${{(sd.kiracili_cezasi||0)<0 ? `<div class="sb"><div class="sb-v" style="color:#fbbf24">${{sd.kiracili_cezasi}}</div><div class="sb-l">Kiracı</div></div>` : ''}}
            </div>

            ${{warnHtml}}
            ${{prosHtml}}
            ${{consHtml}}

            <div class="card-footer">
              <a class="btn-link" href="${{x.url}}" target="_blank" rel="noopener">Ana İlan (${{x.portal}}) ↗</a>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">${{altLinks}}</div>
            </div>
          </article>
        `;
      }}).join('');
    }}

    // Eliminated table
    document.getElementById('elimSummary').textContent =
      `Otomatik Elenen Riskli / Kriter Dışı İlanlar (${{eliminated.length}} adet — data/elenenler.csv)`;
    document.getElementById('elimBody').innerHTML = eliminated.map(e => `
      <tr>
        <td>${{(e.portallar || [e.portal]).join(' + ')}}</td>
        <td>${{e.il}}/${{e.ilce}} (${{e.mahalle}})</td>
        <td>${{fmtTL(e.fiyat_tl)}}</td>
        <td>${{e.oda_sayisi}} / ${{e.net_m2 || '-'}} m²</td>
        <td>${{e.tapu_durumu}} / ${{e.bulundugu_kat}}</td>
        <td style="color:#fca5a5;">${{(e.eleme_nedenleri || []).join(' · ')}}</td>
        <td><a href="${{e.url}}" target="_blank" rel="noopener">İlan ↗</a></td>
      </tr>
    `).join('');

    fIl.addEventListener('change', () => {{ updateDistrictDropdown(); render(); }});
    ['fIlce','fOda','fMaxFiyat','fMinPuan','fSort','fSearch','tOnlyToday','tOnly24h','tOnlyVacant','tHideHighQuake','tPrioBudget','tHideSuspicious','tOnlyKatMulkiyet','tOnly75']
      .forEach(id => document.getElementById(id).addEventListener('input', render));
    document.getElementById('btnReset').addEventListener('click', () => {{
      fIl.value = ''; updateDistrictDropdown(); fIlce.value = ''; fOda.value = '';
      document.getElementById('fMaxFiyat').value = DATA.config_ui_max_budget || DATA.config_max_budget;
      document.getElementById('fMinPuan').value = 0;
      document.getElementById('fSort').value = 'puan_desc';
      document.getElementById('fSearch').value = '';
      ['tOnlyToday','tOnly24h','tOnlyVacant','tHideHighQuake','tPrioBudget','tHideSuspicious','tOnlyKatMulkiyet','tOnly75'].forEach(id => document.getElementById(id).checked = false);
      render();
    }});

    render();
  </script>
</body>
</html>
"""
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html_doc)

    # GitHub Pages canlı yayını için docs/index.html kopyasını otomatik güncelle
    try:
        DOCS_DIR.mkdir(parents=True, exist_ok=True)
        with open(DOCS_INDEX_PATH, "w", encoding="utf-8") as f:
            f.write(html_doc)
        nojekyll = DOCS_DIR / ".nojekyll"
        if not nojekyll.exists():
            nojekyll.write_text("", encoding="utf-8")
    except Exception:
        pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="İzmir & Ege Yatırımlık Konut Fırsat Avcısı (Tam ve Saatlik Delta Modu)")
    parser.add_argument("--delta", action="store_true", help="Saatlik hızlı delta modu (değişiklik yoksa sessiz güncelleme)")
    parser.add_argument(
        "--log-portal",
        action="append",
        default=[],
        help="Portal tarama durumu kaydı (örn. sahibinden=ok, emlakjet=ok, hepsiemlak=blocked_429)",
    )
    parser.add_argument("--liste-taranan", type=int, default=0, help="Liste ekranında kontrol edilen ilan sayısı")
    parser.add_argument("--detay-acilan", type=int, default=0, help="Yeni/fiyatı düşen detay açılan ilan sayısı")
    parser.add_argument("--not", dest="not_metni", type=str, default="", help="tarama_log.json için ek not")
    parser.add_argument("--no-toast", action="store_true", help="Windows masaüstü bildirimini bastır")
    parser.add_argument("--test-toast", action="store_true", help="Windows masaüstü bildirimini test et ve çık")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test_toast:
        ok = trigger_windows_notification(
            "Emlak Fırsat Avcısı — Test Bildirimi",
            "Saatlik delta alarm sistemi aktif (08:00-23:00).",
        )
        print(f"TOAST_TEST | sonuc={'OK' if ok else 'HATA'}")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = load_config()
    raw_listings, rents = load_raw_data()
    allowed_districts, city_priority = build_allowed_districts(cfg)

    deduped = deduplicate_listings(raw_listings)
    office_bait_counts = compute_office_bait_counts(deduped, cfg)

    survivors: List[Dict[str, Any]] = []
    eliminated: List[Dict[str, Any]] = []

    for item in deduped:
        reasons = check_elimination(item, cfg, allowed_districts, office_bait_counts)
        if reasons:
            item["eleme_nedenleri"] = reasons
            eliminated.append(item)
        else:
            rent_info = find_comparable_rent(item, rents, cfg=cfg)
            scored_item = score_listing(item, rent_info, cfg, city_priority)
            survivors.append(scored_item)

    survivors.sort(key=lambda x: (-x["toplam_puan"], x["fiyat_tl"]))
    now_dt = now_tr_naive()
    now_iso = now_dt.strftime("%Y-%m-%dT%H:%M:%S")
    now_str = now_dt.strftime("%d.%m.%Y %H:%M")

    hist, yeni_sayisi, fiyat_dusen_sayisi = update_history(survivors, eliminated, now_dt, now_iso)

    portal_statuses: Dict[str, str] = {}
    for entry in args.log_portal:
        if "=" in entry:
            k, v = entry.split("=", 1)
            portal_statuses[k.strip().lower()] = v.strip()

    triggered_alarms = process_instant_alerts(
        survivors,
        hist,
        cfg,
        now_str,
        allow_toast=(not args.no_toast),
    )

    log_data = update_scan_log(
        now_iso=now_iso,
        delta_mode=args.delta,
        portal_statuses=portal_statuses,
        liste_taranan=args.liste_taranan,
        detay_acilan=args.detay_acilan,
        yeni_sayisi=yeni_sayisi,
        fiyat_dusen_sayisi=fiyat_dusen_sayisi,
        alarm_sayisi=len(triggered_alarms),
        not_metni=args.not_metni,
    )

    last_change_iso = hist.get("son_degisiklik_zamani", now_iso)
    try:
        last_change_str = datetime.fromisoformat(last_change_iso).strftime("%d.%m.%Y %H:%M")
    except Exception:
        last_change_str = now_str

    # Ana veritabanını kaydet (son_kontrol_zamani daima güncellenir)
    with open(ILANLAR_PATH, "w", encoding="utf-8") as f:
        json.dump(
            {
                "son_guncelleme": now_iso,
                "son_kontrol_zamani": now_iso,
                "son_degisiklik_zamani": last_change_iso,
                "toplam_taranan_detay": len(raw_listings),
                "tekillestirilen_toplam": len(deduped),
                "uygun_ilan_sayisi": len(survivors),
                "elenen_ilan_sayisi": len(eliminated),
                "emsal_kiralar": rents,
                "ilanlar": survivors,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    has_changes = (yeni_sayisi > 0) or (fiyat_dusen_sayisi > 0)
    last_log_entry = (log_data.get("loglar") or [{}])[-1]
    # Panoyu ve elenenler.csv'yi her zaman güncel durumla yaz
    write_dashboard_html(
        survivors,
        eliminated,
        len(raw_listings),
        len(deduped),
        cfg,
        now_str,
        last_change_str,
        log_data.get("son_portal_durumlari", {}),
        last_scan_summary=last_log_entry,
    )
    write_eliminated_csv(eliminated)

    # Delta modunda değişiklik yoksa mevcut özet/CSV'yi bozmadan bırak (yoksa oluştur)
    if (not args.delta) or has_changes or (not MD_PATH.exists()) or (not CSV_PATH.exists()):
        write_opportunities_csv(survivors)
        write_daily_summary_md(survivors, eliminated, len(raw_listings), len(deduped), cfg, now_str)

    if args.delta and not has_changes:
        p_summary = ", ".join(f"{k}:{v['durum']}" for k, v in log_data.get("son_portal_durumlari", {}).items())
        print(
            f"SESSİZ DURUM | {now_str} | Yeni: 0 | Fiyatı Düşen: 0 | 75+ Alarm: 0 | Portallar: {p_summary} | Pano son_kontrol_zamani güncellendi."
        )
    else:
        print(
            f"TAMAMLANDI | Mod: {'DELTA' if args.delta else 'TAM'} | Taranan: {len(raw_listings)} | Tekil: {len(deduped)} | Uygun: {len(survivors)} | Elenen: {len(eliminated)} | Yeni: {yeni_sayisi} | Fiyatı Düşen: {fiyat_dusen_sayisi} | 75+ Alarm: {len(triggered_alarms)}"
        )
        for i, s in enumerate(survivors[:5], 1):
            badge = ""
            if s.get("durum_degisimi") == "FIYAT_DUSTU":
                badge = f" [FİYAT DÜŞTÜ -%{s.get('fiyat_degisimi_yuzde', 0)}]"
            elif s.get("durum_degisimi") == "YENI":
                badge = " [YENİ]"
            print(
                f"  {i}. [{s['toplam_puan']} puan] {s['il']}/{s['ilce']} ({s['mahalle']}) - {s['fiyat_tl']:,} TL - {s['oda_sayisi']} {s.get('net_m2')}m2 - Emsal Kira: {s['gercekci_aylik_kira_tl']:,} TL ({s['amortisman_yil']} yıl){badge}"
            )


if __name__ == "__main__":
    main()
