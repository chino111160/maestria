"""Marca, para cada registro de Texto_completo_lista.csv, si hay PDF de acceso abierto (OpenAlex, por DOI).

Uso: python oa_texto_completo.py
No descarga ningún archivo: solo consulta metadatos (estado OA y enlaces) y añade las columnas
oa_estado, oa_pdf y oa_pagina a Texto_completo_lista.csv.
"""
import csv, json, re, sys, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

csv.field_size_limit(10 ** 8)
aqui = Path(__file__).resolve().parent
f = aqui / 'Texto_completo_lista.csv'
filas = list(csv.DictReader(open(f, encoding='utf-8-sig', newline='')))
cab = [c for c in filas[0].keys() if not c.startswith('oa_')] + ['oa_estado', 'oa_pdf', 'oa_pagina']


def doi_de(s):
    m = re.search(r'10\.\d{4,9}/[^\s]+', s or '')
    return m.group(0).lower().rstrip('.,;') if m else ''


dois = {i: doi_de(r['DOI_o_enlace']) for i, r in enumerate(filas)}
unicos = sorted({d for d in dois.values() if d})
info = {}
for k in range(0, len(unicos), 40):
    lote = unicos[k:k + 40]
    filtro = 'doi:' + '|'.join('https://doi.org/' + d for d in lote)
    url = 'https://api.openalex.org/works?' + urllib.parse.urlencode({'filter': filtro, 'per_page': 50, 'select': 'doi,open_access,best_oa_location'}, safe=':/|,')
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'tesis-revision-sistematica/1.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                datos = json.load(r)
            break
        except Exception as e:
            datos = {'results': []}; time.sleep(2)
    for w in datos.get('results', []):
        d = doi_de(w.get('doi'))
        oa = w.get('open_access') or {}
        loc = w.get('best_oa_location') or {}
        info[d] = (oa.get('oa_status') or ('closed' if not oa.get('is_oa') else 'oa'), loc.get('pdf_url') or '', loc.get('landing_page_url') or oa.get('oa_url') or '')
sal = []
for i, r in enumerate(filas):
    d = dois[i]
    est, pdf, pag = info.get(d, ('sin DOI' if not d else 'no encontrado', '', ''))
    r.update(oa_estado=est, oa_pdf=pdf, oa_pagina=pag); sal.append(r)
with open(f, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cab); w.writeheader(); w.writerows(sal)
c = Counter(r['oa_estado'] for r in sal)
print(len(sal), 'registros;', len(unicos), 'DOI únicos')
print(dict(c))
print('con PDF directo:', sum(1 for r in sal if r['oa_pdf']), '| con página OA:', sum(1 for r in sal if r['oa_pagina']))
print('Incluir con PDF:', sum(1 for r in sal if r['oa_pdf'] and r['decision_T/A'] == 'Incluir'), 'de', sum(1 for r in sal if r['decision_T/A'] == 'Incluir'))
