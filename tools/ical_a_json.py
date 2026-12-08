#!/usr/bin/env python3
"""Convierte los .ics de Airbnb en assets/ocupadas.json.

Es el respaldo del calendario: si el Apps Script no responde, el sitio usa
este archivo. Solo guarda las noches ocupadas (AAAA-MM-DD). Los .ics traen
el código de cada reserva y los últimos dígitos del teléfono del huésped;
nada de eso sale de aquí ni entra al repo.

    python3 tools/ical_a_json.py aloha-punta=ruta/aloha.ics punta-vista=ruta/vista.ics ...

Cada argumento es <slug de la casa>=<ruta al .ics o URL https>. Sin
argumentos, lee la variable de entorno CASAS_ICAL (el secreto del repo que usa
el flujo calendario.yml): {"aloha-punta": "https://…ics", …}.
"""

import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def noches(txt):
    """Las noches ocupadas de un .ics: de DTSTART (incluida) a DTEND (excluida)."""
    dias = set()
    for ev in txt.split('BEGIN:VEVENT')[1:]:
        ini = fin = None
        for linea in ev.splitlines():
            if linea.startswith('DTSTART'):
                ini = linea.split(':', 1)[1].strip()[:8]
            elif linea.startswith('DTEND'):
                fin = linea.split(':', 1)[1].strip()[:8]
        if not ini:
            continue
        a = dt.date(int(ini[:4]), int(ini[4:6]), int(ini[6:8]))
        b = dt.date(int(fin[:4]), int(fin[4:6]), int(fin[6:8])) if fin else a + dt.timedelta(days=1)
        while a < b:
            dias.add(a.isoformat())
            a += dt.timedelta(days=1)
    return sorted(dias)


def lee(origen):
    if origen.startswith('https://'):
        pet = urllib.request.Request(origen, headers={'User-Agent': 'Mozilla/5.0'})
        return urllib.request.urlopen(pet, timeout=60).read().decode('utf-8')
    return pathlib.Path(origen).read_text(encoding='utf-8')


def main(args):
    if not args and os.environ.get('CASAS_ICAL'):
        enlaces = json.loads(os.environ['CASAS_ICAL'])
        args = [f'{s}={u if isinstance(u, str) else u[0]}' for s, u in enlaces.items()]
    if not args:
        print(__doc__)
        return 1
    destino = RAIZ / 'assets' / 'ocupadas.json'
    datos = json.loads(destino.read_text(encoding='utf-8')) if destino.exists() else {}
    casas = datos.get('casas', {})
    for arg in args:
        slug, ruta = arg.split('=', 1)
        casas[slug] = noches(lee(ruta))
        print(f'  {slug}: {len(casas[slug])} noches ocupadas')
    datos = {
        '_nota': 'Respaldo del calendario, sacado de los .ics de Airbnb con '
                 'tools/ical_a_json.py. Solo fechas. Se usa si el Apps Script no responde.',
        'actualizado': dt.date.today().isoformat(),
        'casas': dict(sorted(casas.items())),
    }
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'→ {destino.relative_to(RAIZ)}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
