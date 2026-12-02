"""Prepara los registros unidos para el cribado de título y resumen.

Lee Registros_unidos.csv (salida de unir_y_deduplicar.py) y genera:
  Cribado_priorizado.csv           todos los registros, ordenados por relevancia sugerida, con las señales que la justifican
  Rayyan_import_priorizado.csv     lo mismo en formato Rayyan (la nota lleva relevancia, capa y señales)
  Rayyan_palabras_resaltado.txt    términos para el resaltado de Rayyan (incluir en verde, excluir en rojo)

IMPORTANTE: es una ayuda para ordenar, no un criterio de exclusión. Ningún registro se elimina:
la decisión de incluir o excluir la toma el revisor al leer título y resumen.
"""
import csv, re, sys, argparse
from collections import Counter
from pathlib import Path

csv.field_size_limit(10 ** 8)

CTRL = r"traffic[- ]signals?|traffic[- ]lights?|signal timing|signal control|signali[sz]ed intersections?|signal phase|signal plan|adaptive signal|\batsc\b|\btsc\b|green time|phase timing|intersection control"
DT = r"digital twins?|digital shadows?|co-?simulation|virtual replica|cyber-physical"
VIS = r"computer vision|object detection|\byolo|\bvideo|camera|vehicle detection|vehicle tracking|image"
FUS = r"data fusion|sensor fusion|multi-?source|heterogeneous data|floating car|probe data|crowdsourc|google (maps|traffic)|multi-?modal data|bayesian"
SIM = r"\bsumo\b|vissim|aimsun|simulat|field test|real-world|real world|case study|deployment|deployed|testbed|hardware-in-the-loop"
METRICA = r"delay|waiting time|travel time|queue|emission|throughput|fuel"
PCT = r"\d+(\.\d+)?\s?%"
NEG_FUERA = r"air traffic|ramp metering|railway|network traffic|data traffic|web traffic|packet|wireless sensor|\b5g\b|blockchain"
NEG_VIA = r"freeway|highway"
LOC = r"cuenca|ecuador|latin america|south america"

RESALTAR_INCLUIR = ["traffic signal", "traffic light", "signal timing", "adaptive signal", "digital twin", "digital shadow", "computer vision",
                    "object detection", "YOLO", "data fusion", "multi-source", "heterogeneous data", "SUMO", "reinforcement learning",
                    "delay", "waiting time", "travel time", "emission", "Cuenca", "Ecuador"]
RESALTAR_EXCLUIR = ["air traffic", "ramp metering", "railway", "network traffic", "packet", "wireless sensor", "5G", "blockchain",
                    "freeway", "highway", "pedestrian", "bus", "autonomous vehicle", "platoon"]


def buscar(pat, txt):
    return re.search(pat, txt) is not None


def evaluar(r):
    titulo = (r['title'] or '').lower()
    resto = ' '.join([(r['abstract'] or ''), (r['keywords'] or '')]).lower()
    todo = titulo + ' ' + resto
    senales, pts = [], 0
    ctrl_t, ctrl_r = buscar(CTRL, titulo), buscar(CTRL, resto)
    if ctrl_t: pts += 4; senales.append('control semafórico (título)')
    elif ctrl_r: pts += 2; senales.append('control semafórico (resumen)')
    nucleo = []
    for nombre, pat in (('gemelo/sombra digital', DT), ('visión', VIS), ('fusión/APIs', FUS)):
        if buscar(pat, titulo): pts += 2; nucleo.append(nombre + ' (título)')
        elif buscar(pat, resto): pts += 1; nucleo.append(nombre)
    senales += nucleo
    if buscar(PCT, resto) and buscar(METRICA, resto): pts += 1; senales.append('resultados cuantitativos')
    if buscar(SIM, todo): pts += 1; senales.append('simulación/campo')
    ecuador = 'ecuador' in (r.get('affiliations') or '').lower()
    if ecuador: pts += 2; senales.append('afiliación Ecuador')
    elif buscar(LOC, todo): pts += 1; senales.append('menciona Cuenca/Ecuador/Latam')
    avisos = []
    if buscar(NEG_FUERA, todo): pts -= 2; avisos.append('posible EC2 (fuera de tráfico urbano)')
    if buscar(NEG_VIA, todo): pts -= 1; avisos.append('autopista (¿EC2?)')
    if r['tipo_para_IC1'].startswith('Revisar'): pts -= 5; avisos.append(f"tipo «{r['tipodoc']}» (¿EC1?)")
    if r['posible_duplicado_de']: avisos.append('posible duplicado de ' + r['posible_duplicado_de'])
    if r['semilla']: avisos.append('semilla ' + r['semilla'])
    consultas = r['consultas']
    ctrl = ctrl_t or ctrl_r
    contexto = 'Q3' in consultas or 'Q4' in consultas or ecuador
    if r['tipo_para_IC1'].startswith('Revisar'):
        nivel, capa = 'Baja', 'Revisar tipo'
    elif contexto and ctrl:
        nivel, capa = ('Alta' if ctrl_t else 'Media'), 'Contexto'
    elif ctrl and (('Q1' in consultas) or (nucleo and pts >= 7)):
        nivel, capa = 'Alta', 'Núcleo'
    elif ctrl and nucleo and pts >= 4:
        nivel, capa = 'Media', 'Núcleo'
    elif ctrl_t:
        nivel, capa = 'Media', 'Dudoso (sin visión ni fusión)'
    else:
        nivel, capa = 'Baja', ''
    return nivel, pts, capa, senales, avisos


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    aqui = Path(__file__).resolve().parent
    ap.add_argument('--carpeta', default=str(aqui))
    a = ap.parse_args(); d = Path(a.carpeta)
    filas = list(csv.DictReader(open(d / 'Registros_unidos.csv', encoding='utf-8-sig', newline='')))
    for r in filas:
        r['tipodoc'] = r.get('tipo_documento', '')
    orden = {'Alta': 0, 'Media': 1, 'Baja': 2}
    for r in filas:
        r['nivel'], r['pts'], r['capa'], sen, avi = evaluar(r)
        r['senales'], r['avisos'] = '; '.join(sen), '; '.join(avi)
    filas.sort(key=lambda r: (orden[r['nivel']], -r['pts'], -(int(r['year']) if r['year'].isdigit() else 0)))
    for i, r in enumerate(filas, start=1): r['orden'] = i
    cols = ['orden', 'key', 'nivel', 'pts', 'capa', 'senales', 'avisos', 'title', 'authors', 'year', 'journal', 'doi', 'tipodoc', 'bases', 'consultas', 'abstract']
    cab = ['orden', 'key', 'relevancia_sugerida', 'puntaje', 'capa_sugerida', 'senales', 'avisos', 'title', 'authors', 'year', 'journal', 'doi', 'tipo_documento', 'bases', 'consultas', 'abstract']
    with open(d / 'Cribado_priorizado.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(cab)
        for r in filas: w.writerow([r[c] for c in cols])
    rc = ['key', 'title', 'authors', 'journal', 'issn', 'volume', 'issue', 'pages', 'year', 'publisher', 'url', 'abstract', 'notes', 'doi', 'keywords']
    with open(d / 'Rayyan_import_priorizado.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(rc)
        for r in filas:
            r['notes'] = f"[{r['nivel']} {r['pts']}] {('Capa ' + r['capa'] + ' | ') if r['capa'] else ''}{r['senales']}" + (f" | AVISOS: {r['avisos']}" if r['avisos'] else '') + f" | Consultas: {r['consultas']}"
            w.writerow([r.get(c, '') for c in rc])
    (d / 'Rayyan_palabras_resaltado.txt').write_text(
        'Resaltar en verde (incluir):\n' + '\n'.join(RESALTAR_INCLUIR) + '\n\nResaltar en rojo (excluir):\n' + '\n'.join(RESALTAR_EXCLUIR) + '\n', encoding='utf-8')
    c = Counter(r['nivel'] for r in filas)
    print('Total:', len(filas), '|', dict(c))
    print('Capa sugerida:', dict(Counter(r['capa'] or '(sin capa)' for r in filas)))
    print('Nivel x capa:', dict(Counter((r['nivel'], r['capa'] or '-') for r in filas)))
    print('Nivel x tipo:', dict(Counter((r['nivel'], 'EC1?' if r['tipo_para_IC1'].startswith('Revisar') else 'ok') for r in filas)))


if __name__ == '__main__':
    main()
