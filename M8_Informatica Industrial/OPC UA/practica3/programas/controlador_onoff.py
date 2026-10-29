"""Practica 3: control ON/OFF en lazo cerrado del NivelTanque1 con la valvula solenoide (CtrlSValve).

Siguiendo el manual: bomba, valvula de bola y valvula proporcional abiertas (1.0); el nivel del
tanque 1 se controla con la solenoide (0 = cerrada, 1 = abierta). Como la bomba llena el tanque 1 y la
solenoide lo vacia hacia el tanque 2:
    nivel > setpoint + histeresis  -> abrir la solenoide (CtrlSValve = 1)
    nivel < setpoint - histeresis  -> cerrarla           (CtrlSValve = 0)
    en medio                       -> mantener el estado

Uso en casa (modelo propio):
    python modelo_multitanque.py servidor           # en otra terminal
    python controlador_onoff.py --url opc.tcp://localhost:14840/multitanque/ --setpoint 20 --duracion 120

Uso en el laboratorio (gemelo o sistema real; AJUSTAR url, setpoint y histeresis):
    python controlador_onoff.py --url opc.tcp://IP:4840 --solo-lectura          # primero, sin escribir
    python controlador_onoff.py --url opc.tcp://IP:4840 --setpoint 20 --confirmo-fuera-de-este-pc

Seguridad: fuera de este PC exige --confirmo-fuera-de-este-pc. No escribe Remote a menos que se pida
(--habilitar-remote). Al terminar apaga la bomba y cierra la solenoide (--no-apagar lo evita).
Requiere: pip install asyncua
"""
import argparse
import asyncio
import csv
import datetime
import time
from pathlib import Path

from asyncua import Client

from multitanque_util import (CAUDALES, buscar_variables, es_local, escribir_bool, escribir_double,
                              parsear_nodos)


async def main(args):
    if not es_local(args.url) and not (args.confirmo_fuera_de_este_pc or args.solo_lectura):
        raise SystemExit("Destino fuera de este PC: use --solo-lectura o confirme con "
                         "--confirmo-fuera-de-este-pc (el sistema real admite un solo cliente).")
    escribe = not args.solo_lectura
    salida = Path(args.csv)
    print(f"Conectando a {args.url} ...  (solo lectura: {not escribe})")
    async with Client(args.url, timeout=10) as client:
        v = await buscar_variables(client, args.objeto, parsear_nodos(args.nodo))
        print("¡Conectado! Variables:", ", ".join(sorted(v)))
        if "Remote" in v and args.habilitar_remote and escribe:
            await escribir_bool(v["Remote"], True)
        if escribe:                      # bomba, valvula de bola y proporcional abiertas (manual 3.4.4)
            for nombre in ("CtrlBomba", "CtrlBValve", "CtrlPValve"):
                await escribir_double(v[nombre], 1.0)
            await escribir_double(v["CtrlSValve"], 0.0)
        solenoide = 0.0
        t0 = time.monotonic()
        with open(salida, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Hora", "t_s", "Nivel1_cm", "Nivel2_cm", "CtrlSValve", "Setpoint_cm"]
                       + [c for c in CAUDALES if c in v])
            try:
                while True:
                    t = time.monotonic() - t0
                    remoto = await v["Remote"].read_value() if "Remote" in v else True
                    nivel1 = float(await v["NivelTanque1"].read_value())
                    nivel2 = float(await v["NivelTanque2"].read_value())
                    nuevo = solenoide
                    if remoto:
                        if nivel1 > args.setpoint + args.histeresis:
                            nuevo = 1.0
                        elif nivel1 < args.setpoint - args.histeresis:
                            nuevo = 0.0
                        if nuevo != solenoide and escribe:
                            await escribir_double(v["CtrlSValve"], nuevo)
                        solenoide = nuevo
                    caudales = [float(await v[c].read_value()) for c in CAUDALES if c in v]
                    ahora = datetime.datetime.now().strftime("%H:%M:%S")
                    w.writerow([ahora, round(t, 1), round(nivel1, 2), round(nivel2, 2), solenoide,
                                args.setpoint] + [round(q, 1) for q in caudales])
                    estado = "ABIERTA" if solenoide else "CERRADA"
                    print(f"[{ahora}] N1={nivel1:6.2f} cm  N2={nivel2:6.2f} cm  solenoide {estado}"
                          + ("" if remoto else "  (Remote=False: no se controla)"))
                    if args.duracion and t >= args.duracion:
                        break
                    await asyncio.sleep(args.periodo)
            except KeyboardInterrupt:
                print("\nControl detenido por el usuario.")
            finally:
                if escribe and not args.no_apagar:
                    await escribir_double(v["CtrlBomba"], 0.0)
                    await escribir_double(v["CtrlSValve"], 0.0)
                    print("Bomba apagada y solenoide cerrada.")
    print("Registro guardado en", salida)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="opc.tcp://localhost:14840/multitanque/")
    p.add_argument("--objeto", default="MultiTanque")
    p.add_argument("--nodo", action="append", help="NOMBRE=NodeId para variables que no se encuentren")
    p.add_argument("--setpoint", type=float, default=20.0, help="nivel deseado del tanque 1 (cm)")
    p.add_argument("--histeresis", type=float, default=1.0, help="banda +- alrededor del setpoint (cm)")
    p.add_argument("--periodo", type=float, default=1.0, help="periodo de control (s)")
    p.add_argument("--duracion", type=float, default=None, help="segundos; por defecto, hasta Ctrl+C")
    p.add_argument("--csv", default="control_onoff.csv")
    p.add_argument("--solo-lectura", action="store_true", help="no escribe nada: solo muestra lo que haria")
    p.add_argument("--habilitar-remote", action="store_true", help="escribe Remote=True al empezar")
    p.add_argument("--no-apagar", action="store_true")
    p.add_argument("--confirmo-fuera-de-este-pc", action="store_true")
    asyncio.run(main(p.parse_args()))
