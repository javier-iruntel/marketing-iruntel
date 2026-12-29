#!/usr/bin/env python3
"""Monitor de Licitaciones - Perfil del Contratante de Gipuzkoa
Extrae las últimas licitaciones y filtra las relevantes para IRUNTEL SL.
Ejecutar los lunes.
"""

import requests, json, os, re
from bs4 import BeautifulSoup
from datetime import datetime

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "news-alerts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Keywords relevantes para IRUNTEL
KEYWORDS_IRUNTEL = [
    'informática', 'telecomunicaciones', 'fibra', 'redes', 'servidor',
    'ciberseguridad', 'seguridad', 'cctv', 'vigilancia', 'cloud',
    'software', 'hardware', 'mantenimiento informático', 'soporte técnico',
    'voip', 'centralita', 'telefonía', 'datos', 'tic', 'tecnología',
    'digitalización', 'sistemas', 'equipamiento informático',
    'comunicaciones', 'network', 'cableado', 'instalación',
    'equipos informáticos', 'aplicaciones', 'desarrollo',
]

def fetch_licitaciones():
    """Obtiene las licitaciones del perfil del contratante de Gipuzkoa."""
    url = "https://egoitza.gipuzkoa.eus/es/perfil-contratante-nuevo"
    r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "html.parser")
    
    links = set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if 'expjaso' in href or 'anuncio_contratacion' in href:
            links.add(href)
    
    print(f"  {len(links)} licitaciones encontradas")
    
    relevantes = []
    for link in list(links):
        try:
            r2 = requests.get(link, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            s2 = BeautifulSoup(r2.text, "html.parser")
            title = s2.title.string[:150] if s2.title else "Sin título"
            body = s2.get_text(strip=True).lower()
            
            found_kws = [kw for kw in KEYWORDS_IRUNTEL if kw in body]
            if found_kws:
                relevantes.append({
                    'title': title,
                    'url': link,
                    'keywords': found_kws[:5],
                    'relevance': len(found_kws),
                })
                print(f"    ✅ {title[:80]}... ({len(found_kws)} keywords)")
        except:
            pass
    
    relevantes.sort(key=lambda x: x['relevance'], reverse=True)
    return relevantes

def main():
    print(f"🔍 Monitor de Licitaciones - IRUNTEL SL")
    print(f"   {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print()
    
    relevantes = fetch_licitaciones()
    
    print(f"\n📊 {len(relevantes)} licitaciones relevantes encontradas")
    
    # Guardar
    report = {
        'timestamp': datetime.now().isoformat(),
        'total_relevantes': len(relevantes),
        'licitaciones': relevantes,
    }
    outfile = os.path.join(OUTPUT_DIR, f"licitaciones-{datetime.now().strftime('%Y%m%d')}.json")
    with open(outfile, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"  Guardado en: {outfile}")
    
    return relevantes

if __name__ == "__main__":
    main()