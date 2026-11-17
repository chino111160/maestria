#!/usr/bin/env python3
"""Calculadora de planificabilidad para prioridades fijas (Rate Monotonic).

Uso:  python scripts/rta.py tareas.csv
      python scripts/rta.py tareas.csv --factor 1.3     (escala todos los C, para ver dónde se rompe)
      python scripts/rta.py tareas.csv --barrido        (sube el factor de carga hasta el primer plazo incumplido)

CSV con encabezado:  nombre,C,T,D,B
  C = tiempo de cómputo en el peor caso, T = periodo, D = plazo (opcional, por defecto T),
  B = bloqueo máximo por recursos compartidos (opcional, por defecto 0). Todo en las mismas unidades (ms).

Calcula:
  1. Utilización U = sum(C/T)
  2. Cota de Liu y Layland: n(2^(1/n) - 1). Es suficiente, no necesaria.
  3. Cota hiperbólica (Bini et al.): prod(U_i + 1) <= 2. También suficiente, menos pesimista.
  4. Tiempos de respuesta R_i por iteración de punto fijo (Joseph y Pandya; Audsley et al.):
         R_i = C_i + B_i + sum_{j de mayor prioridad} ceil(R_i / T_j) * C_j
     La tarea es planificable si R_i <= D_i.
Supuestos del análisis: un solo procesador, prioridades fijas y únicas asignadas por Rate Monotonic
(menor periodo = mayor prioridad), tareas periódicas con D <= T, sin sobrecostos del núcleo (cambios de contexto, tick).
"""
import argparse
import csv
import math
import sys


def leer(ruta):
    tareas = []
    with open(ruta, newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if not fila.get("nombre") or fila["nombre"].startswith("#"):
                continue
            T = float(fila["T"])
            tareas.append({
                "nombre": fila["nombre"].strip(),
                "C": float(fila["C"]),
                "T": T,
                "D": float(fila["D"]) if fila.get("D") not in (None, "") else T,
                "B": float(fila["B"]) if fila.get("B") not in (None, "") else 0.0,
            })
    if not tareas:
        raise SystemExit("El CSV no tiene tareas (llena tareas.csv)")
    # Rate Monotonic: menor periodo, mayor prioridad. Desempate por plazo, luego por orden.
    tareas.sort(key=lambda t: (t["T"], t["D"]))
    return tareas


def tiempos_respuesta(tareas):
    res = []
    for i, t in enumerate(tareas):
        mayores = tareas[:i]
        R = t["C"] + t["B"]
        for _ in range(1000):
            nuevo = t["C"] + t["B"] + sum(math.ceil(R / j["T"]) * j["C"] for j in mayores)
            if abs(nuevo - R) < 1e-12:
                break
            R = nuevo
            if R > 10 * max(t["D"], t["T"]):  # diverge: la carga no cabe
                break
        res.append(R)
    return res


def analizar(tareas, imprimir=True):
    n = len(tareas)
    U = sum(t["C"] / t["T"] for t in tareas)
    ll = n * (2 ** (1 / n) - 1)
    hip = 1.0
    for t in tareas:
        hip *= t["C"] / t["T"] + 1
    R = tiempos_respuesta(tareas)
    ok = all(r <= t["D"] + 1e-12 for r, t in zip(R, tareas))
    if imprimir:
        print(f"n = {n}   U = {U:.4f}   cota LL = {ll:.4f}   "
              f"producto hiperbólico = {hip:.4f} (límite 2)")
        if U <= ll:
            print("  -> U <= cota de Liu y Layland: planificable (condición suficiente cumplida).")
        elif hip <= 2:
            print("  -> U supera la cota LL pero cumple la cota hiperbólica: planificable.")
        elif U <= 1:
            print("  -> U supera las cotas pero U <= 1: la cota no decide; manda el análisis de respuesta (RTA).")
        else:
            print("  -> U > 1: NO planificable con ninguna política (el procesador no alcanza).")
        print()
        print(f"{'prio':>4} {'tarea':<14}{'C':>8}{'T':>8}{'D':>8}{'B':>7}{'R':>10}  veredicto")
        for k, (t, r) in enumerate(zip(tareas, R)):
            v = "cumple" if r <= t["D"] + 1e-12 else "INCUMPLE"
            print(f"{n - k:>4} {t['nombre']:<14}{t['C']:>8.3g}{t['T']:>8.3g}{t['D']:>8.3g}{t['B']:>7.3g}{r:>10.4g}  {v}")
        print("\n(prio mayor número = mayor prioridad, como en FreeRTOS)")
        print("RESULTADO:", "planificable por RTA" if ok else "NO planificable por RTA")
    return U, ll, hip, R, ok


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # tildes correctas en la consola de Windows
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--factor", type=float, default=1.0, help="multiplica todos los C")
    ap.add_argument("--barrido", action="store_true", help="sube la carga hasta el primer plazo incumplido")
    a = ap.parse_args()
    base = leer(a.csv)

    def escalar(f):
        return [dict(t, C=t["C"] * f) for t in base]

    if a.barrido:
        print(f"{'factor':>7} {'U':>8} {'cota LL':>8}  RTA")
        f = 0.1
        while f <= 3.0001:
            U, ll, hip, R, ok = analizar(escalar(f), imprimir=False)
            print(f"{f:>7.2f} {U:>8.4f} {ll:>8.4f}  {'cumple' if ok else 'INCUMPLE'}")
            if not ok:
                print(f"\nPrimer incumplimiento con factor {f:.2f} (U = {U:.4f}).")
                return 0
            f = round(f + 0.05, 10)
        print("\nNo se rompe hasta factor 3.0")
        return 0
    _, _, _, _, ok = analizar(escalar(a.factor))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
