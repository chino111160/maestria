"""Genera los CSV de ACM DL (ACM_Q#_v2_2026-10-27.csv) sin la exportación de ACM.

La exportación masiva de citas de ACM DL exige cuenta Premium (edición Basic: "To export citations, you must have
Premium access"). Alternativa: los DOI de cada consulta se leyeron de las páginas de resultados (2026-10-27) y
los metadatos y resúmenes se completan desde OpenAlex. El resultado usa los nombres de columna de ACM que
reconoce unir_y_deduplicar.py.

Uso:  python acm_metadatos_openalex.py [--carpeta RUTA]
Límite: el resumen es el de OpenAlex (puede faltar o diferir del de ACM) y el tipo de documento es el de OpenAlex,
no la etiqueta de contenido de ACM (p. ej. EXTENDED-ABSTRACT); revisarlo al cribar.
"""
import argparse, csv, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

DOIS = {  # DOI de los resultados de ACM DL, 2018-2026, 2026-10-27
    'Q1': ['10.1145/3748522.3780038'],
    'Q2': ['10.1145/3746467.3801496', '10.1145/3783998.3784011', '10.1145/3700706.3700717', '10.1145/3651623.3651629',
           '10.1145/3492547.3492584', '10.1145/3702191.3703639', '10.1145/3675888.3676111', '10.1145/3769102.3774635',
           '10.1145/3640872.3640873', '10.1145/3801228.3801263', '10.1145/3674829.3675075', '10.1145/3759023.3759090',
           '10.1145/3793449.3793516'],
    'Q3': ['10.1145/3795154.3795235', '10.1145/3770854.3780308', '10.5555/3709347.3743758', '10.1145/3659154.3659159',
           '10.1145/3718391.3718427', '10.1145/3491396.3506544', '10.1145/3627673.3679605', '10.1145/3418682',
           '10.1145/3806980.3807141', '10.1145/3447556.3447565', '10.1145/3357384.3357900', '10.5555/3398761.3398777',
           '10.1145/3219819.3220096', '10.1145/3378184.3378194', '10.1145/3793449.3793516', '10.1145/3308558.3314139',
           '10.1145/3292500.3330949', '10.1145/3416012.3424632', '10.1145/3821529', '10.1145/3356470.3365532'],
    'Q4': ['10.1145/3551663.3558686', '10.1145/3479240.3488502'],
}
TIPO_ACM = {'10.1145/3748522.3780038': 'extended-abstract'}  # etiqueta vista en la página de resultados de ACM
TIPO_OA = {'article': 'Article', 'conference-paper': 'Conference Paper', 'proceedings-article': 'Conference Paper', 'review': 'Review'}
CAB = ['Title', 'Authors', 'Year', 'Booktitle', 'DOI', 'Abstract', 'Keywords', 'Type', 'URL', 'Publisher', 'Pages']


def abstract(idx):
    if not idx:
        return ''
    pos = {}
    for palabra, lugares in idx.items():
        for p in lugares:
            pos[p] = palabra
    return ' '.join(pos[k] for k in sorted(pos))


def pedir(doi):
    url = 'https://api.openalex.org/works/' + urllib.parse.quote('https://doi.org/' + doi, safe=':/')
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'tesis-revision-sistematica/1.0'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:
            time.sleep(2)
    return None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--carpeta', default=str(Path(__file__).resolve().parent))
    a = ap.parse_args()
    cache = {}
    for q, lista in DOIS.items():
        filas = []
        for doi in lista:
            if doi not in cache:
                cache[doi] = pedir(doi)
            w = cache[doi]
            if not w:
                print('  SIN METADATOS:', doi); filas.append({'Title': '', 'DOI': doi}); continue
            loc = w.get('primary_location') or {}
            src = (loc.get('source') or {})
            bib = w.get('biblio') or {}
            pag = '-'.join(x for x in (bib.get('first_page'), bib.get('last_page')) if x)
            filas.append({'Title': w.get('title') or w.get('display_name') or '',
                          'Authors': '; '.join(x['author']['display_name'] for x in w.get('authorships', [])),
                          'Year': w.get('publication_year') or '', 'Booktitle': src.get('display_name') or '', 'DOI': doi,
                          'Abstract': abstract(w.get('abstract_inverted_index')),
                          'Keywords': '; '.join(k.get('display_name', '') for k in (w.get('keywords') or [])),
                          'Type': TIPO_ACM.get(doi) or TIPO_OA.get(w.get('type'), w.get('type') or ''), 'URL': 'https://dl.acm.org/doi/' + doi,
                          'Publisher': src.get('host_organization_name') or '', 'Pages': pag})
        sal = Path(a.carpeta) / f'ACM_{q}_v2_2026-10-27.csv'
        with open(sal, 'w', encoding='utf-8-sig', newline='') as f:
            w_ = csv.DictWriter(f, fieldnames=CAB); w_.writeheader(); w_.writerows(filas)
        sin_res = sum(1 for r in filas if not r.get('Abstract'))
        print(f'{sal.name}: {len(filas)} registros, {sin_res} sin resumen')


if __name__ == '__main__':
    main()
