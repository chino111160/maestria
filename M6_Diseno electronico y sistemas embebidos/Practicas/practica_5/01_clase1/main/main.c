/*
 * Práctica 5, Parte 1 — Nodo de monitoreo de un tablero eléctrico.
 * ESP32 DevKitC, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
 *
 * Qué hace: mide la corriente (potenciómetro) y la temperatura (NTC) del tablero,
 * enciende un LED de alarma ante sobrecorriente, activa el relé de un ventilador
 * cuando hace calor y muestra el estado en la consola serie.
 *
 * Arquitectura: tres tareas periódicas, cada una con su periodo, prioridad y stack
 * (ver Tabla 3 en README.md). Las prioridades siguen Rate Monotonic: menor periodo,
 * mayor prioridad. Las tres tareas corren en el mismo núcleo (el 0).
 *
 * Limitaciones de esta parte, que se resuelven en la Parte 2 (intencionales):
 *   1. Los datos se comparten entre tareas con variables globales, sin protección.
 *   2. Dos tareas distintas escriben en la consola, así que el panel puede mezclarse
 *      con los avisos de sobrecorriente.
 */

#include <stdio.h>
#include <math.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_err.h"
#include "esp_idf_version.h"

/* ---------- Pines (Tabla 4 de la guía) ---------- */
static const gpio_num_t pin_led_alarma = GPIO_NUM_26;         /* LED rojo + 220 ohm */
static const gpio_num_t pin_rele_ventilador = GPIO_NUM_25;    /* módulo relé */
static const adc_channel_t canal_corriente = ADC_CHANNEL_6;   /* GPIO34 (ADC1) */
static const adc_channel_t canal_temperatura = ADC_CHANNEL_7; /* GPIO35 (ADC1) */

/* ---------- Parámetros de medición y umbrales ---------- */
static const float resolucion_adc = 4095.0f;          /* ADC de 12 bits: lecturas de 0 a 4095 */
static const float corriente_maxima_A = 20.0f;        /* el potenciómetro representa 0 a 20 A */
static const float umbral_sobrecorriente_A = 15.0f;   /* sobre esto: LED y aviso */
static const float umbral_temperatura_C = 40.0f;      /* sobre esto: relé del ventilador */
static const float beta_ntc = 3950.0f;                /* constante Beta del NTC */
static const float temperatura_referencia_K = 298.15f; /* 25 °C en kelvin (R = R0 a esta temperatura) */

/* ---------- Atenuación del ADC ----------
 * En ESP-IDF 5.2 o posterior el rango de 0 a ~3,3 V se llama ADC_ATTEN_DB_12;
 * en versiones anteriores de la serie 5 se llamaba ADC_ATTEN_DB_11. */
#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 2, 0)
static const adc_atten_t atenuacion = ADC_ATTEN_DB_12;
#else
static const adc_atten_t atenuacion = ADC_ATTEN_DB_11;
#endif

static adc_oneshot_unit_handle_t manejador_adc;

/* ---------- Variables globales compartidas entre tareas (sin protección, a propósito) ---------- */
static volatile float corriente_A = 0.0f;
static volatile float temperatura_C = 0.0f;
static volatile int led_encendido = 0;
static volatile int rele_encendido = 0;

/*
 * T_corriente — periodo 100 ms, prioridad 3.
 * Lee el ADC del potenciómetro, escala a 0-20 A, controla el LED de alarma
 * e imprime un aviso mientras haya sobrecorriente.
 */
static void tarea_corriente(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
        /* Cada tarea imprime su nombre y el tick al inicio de cada ciclo. */
        printf("[T_corriente] tick=%lu\n", (unsigned long)xTaskGetTickCount());

        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_corriente, &lectura) != ESP_OK) {
            printf("[T_corriente] error al leer el ADC\n");
        }
        corriente_A = (float)lectura * corriente_maxima_A / resolucion_adc;

        if (corriente_A > umbral_sobrecorriente_A) {
            gpio_set_level(pin_led_alarma, 1);
            led_encendido = 1;
            printf("AVISO: sobrecorriente %.1f A (limite %.1f A)\n",
                   (double)corriente_A, (double)umbral_sobrecorriente_A);
        } else {
            gpio_set_level(pin_led_alarma, 0);
            led_encendido = 0;
        }

        /* Retardo periódico absoluto: el periodo no crece con el tiempo de cómputo. */
        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(100));
    }
}

/*
 * T_temperatura — periodo 1000 ms, prioridad 2.
 * Lee el ADC del NTC, calcula la temperatura con la ecuación Beta y activa el relé
 * del ventilador si supera 40 °C. Tiene más prioridad que T_panel porque un retraso
 * suyo deja el tablero caliente sin ventilar, mientras que un retraso del panel
 * solo retrasa lo que se muestra.
 */
static void tarea_temperatura(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
        printf("[T_temperatura] tick=%lu\n", (unsigned long)xTaskGetTickCount());

        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_temperatura, &lectura) != ESP_OK) {
            printf("[T_temperatura] error al leer el ADC\n");
        }

        /* Se evitan los extremos 0 y 4095 para que el logaritmo no se vaya a infinito. */
        if (lectura < 1) {
            lectura = 1;
        }
        if (lectura > 4094) {
            lectura = 4094;
        }

        /* Divisor con el NTC en la parte baja: x = R_ntc / (R_ntc + R). Entonces
         * R_ntc / R0 = x / (1 - x). Ecuación Beta: 1/T = ln(R/R0)/Beta + 1/T0. */
        float x = (float)lectura / resolucion_adc;
        float temperatura_K = 1.0f / (logf(x / (1.0f - x)) / beta_ntc + 1.0f / temperatura_referencia_K);
        temperatura_C = temperatura_K - 273.15f;

        if (temperatura_C > umbral_temperatura_C) {
            gpio_set_level(pin_rele_ventilador, 1);
            rele_encendido = 1;
        } else {
            gpio_set_level(pin_rele_ventilador, 0);
            rele_encendido = 0;
        }

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(1000));
    }
}

/*
 * T_panel — periodo 1000 ms, prioridad 1.
 * Imprime el panel de 4 líneas con la corriente, la temperatura y el estado
 * del LED y del relé, leyendo las variables globales.
 */
static void tarea_panel(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
        printf("[T_panel] tick=%lu\n", (unsigned long)xTaskGetTickCount());

        printf("--- PANEL DEL TABLERO ---\n");
        printf("Corriente: %.1f A\n", (double)corriente_A);
        printf("Temperatura: %.1f C\n", (double)temperatura_C);
        printf("LED alarma: %s | Rele ventilador: %s\n",
               led_encendido ? "ENCENDIDO" : "APAGADO",
               rele_encendido ? "ENCENDIDO" : "APAGADO");

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(1000));
    }
}

void app_main(void)
{
    /* Salidas: LED de alarma y relé del ventilador, apagados al arrancar. */
    gpio_reset_pin(pin_led_alarma);
    gpio_set_direction(pin_led_alarma, GPIO_MODE_OUTPUT);
    gpio_set_level(pin_led_alarma, 0);

    gpio_reset_pin(pin_rele_ventilador);
    gpio_set_direction(pin_rele_ventilador, GPIO_MODE_OUTPUT);
    gpio_set_level(pin_rele_ventilador, 0);

    /* ADC1 con el driver adc_oneshot, 12 bits, dos canales. */
    adc_oneshot_unit_init_cfg_t config_unidad = {
        .unit_id = ADC_UNIT_1,
    };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&config_unidad, &manejador_adc));

    adc_oneshot_chan_cfg_t config_canal = {
        .atten = atenuacion,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(manejador_adc, canal_corriente, &config_canal));
    ESP_ERROR_CHECK(adc_oneshot_config_channel(manejador_adc, canal_temperatura, &config_canal));

    /* Tres tareas en el mismo núcleo (0), con los valores de la Tabla 3:
     * nombre, stack en BYTES, parámetro, prioridad, sin manejador, núcleo. */
    xTaskCreatePinnedToCore(tarea_corriente, "T_corriente", 3072, NULL, 3, NULL, 0);
    xTaskCreatePinnedToCore(tarea_temperatura, "T_temperatura", 3072, NULL, 2, NULL, 0);
    xTaskCreatePinnedToCore(tarea_panel, "T_panel", 3072, NULL, 1, NULL, 0);
}
