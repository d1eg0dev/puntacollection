"""Etiquetas SEO compartidas por genera.py y genera_secciones.py.

Añade a cada página: hreflang (es, en y x-default), Open Graph completo,
Twitter Card y datos estructurados JSON-LD. Así Google relaciona cada página
con su versión en el otro idioma y entiende que las cuatro casas forman una
misma colección en La Punta de Zicatela (y no el Hotel Punta Zicatela).
"""

import html
import json

DOMINIO = 'https://puntacollection.com/'
COLECCION_ID = DOMINIO + '#coleccion'


def _esc(s):
    return html.escape(str(s), quote=True)


def etiquetas(url_es, url_en, en, titulo, descripcion, imagen, ld):
    """Bloque para el <head>. `imagen` es una URL absoluta o ''."""
    url = url_en if en else url_es
    lineas = [
        f'<link rel="alternate" hreflang="es" href="{url_es}">',
        f'<link rel="alternate" hreflang="en" href="{url_en}">',
        f'<link rel="alternate" hreflang="x-default" href="{url_es}">',
        '<meta property="og:site_name" content="Punta Collection">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:locale" content="{"en_US" if en else "es_MX"}">',
        f'<meta property="og:locale:alternate" content="{"es_MX" if en else "en_US"}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{_esc(titulo)}">',
        f'<meta name="twitter:description" content="{_esc(descripcion)}">',
    ]
    if imagen:
        lineas.append(f'<meta name="twitter:image" content="{imagen}">')
    lineas.append('<script type="application/ld+json">'
                  + json.dumps(ld, ensure_ascii=False, separators=(',', ':'))
                  + '</script>')
    return '\n'.join(lineas)


def migas(en, pasos):
    """BreadcrumbList. `pasos`: lista de (nombre, url)."""
    inicio = ('Home' if en else 'Inicio', DOMINIO + ('en/' if en else ''))
    return {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u}
            for i, (n, u) in enumerate([inicio] + pasos)
        ],
    }


def casa_ld(casa, en, url, imagen, incluido):
    idioma = 'en' if en else 'es'
    banos = casa['banos']
    return {
        '@type': 'House',
        'name': casa['nombre'],
        'url': url,
        'description': casa['texto'][idioma],
        'image': imagen or None,
        'numberOfBedrooms': casa['recamaras'],
        'numberOfBathroomsTotal': float(banos) if '.' in str(banos) else int(banos),
        'occupancy': {'@type': 'QuantitativeValue', 'maxValue': casa['huespedes']},
        'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': n, 'value': True}
                           for n in incluido],
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Puerto Escondido',
                    'addressRegion': 'Oaxaca', 'addressCountry': 'MX',
                    'streetAddress': 'La Punta de Zicatela'},
        'containedInPlace': {'@id': COLECCION_ID},
        'sameAs': [f'https://instagram.com/{casa["instagram"]}'] if casa.get('instagram') else None,
    }


def limpia(d):
    """Quita claves con None para no publicar campos vacíos."""
    if isinstance(d, dict):
        return {k: limpia(v) for k, v in d.items() if v is not None}
    if isinstance(d, list):
        return [limpia(v) for v in d]
    return d
