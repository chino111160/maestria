"""Integra las decisiones del segundo revisor y calcula la concordancia (kappa de Cohen).

Uso:
    python integrar_revisor2.py MUESTRA_LLENA.xlsx [COMPLEMENTO_ACM_LLENO.xlsx] [--hoja RUTA_HOJA_EXTRACCION.xlsx] [--n-calibracion 30]

Lee el Excel (o los Excel: la muestra principal y Muestra_complemento_ACM.xlsx) que devolvió el segundo revisor (hoja Cribado_2do_revisor: ID, Decisión, Motivo) y la hoja
Cribado de la hoja de extracción (solo lectura: NO la modifica, para no perder los menús desplegables).
Cuenta «Duda» como «Incluir», igual que Resumen_PRISMA, y genera en la carpeta Muestra_segundo_revisor/:
  Revisor2_columna_L.csv      una columna alineada con Cribado!L5:L851 (pegar en L5); vacía donde no hay decisión
  Discrepancias.csv           registros donde los revisores no coinciden, con título, motivos y estrato
  Concordancia.md             tabla 2x2, concordancia observada, kappa y kappa de la calibración (primeros N)
Avisa de IDs que no están en la muestra, decisiones fuera de lista, registros sin decisión y de un
primer revisor que aún no cribó parte de la muestra.
"""
import argparse, csv, sys
from pathlib import Path
from openpyxl import load_workbook

VALIDAS = {'Incluir', 'Excluir', 'Duda'}


def kappa(a, b, c, d):
    n = a + b + c + d
    if n == 0:
        return None, None
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    return po, (None if pe == 1 else (po - pe) / (1 - pe))


def tabla(pares):
    a = sum(1 for x, y in pares if x and y)
    b = sum(1 for x, y in pares if x and not y)
    c = sum(1 for x, y in pares if not x and y)
    d = sum(1 for x, y in pares if not x and not y)
    return a, b, c, d


def fmt(x):
    return 'n/d' if x is None else f'{x:.3f}'.replace('.', ',')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    aqui = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('muestra_llena', nargs='+')
    ap.add_argument('--hoja', default=str(aqui.parent / 'Hoja_extraccion_revision_OE1.xlsx'))
    ap.add_argument('--n-calibracion', type=int, default=30)
    a = ap.parse_args()
    out = aqui / 'Muestra_segundo_revisor'

    # --- orden de la muestra (clave interna) y decisiones del revisor 2
    clave = list(csv.DictReader(open(out / 'Muestra_clave.csv', encoding='utf-8-sig', newline='')))
    orden = {r['key']: int(r['orden_en_muestra']) for r in clave}
    estrato = {r['key']: r['estrato_relevancia'] for r in clave}
    r2, aviso, enviados = {}, [], set()
    for ruta in a.muestra_llena:
        ws = load_workbook(ruta, read_only=True, data_only=True)['Cribado_2do_revisor']
        filas = list(ws.iter_rows(min_row=3, values_only=True))
        cab = [str(x or '').strip() for x in filas[0]]
        i_dec = cab.index('Decisión'); i_mot = next(i for i, x in enumerate(cab) if x.startswith('Motivo'))
        for f in filas[1:]:
            if not f or not f[0]:
                continue
            idr, dec, mot = str(f[0]).strip(), (f[i_dec] or '').strip() if isinstance(f[i_dec], str) else f[i_dec], f[i_mot]
            if idr not in orden:
                aviso.append(f'ID que no está en la muestra: {idr}'); continue
            enviados.add(idr)
            if dec in (None, ''):
                continue
            if dec not in VALIDAS:
                aviso.append(f'Decisión fuera de lista en {idr}: {dec!r}'); continue
            r2[idr] = (dec, mot or '')
    if enviados:   # muestra reducida (p. ej. los 50 primeros): solo cuenta lo que se envió al revisor 2
        orden = {k: v for k, v in orden.items() if k in enviados}
    faltan = [k for k in orden if k not in r2]

    # --- decisiones del revisor 1 (hoja de extracción, solo lectura)
    wc = load_workbook(a.hoja, read_only=True, data_only=True)['Cribado']
    r1, fila, titulo, motivo1 = {}, {}, {}, {}
    for i, f in enumerate(wc.iter_rows(min_row=5, values_only=True), start=5):
        if not f or not f[0]:
            continue
        idr = str(f[0]).strip()
        fila[idr], titulo[idr], motivo1[idr] = i, f[3] or '', f[8] or ''
        if f[7] in VALIDAS:
            r1[idr] = f[7]
    sin_r1 = [k for k in r2 if k not in r1]

    # --- columna L alineada con Cribado
    ultima = max(fila.values()) if fila else 5  # incluye las filas de ACM (852 en adelante)
    col = [''] * (ultima - 4)
    for k, (d, _) in r2.items():
        if k in fila:
            col[fila[k] - 5] = d
    with open(out / 'Revisor2_columna_L.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        for v in col:
            w.writerow([v])

    # --- concordancia (Duda = Incluir)
    comp = [k for k in orden if k in r2 and k in r1]
    inc = lambda d: d in ('Incluir', 'Duda')
    pares = [(inc(r1[k]), inc(r2[k][0])) for k in comp]
    A, B, C, D = tabla(pares)
    po, kap = kappa(A, B, C, D)
    cal = [k for k in comp if orden[k] <= a.n_calibracion]
    Ac, Bc, Cc, Dc = tabla([(inc(r1[k]), inc(r2[k][0])) for k in cal])
    poc, kapc = kappa(Ac, Bc, Cc, Dc)

    disc = [k for k in comp if inc(r1[k]) != inc(r2[k][0])]
    disc.sort(key=lambda k: orden[k])
    with open(out / 'Discrepancias.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ID', 'fila_en_Cribado', 'estrato', 'revisor_1', 'revisor_2', 'motivo_revisor_1', 'motivo_revisor_2', 'titulo', 'decision_final'])
        for k in disc:
            w.writerow([k, fila[k], estrato[k], r1[k], r2[k][0], motivo1[k], r2[k][1], titulo[k], ''])

    nivel = lambda k: 'sin dato' if k is None else ('casi perfecta' if k > 0.8 else 'sustancial' if k > 0.6 else 'moderada' if k > 0.4 else 'débil')
    md = [f'# Concordancia entre revisores (cribado de título y resumen)', '',
          f'- Registros en la muestra: {len(orden)} · con decisión del revisor 2: {len(r2)} · del revisor 1: {len(comp)} comparables',
          '- «Duda» se cuenta como «Incluir» (igual que Resumen_PRISMA).', '',
          '| | Revisor 2 incluye | Revisor 2 excluye |', '|---|---|---|',
          f'| Revisor 1 incluye | {A} (a) | {B} (b) |', f'| Revisor 1 excluye | {C} (c) | {D} (d) |', '',
          f'- Concordancia observada: {fmt(po)}', f'- Kappa de Cohen: **{fmt(kap)}** ({nivel(kap)})', '',
          f'## Calibración (primeros {a.n_calibracion} de la muestra, n comparable = {len(cal)})', '',
          f'- a={Ac}, b={Bc}, c={Cc}, d={Dc} · concordancia {fmt(poc)} · kappa **{fmt(kapc)}** ({nivel(kapc)})', '',
          f'## Discrepancias: {len(disc)} (ver Discrepancias.csv)', '',
          'Regla propuesta: si el kappa de la calibración es menor que 0,6, reunirse, aclarar los criterios (sobre todo IC2/IC3 y EC1) y repetir con otros 30.', '']
    if aviso or faltan or sin_r1:
        md += ['## Avisos', '']
        md += [f'- {x}' for x in aviso]
        if faltan:
            md.append(f'- El revisor 2 no decidió {len(faltan)} registros de la muestra.')
        if sin_r1:
            md.append(f'- El revisor 1 aún no cribó {len(sin_r1)} registros de la muestra (no entran en el kappa).')
    (out / 'Concordancia.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
