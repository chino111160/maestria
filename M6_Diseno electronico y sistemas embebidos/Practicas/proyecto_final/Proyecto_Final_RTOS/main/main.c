/*
 * MARCADOR. Este archivo solo comprueba que la cadena compilar -> simular funciona.
 * El firmware real lo genera la IA a partir de docs/02-especificacion-ia.md,
 * y solo después de completar y subir al repositorio docs/01-diseno.md.
 */
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

void app_main(void)
{
    printf("MARCADOR: cadena de compilacion y simulacion OK\n");
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
