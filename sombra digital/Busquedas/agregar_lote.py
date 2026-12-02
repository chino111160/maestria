"""Prepara la incorporación de un lote nuevo de registros (otra base) al cribado ya armado.

Uso:
    python agregar_lote.py --nuevo union_con_IEEE --base union_con_ACM --etiqueta IEEE

--base   carpeta cuyo Cribado_priorizado.csv es lo que YA está en la hoja Cribado (sus IDs no cambian).
--nuevo  carpeta de la unión que incluye además el lote nuevo (salida de unir_y_deduplicar.py + preparar_cribado.py).
Los registros que solo aporta el lote (sin el mismo DOI ni título en la base) reciben IDs a continuación de los
existentes. Para que la muestra del segundo revisor siga siendo el 20 % del total, se sortean los que faltan
(ceil(0,2 x total) - registros ya en la muestra) entre los nuevos, con la semilla 20261027. Genera:
  Registros_<ETIQUETA>_nuevos.csv                              filas para añadir a Cribado (orden de relevancia)
  Registros_<ETIQUETA>_nuevos_muestra.txt                      IDs sorteados para el segundo revisor
  Muestra_segundo_revisor/Muestra_complemento_<ETIQUETA>.xlsx  los registros extra del segundo revisor
  Muestra_segundo_revisor/Muestra_clave.csv                    se le añaden las filas nuevas (una sola vez)
"""
import argparse, csv, random, re, sys, unicodedata
from math import ceil
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

csv.field_size_limit(10 ** 8)
aqui = Path(__file__).resolve().parent
out = aqui / 'Muestra_segundo_revisor'


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in s if not unicodedata.combining(c)).lower())


def leer(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--nuevo', required=True); ap.add_argument('--base', required=True); ap.add_argument('--etiqueta', required=True)
    a = ap.parse_args(); et = a.etiqueta
    base = leer(aqui / a.base / 'Cribado_priorizado.csv')
    con = leer(aqui / a.nuevo / 'Cribado_priorizado.csv')
    con_reg = {r['key']: r for r in leer(aqui / a.nuevo / 'Registros_unidos.csv')}
    dois = {r['doi'].lower() for r in base if r['doi']}
    tits = {norm(r['title']) for r in base}
    # duplicado = mismo DOI; el título solo cuenta si el registro no trae DOI (un título repetido con otro DOI queda como
    # nuevo y lleva el aviso «posible duplicado de ...» para decidir EC4 al cribar)
    nuevos = [r for r in con if not (r['doi'] and r['doi'].lower() in dois) and not (not r['doi'] and norm(r['title']) in tits)]
    for i, r in enumerate(nuevos, start=len(base) + 1):
        r['id_nuevo'] = f'R{i:04d}'
    cab = ['id', 'authors', 'year', 'title', 'doi_o_enlace', 'bases', 'consultas', 'relevancia', 'puntaje', 'capa', 'senales', 'tipo_documento', 'abstract']
    with open(aqui / f'Registros_{et}_nuevos.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(cab)
        for r in nuevos:
            enlace = r['doi'] or con_reg[r['key']].get('url', '')
            w.writerow([r['id_nuevo'], r['authors'], r['year'], r['title'], enlace, r['bases'], r['consultas'], r['relevancia_sugerida'],
                        r['puntaje'], r['capa_sugerida'], '; '.join(x for x in (r['senales'], r['avisos']) if x), r['tipo_documento'], r['abstract']])
    total = len(base) + len(nuevos)
    clave = leer(out / 'Muestra_clave.csv')
    en_muestra = len(clave)
    faltan = ceil(total * 0.2) - en_muestra
    if faltan <= 0:
        print(f'La muestra ya tiene {en_muestra} registros (>= 20 % de {total}); no se vuelve a sortear.'); return
    rng = random.Random(20261027)
    extra = rng.sample(nuevos, faltan)
    wb = Workbook(); ws = wb.active; ws.title = 'Cribado_2do_revisor'
    fn = 'Arial'; borde = Border(*(Side(style='thin', color='BFBFBF'),) * 4)
    ws['A1'] = f'Cribado de título y resumen: segundo revisor (complemento {et})'; ws['A1'].font = Font(name=fn, size=14, bold=True, color='1F3A5F')
    ws['A2'] = (f'Estos registros completan la muestra del 20 % tras añadir los resultados de {et}. Mismos criterios que la muestra principal '
                '(hoja «Criterios» de Muestra_segundo_revisor.xlsx). No consultes las decisiones del primer revisor.')
    ws['A2'].font = Font(name=fn, size=9, italic=True, color='595959')
    cols = [('ID', 9), ('Título', 55), ('Resumen', 100), ('Año', 7), ('Revista o congreso', 30), ('Tipo de documento', 16), ('Decisión', 12), ('Motivo (código EC o nota)', 30)]
    for j, (t, wd) in enumerate(cols, start=1):
        c = ws.cell(row=3, column=j, value=t); c.font = Font(name=fn, size=10, bold=True, color='FFFFFF' if j < 7 else '1F1F1F')
        c.fill = PatternFill('solid', fgColor='1F3A5F' if j < 7 else 'FFE699'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = borde
        ws.column_dimensions[chr(64 + j)].width = wd
    rng.shuffle(extra)
    for i, r in enumerate(extra, start=4):
        vals = [r['id_nuevo'], r['title'], r['abstract'], int(r['year']) if r['year'].isdigit() else r['year'], r['journal'], r['tipo_documento'], None, None]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=j, value=v); c.font = Font(name=fn, size=10); c.border = borde
            c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if j in (1, 4, 7) else None)
    dv = DataValidation(type='list', formula1='"Incluir,Excluir,Duda"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'G4:G{3 + len(extra)}')
    ws.freeze_panes = 'C4'
    wb.save(out / f'Muestra_complemento_{et}.xlsx')
    pos = {r['id_nuevo']: len(base) + i for i, r in enumerate(nuevos, start=1)}
    with open(out / 'Muestra_clave.csv', 'a', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        for i, r in enumerate(extra, start=en_muestra + 1):
            w.writerow([i, r['id_nuevo'], r['relevancia_sugerida'], pos[r['id_nuevo']]])
    (aqui / f'Registros_{et}_nuevos_muestra.txt').write_text('\n'.join(r['id_nuevo'] for r in extra) + '\n', encoding='utf-8')
    from collections import Counter
    print(f'Nuevos de {et}: {len(nuevos)} | total {total} | muestra {en_muestra} -> {en_muestra + len(extra)} (20 % de {total} = {ceil(total * .2)})')
    print('Nuevos por relevancia:', dict(Counter(r['relevancia_sugerida'] for r in nuevos)), '| por tipo:', dict(Counter(r['tipo_documento'] for r in nuevos)))
    print('Muestra extra por relevancia:', dict(Counter(r['relevancia_sugerida'] for r in extra)))


if __name__ == '__main__':
    main()
