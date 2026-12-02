"""Descarga los PDF de acceso abierto marcados en Texto_completo_lista.csv (columna oa_pdf).

Uso: python descargar_oa.py
Guarda en ../Referencias_PDF/texto_completo/ como <ID>.pdf. Solo acepta http(s), exige que el archivo empiece con %PDF,
limita el tamaño (60 MB) y no abre ni ejecuta nada. Registra el resultado en Descarga_oa_registro.csv y rellena la
columna PDF_obtenido de Texto_completo_lista.csv.
"""
import csv, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

csv.field_size_limit(10 ** 8)
aqui = Path(__file__).resolve().parent
dest = aqui.parent / 'Referencias_PDF' / 'texto_completo'
dest.mkdir(parents=True, exist_ok=True)
f = aqui / 'Texto_completo_lista.csv'
filas = list(csv.DictReader(open(f, encoding='utf-8-sig', newline='')))
MAX = 60 * 1024 * 1024


def bajar(r):
    url = r['oa_pdf']; destino = dest / f"{r['ID']}.pdf"
    if not url.lower().startswith(('http://', 'https://')):
        return r['ID'], 'url no válida', 0, url
    if destino.exists():
        return r['ID'], 'ya existía', destino.stat().st_size, url
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (tesis-revision-sistematica; mailto:efrain.alvarado@ucuenca.edu.ec)', 'Accept': 'application/pdf,*/*'})
        with urllib.request.urlopen(req, timeout=45) as resp:
            datos = resp.read(MAX + 1)
        if len(datos) > MAX: return r['ID'], 'demasiado grande', len(datos), url
        if not datos.startswith(b'%PDF'): return r['ID'], 'no es PDF (página o acceso bloqueado)', len(datos), url
        destino.write_bytes(datos)
        return r['ID'], 'ok', len(datos), url
    except Exception as e:
        return r['ID'], 'error: ' + str(e)[:70], 0, url


cand = [r for r in filas if r['oa_pdf']]
print(len(cand), 'PDF por descargar')
with ThreadPoolExecutor(max_workers=5) as ex:
    res = list(ex.map(bajar, cand))
with open(aqui / 'Descarga_oa_registro.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh); w.writerow(['ID', 'estado', 'bytes', 'url']); w.writerows(res)
ok = {i for i, e, b, u in res if e in ('ok', 'ya existía')}
for r in filas:
    if r['ID'] in ok: r['PDF_obtenido'] = f"Referencias_PDF/texto_completo/{r['ID']}.pdf"
with open(f, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
from collections import Counter
print(Counter(e for _, e, _, _ in res)); print('MB:', round(sum(b for _, e, b, _ in res if e == 'ok') / 1e6, 1))
