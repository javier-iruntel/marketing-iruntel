#!/usr/bin/env python3
"""Monitor de Noticias - IRUNTEL SL
Detecta noticias relevantes para el sector TIC en Gipuzkoa y País Vasco.
Ejecutar periódicamente para mantenerte informado.
"""

import requests, json, os, re
from xml.etree import ElementTree as ET
from datetime import datetime
from io import BytesIO

# ── Configuración ──
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "news-alerts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

QUERIES = {
    "Ciberseguridad Gipuzkoa": "ciberseguridad+Gipuzkoa+Pa%C3%ADs+Vasco",
    "Fibra caída": "ca%C3%ADda+fibra+%C3%B3ptica+Pa%C3%ADs+Vasco",
    "TicketBAI": "TicketBAI+Gipuzkoa",
    "Ransomware empresas": "ransomware+empresas+Espa%C3%B1a",
    "Telecomunicaciones Euskadi": "telecomunicaciones+Euskadi+empresas",
    "IA pymes España": "inteligencia+artificial+pymes+Espa%C3%B1a",
    "SPRI Ayudas Tecnología": "SPRI+subvenciones+tecnolog%C3%ADa+pymes",
    "Licitaciones TIC Gipuzkoa": "contrataci%C3%B3n+p%C3%BAblica+Gipuzkoa+tecnolog%C3%ADa",
    "Ayudas Ciberseguridad": "ayudas+ciberseguridad+empresas+Pa%C3%ADs+Vasco+2026",
}

KEYWORDS_ALERTA = [
    "caída", "avería", "apagón", "ataque", "ransomware", "brecha",
    "vulnerabilidad", "sanción", "multa", "ciberataque", "phishing",
    "incidente", "corte", "interrupción", "alerta", "riesgo crítico",
]

from email.utils import parsedate_to_datetime

# SOLO noticias de DICIEMBRE 2026 (mes actual)
# No se admiten noticias de otros meses o años

def parse_rss_date(date_str):
    try:
        dt = parsedate_to_datetime(date_str)
        return dt.replace(tzinfo=None)
    except:
        return None

def is_current_month(dt):
    """Solo acepta noticias del mes actual (diciembre 2026)"""
    if dt is None:
        return False
    return dt.year == 2026 and dt.month == 12

def fetch_google_news(query, topic):
    url = f"https://news.google.com/rss/search?q={query}&hl=es&gl=ES&ceid=ES:es"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            return []
        root = ET.fromstring(r.content)
        items = []
        for item in root.findall('.//item'):
            title = item.findtext('title', '')
            link = item.findtext('link', '')
            pubdate = item.findtext('pubDate', '')
            desc = item.findtext('description', '')
            # 🚨 FILTRO ESTRICTO: Solo diciembre 2026
            item_date = parse_rss_date(pubdate.strip())
            if not is_current_month(item_date):
                continue
            items.append({
                'title': title.strip() if title else '',
                'link': link.strip() if link else '',
                'date': pubdate.strip() if pubdate else '',
                'description': desc.strip()[:200] if desc else '',
                'topic': topic,
            })
        return items
    except Exception as e:
        print(f"  Error en {topic}: {e}")
        return []

def check_alerts(items):
    alerts = []
    for item in items:
        text = (item['title'] + ' ' + item['description']).lower()
        for kw in KEYWORDS_ALERTA:
            if kw.lower() in text:
                item['alert'] = kw
                alerts.append(item)
                break
    return alerts

def main():
    print(f"🔍 Monitor de Noticias - IRUNTEL SL")
    print(f"   {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"   {len(QUERIES)} temas monitorizados\n")
    
    all_items = []
    all_alerts = []
    
    for topic, query in QUERIES.items():
        print(f"  📡 {topic}...", end=" ", flush=True)
        items = fetch_google_news(query, topic)
        all_items.extend(items)
        alerts = check_alerts(items)
        all_alerts.extend(alerts)
        print(f"{len(items)} noticias, {len(alerts)} alertas")
    
    # Guardar resultados
    report = {
        'timestamp': datetime.now().isoformat(),
        'total_news': len(all_items),
        'total_alerts': len(all_alerts),
        'queries': list(QUERIES.keys()),
        'alerts': [{'title': a['title'][:100], 'alert': a['alert'], 'topic': a['topic']} for a in all_alerts],
        'all_news': [{'title': n['title'][:100], 'topic': n['topic']} for n in all_items],
    }
    
    outfile = os.path.join(OUTPUT_DIR, f"news-{datetime.now().strftime('%Y%m%d')}.json")
    with open(outfile, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n📊 Resumen:")
    print(f"   Total noticias: {len(all_items)}")
    print(f"   Alertas críticas: {len(all_alerts)}")
    
    if all_alerts:
        print(f"\n🚨 ALERTAS DETECTADAS:")
        for a in all_alerts[:10]:
            print(f"   ⚠️ [{a['alert'].upper()}] {a['title'][:90]}")
            print(f"      {a['topic']}")
    
    print(f"\n📁 Guardado en: {outfile}")
    return all_alerts

if __name__ == "__main__":
    main()