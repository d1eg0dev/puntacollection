/* Punta Collection · comportamiento del sitio
   Sin dependencias: son cuatro casas y un calendario, no hace falta más. */

(function () {
  'use strict';

  // La configuración vive en assets/config.js, que es el único archivo que
  // se edita al poner el sitio en marcha.
  var CFG = window.PC || {};
  var DISPONIBILIDAD = CFG.DISPONIBILIDAD || '';
  var WHATSAPP = CFG.WHATSAPP || '';

  /* ───────────────────────────────────────────────────────────────── */

  var ES = document.documentElement.lang !== 'en';
  var CASAS = {
    'aloha-punta': { nombre: 'Aloha Punta', max: 10 },
    'punta-vista': { nombre: 'Punta Vista', max: 10 },
    'punta-maeva': { nombre: 'Punta Maeva', max: 8 },
    'punta-rosa':  { nombre: 'Punta Rosa',  max: 6 }
  };

  var T = ES ? {
    faltan: 'Elige fecha de llegada y de salida.',
    orden: 'La salida tiene que ser después de la llegada.',
    pasado: 'Esa fecha ya pasó.',
    buscando: 'Consultando disponibilidad…',
    libre: 'está libre',
    libres: 'casas libres',
    ocupada: 'no está libre esas fechas',
    ninguna: 'Ninguna de las casas está libre esas fechas',
    alterna: 'Escríbenos y te proponemos fechas cercanas.',
    caben: 'para',
    huespedes: 'huéspedes',
    escribir: 'Escribir por WhatsApp',
    error: 'No pudimos consultar el calendario en este momento.',
    errorPie: 'Escríbenos y te confirmamos a mano en unos minutos.',
    noches: 'noches',
    noche: 'noche',
    saludo: 'Hola, me interesa reservar'
  } : {
    faltan: 'Pick a check-in and a check-out date.',
    orden: 'Check-out has to be after check-in.',
    pasado: 'That date is in the past.',
    buscando: 'Checking availability…',
    libre: 'is free',
    libres: 'houses free',
    ocupada: 'is not free on those dates',
    ninguna: 'None of the houses are free on those dates',
    alterna: 'Message us and we will suggest nearby dates.',
    caben: 'for',
    huespedes: 'guests',
    escribir: 'Message us on WhatsApp',
    error: 'We could not check the calendar right now.',
    errorPie: 'Message us and we will confirm by hand in a few minutes.',
    noches: 'nights',
    noche: 'night',
    saludo: 'Hi, I would like to book'
  };

  var $ = function (id) { return document.getElementById(id); };

  /* ── Fotos ───────────────────────────────────────────────────────
     Los huecos se rellenan desde un archivo aparte para que cambiar una
     foto no obligue a tocar el HTML. Si el archivo no está todavía, los
     huecos se quedan con su color de fondo y la página se ve entera. */
  function fotos() {
    var base = document.documentElement.lang === 'en' ? '../' : '';
    fetch(base + 'assets/fotos.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (mapa) {
        if (!mapa) return;
        document.querySelectorAll('[data-foto]').forEach(function (el) {
          var f = mapa[el.getAttribute('data-foto')];
          if (f) el.style.backgroundImage = 'url("' + base + f + '")';
        });
      })
      .catch(function () { /* sin fotos la página sigue en pie */ });
  }

  /* ── Reseñas ─────────────────────────────────────────────────────
     Las del HTML son el respaldo: si la hoja responde, se sustituyen.
     Así el sitio nunca sale sin reseñas, ni cuando el script falla. */
  function resenas() {
    var pista = $('lista-resenas');
    if (!pista) return;
    var en = document.documentElement.lang === 'en';
    carrusel(pista);
    if (!DISPONIBILIDAD) return;
    // Si la hoja de reseñas tiene al menos tres, sustituyen a las del HTML
    // (reseñas reales de Aloha Punta en Airbnb). Columnas opcionales de la
    // hoja: fecha (AAAA-MM-DD) y estrellas.
    fetch(DISPONIBILIDAD + '?accion=resenas')
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok || !d.resenas || d.resenas.length < 3) return;
        var colores = ['#C9A27E', '#8FA39A', '#B98E7A', '#9C8FB0', '#C2A46B', '#7F9BB0'];
        var verif = pista.querySelector('.verif');
        verif = verif ? verif.outerHTML : '';
        pista.innerHTML = d.resenas.slice(0, 12).map(function (r, i) {
          var n = r.nombre || (en ? 'Guest' : 'Huésped');
          var est = Math.max(1, Math.min(5, Number(r.estrellas) || 5));
          return '<article class="ab-tarjeta"><header>' +
            '<span class="ab-avatar" style="background:' + colores[i % colores.length] + '" aria-hidden="true">' + esc(n.charAt(0)) + '</span>' +
            '<span class="ab-quien"><b>' + esc(n) + '</b>' + (r.fecha ? '<time>' + esc(r.fecha) + '</time>' : (r.lugar ? '<time>' + esc(r.lugar) + '</time>' : '')) + '</span>' +
            '<span class="ab-marca" aria-hidden="true">airbnb</span></header>' +
            '<div class="ab-estrellas"><span role="img" aria-label="' + est + (en ? ' out of 5 stars' : ' de 5 estrellas') + '">' +
            '★★★★★'.slice(0, est) + '</span>' + verif + '</div>' +
            '<p class="ab-texto">' + esc(r.texto) + '</p>' +
            '<button type="button" class="ab-mas" hidden>' + (en ? 'Read more' : 'Leer más') + '</button></article>';
        }).join('');
        carrusel(pista);
      })
      .catch(function () { /* se quedan las del HTML */ });
  }

  // Flechas, "Leer más" solo donde el texto está cortado.
  function carrusel(pista) {
    var caja = pista.parentNode;
    var prev = caja.querySelector('.ab-prev'), next = caja.querySelector('.ab-next');
    function paso() {
      var t = pista.querySelector('.ab-tarjeta');
      return t ? t.getBoundingClientRect().width + 16 : pista.clientWidth;
    }
    function estado() {
      if (prev) prev.disabled = pista.scrollLeft <= 4;
      if (next) next.disabled = pista.scrollLeft + pista.clientWidth >= pista.scrollWidth - 4;
    }
    if (prev && !prev.dataset.listo) {
      prev.dataset.listo = next.dataset.listo = '1';
      prev.addEventListener('click', function () { pista.scrollBy({ left: -paso(), behavior: 'smooth' }); });
      next.addEventListener('click', function () { pista.scrollBy({ left: paso(), behavior: 'smooth' }); });
      pista.addEventListener('scroll', estado, { passive: true });
      window.addEventListener('resize', estado);
    }
    pista.querySelectorAll('.ab-tarjeta').forEach(function (t) {
      var p = t.querySelector('.ab-texto'), b = t.querySelector('.ab-mas');
      if (!p || !b) return;
      b.hidden = p.scrollHeight <= p.clientHeight + 2;
      b.onclick = function () {
        var abierta = t.classList.toggle('abierta');
        b.textContent = abierta ? (document.documentElement.lang === 'en' ? 'Read less' : 'Leer menos')
                                : (document.documentElement.lang === 'en' ? 'Read more' : 'Leer más');
      };
    });
    estado();
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  /* ── Fechas ──────────────────────────────────────────────────────── */
  function hoy() { return new Date().toISOString().slice(0, 10); }

  function masUnDia(iso) {
    var p = iso.split('-');
    return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2] + 1)).toISOString().slice(0, 10);
  }

  /** Las noches de una estancia: la de salida no cuenta, esa ya está libre. */
  function nochesEntre(a, b) {
    var fuera = [];
    for (var d = a; d < b; d = masUnDia(d)) fuera.push(d);
    return fuera;
  }

  function formatea(iso) {
    var p = iso.split('-');
    var f = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    return f.toLocaleDateString(ES ? 'es-MX' : 'en-US',
      { day: 'numeric', month: 'short', timeZone: 'UTC' });
  }

  /* ── WhatsApp ────────────────────────────────────────────────────── */
  function enlaceWa(texto) {
    return 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(texto);
  }

  function mensaje(casa, a, b, g) {
    var partes = [T.saludo];
    if (casa) partes.push(CASAS[casa] ? CASAS[casa].nombre : casa);
    if (a && b) partes.push((ES ? 'del ' : 'from ') + formatea(a) +
      (ES ? ' al ' : ' to ') + formatea(b));
    if (g) partes.push((ES ? 'para ' : 'for ') + g + ' ' + T.huespedes);
    return partes.join(' ') + '.';
  }

  /* ── Buscador ────────────────────────────────────────────────────── */
  function buscador() {
    var form = $('buscador');
    if (!form) return;

    var llegada = $('llegada'), salida = $('salida'), caja = $('respuesta');
    llegada.min = hoy();
    salida.min = masUnDia(hoy());
    llegada.addEventListener('change', function () {
      if (llegada.value) {
        salida.min = masUnDia(llegada.value);
        if (salida.value && salida.value <= llegada.value) salida.value = '';
      }
    });

    // Los botones de cada tarjeta preseleccionan la casa y suben al buscador,
    // en vez de abrir otro formulario que habría que mantener por duplicado.
    document.querySelectorAll('[data-casa]').forEach(function (b) {
      b.addEventListener('click', function () {
        $('casa').value = b.getAttribute('data-casa');
        document.querySelector('.portada').scrollIntoView({ behavior: 'smooth' });
        setTimeout(function () { llegada.focus(); }, 500);
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var casa = $('casa').value, a = llegada.value, b = salida.value,
          g = +$('huespedes').value;

      if (!a || !b) return pinta(T.faltan, false);
      if (b <= a) return pinta(T.orden, false);
      if (a < hoy()) return pinta(T.pasado, false);

      pinta(T.buscando, false, true);
      consulta(casa)
        .then(function (d) { resuelve(d, casa, a, b, g); })
        .catch(function () {
          // Si no hay calendario de ninguna forma, el huésped no se puede
          // quedar sin salida: se le ofrece WhatsApp y lo confirmamos a mano.
          if (!DISPONIBILIDAD) return directo(casa, a, b, g);
          pinta('<b>' + T.error + '</b><br>' + T.errorPie, true,
            false, mensaje(casa, a, b, g));
        });
    });

    // Primero el Apps Script (en vivo); si falla, assets/ocupadas.json, que
    // sale de los .ics con tools/ical_a_json.py. Devuelve la misma forma.
    function consulta(casa) {
      var vivo = DISPONIBILIDAD
        ? fetch(DISPONIBILIDAD + '?casa=' + encodeURIComponent(casa || 'todas'))
            .then(function (r) { return r.json(); })
            .then(function (d) { if (!d.ok) throw new Error(d.error || ''); return d; })
        : Promise.reject(new Error('sin calendario'));
      return vivo.catch(function () {
        var base = document.documentElement.lang === 'en' ? '../' : '';
        return fetch(base + 'assets/ocupadas.json', { cache: 'no-cache' })
          .then(function (r) { if (!r.ok) throw new Error('sin respaldo'); return r.json(); })
          .then(function (j) {
            return casa ? { ok: true, ocupadas: j.casas[casa] || [] }
                        : { ok: true, casas: j.casas };
          });
      });
    }

    function resuelve(d, casa, a, b, g) {
      var noches = nochesEntre(a, b);
      var cuantas = noches.length;
      var sufijo = ' · ' + cuantas + ' ' + (cuantas === 1 ? T.noche : T.noches);

      function libre(ocupadas) {
        return !noches.some(function (n) { return ocupadas.indexOf(n) >= 0; });
      }

      if (casa) {
        var ok = libre(d.ocupadas || []);
        var nom = CASAS[casa].nombre;
        if (ok) {
          pinta('<b>' + nom + ' ' + T.libre + '</b>' + sufijo, false, false,
            mensaje(casa, a, b, g));
        } else {
          pinta('<b>' + nom + ' ' + T.ocupada + '.</b><br>' + T.alterna, true,
            false, mensaje(casa, a, b, g));
        }
        return;
      }

      var disponibles = Object.keys(CASAS).filter(function (s) {
        var o = (d.casas && d.casas[s]) || [];
        if (o.error) return false;
        return CASAS[s].max >= g && libre(o);
      });

      if (!disponibles.length) {
        pinta('<b>' + T.ninguna + sufijo + '.</b><br>' + T.alterna, true, false,
          mensaje('', a, b, g));
        return;
      }
      var nombres = disponibles.map(function (s) { return CASAS[s].nombre; });
      pinta('<b>' + nombres.length + ' ' + T.libres + sufijo + '</b><br>' +
        nombres.join(' · ') + ' — ' + T.caben + ' ' + g + ' ' + T.huespedes,
        false, false, mensaje(disponibles.length === 1 ? disponibles[0] : '', a, b, g));
    }

    function directo(casa, a, b, g) {
      window.open(enlaceWa(mensaje(casa, a, b, g)), '_blank', 'noopener');
    }

    function pinta(html, ocupado, cargando, textoWa) {
      caja.className = 'respuesta puesta';
      var acciones = textoWa
        ? '<div class="acciones"><a class="boton" target="_blank" rel="noopener" href="' +
          enlaceWa(textoWa) + '">' + T.escribir + '</a></div>'
        : '';
      caja.innerHTML = '<div class="aviso' + (ocupado ? ' ocupado' : '') + '">' +
        html + acciones + '</div>';
      if (cargando) caja.firstChild.style.opacity = '.7';
    }
  }

  /* ── WhatsApp suelto ─────────────────────────────────────────────── */
  function enlacesWa() {
    ['wa-cierre', 'wa-flotante'].forEach(function (id) {
      var el = $(id);
      if (el) el.href = enlaceWa(T.saludo + '.');
    });
  }

  /* ── Aparición al desplazar ──────────────────────────────────────── */
  function aparicion() {
    var piezas = document.querySelectorAll('.oculto');
    if (!('IntersectionObserver' in window)) {
      piezas.forEach(function (p) { p.classList.remove('oculto'); });
      return;
    }
    piezas.forEach(function (p) { p.classList.add('aparece'); });
    var ojo = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('visible');
        ojo.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: .05 });
    piezas.forEach(function (p) { ojo.observe(p); });
  }

  /* ── Arranque ────────────────────────────────────────────────────── */
  var anio = $('anio');
  if (anio) anio.textContent = new Date().getFullYear();
  fotos();
  resenas();
  buscador();
  enlacesWa();
  aparicion();
})();
