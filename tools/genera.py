#!/usr/bin/env python3
"""Escribe la página de cada casa, en español y en inglés, desde casas.json.

Son ocho páginas con la misma estructura y distinto contenido. A mano se
desincronizan a la primera corrección; así se edita casas.json y se vuelve
a correr esto.

    python3 tools/genera.py

Deja casas/<slug>.html y en/houses/<slug>.html.
"""

import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import seo  # noqa: E402  (etiquetas SEO compartidas)

RAIZ = pathlib.Path(__file__).resolve().parent.parent


# Los seis puntos que comparten las cuatro casas. Se repiten en la portada;
# aquí se vuelven a poner porque mucha gente entra directo a una casa desde
# Google y nunca pasa por la página principal.
INCLUIDO_ES = (
    '<div><h3>Casa completa y privada</h3><p>Nadie más se hospeda contigo.</p></div>'
    '<div><h3>Limpieza diaria</h3><p>Incluida, sin costo extra.</p></div>'
    '<div><h3>Internet Starlink</h3><p>El más estable de la zona, para trabajar sin cortes.</p></div>'
    '<div><h3>Alberca y plunge pool</h3><p>Abajo para nadar, arriba para el atardecer.</p></div>'
    '<div><h3>Aire acondicionado</h3><p>En todas las recámaras, cada una con su baño.</p></div>'
    '<div><h3>Llegada autónoma</h3><p>Cerradura con código, llegas a la hora que quieras.</p></div>'
)

INCLUIDO_EN = (
    '<div><h3>The whole house, privately</h3><p>Nobody else stays with you.</p></div>'
    '<div><h3>Daily cleaning</h3><p>Included, at no extra cost.</p></div>'
    '<div><h3>Starlink internet</h3><p>The most stable around, so you can work without drops.</p></div>'
    '<div><h3>Pool and plunge pool</h3><p>Downstairs to swim, upstairs for the sunset.</p></div>'
    '<div><h3>Air conditioning</h3><p>In every bedroom, each with its own bathroom.</p></div>'
    '<div><h3>Self check-in</h3><p>Keypad lock, so you arrive whenever you like.</p></div>'
)


# Lo mismo en texto plano, para los datos estructurados.
INCLUIDO_LD_ES = ['Casa completa y privada', 'Limpieza diaria', 'Internet Starlink',
                  'Alberca y plunge pool', 'Aire acondicionado en todas las recámaras',
                  'Llegada autónoma con cerradura de código']
INCLUIDO_LD_EN = ['The whole house, privately', 'Daily cleaning', 'Starlink internet',
                  'Pool and plunge pool', 'Air conditioning in every bedroom',
                  'Self check-in with keypad lock']


# Iconos de redes, en línea para que hereden el color del texto.
ICONO_IG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/>'
            '<circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" class="lleno"/></svg>')
ICONO_TT = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/>'
            '<path d="M14 3c.4 2.9 2.4 4.8 5 5"/></svg>')


def redes(casa, en):
    """Enlaces a Instagram y TikTok de la casa, los que tenga."""
    r = ''
    if casa.get('instagram'):
        r += (f'<a class="red" href="https://instagram.com/{casa["instagram"]}" target="_blank" '
              f'rel="noopener" aria-label="Instagram {esc(casa["nombre"])}">{ICONO_IG}</a>')
    if casa.get('tiktok'):
        r += (f'<a class="red" href="https://www.tiktok.com/@{casa["tiktok"]}" target="_blank" '
              f'rel="noopener" aria-label="TikTok {esc(casa["nombre"])}">{ICONO_TT}</a>')
    return f'<div class="redes">{r}</div>' if r else ''


def esc(s):
    return html.escape(str(s), quote=True)


def fotos_de(casa):
    """Las fotos de una casa, por orden de archivo.

    Si la casa trae "portada" en casas.json, esa foto pasa al frente: es la que
    encabeza su página y la que sale en su tarjeta. Así se cambia la imagen con
    la que se presenta una casa sin renombrar archivos ni tocar el manifiesto.
    El número es el del archivo: "portada": 10 → 10-grande.jpg.
    """
    carpeta = RAIZ / 'fotos' / casa['carpeta']
    if not carpeta.is_dir():
        return []
    grandes = sorted(carpeta.glob('*-grande.jpg'))
    elegida = casa.get('portada')
    if elegida:
        nombre = f'{int(elegida):02d}-grande.jpg'
        for i, f in enumerate(grandes):
            if f.name == nombre:
                grandes.insert(0, grandes.pop(i))
                break
        else:
            print(f'Aviso: {casa["slug"]} pide la portada {nombre} y no está; '
                  f'se queda la primera.')
    return [(f'fotos/{casa["carpeta"]}/{f.name}',
             f'fotos/{casa["carpeta"]}/{f.name.replace("-grande", "-tarjeta")}')
            for f in grandes]


def pagina(casa, casas, en):
    idioma = 'en' if en else 'es'
    base = '../' if not en else '../../'
    nombre = casa['nombre']
    fotos = fotos_de(casa)
    portada = fotos[0][0] if fotos else ''

    t = {
        'inicio': 'Home' if en else 'Inicio',
        'casas': 'The houses' if en else 'Las casas',
        'resenas': 'reviews' if en else 'reseñas',
        'huespedes': 'guests' if en else 'huéspedes',
        'recamaras': 'bedrooms' if en else 'recámaras',
        'banos': 'bathrooms' if en else 'baños',
        'galeria': 'The house' if en else 'La casa',
        'disponibilidad': 'Availability' if en else 'Disponibilidad',
        'disponibilidad_pie': (
            'Booked nights come straight from the house calendar and update on '
            'their own. Pick your dates and we confirm the rate the same day.'
            if en else
            'Las noches ocupadas salen del calendario de la casa y se '
            'actualizan solas. Elige tus fechas y te confirmamos la tarifa el '
            'mismo día.'),
        'otras': 'The other houses' if en else 'Las otras casas',
        'incluye': 'Everything in the collection is included here too'
                   if en else 'Aquí también viene incluido todo',
        'incluye_pie': ('Whole house, daily cleaning, Starlink internet, pool '
                        'and plunge pool, air conditioning in every bedroom and '
                        'self check-in.'
                        if en else
                        'Casa completa, limpieza diaria, internet Starlink, '
                        'alberca y plunge pool, aire acondicionado en todas las '
                        'recámaras y llegada autónoma.'),
        'volver': 'See all four houses' if en else 'Ver las cuatro casas',
        'derechos': 'All rights reserved.' if en else 'Todos los derechos reservados.',
        'sitio': 'By' if en else 'Por',
    }

    otras = [c for c in casas if c['slug'] != casa['slug']]
    enlace_otra = (lambda c: f'{c["slug"]}.html')

    # Todas las fotos, no nueve: ahora que van en carrusel no estorban.
    diapositivas = ''
    for grande, tarjeta in fotos:
        diapositivas += (f'<a href="{base}{grande}" target="_blank" rel="noopener">'
                         f'<img src="{base}{tarjeta}" alt="{esc(nombre)}" loading="lazy"></a>')
    galeria = (f'<div class="tira">{diapositivas}</div>'
               f'<div class="flechas">'
               f'<button type="button" class="atras" aria-label="Anterior">‹</button>'
               f'<button type="button" class="adelante" aria-label="Siguiente">›</button>'
               f'</div>')

    recamaras = ''.join(
        f'<div class="recamara"><span>{"Bedroom" if en else "Recámara"} {i}</span>'
        f'<b>{esc(h[idioma])}</b></div>'
        for i, h in enumerate(casa.get('habitaciones', []), 1))

    tarjetas_otras = ''
    for c in otras:
        f = fotos_de(c)
        fondo = f' style="background-image:url(\'{base}{f[0][1]}\')"' if f else ''
        tarjetas_otras += (
            f'<a class="otra" href="{enlace_otra(c)}">'
            f'<div class="foto"{fondo}></div>'
            f'<div class="cuerpo"><h3>{esc(c["nombre"])}</h3>'
            f'<span>{esc(c["resumen"][idioma])}</span></div></a>')

    # El pie de las páginas de casa repite la navegación de la portada: mucha
    # gente llega aquí desde Google y nunca ve la principal.
    enlaces_pie = ''.join(
        f'<li><a href="{c["slug"]}.html">{esc(c["nombre"])}</a></li>' for c in casas)
    instagram_pie = ''.join(
        f'<li><a class="social" href="https://instagram.com/{c["instagram"]}" target="_blank" rel="noopener">'
        f'{ICONO_IG}<span>{esc(c["nombre"])}</span></a></li>' for c in casas) + (
        f'<li><a class="social" href="https://www.tiktok.com/@puntavibes" target="_blank" rel="noopener">'
        f'{ICONO_TT}<span>Punta Vibes</span></a></li>')

    otro_idioma = (f'../../casas/{casa["slug"]}.html' if en
                   else f'../en/houses/{casa["slug"]}.html')

    url_es = f'{seo.DOMINIO}casas/{casa["slug"]}.html'
    url_en = f'{seo.DOMINIO}en/houses/{casa["slug"]}.html'
    imagen = f'{seo.DOMINIO}{portada}' if portada else ''
    descripcion = (f"{casa['resumen'][idioma]} {casa['huespedes']} {t['huespedes']}, "
                   f"{casa['recamaras']} {t['recamaras']}. La Punta de Zicatela, Puerto Escondido.")
    ld = seo.limpia({'@context': 'https://schema.org', '@graph': [
        seo.casa_ld(casa, en, url_en if en else url_es, imagen,
                    INCLUIDO_LD_EN if en else INCLUIDO_LD_ES),
        seo.migas(en, [(nombre, url_en if en else url_es)]),
    ]})
    etiquetas_seo = seo.etiquetas(url_es, url_en, en, f'{nombre} · Punta Collection',
                                  descripcion, imagen, ld)

    return f"""<!doctype html>
<html lang="{idioma}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(nombre)} · Punta Collection</title>
<meta name="description" content="{esc(casa['resumen'][idioma])} {esc(casa['huespedes'])} {t['huespedes']}, {esc(casa['recamaras'])} {t['recamaras']}. La Punta de Zicatela, Puerto Escondido.">
<link rel="canonical" href="https://puntacollection.com/{'en/houses' if en else 'casas'}/{casa['slug']}.html">
<meta property="og:title" content="{esc(nombre)} · Punta Collection">
<meta property="og:description" content="{esc(casa['resumen'][idioma])}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://puntacollection.com/{portada}">
{etiquetas_seo}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/estilo.css">
</head>
<body>

<header class="barra">
  <div class="envoltura">
    <a href="{base}{'en/' if en else ''}" class="marca"><b>Punta Collection</b><span>Puerto Escondido</span></a>
    <nav class="menu">
      <a href="{base}{'en/' if en else ''}#casas">{t['casas']}</a>
      <a href="{base}{'en/whats-included.html' if en else 'secciones/que-incluye.html'}">{'What is included' if en else 'Qué incluye'}</a>
      <a href="{base}{'en/la-punta.html' if en else 'secciones/la-punta.html'}">La Punta</a>
      <a href="{base}{'en/questions.html' if en else 'secciones/preguntas.html'}">{'Questions' if en else 'Preguntas'}</a>
      <a href="#disponibilidad">{t['disponibilidad']}</a>
    </nav>
    <div class="idiomas">
      <a href="{otro_idioma if en else '#'}"{'' if en else ' class="activo"'}>ES</a>
      <a href="{'#' if en else otro_idioma}"{' class="activo"' if en else ''}>EN</a>
    </div>
  </div>
</header>

<main>

<section class="casa-portada">
  <div class="fondo" style="background-image:url('{base}{portada}')"></div>
  <div class="velo"></div>
  <div class="envoltura">
    <p class="migas"><a href="{base}{'en/' if en else ''}">{t['inicio']}</a> ·
      <a href="{base}{'en/' if en else ''}#casas">{t['casas']}</a></p>
    <p class="rotulo">{esc(casa['estilo'][idioma])}</p>
    <h1>{esc(nombre)}</h1>
    <p class="entradilla">{esc(casa['resumen'][idioma])}</p>
    <div class="ficha">
      <span><b>{esc(casa['huespedes'])}</b> {t['huespedes']}</span>
      <span><b>{esc(casa['recamaras'])}</b> {t['recamaras']}</span>
      <span><b>{esc(casa['banos'])}</b> {t['banos']}</span>
      {f'<a class="ab-enlace" href="{esc(casa["airbnb"])}" target="_blank" rel="noopener">★ {esc(casa["estrellas"])} · {esc(casa["resenas"])} {t["resenas"]} en Airbnb →</a>' if casa.get('airbnb') and not en else (f'<a class="ab-enlace" href="{esc(casa["airbnb"])}" target="_blank" rel="noopener">★ {esc(casa["estrellas"])} · {esc(casa["resenas"])} {t["resenas"]} on Airbnb →</a>' if casa.get('airbnb') else f'<span>★ {esc(casa["estrellas"])} · {esc(casa["resenas"])} {t["resenas"]}</span>')}
      <span>{esc(casa['ubicacion'][idioma])}</span>
    </div>
    {redes(casa, en)}
  </div>
</section>

<section>
  <div class="envoltura">
    <div class="cabecera oculto">
      <p class="rotulo">{t['galeria']}</p>
      <h2 style="margin:12px 0 14px">{esc(nombre)}</h2>
      <p class="entradilla">{esc(casa['texto'][idioma])}</p>
    </div>
    <div class="carrusel oculto">{galeria}</div>
  </div>
</section>

<section class="hondo">
  <div class="envoltura">
    <div class="cabecera oculto">
      <p class="rotulo">{'Where you sleep' if en else 'Dónde duermes'}</p>
      <h2 style="margin:12px 0 14px">{'The bedrooms' if en else 'Las recámaras'}</h2>
      <p class="entradilla">{(f"{casa['recamaras']} bedrooms with air conditioning, for up to {casa['huespedes']} guests." if en else f"{casa['recamaras']} recámaras con aire acondicionado, para hasta {casa['huespedes']} huéspedes.")}</p>
    </div>
    <div class="recamaras oculto">{recamaras}</div>
  </div>
</section>

<section id="disponibilidad">
  <div class="envoltura">
    <div class="cabecera oculto">
      <p class="rotulo">{t['disponibilidad']}</p>
      <h2 style="margin:12px 0 14px">{'When are you coming?' if en else '¿Cuándo vienes?'}</h2>
      <p class="entradilla">{t['disponibilidad_pie']}</p>
    </div>
    <div class="calendario oculto" data-calendario="{casa['slug']}" data-nombre="{esc(nombre)}"></div>
  </div>
</section>

<section class="hondo">
  <div class="envoltura">
    <div class="cabecera oculto">
      <p class="rotulo">{'In every house' if en else 'En todas las casas'}</p>
      <h2 style="margin:12px 0 14px">{t['incluye']}</h2>
    </div>
    <div class="incluido oculto">{INCLUIDO_EN if en else INCLUIDO_ES}</div>
  </div>
</section>

<section>
  <div class="envoltura">
    <div class="cabecera oculto">
      <p class="rotulo">{t['otras']}</p>
      <h2 style="margin:12px 0 14px">{'Maybe one of these fits better' if en else 'Quizá te cuadre mejor otra'}</h2>
    </div>
    <div class="otras oculto">{tarjetas_otras}</div>
    <p style="margin-top:32px"><a class="boton linea" href="{base}{'en/' if en else ''}#casas">{t['volver']}</a></p>
  </div>
</section>

</main>

<footer>
  <div class="envoltura">
    <div class="pie-alto">
      <div>
        <div class="marca"><b>Punta Collection</b><span>Puerto Escondido</span></div>
        <p style="margin-top:14px;max-width:34ch">La Punta de Zicatela, Puerto
          Escondido, Oaxaca{'' if en else ''}.</p>
      </div>
      <div>
        <h4>{t['casas']}</h4>
        <ul>{enlaces_pie}</ul>
      </div>
      <div>
        <h4>{'Follow us' if en else 'Síguenos'}</h4>
        <ul class="sociales">{instagram_pie}</ul>
      </div>
    </div>
    <div class="pie-bajo">
      <span>© <span id="anio">2026</span> Punta Collection. {t['derechos']}</span>
      <span>{t['sitio']} <a href="https://wdstudio.agency" rel="noopener">WD Studio Agency</a></span>
    </div>
  </div>
</footer>

<a class="flotante" id="wa-flotante" href="#" rel="noopener" aria-label="WhatsApp">
  <svg viewBox="0 0 24 24"><path d="M17.5 14.4c-.3-.2-1.8-.9-2-1-.3-.1-.5-.2-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.2-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.5c.1-.2.2-.3.3-.5 0-.2 0-.4 0-.5 0-.2-.7-1.6-.9-2.2-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.2.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.5.3-.7.3-1.3.2-1.5 0-.1-.2-.2-.5-.3zM12 2a10 10 0 00-8.6 15L2 22l5.2-1.4A10 10 0 1012 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3.1.8.8-3-.2-.3a8.2 8.2 0 1115.4-4.1 8.2 8.2 0 01-8.2 8z"/></svg>
</a>

<script src="{base}assets/config.js"></script>
<script src="{base}assets/calendario.js"></script>
<script src="{base}assets/carrusel.js"></script>
<script>
  document.getElementById('anio').textContent = new Date().getFullYear();
  var wa = document.getElementById('wa-flotante');
  if (wa && window.PC) wa.href = 'https://wa.me/' + window.PC.WHATSAPP +
    '?text=' + encodeURIComponent({'"Hi, I would like to book ' if en else '"Hola, me interesa reservar '}{json.dumps(nombre)[1:-1]}.");
  // Sin JavaScript la página se ve entera; la clase de ocultar la pone él.
  document.querySelectorAll('.oculto').forEach(function (e) {{
    e.classList.add('aparece');
  }});
  var ojo = new IntersectionObserver(function (xs) {{
    xs.forEach(function (x) {{
      if (!x.isIntersecting) return;
      x.target.classList.add('visible');
      ojo.unobserve(x.target);
    }});
  }}, {{ rootMargin: '0px 0px -8% 0px', threshold: .05 }});
  document.querySelectorAll('.oculto').forEach(function (e) {{ ojo.observe(e); }});
</script>
</body>
</html>
"""


def main():
    datos = json.loads((RAIZ / 'casas.json').read_text(encoding='utf-8'))
    casas = datos['casas']

    (RAIZ / 'casas').mkdir(exist_ok=True)
    (RAIZ / 'en' / 'houses').mkdir(parents=True, exist_ok=True)

    sin_fotos = []
    for casa in casas:
        if not fotos_de(casa):
            sin_fotos.append(casa['slug'])
        for en in (False, True):
            destino = (RAIZ / 'en' / 'houses' if en else RAIZ / 'casas') / f'{casa["slug"]}.html'
            destino.write_text(pagina(casa, casas, en), encoding='utf-8')
            print(f'  {destino.relative_to(RAIZ)}')

    if sin_fotos:
        print('\nAviso: sin fotos todavía → ' + ', '.join(sin_fotos))
    print(f'\n{len(casas) * 2} páginas escritas.')


if __name__ == '__main__':
    sys.exit(main())
