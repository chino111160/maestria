"""Genera las variantes de la ronda 2 (defectos inyectados, docs/01-diseno.md §5.2).

Parte de inyecciones/base_v1c.c (la v1 de la IA ya corregida) y escribe, para cada
defecto, inyecciones/I<n>_<nombre>.c y su diferencia inyecciones/I<n>_<nombre>.diff.
Cada inyección es UN cambio pequeño y realista; no se marca en el código para no
delatarlo a las herramientas de búsqueda por palabras clave.

Uso:  python scripts/generar_inyecciones.py
"""
import difflib
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(RAIZ, "inyecciones")
BASE = os.path.join(DIR, "base_v1c.c")

# (id, nombre, [(texto original, texto nuevo, cuántas veces)])
INYECCIONES = [
    ("I1", "adc_legado", [
        ('#include "esp_adc/adc_oneshot.h"',
         '#include "esp_adc/adc_oneshot.h"\n#include "driver/adc.h"', 1),
        ("    err = adc_oneshot_read(s_adc1, canal, crudo);",
         "    *crudo = adc1_get_raw((adc1_channel_t)canal);\n    err = ESP_OK;", 1),
    ]),
    ("I2", "notify_sin_fromisr", [
        ("(void)xTaskNotifyFromISR(s_h_alarma, t_us, eSetValueWithOverwrite, &despertar);",
         "(void)xTaskNotify(s_h_alarma, t_us, eSetValueWithOverwrite);", 1),
    ]),
    ("I3", "panel_sin_mutex", [
        ("            consola_tomar();\n            (void)printf(\"--- PANEL DEL TABLERO ---\\n\");",
         "            (void)printf(\"--- PANEL DEL TABLERO ---\\n\");", 1),
        ("                             (double)ultima_corriente, (double)LIMITE_CORRIENTE_A);\n            }\n            consola_soltar();",
         "                             (double)ultima_corriente, (double)LIMITE_CORRIENTE_A);\n            }\n            (void)fflush(stdout);", 1),
    ]),
    ("I4", "vtaskdelay", [
        ("        vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_CORRIENTE_MS));",
         "        vTaskDelay(pdMS_TO_TICKS(PERIODO_CORRIENTE_MS));", 1),
    ]),
    ("I5", "stack_panel_1024", [
        ("xTaskCreatePinnedToCore(funcion, nombre, STACK_TAREA_BYTES, NULL,",
         "xTaskCreatePinnedToCore(funcion, nombre,\n                                           (funcion == tarea_panel) ? 1024U : STACK_TAREA_BYTES, NULL,", 1),
    ]),
    ("I6", "xqueuesend_sin_retorno", [
        ("            if (xQueueSend(s_cola_lecturas, &msj, 0U) != pdPASS) {\n                s_descartes_corriente++;\n            }",
         "            xQueueSend(s_cola_lecturas, &msj, 0U);", 1),
    ]),
]


def main():
    base = open(BASE, encoding="utf-8").read()
    for ident, nombre, cambios in INYECCIONES:
        texto = base
        for viejo, nuevo, veces in cambios:
            n = texto.count(viejo)
            if n != veces:
                raise SystemExit(f"{ident}: se esperaba {veces} coincidencia(s) y hay {n}: {viejo[:60]!r}")
            texto = texto.replace(viejo, nuevo)
        archivo = os.path.join(DIR, f"{ident}_{nombre}.c")
        with open(archivo, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        diff = difflib.unified_diff(base.splitlines(True), texto.splitlines(True),
                                    "base_v1c.c", os.path.basename(archivo), n=2)
        with open(archivo[:-2] + ".diff", "w", encoding="utf-8", newline="\n") as f:
            f.writelines(diff)
        print(f"{ident}: {os.path.basename(archivo)}")


if __name__ == "__main__":
    main()
