#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Emlak Avcısı — Anlık Telegram Bildirim Modülü.

.env dosyasından veya ortam değişkenlerinden TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
ve isteğe bağlı DASHBOARD_URL değerlerini okur.
Token ayarlı değilse hata vermeden sessizce atlar (yerel Windows bildirimine düşer).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
SESSION_WARN_STATE_PATH = BASE_DIR / ".browser_profile" / "oturum_uyari.json"
DEFAULT_DASHBOARD_URL = "https://mertozoglu35-arch.github.io/emlaksbot/"
TR_TZ = timezone(timedelta(hours=3))


def load_dotenv_file(env_path: Path = ENV_PATH) -> None:
    """Harici paket gerektirmeden .env dosyasını ortam değişkenlerine yükler."""
    if not env_path.exists():
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                    value = value[1:-1]
                if key and key not in os.environ:
                    os.environ[key] = value
    except Exception:
        pass


def get_telegram_credentials() -> Tuple[str, str, str]:
    load_dotenv_file()
    token = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat_id = (os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    dashboard_url = (os.environ.get("DASHBOARD_URL") or "").strip() or DEFAULT_DASHBOARD_URL
    return token, chat_id, dashboard_url


def is_configured() -> bool:
    token, chat_id, _ = get_telegram_credentials()
    return bool(token and chat_id)


def _fmt_tl(amount: Any) -> str:
    try:
        val = int(round(float(amount)))
        return f"{val:,} TL".replace(",", ".")
    except Exception:
        return "-"


def format_opportunity_message(
    item: Dict[str, Any],
    dashboard_url: str = "",
) -> str:
    """75+ puanlı yeni veya fiyatı düşen fırsat için zengin Telegram HTML mesajı üretir."""
    durum = item.get("durum_degisimi", "YENI")
    fiyat_tl = item.get("fiyat_tl", 0)
    eski_fiyat = item.get("onceki_fiyat_tl")
    dusum_pct = item.get("fiyat_degisimi_yuzde") or 0.0
    dusum_tl = abs(int(item.get("fiyat_degisimi_tl") or 0))

    if durum == "FIYAT_DUSTU" and eski_fiyat:
        header = f"📉 <b>FİYAT DÜŞTÜ (-%{dusum_pct:g})</b>"
        fiyat_satiri = (
            f"<s>{_fmt_tl(eski_fiyat)}</s> → <b>{_fmt_tl(fiyat_tl)}</b> "
            f"<i>(-{_fmt_tl(dusum_tl)} / -%{dusum_pct:g})</i>"
        )
    else:
        header = "🔥 <b>YENİ 75+ FIRSAT İLAN</b>"
        fiyat_satiri = f"<b>{_fmt_tl(fiyat_tl)}</b>"

    il = html.escape(str(item.get("il") or "-"))
    ilce = html.escape(str(item.get("ilce") or "-"))
    mahalle = html.escape(str(item.get("mahalle") or "-"))
    baslik = html.escape(str(item.get("baslik") or "")[:110])

    oda = html.escape(str(item.get("oda_sayisi") or "-"))
    net_m2 = item.get("net_m2") or item.get("brut_m2") or "-"
    kat = html.escape(str(item.get("bulundugu_kat") or "-"))
    bina_yasi = html.escape(str(item.get("bina_yasi") or "-"))
    tapu = html.escape(str(item.get("tapu_durumu") or "-"))

    kredi = item.get("kredi_ozeti") or {}
    kredi_min = kredi.get("azami_kredi_min_tl")
    kredi_max = kredi.get("azami_kredi_max_tl")
    pesinat_min = kredi.get("gereken_pesinat_min_tl")
    pesinat_max = kredi.get("gereken_pesinat_max_tl")
    ltv_band = html.escape(str(kredi.get("ltv_band") or ""))

    if kredi_min is not None and kredi_max is not None:
        if kredi_min == kredi_max:
            kredi_str = f"{_fmt_tl(kredi_max)} ({ltv_band})"
        else:
            kredi_str = f"{_fmt_tl(kredi_min)} – {_fmt_tl(kredi_max)} ({ltv_band})"
    else:
        kredi_str = "-"

    if pesinat_min is not None and pesinat_max is not None:
        if pesinat_min == pesinat_max:
            pesinat_str = _fmt_tl(pesinat_min)
        else:
            pesinat_str = f"{_fmt_tl(pesinat_min)} – {_fmt_tl(pesinat_max)}"
    else:
        pesinat_str = "-"

    kira_tl = item.get("gercekci_aylik_kira_tl") or 0
    amortisman = item.get("amortisman_yil") or "-"
    brut_getiri = item.get("yillik_brut_getiri_pct") or "-"
    puan = item.get("toplam_puan") or 0
    portal = html.escape(str(item.get("portal") or "").title())

    # V2: Bölge 1Y Primi, Deprem/Yaş Riski ve Aylık Net Cepten Çıkış
    bp = item.get("bolge_potansiyel") or {}
    prim_1y = bp.get("yillik_prim_yuzde")
    pot_rozet = html.escape(str(bp.get("potansiyel_rozeti") or "Dengeli"))
    top_guc = bp.get("toplam_yatirim_gucu_pct")
    prim_satiri = (
        f"🚀 <b>Bölge 1Y Primi:</b> +%{prim_1y} ({pot_rozet} · Toplam Güç: %{top_guc})"
        if prim_1y is not None
        else f"🚀 <b>Bölge Potansiyeli:</b> {pot_rozet}"
    )

    dr = item.get("deprem_riski") or {}
    dep_sev = dr.get("seviye", "orta")
    dep_dot = "🟢" if dep_sev == "dusuk" else ("🔴" if dep_sev == "yuksek" else "🟡")
    dep_etiket = html.escape(str(dr.get("etiket") or "Orta Risk"))
    dep_pga = dr.get("pga_g")
    dep_pga_s = f"PGA {dep_pga:.3f}g" if isinstance(dep_pga, (int, float)) else "PGA -"
    deprem_satiri = f"🛡️ <b>Deprem / Yaş Riski:</b> {dep_dot} {dep_etiket} ({dep_pga_s} · {bina_yasi} yaş)"

    taksit_tl = kredi.get("tahmini_aylik_taksit_tl") or 0
    net_cikis = kredi.get("aylik_net_cepten_cikis_tl")
    if net_cikis is None and taksit_tl:
        net_cikis = int(taksit_tl) - int(kira_tl)
    kira_kars = kredi.get("kira_karsilama_orani_pct")
    if kira_kars is None and taksit_tl:
        kira_kars = round((float(kira_tl) / max(float(taksit_tl), 1.0)) * 100.0, 1)
    if net_cikis is not None:
        cikis_fmt = (
            f"+{_fmt_tl(abs(net_cikis))}/ay (Artı Nakit)"
            if net_cikis <= 0
            else f"{_fmt_tl(net_cikis)}/ay"
        )
        nakit_satiri = (
            f"💸 <b>Aylık Net Cepten Çıkış:</b> <b>{cikis_fmt}</b> "
            f"(Taksit: ~{_fmt_tl(taksit_tl)} · Kira Karşılama: %{kira_kars})"
        )
    else:
        nakit_satiri = ""

    url = str(item.get("url") or "").strip()
    safe_url = html.escape(url, quote=True)
    safe_dash = html.escape(dashboard_url.strip(), quote=True) if dashboard_url else ""

    lines = [
        f"{header}  |  ⭐ <b>{puan}/100</b>",
        f"📍 <b>{il} / {ilce}</b> ({mahalle})",
        f"🏷 <i>{baslik}</i>" if baslik else "",
        "",
        f"💰 <b>Fiyat:</b> {fiyat_satiri}",
        f"🏠 <b>Özellikler:</b> {oda} · {net_m2} m² net · {kat} · Bina Yaşı: {bina_yasi}",
        f"📜 <b>Tapu:</b> {tapu} ({portal})",
        f"🏦 <b>Tahmini Kredi:</b> {kredi_str}",
        f"💵 <b>Gereken Peşinat:</b> {pesinat_str}",
        f"📈 <b>Emsal Kira:</b> ~{_fmt_tl(kira_tl)}/ay · <b>Amortisman:</b> {amortisman} yıl (%{brut_getiri})",
        nakit_satiri,
        prim_satiri,
        deprem_satiri,
        "",
    ]

    link_parts = []
    if safe_url:
        link_parts.append(f'🔗 <a href="{safe_url}">İlana Git</a>')
    if safe_dash:
        link_parts.append(f'📊 <a href="{safe_dash}">Canlı Fırsat Panosu</a>')
    if link_parts:
        lines.append("  |  ".join(link_parts))

    return "\n".join(ln for ln in lines if ln is not None)


def send_telegram_html(text: str, token: str, chat_id: str, timeout: int = 15) -> bool:
    """Telegram Bot API sendMessage çağrısı yapar."""
    api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        api_url,
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8", errors="ignore"))
            return bool(body.get("ok"))
    except urllib.error.HTTPError as e:
        err_body = ""
        try:
            err_body = e.read().decode("utf-8", errors="ignore")[:250]
        except Exception:
            pass
        print(f"TELEGRAM_UYARI | HTTP {e.code}: {err_body}")
        return False
    except Exception as e:
        print(f"TELEGRAM_UYARI | Gönderim hatası: {e}")
        return False


def send_opportunity_alerts(
    items: List[Dict[str, Any]],
    dashboard_url: Optional[str] = None,
) -> Dict[str, Any]:
    """
    75+ puanlı yeni/fiyatı düşen fırsat listesini Telegram'a gönderir.
    Token/chat_id yoksa hata vermeden sessizce atlar.
    """
    token, chat_id, env_dash = get_telegram_credentials()
    if not token or not chat_id:
        return {"configured": False, "sent": 0, "failed": 0}

    dash = dashboard_url if dashboard_url is not None else env_dash
    sent = 0
    failed = 0
    for item in items:
        msg = format_opportunity_message(item, dashboard_url=dash)
        if send_telegram_html(msg, token, chat_id):
            sent += 1
        else:
            failed += 1
    return {"configured": True, "sent": sent, "failed": failed}


def send_session_warning_once_per_day(
    portal: str,
    reason: str,
    state_path: Path = SESSION_WARN_STATE_PATH,
) -> bool:
    """
    Sahibinden oturum düşmesi / Cloudflare engeli durumunda günde en fazla 1 kez
    Telegram uyarısı gönderir. Token yoksa hata vermeden sessizce atlar.
    """
    token, chat_id, dash = get_telegram_credentials()
    if not token or not chat_id:
        return False

    today_tr = datetime.now(TR_TZ).strftime("%Y-%m-%d")
    portal_key = (portal or "sahibinden").lower().strip()
    state: Dict[str, str] = {}
    if state_path.exists():
        try:
            with open(state_path, "r", encoding="utf-8") as f:
                state = json.load(f) or {}
        except Exception:
            state = {}

    if state.get(portal_key) == today_tr:
        return False

    portal_title = portal_key.title()
    safe_reason = html.escape(str(reason or "cloudflare_skipped"))
    msg = (
        f"⚠️ <b>{portal_title} oturumu yenilenmeli — PC'de -ProfilHazirla çalıştır</b>\n\n"
        f"• Tespit edilen durum: <code>{safe_reason}</code>\n"
        f"• Komut:\n"
        f"<code>powershell -ExecutionPolicy Bypass -File .\\scripts\\windows_servis_kur.ps1 -ProfilHazirla</code>\n\n"
        f"<i>Not: Bu uyarı günde en fazla 1 kez gönderilir; Emlakjet &amp; Hepsiemlak bulutta kesintisiz devam eder.</i>"
    )
    if dash:
        msg += f'\n📊 <a href="{html.escape(dash, quote=True)}">Canlı Fırsat Panosu</a>'

    ok = send_telegram_html(msg, token, chat_id)
    if ok:
        try:
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state[portal_key] = today_tr
            with open(state_path, "w", encoding="utf-8") as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return ok


def main() -> None:
    parser = argparse.ArgumentParser(description="Emlak Avcısı Telegram Bildirim Testi")
    parser.add_argument("--test", action="store_true", help="Örnek bir fırsat test mesajı gönder")
    parser.add_argument("--ping", action="store_true", help="Hızlı bağlantı doğrulama mesajı + canlı pano linki gönder")
    args = parser.parse_args()

    token, chat_id, dash = get_telegram_credentials()
    if not token or not chat_id:
        print("TELEGRAM_PASIF | TELEGRAM_BOT_TOKEN veya TELEGRAM_CHAT_ID ayarlı değil (sessizce atlandı).")
        if args.ping:
            raise SystemExit(1)
        return

    if args.ping:
        safe_dash = html.escape(dash, quote=True)
        ping_msg = (
            "✅ <b>Emlak Avcısı 7/24 Telegram Bağlantısı Aktif!</b>\n\n"
            f'📊 <a href="{safe_dash}">Canlı Fırsat Panosu</a> ({html.escape(dash)})'
        )
        ok = send_telegram_html(ping_msg, token, chat_id)
        print(f"TELEGRAM_PING | sonuc={'OK' if ok else 'HATA'} | pano={dash}")
        if not ok:
            raise SystemExit(1)
        return

    if args.test:
        sample = {
            "durum_degisimi": "YENI",
            "il": "Manisa",
            "ilce": "Salihli",
            "mahalle": "Cumhuriyet",
            "baslik": "Test Bildirimi — Emlak Avcısı 7/24 Bulut Sistemi Aktif",
            "fiyat_tl": 1750000,
            "oda_sayisi": "2+1",
            "net_m2": 85,
            "bulundugu_kat": "2. Kat",
            "bina_yasi": "5-10",
            "tapu_durumu": "Kat Mülkiyeti",
            "portal": "emlakjet",
            "gercekci_aylik_kira_tl": 24000,
            "amortisman_yil": 6.1,
            "yillik_brut_getiri_pct": 16.5,
            "toplam_puan": 84.5,
            "url": dash or "https://www.emlakjet.com",
            "kredi_ozeti": {
                "ltv_band": "%75–%80",
                "azami_kredi_min_tl": 1315000,
                "azami_kredi_max_tl": 1400000,
                "gereken_pesinat_min_tl": 350000,
                "gereken_pesinat_max_tl": 435000,
                "tahmini_aylik_taksit_tl": 41850,
                "kira_karsilama_orani_pct": 57.3,
                "aylik_net_cepten_cikis_tl": 17850,
            },
            "bolge_potansiyel": {
                "yillik_prim_yuzde": 35.0,
                "potansiyel_rozeti": "Yüksek Potansiyel",
                "toplam_yatirim_gucu_pct": 51.5,
            },
            "deprem_riski": {
                "seviye": "dusuk",
                "etiket": "Düşük Risk",
                "pga_g": 0.435,
            },
        }
        res = send_opportunity_alerts([sample], dashboard_url=dash)
        print(f"TELEGRAM_TEST | sonuc={res}")
    else:
        print("TELEGRAM_HAZIR | Token ve Chat ID tanımlı. Test için: python scripts/telegram_bildir.py --test")


if __name__ == "__main__":
    main()
