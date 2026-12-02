"""Extrae la muestra para el segundo revisor (cribado de título y resumen).

Uso:
    python extraer_muestra.py                       # 20 %, semilla 20261027
    python extraer_muestra.py --porcentaje 20 --semilla 20261027

Estratifica por la relevancia sugerida (Alta/Media/Baja) con reparto proporcional (resto mayor), sorteo con semilla
fija (reproducible) y baraja el orden. El archivo del revisor NO incluye relevancia, puntaje ni decisiones del
primer revisor, para que el cribado sea a ciegas.

Genera en la carpeta Muestra_segundo_revisor/:
  Muestra_segundo_revisor.xlsx          para el segundo revisor (título, resumen, decisión)
  Rayyan_muestra_segundo_revisor.csv    la misma muestra en formato Rayyan, sin notas
  Muestra_clave.csv                     clave interna (estrato y orden original); no se entrega al revisor
"""
import argparse, csv, random, sys
from collections import Counter
from math import ceil, floor
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

csv.field_size_limit(10 ** 8)


def reparto(tam, total, n):
    """reparto proporcional por resto mayor: devuelve {estrato: cuantos}"""
    exacto = {k: v * n / total for k, v in tam.items()}
    base = {k: floor(x) for k, x in exacto.items()}
    faltan = n - sum(base.values())
    for k in sorted(exacto, key=lambda k: exacto[k] - base[k], reverse=True)[:faltan]:
        base[k] += 1
    return base


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    aqui = Path(__file__).resolve().parent
    ap.add_argument('--carpeta', default=str(aqui)); ap.add_argument('--porcentaje', type=float, default=20)
    ap.add_argument('--semilla', type=int, default=20261027)
    a = ap.parse_args(); d = Path(a.carpeta); out = d / 'Muestra_segundo_revisor'; out.mkdir(exist_ok=True)
    filas = list(csv.DictReader(open(d / 'Cribado_priorizado.csv', encoding='utf-8-sig', newline='')))
    n = ceil(len(filas) * a.porcentaje / 100)
    estratos = {}
    for r in filas: estratos.setdefault(r['relevancia_sugerida'], []).append(r)
    cuota = reparto({k: len(v) for k, v in estratos.items()}, len(filas), n)
    rng = random.Random(a.semilla)
    muestra = []
    for k in sorted(estratos):
        muestra += rng.sample(estratos[k], cuota[k])
    rng.shuffle(muestra)
    # --- Excel para el revisor
    wb = Workbook(); ws = wb.active; ws.title = 'Cribado_2do_revisor'
    fn = 'Arial'; borde = Border(*(Side(style='thin', color='BFBFBF'),) * 4)
    ws['A1'] = 'Cribado de título y resumen: segundo revisor'; ws['A1'].font = Font(name=fn, size=14, bold=True, color='1F3A5F')
    ws['A2'] = ('Lee título y resumen y decide con los criterios de la hoja «Criterios». Marca Incluir, Excluir o Duda. '
                'No consultes las decisiones del primer revisor. Si excluyes, anota el código (EC1 a EC5) en «Motivo».')
    ws['A2'].font = Font(name=fn, size=9, italic=True, color='595959')
    cab = [('ID', 9), ('Título', 55), ('Resumen', 100), ('Año', 7), ('Revista o congreso', 30), ('Tipo de documento', 16), ('Decisión', 12), ('Motivo (código EC o nota)', 30)]
    for j, (t, w) in enumerate(cab, start=1):
        c = ws.cell(row=3, column=j, value=t); c.font = Font(name=fn, size=10, bold=True, color='FFFFFF' if j < 7 else '1F1F1F')
        c.fill = PatternFill('solid', fgColor='1F3A5F' if j < 7 else 'FFE699'); c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = borde
        ws.column_dimensions[chr(64 + j)].width = w
    ws.row_dimensions[3].height = 32
    for i, r in enumerate(muestra, start=4):
        vals = [r['key'], r['title'], r['abstract'], int(r['year']) if r['year'].isdigit() else r['year'], r['journal'], r['tipo_documento'], None, None]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=j, value=v); c.font = Font(name=fn, size=10); c.border = borde
            c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if j in (1, 4, 7) else None)
    dv = DataValidation(type='list', formula1='"Incluir,Excluir,Duda"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f'G4:G{3 + len(muestra)}')
    ws.freeze_panes = 'C4'; ws.auto_filter.ref = f'A3:H{3 + len(muestra)}'
    wc = wb.create_sheet('Criterios')
    wc.column_dimensions['A'].width = 10; wc.column_dimensions['B'].width = 120
    wc['A1'] = 'Criterios de selección (Protocolo de la revisión, sección 5)'; wc['A1'].font = Font(name=fn, size=14, bold=True, color='1F3A5F')
    crit = [('Pregunta', '¿Qué arquitecturas de sombra o gemelo digital para tráfico urbano y técnicas de control semafórico adaptativo han demostrado reducir el retraso vehicular en redes de intersecciones instrumentadas con visión por computadora o fusión de datos heterogéneos?'),
            ('IC1', 'Artículo de revista o de conferencia con revisión por pares, en inglés o español, de 2018 en adelante.'),
            ('IC2', 'Trata control semafórico en redes urbanas (adaptativo, de aprendizaje o basado en datos).'),
            ('IC3', 'Usa visión por computadora, fusión de datos de varias fuentes, o una sombra o gemelo digital.'),
            ('IC4', 'Reporta resultados cuantitativos (retraso, tiempo de viaje, cola, emisiones, error de conteo o de estimación).'),
            ('IC5', 'Describe el método de validación (simulación, campo o ambos).'),
            ('EC1', 'Resúmenes, pósteres, tesis, libros, encabezados de actas o documentos sin revisión por pares.'),
            ('EC2', 'No trata intersecciones semaforizadas urbanas (autopistas, solo peatones, vehículos autónomos sin control de fases).'),
            ('EC3', 'Sin resultados cuantitativos.'),
            ('EC4', 'Duplicado o versión previa de un trabajo ya incluido (se conserva la versión más completa).'),
            ('EC5', 'Texto completo no disponible.'),
            ('Cómo decidir', 'En título y resumen, marca «Excluir» solo ante duda razonable de que cumpla; ante la duda, «Duda» o «Incluir». Los criterios IC4 y IC5 y la disponibilidad del texto se terminan de verificar en texto completo.')]
    for i, (a_, b_) in enumerate(crit, start=3):
        wc.cell(row=i, column=1, value=a_).font = Font(name=fn, size=10, bold=True)
        c = wc.cell(row=i, column=2, value=b_); c.font = Font(name=fn, size=10); c.alignment = Alignment(wrap_text=True, vertical='top')
        wc.cell(row=i, column=1).alignment = Alignment(vertical='top')
    wb.save(out / 'Muestra_segundo_revisor.xlsx')
    # --- Rayyan (sin notas) y clave interna
    rc = ['key', 'title', 'authors', 'journal', 'year', 'abstract', 'doi']
    pos = {r['key']: i for i, r in enumerate(filas, start=1)}
    with open(out / 'Rayyan_muestra_segundo_revisor.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(rc + ['notes'])
        for r in muestra: w.writerow([r[c] for c in rc] + [''])
    with open(out / 'Muestra_clave.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['orden_en_muestra', 'key', 'estrato_relevancia', 'orden_en_cribado_priorizado'])
        for i, r in enumerate(muestra, start=1): w.writerow([i, r['key'], r['relevancia_sugerida'], pos[r['key']]])
    print(f"Registros: {len(filas)} | muestra: {len(muestra)} ({a.porcentaje:g} %) | semilla: {a.semilla}")
    print('Estratos (total -> muestra):', {k: f"{len(v)} -> {cuota[k]}" for k, v in sorted(estratos.items())})
    print('Tipos en la muestra:', dict(Counter(r['tipo_documento'] for r in muestra).most_common(4)))


if __name__ == '__main__':
    main()
