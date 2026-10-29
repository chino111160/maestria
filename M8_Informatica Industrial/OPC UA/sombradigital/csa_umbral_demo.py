"""Juguete de control semaforico adaptativo por umbral con histeresis (NO es Webster ni RL).

Es la misma idea del control ON/OFF de la Practica 3 (abrir/cerrar la solenoide segun el nivel),
pero aplicada al flujo fusionado de una interseccion:

    flujo > umbral + histeresis  -> plan PICO   (ciclo largo)
    flujo < umbral - histeresis  -> plan VALLE  (ciclo corto)
    en medio                     -> se mantiene el plan (sin histeresis, el plan "parpadearia" por el ruido)
    calidad Bad (sin datos)      -> plan TIEMPO_FIJO (el plan vigente de EMOV-EP): degradacion controlada

Solo LEE la sombra y escribe un CSV con la decision: en la tesis la decision viajaria a SUMO por TraCI,
nunca de vuelta a la sombra ni al semaforo real (Fase 4: se evalua en simulacion).

    python csa_umbral_demo.py --duracion 120 --csv csa_decisiones.csv
"""
import argparse
import asyncio
import csv
import time

from asyncua import Client


def decidir(flujo, plan, umbral, hist):
    if flujo > umbral + hist:
        return "PICO"
    if flujo < umbral - hist:
        return "VALLE"
    return plan


async def main(args):
    async with Client(args.url, timeout=10) as client:
        idx = await client.get_namespace_index("http://synchrocity.ucuenca.edu.ec/sombra")
        inter = await client.nodes.objects.get_child([f"{idx}:SynchroCity", f"{idx}:{args.interseccion}"])
        nodo = await inter.get_child([f"{idx}:FlujoFusionado_vehmin"])
        plan, plan_sin_hist, cambios, cambios_sin_hist = "VALLE", "VALLE", 0, 0
        t0 = time.monotonic()
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["t_s", "flujo_vehmin", "calidad_opcua", "plan", "plan_sin_histeresis"])
            while (t := time.monotonic() - t0) < args.duracion:
                dv = await nodo.read_data_value(raise_on_bad_status=False)
                q = float(dv.Value.Value)
                bueno = not dv.StatusCode.is_bad()
                anterior = plan
                plan = decidir(q, plan, args.umbral, args.histeresis) if bueno else "TIEMPO_FIJO"
                if plan != anterior and anterior != "TIEMPO_FIJO" and plan != "TIEMPO_FIJO":
                    cambios += 1
                nuevo_sin = decidir(q, plan_sin_hist, args.umbral, 0.0) if bueno else "TIEMPO_FIJO"
                if nuevo_sin != plan_sin_hist and "TIEMPO_FIJO" not in (nuevo_sin, plan_sin_hist):
                    cambios_sin_hist += 1
                plan_sin_hist = nuevo_sin
                w.writerow([round(t, 1), round(q, 2), dv.StatusCode.name, plan, plan_sin_hist])
                await asyncio.sleep(args.periodo)
    print(f"Cambios de plan con histeresis {args.histeresis}: {cambios}  |  sin histeresis: {cambios_sin_hist}")
    print("Registro en", args.csv)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="opc.tcp://localhost:14850/synchrocity/")
    p.add_argument("--interseccion", default="Interseccion_01")
    p.add_argument("--umbral", type=float, default=40.0, help="veh/min")
    p.add_argument("--histeresis", type=float, default=4.0, help="veh/min")
    p.add_argument("--periodo", type=float, default=1.0)
    p.add_argument("--duracion", type=float, default=240.0)
    p.add_argument("--csv", default="csa_decisiones.csv")
    asyncio.run(main(p.parse_args()))
