"""Intenta bajar, desde OTRAS copias de acceso abierto (repositorios, arXiv, PMC...), los PDF que fallaron en descargar_oa.py.

Consulta en OpenAlex todas las ubicaciones OA de cada DOI y prueba las que no son el enlace ya fallido ni un editor que bloquea
descargas automáticas. Mismas salvaguardas que descargar_oa.py (solo http(s), %PDF, 60 MB, nada se abre ni ejecuta). No salta
ninguna protección: si el servidor rechaza la petición, se deja.
"""
import csv, json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

csv.field_size_limit(10 ** 8)
aqui = Path(__file__).resolve().parent
dest = aqui.parent / 'Referencias_PDF' / 'texto_completo'
L = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
reg = L(aqui / 'Descarga_oa_registro.csv'); lista = {r['ID']: r for r in L(aqui / 'Texto_completo_lista.csv')}
fallidos = [r for r in reg if r['estado'] not in ('ok', 'ya existía')]
BLOQ = ('mdpi.com',)
MAX = 60 * 1024 * 1024


def doi_de(s):
    m = re.search(r'10\.\d{4,9}/[^\s]+', s or ''); return m.group(0).lower().rstrip('.,;') if m else ''


def ubicaciones(doi):
    url = 'https://api.openalex.org/works/' + urllib.parse.quote('https://doi.org/' + doi, safe=':/') + '?select=locations'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'tesis-revision-sistematica/1.0'})
        with urllib.request.urlopen(req, timeout=40) as r: return json.load(r).get('locations') or []
    except Exception: return []


def intentar(r):
    i = r['ID']; doi = doi_de(lista[i]['DOI_o_enlace'])
    if not doi: return i, 'sin DOI', 0, ''
    cands = []
    for l in ubicaciones(doi):
        u = l.get('pdf_url') or ''
        if l.get('is_oa') and u.startswith(('http://', 'https://')) and u != r['url'] and not any(b in urlparse(u).netloc for b in BLOQ) and u not in cands: cands.append(u)
    for u in cands[:4]:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (tesis-revision-sistematica)', 'Accept': 'application/pdf,*/*'})
            with urllib.request.urlopen(req, timeout=40) as resp: datos = resp.read(MAX + 1)
            if len(datos) <= MAX and datos.startswith(b'%PDF'):
                (dest / f'{i}.pdf').write_bytes(datos); return i, 'ok', len(datos), u
        except Exception: continue
    return i, ('sin otra copia' if not cands else 'las otras copias fallaron'), 0, ''


with ThreadPoolExecutor(max_workers=5) as ex: res = list(ex.map(intentar, fallidos))
with open(aqui / 'Descarga_oa_alt_registro.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh); w.writerow(['ID', 'estado', 'bytes', 'url']); w.writerows(res)
ok = {i for i, e, b, u in res if e == 'ok'}
filas = L(aqui / 'Texto_completo_lista.csv')
for r in filas:
    if r['ID'] in ok: r['PDF_obtenido'] = f"Referencias_PDF/texto_completo/{r['ID']}.pdf"
with open(aqui / 'Texto_completo_lista.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
from collections import Counter
print(len(fallidos), 'fallidos;', Counter(e for _, e, _, _ in res), '| MB:', round(sum(b for _, _, b, _ in res) / 1e6, 1))
