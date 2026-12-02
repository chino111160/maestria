"""Dibuja el diagrama de flujo PRISMA 2020 (borrador) con los contadores de la hoja de extracción.

Uso:  python dibujar_prisma.py [--hoja RUTA_Hoja_extraccion_revision_OE1.xlsx]
Lee Resumen_PRISMA (identificación, duplicados, cribados, excluidos, texto completo, incluidos) y la hoja Cribado
(motivo EC1/EC2 de los excluidos en título y resumen). Las etapas sin dato (cifra 0 todavía) se dibujan punteadas
y con «n = …»; al llenar la hoja y volver a ejecutar, se completan solas.
Genera PRISMA_borrador.png y PRISMA_borrador.pdf en la carpeta del script.
"""
import argparse, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from openpyxl import load_workbook

AZUL, ROJO, VERDE, GRIS = '#EAF1FB', '#FBEAEA', '#E8F5E9', '#F2F2F2'


def num(v):
    return f'{int(v):,}'.replace(',', ' ')


def leer(hoja):
    wb = load_workbook(hoja, read_only=True, data_only=True)
    r = wb['Resumen_PRISMA']
    val = {i: row[1] for i, row in enumerate(r.iter_rows(min_row=1, max_row=40, values_only=True), start=1)}
    ec = {'EC1': 0, 'EC2': 0, 'otro': 0}
    for row in wb['Cribado'].iter_rows(min_row=5, max_row=1304, values_only=True):
        if row[0] and row[7] == 'Excluir':
            m = str(row[8] or '')[:3]
            ec[m if m in ec else 'otro'] += 1
    return val, ec


def caja(ax, x, y, w, h, texto, color, borde='#333333', estilo='-', size=10, bold_first=True, italic=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.004,rounding_size=0.012',
                                fc=color, ec=borde, lw=1.3, ls=estilo))
    lineas = texto.split('\n')
    n = len(lineas)
    paso = min(0.0215, (h - 0.012) / max(n, 1))
    y0 = y + (n - 1) * paso / 2
    for i, l in enumerate(lineas):
        ax.text(x, y0 - i * paso, l, ha='center', va='center', fontsize=size, color='#111111',
                fontweight='bold' if (bold_first and i == 0) else 'normal', style='italic' if italic else 'normal')


def flecha(ax, x0, y0, x1, y1):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', lw=1.5, color='#222222'))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    aqui = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--hoja', default=str(aqui.parent.parent / 'Hoja_extraccion_revision_OE1.xlsx'))
    a = ap.parse_args()
    v, ec = leer(a.hoja)
    ident, dup, crib, excl, dud = v[9], v[10], v[13], v[14], v[15]
    pasan = crib - excl
    tc_eval, tc_excl = v[20] or 0, v[26] or 0
    ec_tc = [v[21], v[22], v[23], v[24], v[25]]
    incl = v[30] or 0
    tc_hecho = tc_eval > 0
    cerrado = True   # decisión del 27-oct-2026: la lectura de texto completo se cierra con los informes obtenidos
    parcial = tc_hecho and tc_eval < pasan and not cerrado
    no_eval = pasan - tc_eval
    en_curso = ' (en curso)' if parcial else ''

    fig = plt.figure(figsize=(11.5, 14), dpi=170)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
    ax.text(0.5, 0.975, 'Diagrama de flujo PRISMA 2020: revisión sistemática del OE1 (Act. 1.1)', ha='center', fontsize=15, fontweight='bold')
    ax.text(0.5, 0.955, 'Cifras de la hoja de extracción al 27-oct-2026 · OE1 cerrado con un solo revisor',
            ha='center', fontsize=10.5, color='#B00020')

    xm, wm = 0.35, 0.40     # columna principal
    xr, wr = 0.80, 0.33     # columna de exclusiones
    # bandas de fase
    for y0, y1, t in ((0.790, 0.935, 'Identificación'), (0.615, 0.780, 'Cribado'), (0.060, 0.605, 'Elegibilidad e inclusión')):
        ax.add_patch(FancyBboxPatch((0.012, y0), 0.04, y1 - y0, boxstyle='round,pad=0.002,rounding_size=0.01', fc='#1F3A5F', ec='none'))
        ax.text(0.032, (y0 + y1) / 2, t, rotation=90, ha='center', va='center', color='white', fontsize=12, fontweight='bold')

    # 1. Identificación
    y1 = 0.855
    caja(ax, xm, y1, wm, 0.15,
         f'Registros identificados en bases de datos (n = {num(ident)})\n'
         f'Scopus: {num(v[6])}\nIEEE Xplore: {num(v[5])}\nACM Digital Library: {num(v[7])}\n'
         f'Web of Science: {num(v[8])} (sin acceso a la Core Collection)', AZUL, size=10.5)
    caja(ax, xr, y1, wr, 0.115, f'Registros eliminados antes del cribado\nDuplicados (n = {num(dup)})', ROJO, size=10.5)
    flecha(ax, xm + wm / 2, y1, xr - wr / 2, y1)

    # 2. Cribado
    y2 = 0.69
    caja(ax, xm, y2, wm, 0.085, f'Registros cribados\n(título y resumen) (n = {num(crib)})', AZUL, size=11)
    flecha(ax, xm, y1 - 0.075, xm, y2 + 0.0425)
    caja(ax, xr, y2, wr, 0.115,
         f'Registros excluidos (n = {num(excl)})\nEC2 no trata control semafórico\nurbano: {num(ec["EC2"])}\n'
         f'EC1 sin revisión por pares\no tipo no válido: {num(ec["EC1"])}', ROJO, size=10)
    flecha(ax, xm + wm / 2, y2, xr - wr / 2, y2)

    # 3. Informes solicitados
    y3 = 0.51
    caja(ax, xm, y3, wm, 0.105,
         f'Informes buscados para recuperación (n = {num(pasan)})\nIncluir: {num(pasan - dud)} · Duda: {num(dud)}', AZUL, size=10.5)
    flecha(ax, xm, y2 - 0.0425, xm, y3 + 0.0525)
    caja(ax, xr, y3, wr, 0.095, f'Informes no evaluados (n = {num(no_eval)})\nTexto completo no obtenido;\ncierre por alcance de la revisión', ROJO, size=10)
    flecha(ax, xm + wm / 2, y3, xr - wr / 2, y3)

    # 4. Evaluados
    y4 = 0.345
    est = '--' if (parcial or not tc_hecho) else '-'
    caja(ax, xm, y4, wm, 0.085,
         f'Informes evaluados para elegibilidad\n(texto completo) (n = {num(tc_eval) if tc_hecho else "…"}{" de " + num(pasan) + ", en curso" if parcial else ""})',
         AZUL if tc_hecho else GRIS, borde='#333333' if tc_hecho else '#777777', estilo=est, size=10.5, italic=not tc_hecho)
    flecha(ax, xm, y3 - 0.0525, xm, y4 + 0.0425)
    cuerpo = [f'Informes excluidos (n = {num(tc_excl) if tc_hecho else "…"}){en_curso}'] + [
        f'{c}: {num(n) if tc_hecho else "…"}' for c, n in zip(('EC1 sin revisión por pares', 'EC2 fuera de alcance', 'EC3 sin resultados cuantitativos',
                                                              'EC4 duplicado o versión previa', 'EC5 texto no disponible'), ec_tc)]
    caja(ax, xr, y4, wr, 0.14, '\n'.join(cuerpo), ROJO if tc_hecho else GRIS, borde='#333333' if tc_hecho else '#777777',
         estilo=est, size=9.5, italic=not tc_hecho)
    flecha(ax, xm + wm / 2, y4, xr - wr / 2, y4)

    # 5. Incluidos
    y5 = 0.16
    hecho = tc_hecho and incl > 0
    caja(ax, xm, y5, wm, 0.085, f'Estudios incluidos en la revisión\n(n = {num(incl) if hecho else "…"}){en_curso}',
         VERDE if hecho else GRIS, borde='#2E7D32' if hecho else '#777777', estilo='--' if (parcial or not hecho) else '-', size=11, italic=not hecho)
    flecha(ax, xm, y4 - 0.0425, xm, y5 + 0.0425)

    ax.text(0.06, 0.012,
            'Fuentes: Scopus, IEEE Xplore y ACM DL (27-oct-2026), años 2018–2026. Web of Science no se pudo consultar (limitación). '
            'Las exclusiones en título y resumen son de un solo revisor (sin kappa entre revisores; limitación). '
            'La lectura de texto completo se cerró el 27-oct-2026 con los informes obtenidos (limitación: los no evaluados no son una muestra aleatoria).',
            fontsize=8.2, color='#444444', wrap=True, va='bottom')
    fig.savefig(aqui / 'PRISMA_borrador.png', dpi=170)
    fig.savefig(aqui / 'PRISMA_borrador.pdf')
    print('ok', dict(ident=ident, dup=dup, crib=crib, excl=excl, ec=ec, pasan=pasan, dud=dud))


if __name__ == '__main__':
    main()
