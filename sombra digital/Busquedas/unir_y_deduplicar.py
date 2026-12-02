"""Une los CSV exportados de las bases de datos y elimina duplicados.

Uso (desde cualquier carpeta):
    python unir_y_deduplicar.py                 # lee los CSV de la carpeta del script
    python unir_y_deduplicar.py --entrada RUTA --salida RUTA

Nombre de los archivos de entrada: <Base>_<Consulta>_...csv, por ejemplo Scopus_Q1_v2_2026-10-27.csv.
Bases reconocidas: Scopus, WoS, IEEE, ACM. Están probados con datos reales Scopus e IEEE Xplore (CSV de «Export»);
los de WoS y ACM usan los nombres de columna habituales y deben comprobarse con el primer export.

Se eliminan solo los duplicados exactos (mismo DOI, mismo EID/UT, o mismo título, año y revista).
Los de título igual pero distinta revista o año se marcan en la columna posible_duplicado_de y se conservan.
Genera: Registros_unidos.csv, Rayyan_import.csv, Duplicados_eliminados.csv y Resumen_union.md.
"""
import argparse, csv, re, sys, unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

csv.field_size_limit(10 ** 8)
SALIDAS = ('Registros_unidos.csv', 'Rayyan_import.csv', 'Duplicados_eliminados.csv')

BASES = {'scopus': 'Scopus', 'wos': 'Web of Science', 'webofscience': 'Web of Science',
         'ieee': 'IEEE Xplore', 'acm': 'ACM DL'}
# campo canónico -> columnas posibles (la primera que exista)
MAPAS = {
    'Scopus': {'title': ['Title'], 'authors': ['Authors'], 'year': ['Year'], 'journal': ['Source title'], 'volume': ['Volume'],
               'issue': ['Issue'], 'issn': ['ISSN'], 'publisher': ['Publisher'], 'doi': ['DOI'], 'abstract': ['Abstract'],
               'keywords': ['Author Keywords', 'Index Keywords'], 'doc_type': ['Document Type'],
               'language': ['Language of Original Document'], 'url': ['Link'], 'id_origen': ['EID'],
               'page_start': ['Page start'], 'page_end': ['Page end'], 'art_no': ['Art. No.'], 'affiliations': ['Affiliations'], 'cited_by': ['Cited by']},
    'Web of Science': {'title': ['Article Title', 'TI'], 'authors': ['Authors', 'AU'], 'year': ['Publication Year', 'PY'],
                       'journal': ['Source Title', 'SO'], 'volume': ['Volume', 'VL'], 'issue': ['Issue', 'IS'],
                       'issn': ['ISSN', 'SN'], 'publisher': ['Publisher', 'PU'], 'doi': ['DOI', 'DI'], 'abstract': ['Abstract', 'AB'],
                       'keywords': ['Author Keywords', 'DE'], 'doc_type': ['Document Type', 'DT'], 'language': ['Language', 'LA'],
                       'url': [], 'id_origen': ['UT (Unique WOS ID)', 'UT'], 'page_start': ['Start Page', 'BP'], 'page_end': ['End Page', 'EP']},
    'IEEE Xplore': {'title': ['Document Title'], 'authors': ['Authors'], 'year': ['Publication Year'], 'journal': ['Publication Title'],
                    'volume': ['Volume'], 'issue': ['Issue'], 'issn': ['ISSN'], 'publisher': ['Publisher'], 'doi': ['DOI'],
                    'abstract': ['Abstract'], 'keywords': ['Author Keywords'], 'doc_type': ['Document Identifier'], 'language': [],
                    'url': ['PDF Link'], 'id_origen': ['DOI'], 'page_start': ['Start Page'], 'page_end': ['End Page'],
                    'affiliations': ['Author Affiliations'], 'cited_by': ['Article Citation Count']},
    'ACM DL': {'title': ['Title', 'title'], 'authors': ['Authors', 'Author', 'author'], 'year': ['Year', 'Publication Year', 'year'],
               'journal': ['Journal', 'Booktitle', 'Source', 'journal', 'booktitle'], 'volume': ['Volume', 'volume'], 'issue': ['Issue', 'number'],
               'issn': ['ISSN'], 'publisher': ['Publisher', 'publisher'], 'doi': ['DOI', 'doi'], 'abstract': ['Abstract', 'abstract'],
               'keywords': ['Keywords', 'keywords'], 'doc_type': ['Type', 'type'], 'language': [], 'url': ['URL', 'url'],
               'id_origen': ['DOI', 'doi'], 'page_start': ['Pages', 'pages'], 'page_end': []},
}
TIPOS_OK = {'article', 'conference paper', 'review', 'short survey', 'proceedings paper', 'journal article', 'conferences',
            'journals', 'early access', 'article; early access', 'article; proceedings paper', 'research-article'}
SEMILLAS = {  # DOI -> id (ver hoja Extraccion)
    '10.1109/vtc2025-spring65109.2025.11174739': 'S01', '10.1109/mswim67937.2025.11308772': 'S02', '10.5220/0013375000003941': 'S03',
    '10.1145/3551663.3558686': 'S04', '10.7717/peerj-cs.1676': 'S05', '10.3390/smartcities9010012': 'S06',
    '10.1016/j.eswa.2022.116830': 'S07', '10.24963/ijcai.2018/505': 'S08', '10.52825/scp.v6i.2619': 'S10',
    '10.3390/data3040067': 'S11', '10.5220/0009594501370144': 'S12', '10.5220/0009594500002550': 'S12'}
SEMILLAS_TITULO = {'diffusionconvolutionalrecurrentneuralnetworkdatadriventrafficforecasting': 'S09'}


def norm_doi(s):
    s = (s or '').strip().lower()
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', s)


def norm_titulo(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]', '', s)


def a_entero(s):
    m = re.search(r'(19|20)\d\d', s or '')
    return int(m.group(0)) if m else None


def leer(path, base):
    with open(path, encoding='utf-8-sig', newline='') as f:
        muestra = f.readline(); f.seek(0)
        delim = '\t' if muestra.count('\t') > muestra.count(',') else ','
        filas = list(csv.DictReader(f, delimiter=delim))
    cols = filas[0].keys() if filas else []
    mapa = MAPAS[base]
    elegido = {}
    for campo, cands in mapa.items():
        elegido[campo] = next((c for c in cands if c in cols), None)
    if not elegido['title']:
        print(f'  AVISO {path.name}: no se encontró la columna de título. Columnas: {list(cols)[:12]}...')
        return []
    out = []
    for fila in filas:
        g = lambda k: (fila.get(elegido[k]) or '').strip() if elegido.get(k) else ''
        kw = g('keywords')
        tipo = g('doc_type')
        if base == 'IEEE Xplore':  # Document Identifier: «IEEE Conferences», «IEEE Journals», «IET Conferences»...
            tipo = 'Conference paper' if 'Conferences' in tipo else 'Article' if 'Journals' in tipo else tipo
        if base == 'Scopus' and not kw:
            kw = (fila.get('Index Keywords') or '').strip()
        pag = '-'.join(x for x in (g('page_start'), g('page_end')) if x) or g('art_no')
        out.append(OrderedDict(title=g('title'), authors=g('authors'), year=g('year'), journal=g('journal'), volume=g('volume'),
                               issue=g('issue'), pages=pag, issn=g('issn'), publisher=g('publisher'), doi=norm_doi(g('doi')),
                               abstract=g('abstract'), keywords=kw, doc_type=tipo, language=g('language'),
                               url=g('url'), id_origen=g('id_origen'), affiliations=g('affiliations'), cited_by=g('cited_by')))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    aqui = Path(__file__).resolve().parent
    ap.add_argument('--entrada', default=str(aqui)); ap.add_argument('--salida', default=str(aqui))
    a = ap.parse_args()
    ent, sal = Path(a.entrada), Path(a.salida)
    archivos = sorted(p for p in ent.glob('*.csv') if p.name not in SALIDAS and not p.name.startswith(('Resumen', 'Registros_')))
    registros, leidos = [], Counter()
    for p in archivos:
        m = re.match(r'^([A-Za-z]+)_(Q\d+[a-z]?)_', p.name)
        if not m or m.group(1).lower() not in BASES:
            print(f'  Se omite {p.name}: el nombre debe ser <Base>_<Consulta>_...csv'); continue
        base, q = BASES[m.group(1).lower()], m.group(2).upper()
        for r in leer(p, base):
            r['base'], r['consulta'], r['archivo'] = base, q, p.name
            registros.append(r)
        leidos[(base, q)] = sum(1 for r in registros if r['archivo'] == p.name)
    # --- deduplicación
    unicos, por_doi, por_titulo, quitados = [], {}, {}, []
    for r in registros:
        tk, yr = norm_titulo(r['title']), a_entero(r['year'])
        destino, motivo = None, ''
        es_portada = (r['doc_type'] or '').strip().lower() == 'conference review'  # encabezados de actas: no se fusionan por título
        if r['doi'] and r['doi'] in por_doi:
            destino, motivo = por_doi[r['doi']], 'mismo DOI'
        elif r['id_origen'] and any(u['id_origen'] == r['id_origen'] and u['base'] == r['base'] for u in por_titulo.get(tk, [])):
            destino, motivo = next(u for u in por_titulo[tk] if u['id_origen'] == r['id_origen'] and u['base'] == r['base']), 'mismo identificador de la base (EID/UT)'
        elif tk and len(tk) >= 20 and not es_portada:
            for u in por_titulo.get(tk, []):
                if yr == a_entero(u['year']) and norm_titulo(r['journal']) == norm_titulo(u['journal']):
                    destino, motivo = u, 'mismo título, año y revista'; break
        r['sospechas'] = []
        if destino is None and tk and len(tk) >= 20 and not es_portada:
            r['sospechas'] = [u for u in por_titulo.get(tk, []) if (yr is None or a_entero(u['year']) is None or abs(yr - a_entero(u['year'])) <= 1)]
        if destino is None:
            r['bases'], r['consultas'], r['ids_origen'], r['n_apariciones'] = {r['base']}, {r['consulta']}, {r['id_origen']}, 1
            unicos.append(r); por_titulo.setdefault(tk, []).append(r)
            if r['doi']: por_doi[r['doi']] = r
        else:
            destino['bases'].add(r['base']); destino['consultas'].add(r['consulta']); destino['ids_origen'].add(r['id_origen'])
            destino['n_apariciones'] += 1
            if len(r['abstract']) > len(destino['abstract']): destino['abstract'] = r['abstract']
            if not destino['doi'] and r['doi']: destino['doi'] = r['doi']; por_doi[r['doi']] = destino
            quitados.append((r, destino, motivo))
    # --- columnas derivadas y claves
    for i, r in enumerate(unicos, start=1):
        r['key'] = f'R{i:04d}'
    for r in unicos:
        for u in r.get('sospechas', []):
            r.setdefault('posible_dup', set()).add(u['key']); u.setdefault('posible_dup', set()).add(r['key'])
    for r in unicos:
        r['posible_dup_txt'] = ', '.join(sorted(r.get('posible_dup', [])))
    for r in unicos:
        r['semilla'] = SEMILLAS.get(r['doi']) or SEMILLAS_TITULO.get(norm_titulo(r['title']), '')
        tipo = (r['doc_type'] or '').strip().lower()
        r['tipo_para_IC1'] = 'Tipo admitido' if (not tipo or tipo in TIPOS_OK) else 'Revisar tipo (EC1)'
        r['bases_txt'], r['consultas_txt'] = '; '.join(sorted(r['bases'])), '; '.join(sorted(r['consultas']))
        r['notes'] = f"Consultas: {r['consultas_txt']} | Tipo: {r['doc_type']}" + (f" | Semilla: {r['semilla']}" if r['semilla'] else '') + (f" | Posible duplicado de: {r['posible_dup_txt']}" if r['posible_dup_txt'] else '')
    # --- salidas
    completo = ['key', 'title', 'authors', 'year', 'journal', 'volume', 'issue', 'pages', 'doi', 'abstract', 'keywords', 'doc_type',
                'tipo_para_IC1', 'language', 'bases_txt', 'consultas_txt', 'n_apariciones', 'semilla', 'posible_dup_txt', 'url', 'issn', 'publisher', 'affiliations', 'cited_by']
    nombres = {'posible_dup_txt': 'posible_duplicado_de', 'bases_txt': 'bases', 'consultas_txt': 'consultas', 'doc_type': 'tipo_documento', 'language': 'idioma'}
    with open(sal / 'Registros_unidos.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow([nombres.get(c, c) for c in completo])
        for r in unicos: w.writerow([r.get(c, '') for c in completo])
    rayyan = ['key', 'title', 'authors', 'journal', 'issn', 'volume', 'issue', 'pages', 'year', 'publisher', 'url', 'abstract', 'notes', 'doi', 'keywords']
    with open(sal / 'Rayyan_import.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(rayyan)
        for r in unicos: w.writerow([r.get(c, '') for c in rayyan])
    with open(sal / 'Duplicados_eliminados.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['base', 'consulta', 'id_origen', 'titulo', 'año', 'se_conserva_como', 'motivo'])
        for r, d, mot in quitados: w.writerow([r['base'], r['consulta'], r['id_origen'], r['title'], r['year'], d['key'], mot])
    # --- resumen
    tot = len(registros)
    L = ['# Resumen de la unión de registros', '', '| Base | Consulta | Registros leídos |', '|---|---|---|']
    for (b, q), n in sorted(leidos.items()): L.append(f'| {b} | {q} | {n} |')
    L += ['', f'- Registros leídos (total): **{tot}**', f'- Duplicados eliminados: **{len(quitados)}**', f'- Registros únicos: **{len(unicos)}**',
          '', 'Motivos de los duplicados: ' + ', '.join(f'{k} = {v}' for k, v in Counter(m for _, _, m in quitados).items()),
          '', 'Tipos de documento de los registros únicos:']
    for k, v in Counter(r['doc_type'] or '(vacío)' for r in unicos).most_common(): L.append(f'- {k}: {v}')
    rev = sum(1 for r in unicos if r['tipo_para_IC1'].startswith('Revisar'))
    sosp = sum(1 for r in unicos if r['posible_dup_txt'])
    L += ['', f'- Registros marcados como posible duplicado (mismo título, distinta revista o año): **{sosp}**. No se eliminan: revísalos al cribar (criterio EC4).']
    L += ['', f"- Marcados «Revisar tipo (EC1)»: **{rev}** (no se eliminan; se decide al cribar)",
          f"- Semillas presentes: {', '.join(sorted(r['semilla'] for r in unicos if r['semilla'])) or 'ninguna'}",
          '', 'Para el diagrama PRISMA: registros identificados = total leído; duplicados eliminados = la cifra de arriba.']
    (sal / 'Resumen_union.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
