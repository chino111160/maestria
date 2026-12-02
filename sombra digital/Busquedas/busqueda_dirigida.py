"""Búsqueda dirigida (fuera de PRISMA) para confirmar los vacíos del marco comparativo (Act. 2.1).

Consulta OpenAlex con cadenas por tema y guarda título, año, revista, citas, DOI y las primeras palabras del resumen
en Busqueda_dirigida_resultados.csv. No es una revisión sistemática: sirve para comprobar si algo que el corpus de 52
estudios no contiene existe en la literatura. Fecha de ejecución en la columna `fecha`.
"""
import csv, json, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'https://api.openalex.org/works'
HEAD = {'User-Agent': 'tesis-marco-comparativo/1.0'}
FECHA = date.today().isoformat()

Q = {
 'D1 detectores modernos en trafico': '("YOLO-NAS" OR "RF-DETR" OR "RT-DETR") AND (traffic OR vehicle OR intersection)',
 'D2 ByteTrack en trafico': 'ByteTrack AND (intersection OR "traffic" ) AND (vehicle OR vehicles) AND (counting OR tracking)',
 'D3 comparacion YOLO y DETR en trafico': '(YOLOv8 OR YOLOv9 OR YOLOv10) AND (DETR OR "YOLO-NAS") AND (vehicle detection OR "vehicle counting")',
 'H1 homografia y error': 'homography AND (vehicle OR traffic) AND (camera) AND (error OR accuracy OR calibration) AND (counting OR localization OR speed)',
 'H2 calibracion de camara en interseccion': '"camera calibration" AND (intersection OR "traffic camera") AND (vehicle position OR "world coordinates" OR "speed estimation")',
 'B1 fusion bayesiana y semaforo': 'Bayesian AND "data fusion" AND ("traffic signal" OR "signal control")',
 'B2 fusion bayesiana estado de trafico': 'Bayesian AND ("data fusion" OR "multi-source" OR "multisource" OR "heterogeneous data") AND ("traffic state" OR "traffic flow" OR "traffic volume")',
 'B3 fusion de camara y API o sondas': '(Bayesian OR Kalman) AND (camera OR video) AND (probe OR crowdsourced OR "Google" OR "floating car") AND (intersection OR "traffic signal")',
 'S1 sombra digital de trafico': '"digital shadow" AND (traffic OR "traffic signal" OR intersection)',
 'S2 gemelo digital, vision y semaforo': '("digital twin" OR "digital shadow") AND "traffic signal" AND ("computer vision" OR YOLO OR camera)',
 'X1 RF-DETR': '"RF-DETR"',
 'X2 sombra digital y movilidad urbana': '("digital shadow" OR "digital shadows") AND ("urban mobility" OR "traffic" OR "intersection")',
 'X3 ciudades latinoamericanas y control semaforico': '(Quito OR Cuenca OR Bogota OR Medellin OR Lima OR Santiago OR "Sao Paulo" OR "Mexico City" OR "Buenos Aires" OR Cali OR Guayaquil) AND ("traffic signal" OR "traffic light") AND (reinforcement OR adaptive OR YOLO OR detection)',
 'L1 Latinoamerica, semaforo y vision': '(Ecuador OR Cuenca OR "Latin America" OR Colombia OR Peru OR Brazil OR Mexico) AND ("traffic signal" OR "traffic light") AND (camera OR "computer vision" OR YOLO)',
}


def get(params):
    url = BASE + '?' + urllib.parse.urlencode(params, safe='|:,()"')
    err = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=40) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(2)
    return {'error': str(err)}


def abstract(w):
    inv = w.get('abstract_inverted_index')
    if not inv:
        return ''
    pos = {}
    for pal, ps in inv.items():
        for p in ps:
            pos[p] = pal
    return ' '.join(pos[k] for k in sorted(pos))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    out = Path(__file__).resolve().parent / 'Busqueda_dirigida_resultados.csv'
    filas = []
    for k, q in Q.items():
        r = get({'search': q, 'filter': 'from_publication_date:2018-01-01', 'per-page': n, 'sort': 'relevance_score:desc'})
        if 'error' in r:
            print(k, 'ERROR', r['error']); continue
        print(f"\n## {k}: {r['meta']['count']} resultados (primeros {n})")
        for w in r['results']:
            src = ((w.get('primary_location') or {}).get('source') or {}).get('display_name') or ''
            ab = abstract(w)
            filas.append([FECHA, k, r['meta']['count'], w.get('publication_year'), w.get('type'), (w.get('title') or '').replace('\n', ' '), src,
                          w.get('cited_by_count'), w.get('doi') or '', ab[:350]])
            print(f" - {w.get('publication_year')} | {(w.get('title') or '')[:105]} | {src[:35]} | c={w.get('cited_by_count')}")
        time.sleep(1.6)
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['fecha', 'consulta', 'total_resultados', 'anio', 'tipo', 'titulo', 'fuente', 'citas', 'doi', 'resumen_inicio'])
        wr.writerows(filas)
    print('\nguardado', out, len(filas))


if __name__ == '__main__':
    main()
