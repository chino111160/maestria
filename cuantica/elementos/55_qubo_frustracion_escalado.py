"""Paso 55: frustracion y escalado. ¿Aporta QAOA o basta con los clasicos sobre el mismo QUBO?

Dos familias de redes binarias (2 planes por interseccion, n = N qubits), generadas con
qubo_red.red_malla y verificadas en el paso 54:
  'sin frustracion': malla de corredores y conflictos; tras voltear filas alternas todos los
                     Q_uv <= 0 y el problema se resuelve EXACTO con un corte minimo.
  'frustrada'      : la misma malla con corredores diagonales (avenidas) que crean triangulos
                     frustrados; contiene Max-Cut y el corte minimo ya no aplica.
Tamanos N = 6 ... 20; QAOA (p = 1, 2, 3, vector de estado exacto, sin ruido) hasta N = 16.

Medidas por instancia, todas sobre la misma funcion de costo:
  P(optimo) al azar, de QAOA (por disparo) y de una corrida de recocido con presupuesto
  fijo de 10 N pasos; aciertos de busqueda local; energia residual de QAOA
  r = (<C> - optimo) / (promedio - optimo)  (0 = perfecto, 1 = azar).
Las cifras de QAOA son un limite optimista: simulador ideal, sin ruido, y sin contar el costo
de optimizar los angulos. Datos SINTETICOS; no usa la topologia ni los flujos de Cuenca.
"""
import numpy as np

import qubo_red as qr

TAMANOS = [(2, 3), (2, 4), (2, 5), (3, 4), (2, 7), (4, 4), (3, 6), (4, 5)]
QAOA_MAX_N = 16
INSTANCIAS = 4
P_MAX = 3


def instancia(filas, cols, frustrada, semilla):
    r = np.random.default_rng(semilla)
    while True:
        red = qr.red_malla(filas, cols, r, diagonales=0.6 if frustrada else 0.0)
        q = qr.a_qubo(red)
        if (qr.frustracion(q) is not None) == frustrada:
            return red, q


def muestras_99(p):
    """Repeticiones necesarias para ver el optimo al menos una vez con 99 % de probabilidad."""
    if p <= 0:
        return np.inf
    if p >= 1:
        return 1.0
    return np.log(0.01) / np.log(1 - p)


filas_tabla = []
reloj = qr.cronometro()
print(f"{'familia':<16}{'N':>3} {'inst':>4} {'P azar':>9} {'P QAOA p=1/2/3':>24} {'r QAOA p=3':>11} "
      f"{'P recocido':>11} {'loc':>5} {'corte':>6}")
for frustrada in (False, True):
    fam = "frustrada" if frustrada else "sin frustracion"
    for (f, c) in TAMANOS:
        N = f * c
        for k in range(INSTANCIAS):
            red, q = instancia(f, c, frustrada, 1000 * N + 17 * k + frustrada)
            opt, optimos, E = qr.exacto(q)
            p_azar = len(optimos) / E.size
            res = qr.corte_minimo(q)
            corte = "-" if res is None else ("exacto" if np.isclose(res[0], opt) else "ERROR")
            sa = np.array([qr.recocido(red, np.random.default_rng(s), pasos=10 * N)[0] for s in range(200)])
            p_sa = float(np.isclose(sa, opt).mean())
            loc = np.array([qr.busqueda_local(red, np.random.default_rng(s))[0] for s in range(200)])
            p_loc = float(np.isclose(loc, opt).mean())
            pq, rqs = [np.nan] * P_MAX, [np.nan] * P_MAX
            if N <= QAOA_MAX_N:
                semilla = None
                for p in range(1, P_MAX + 1):
                    cq, po, _, th = qr.qaoa(E, N, p, arranques=4, rng=np.random.default_rng(N + p),
                                            semilla_param=semilla)
                    pq[p - 1] = po
                    rqs[p - 1] = (cq - opt) / (E.mean() - opt)
                    semilla = np.r_[th[:p], th[p - 1], th[p:], th[-1]]   # repetir la ultima capa
            filas_tabla.append(dict(fam=fam, N=N, k=k, p_azar=p_azar, pq=pq, rq=rqs, p_sa=p_sa, p_loc=p_loc,
                                    corte=corte, n_opt=len(optimos)))
            pqs = "/".join("  -  " if np.isnan(x) else f"{x:.3f}" for x in pq)
            print(f"{fam:<16}{N:>3} {k:>4} {p_azar:>9.1e} {pqs:>24} "
                  f"{'-' if np.isnan(rqs[-1]) else f'{rqs[-1]:.3f}':>11} {p_sa:>11.3f} {p_loc:>5.2f} {corte:>6}",
                  flush=True)

print(f"\n(tiempo total {reloj()/60:.1f} min)")
print("\n== Resumen por familia y tamano (media de las instancias) ==")
print(f"{'familia':<16}{'N':>3} {'P azar':>9} {'P QAOA p=3':>11} {'QAOA/azar':>10} {'r p=1':>7} {'r p=3':>7} "
      f"{'P recocido':>11} {'P local':>8} {'disparos QAOA 99%':>18} {'pasos recocido 99%':>19}")
resumen = {}
for fam in ("sin frustracion", "frustrada"):
    for (f, c) in TAMANOS:
        N = f * c
        g = [t for t in filas_tabla if t["fam"] == fam and t["N"] == N]
        pa = np.mean([t["p_azar"] for t in g])
        p3 = np.mean([t["pq"][2] for t in g])
        psa = np.mean([t["p_sa"] for t in g])
        plo = np.mean([t["p_loc"] for t in g])
        r1 = np.mean([t["rq"][0] for t in g])
        r3 = np.mean([t["rq"][2] for t in g])
        resumen[(fam, N)] = (pa, p3, psa)
        dq = muestras_99(p3)
        dsa = muestras_99(psa) * 10 * N
        print(f"{fam:<16}{N:>3} {pa:>9.1e} {'-' if np.isnan(p3) else f'{p3:.3f}':>11} "
              f"{'-' if np.isnan(p3) else f'{p3/pa:.0f}x':>10} {'-' if np.isnan(r1) else f'{r1:.3f}':>7} {'-' if np.isnan(r3) else f'{r3:.3f}':>7} "
              f"{psa:>11.3f} {plo:>8.2f} {'-' if np.isnan(dq) else f'{dq:.0f}':>18} {dsa:>19.0f}")

print("\n== Tendencia: como cae P(optimo) con N (ajuste log-lineal, pendiente por interseccion) ==")
for fam in ("sin frustracion", "frustrada"):
    Ns = np.array([f * c for f, c in TAMANOS])
    for nombre, j in (("azar", 0), ("QAOA p=3", 1), ("recocido 10N", 2)):
        v = np.array([resumen[(fam, N)][j] for N in Ns])
        m = ~np.isnan(v) & (v > 0)
        b = np.polyfit(Ns[m], np.log(v[m]), 1)[0]
        print(f"{fam:<16} {nombre:<13}: P(optimo) se multiplica por {np.exp(b):.3f} por cada interseccion extra "
              f"(N = {Ns[m].min()}..{Ns[m].max()})")

cortes = [t["corte"] for t in filas_tabla]
print(f"\nCorte minimo: exacto en {cortes.count('exacto')} instancias (todas las sin frustracion), "
      f"no aplicable en {cortes.count('-')}, errores {cortes.count('ERROR')}.")
