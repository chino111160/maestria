"""Junta en un solo Excel los 224 registros de la muestra del segundo revisor (170 de Scopus + 3 de ACM + 51 de IEEE).

Uso: python consolidar_muestra.py
Orden = Muestra_clave.csv; los 30 primeros son la calibración. NO incluye relevancia, puntaje ni decisiones del primer revisor.
Genera Muestra_segundo_revisor/Muestra_segundo_revisor_224.xlsx (hojas Cribado_2do_revisor y Criterios).
integrar_revisor2.py lo lee igual que los archivos separados.
"""
import csv, glob, sys
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

csv.field_size_limit(10 ** 8)
aqui = Path(__file__).resolve().parent
out = aqui / 'Muestra_segundo_revisor'
L = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))

clave = L(out / 'Muestra_clave.csv')
dat = {r['key']: dict(title=r['title'], abstract=r['abstract'], year=r['year'], journal=r['journal'], tipo=r['tipo_documento'], doi=r['doi'])
       for r in L(aqui / 'Cribado_priorizado.csv')}
revista = {}
for f in glob.glob(str(aqui / 'IEEE_Q*_v2_2026-10-27.csv')):
    for r in L(f): revista[r['DOI'].lower()] = r['Publication Title']
for f in glob.glob(str(aqui / 'union_con_ACM' / 'ACM_Q*_v2_2026-10-27.csv')):
    for r in L(f): revista[r['DOI'].lower()] = r['Booktitle']
for f in ('Registros_ACM_nuevos.csv', 'Registros_IEEE_nuevos.csv'):
    for r in L(aqui / f):
        d = r['doi_o_enlace'].lower()
        dat[r['id']] = dict(title=r['title'], abstract=r['abstract'], year=r['year'], journal=revista.get(d, ''), tipo=r['tipo_documento'], doi=d)

wb = Workbook(); ws = wb.active; ws.title = 'Cribado_2do_revisor'
fn = 'Arial'; borde = Border(*(Side(style='thin', color='BFBFBF'),) * 4)
ws['A1'] = 'Cribado de título y resumen: segundo revisor (muestra del 20 %, 224 registros)'; ws['A1'].font = Font(name=fn, size=14, bold=True, color='1F3A5F')
ws['A2'] = ('Los 30 primeros son la calibración: críbalos primero y, antes de seguir, comparemos. Lee título y resumen y decide con la hoja «Criterios»: '
            'Incluir, Excluir o Duda. No consultes las decisiones del primer revisor. Si excluyes, anota el código (EC1 a EC5) en «Motivo».')
ws['A2'].font = Font(name=fn, size=9, italic=True, color='595959')
cols = [('ID', 9), ('Lote', 13), ('Título', 55), ('Resumen', 100), ('Año', 7), ('Revista o congreso', 30), ('Tipo de documento', 16), ('Decisión', 12), ('Motivo (código EC o nota)', 30)]
for j, (t, w) in enumerate(cols, start=1):
    c = ws.cell(row=3, column=j, value=t); c.font = Font(name=fn, size=10, bold=True, color='FFFFFF' if j < 8 else '1F1F1F')
    c.fill = PatternFill('solid', fgColor='1F3A5F' if j < 8 else 'FFE699'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = borde
    ws.column_dimensions[chr(64 + j)].width = w
ws.row_dimensions[3].height = 32
for i, r in enumerate(clave, start=4):
    d = dat[r['key']]; n = int(r['orden_en_muestra'])
    vals = [r['key'], 'Calibración' if n <= 30 else 'Resto', d['title'], d['abstract'], int(d['year']) if d['year'].isdigit() else d['year'], d['journal'], d['tipo'], None, None]
    for j, v in enumerate(vals, start=1):
        c = ws.cell(row=i, column=j, value=v); c.font = Font(name=fn, size=10); c.border = borde
        c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if j in (1, 2, 5, 8) else None)
        if n <= 30 and j <= 2: c.fill = PatternFill('solid', fgColor='E8F1FB')
dv = DataValidation(type='list', formula1='"Incluir,Excluir,Duda"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'H4:H{3 + len(clave)}')
ws.freeze_panes = 'D4'; ws.auto_filter.ref = f'A3:I{3 + len(clave)}'
wc = wb.create_sheet('Criterios'); orig = load_workbook(out / 'Muestra_segundo_revisor.xlsx')['Criterios']
for row in orig.iter_rows():
    for c in row:
        n = wc.cell(row=c.row, column=c.column, value=c.value); n.font = Font(name=fn, size=14 if c.row == 1 else 10, bold=c.font.b); n.alignment = Alignment(wrap_text=True, vertical='top')
wc.column_dimensions['A'].width = 12; wc.column_dimensions['B'].width = 120
wb.save(out / 'Muestra_segundo_revisor_224.xlsx')
print(len(clave), 'registros; sin journal:', sum(1 for r in clave if not dat[r['key']]['journal']))
