"""Genera tests/estres.test.yaml: prueba de estrés de 2 minutos (Parte 2 y Parte 3).
Cada bloque de 4 s: sobrecorriente (enciende el LED), ráfaga de 4 pulsaciones separadas 60 ms
(solo la primera se atiende), comprobación de que el LED se apagó, y bajada de la corriente
(rearma la alarma). 30 bloques = 120 s y 30 reconocimientos esperados.
Uso: python -I tests/genera_estres.py [bloques] [archivo_salida]"""
import sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
l = ["# Generado por tests/genera_estres.py. Estrés: sobrecorriente + pulsaciones en ráfaga.",
     f"# Esperado: {n} reconocimientos. Ejecutar: wokwi-cli . --scenario tests/estres.test.yaml --timeout {n*4*1000+15000} --serial-log-file evidencia/serial_estres.log",
     "name: 'Estres 2 minutos'", "version: 1", "author: 'Efraín Alvarado'", "steps:",
     "  - wait-serial: '--- PANEL DEL TABLERO ---'"]
for _ in range(n):
    l += ["  - set-control: { part-id: pot1, name: position, value: 1 }",
          "  - delay: 500ms",
          "  - expect-pin: { part-id: esp, name: 26, value: 1 }"]
    for _ in range(4):
        l += ["  - set-control: { part-id: btn1, name: pressed, value: 1 }",
              "  - delay: 10ms",
              "  - set-control: { part-id: btn1, name: pressed, value: 0 }",
              "  - delay: 50ms"]
    l += ["  - delay: 100ms",
          "  - expect-pin: { part-id: esp, name: 26, value: 0 }",
          "  - delay: 1500ms",
          "  - set-control: { part-id: pot1, name: position, value: 0 }",
          "  - delay: 1400ms"]
open(sys.argv[2] if len(sys.argv) > 2 else "tests/estres.test.yaml", "w", encoding="utf-8").write("\n".join(l) + "\n")
print(n, "bloques")
