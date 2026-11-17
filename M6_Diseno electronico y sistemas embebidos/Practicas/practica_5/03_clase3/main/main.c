/*
 * Práctica 5, Parte 3 — Nodo de monitoreo de un tablero eléctrico: medir, ajustar y optimizar.
 * ESP32 DevKitC, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
 *
 * Parte del código de la Parte 2 (02_clase2) y cambia solo lo necesario. Cada cambio se marca con
 * // [CAMBIO-C3] y una frase. La arquitectura no cambia: se agrega T_monitor, que mide los recursos
 * del resto del sistema y publica una tabla en la consola. Con las cuatro optimizaciones en 0 el
 * comportamiento del nodo es idéntico al de la Parte 2 (salvo la línea de arranque y la tabla).
 *
 * Mecanismos de la Parte 2 (sin cambios): cola de lecturas (tipo, valor y tick), mutex de consola,
 * ISR del pulsador que solo notifica a T_alarma. Las tareas corren en el núcleo 0.
 */

#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"
#include "freertos/timers.h"
#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_heap_caps.h"
#include "esp_idf_version.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "sdkconfig.h"

/* ---------- Pines (Tabla 4 de la guía) ---------- */
static const gpio_num_t pin_led_alarma = GPIO_NUM_26;
static const gpio_num_t pin_rele_ventilador = GPIO_NUM_25;
static const gpio_num_t pin_pulsador = GPIO_NUM_27;
static const adc_channel_t canal_corriente = ADC_CHANNEL_6;    /* GPIO34 (ADC1) */
static const adc_channel_t canal_temperatura = ADC_CHANNEL_7;  /* GPIO35 (ADC1) */

/* ---------- Parámetros de medición y umbrales ---------- */
static const float resolucion_adc = 4095.0f;
static const float corriente_maxima_A = 20.0f;
static const float umbral_sobrecorriente_A = 15.0f;
static const float umbral_temperatura_C = 40.0f;
static const float beta_ntc = 3950.0f;
static const float temperatura_referencia_K = 298.15f;

#define ANTIRREBOTE_US 200000u
#define IMPRIMIR_TICK_CICLO 0

/* [CAMBIO-C3] Solo para MEDIR el stack: con 1 las tareas T_corriente y T_temperatura recorren una vez
 * su camino de error (el aviso de fallo del ADC, que imprime). Ese camino casi nunca se ejecuta, pero
 * es el que más stack usa (imprimir cuesta ~1,7 kB); si no se mide, el ajuste lo dejaría fuera. */
#ifndef SIMULAR_ERROR_ADC
#define SIMULAR_ERROR_ADC 0
#endif

/* ---------- [CAMBIO-C3] Optimizaciones activables (Tabla 3). Todas en 0 por defecto ----------
 * Se pueden activar aquí o al compilar con -D (p. ej. idf.py -DOPT_FLAGS="-DOPT_TEMP_TIMER=1" build).
 * Qué se espera ganar y qué se paga, en cada una:
 *
 * OPT_TEMP_TIMER: T_temperatura pasa a ser un software timer de 1000 ms.
 *   Gana RAM: una tarea menos (su stack y su bloque de control). Paga: el callback corre en la
 *   tarea de servicio de timers (FreeRTOS "Tmr Svc", prioridad 1 en ESP-IDF, no la 2 de T_temperatura)
 *   y comparte un único stack con todos los timers. Por eso el callback debe ser CORTO y NO PUEDE
 *   BLOQUEARSE: si esperara un mutex o una cola, detendría a todos los demás timers del sistema (y
 *   la cola de comandos del servicio). Aquí solo lee el ADC, actúa sobre el relé y envía a la cola
 *   con timeout 0; no imprime.
 * OPT_COLA_CORTA: la cola pasa de LONG_COLA_NORMAL (10) a LONG_COLA_CORTA (4) elementos.
 *   Gana RAM (12 B por elemento). Paga: más lecturas descartadas cuando T_panel tarda en vaciarla.
 * OPT_LOG_WARN: el nivel de log global pasa a advertencias (esp_log_level_set, en ejecución).
 *   Espera ganar CPU y algo de UART. Paga: menos información para depurar. El ahorro de FLASH
 *   exigiría además cambiar CONFIG_LOG_DEFAULT_LEVEL / CONFIG_LOG_MAXIMUM_LEVEL en sdkconfig.
 * OPT_CORRIENTE_200MS: el periodo de T_corriente pasa de 100 ms a 200 ms.
 *   Gana CPU y energía (la mitad de activaciones de la tarea más frecuente). Paga: la respuesta a una
 *   sobrecorriente (LED) puede tardar hasta 200 ms en vez de 100 ms.
 */
#ifndef OPT_TEMP_TIMER
#define OPT_TEMP_TIMER 0
#endif
#ifndef OPT_COLA_CORTA
#define OPT_COLA_CORTA 0
#endif
#ifndef OPT_LOG_WARN
#define OPT_LOG_WARN 0
#endif
#ifndef OPT_CORRIENTE_200MS
#define OPT_CORRIENTE_200MS 0
#endif

#ifndef LONG_COLA_NORMAL
#define LONG_COLA_NORMAL 10   /* tamaño de la cola de la Parte 2 */
#endif
#ifndef LONG_COLA_CORTA
#define LONG_COLA_CORTA 4
#endif

#if OPT_COLA_CORTA
#define LONG_COLA LONG_COLA_CORTA
#else
#define LONG_COLA LONG_COLA_NORMAL
#endif

#if OPT_CORRIENTE_200MS
#define PERIODO_CORRIENTE_MS 200
#else
#define PERIODO_CORRIENTE_MS 100
#endif

#define PERIODO_TEMPERATURA_MS 1000
#define PERIODO_PANEL_MS 1000
#define PERIODO_MONITOR_MS 5000

/* ---------- Tareas: prioridad y stack (bytes) ---------- */
#define PRIO_T_ALARMA 4
#define PRIO_T_CORRIENTE 3
#define PRIO_T_TEMPERATURA 2
#define PRIO_T_PANEL 1
#define PRIO_T_MONITOR 1   /* medir no debe interferir con el trabajo del nodo */

/* [CAMBIO-C3] Stacks como constantes al inicio. Cómo ajustarlos con datos (Figura 2 de la guía):
 *     stack_nuevo = (asignado - libre_minimo) * 1,3
 * donde "libre_minimo" es el stack libre mínimo (high water mark) que T_monitor imprime en el peor
 * caso: alarma activa, pulsaciones en ráfaga y sobrecorriente (y, con SIMULAR_ERROR_ADC=1, el camino
 * de error que imprime). El 30 % cubre lo que la prueba no alcanzó. Se redondea hacia arriba a
 * múltiplo de 16 B.
 *
 * Valores de partida de la guía: 3072 B en las cuatro tareas y 4096 B en T_monitor.
 * Medición con ESP-IDF v6.1 y los valores de partida (peor "usado" de once corridas de 20 s, entre ellas
 * las del camino de error del ADC y las de la configuración final; evidencia_idf61/serial_*.log):
 *   tarea         usado = asignado - libre mínimo    usado * 1,3  ->  stack (múltiplo de 16)
 *   T_alarma             876                           1138,8        1152
 *   T_corriente          952 (camino de error)         1237,6        1248
 *   T_temperatura        928 (camino de error)         1206,4        1216
 *   T_panel              976 (con OPT_TEMP_TIMER y 200MS) 1268,8        1280
 *   T_monitor           1072                           1393,6        1408
 * Nota: en la prueba de estrés de 120 s T_panel llegó a usar 1032 B (1280 B deja un 24 %, no el 30 %);
 * con la fórmula serían 1344 B, valor pendiente de verificar en simulación (ver README).
 * Con ESP-IDF v5.3 el uso era casi el doble (stacks de 2288 / 2368 / 2336 / 2544 / 2464 B): los valores
 * ajustados dependen de la versión del SDK y de la libc, y hay que repetir la medición al cambiarla.
 * Para repetir la medición "Antes", compilar con -DSTACK_T_ALARMA=3072 ... (los #ifndef lo permiten). */
#ifndef STACK_T_ALARMA
#define STACK_T_ALARMA 1152
#endif
#ifndef STACK_T_CORRIENTE
#define STACK_T_CORRIENTE 1248
#endif
#ifndef STACK_T_TEMPERATURA
#define STACK_T_TEMPERATURA 1216
#endif
#ifndef STACK_T_PANEL
#define STACK_T_PANEL 1280
#endif
#ifndef STACK_T_MONITOR
#define STACK_T_MONITOR 1408
#endif

#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 2, 0)
static const adc_atten_t atenuacion = ADC_ATTEN_DB_12;
#else
static const adc_atten_t atenuacion = ADC_ATTEN_DB_11;
#endif

static adc_oneshot_unit_handle_t manejador_adc;

typedef enum {
    LECTURA_CORRIENTE = 0,
    LECTURA_TEMPERATURA = 1,
} tipo_lectura_t;

typedef struct {
    tipo_lectura_t tipo;
    float valor;
    uint32_t tick;
} lectura_t;

static QueueHandle_t cola_lecturas;
static SemaphoreHandle_t mutex_consola;

/* [CAMBIO-C3] Manejadores de todas las tareas, para consultar sus métricas desde T_monitor. */
enum { ID_ALARMA, ID_CORRIENTE, ID_TEMPERATURA, ID_PANEL, ID_MONITOR, ID_TOTAL };
static TaskHandle_t manejadores[ID_TOTAL];
static const char *const nombres[ID_TOTAL] = {"T_alarma", "T_corriente", "T_temperatura", "T_panel", "T_monitor"};
static const unsigned stacks_asignados[ID_TOTAL] = {STACK_T_ALARMA, STACK_T_CORRIENTE, STACK_T_TEMPERATURA,
                                                    STACK_T_PANEL, STACK_T_MONITOR};

/* [CAMBIO-C3] Contadores de diagnóstico. Cada uno lo escribe UNA sola tarea; T_monitor solo lo lee.
 *   descartadas_corriente   : lo escribe T_corriente
 *   descartadas_temperatura : lo escribe T_temperatura (o el callback del timer con OPT_TEMP_TIMER)
 *   ocupacion_maxima_cola   : lo escribe T_panel, antes de vaciar la cola */
static volatile uint32_t descartadas_corriente = 0;
static volatile uint32_t descartadas_temperatura = 0;
static volatile uint32_t ocupacion_maxima_cola = 0;

/* [CAMBIO-C3] Búfer de vTaskGetRunTimeStats ESTÁTICO: en el stack de T_monitor ocuparía ~1 kB de
 * un stack que se quiere medir y ajustar. Solo lo usa T_monitor. */
static char bufer_cpu[1024];

static TaskHandle_t manejador_alarma;

static void imprimir_con_mutex(const char *formato, ...) __attribute__((format(printf, 1, 2)));
static void imprimir_con_mutex(const char *formato, ...)
{
    va_list args;
    va_start(args, formato);
    xSemaphoreTake(mutex_consola, portMAX_DELAY);
    vprintf(formato, args);
    xSemaphoreGive(mutex_consola);
    va_end(args);
}

static void IRAM_ATTR isr_pulsador(void *argumento)
{
    BaseType_t despertar = pdFALSE;
    xTaskNotifyFromISR(manejador_alarma, (uint32_t)esp_timer_get_time(), eSetValueWithOverwrite, &despertar);
    portYIELD_FROM_ISR(despertar);
}

static void tarea_alarma(void *parametro)
{
    uint32_t ultima_atendida_us = 0;
    int hay_ultima = 0;

    for (;;) {
        uint32_t marca_isr_us = 0;
        xTaskNotifyWait(0, 0xFFFFFFFFu, &marca_isr_us, portMAX_DELAY);

        if (hay_ultima && (uint32_t)(marca_isr_us - ultima_atendida_us) < ANTIRREBOTE_US) {
            continue;
        }
        ultima_atendida_us = marca_isr_us;
        hay_ultima = 1;

        gpio_set_level(pin_led_alarma, 0);
        uint32_t latencia_us = (uint32_t)esp_timer_get_time() - marca_isr_us;

        xSemaphoreTake(mutex_consola, portMAX_DELAY);
        printf("Alarma reconocida, latencia: %lu us\n", (unsigned long)latencia_us);
        xSemaphoreGive(mutex_consola);
    }
}

static void tarea_corriente(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    int sobrecorriente_previa = 0;

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_corriente] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
#if SIMULAR_ERROR_ADC
        static int camino_error_probado = 0;   /* prueba de stack: una sola vez */
        if (!camino_error_probado) {
            camino_error_probado = 1;
            imprimir_con_mutex("[T_corriente] error simulado del ADC (prueba de stack)\n");
        }
#endif
        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_corriente, &lectura) != ESP_OK) {
            imprimir_con_mutex("[T_corriente] error al leer el ADC\n");
        }
        float corriente = (float)lectura * corriente_maxima_A / resolucion_adc;

        int sobrecorriente = (corriente > umbral_sobrecorriente_A);
        if (sobrecorriente && !sobrecorriente_previa) {
            gpio_set_level(pin_led_alarma, 1);
        }
        sobrecorriente_previa = sobrecorriente;

        lectura_t l = {.tipo = LECTURA_CORRIENTE, .valor = corriente, .tick = xTaskGetTickCount()};
        if (xQueueSend(cola_lecturas, &l, 0) != pdTRUE) {
            descartadas_corriente++;
        }

        /* [CAMBIO-C3] Periodo según OPT_CORRIENTE_200MS (100 ms por defecto). */
        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(PERIODO_CORRIENTE_MS));
    }
}

/*
 * [CAMBIO-C3] Lectura de temperatura, relé y envío a la cola, separada para que la use tanto la
 * tarea T_temperatura como el callback del timer (OPT_TEMP_TIMER). No imprime ni espera: el timeout
 * de la cola es 0. Devuelve ESP_OK o el error del ADC (el que llama decide si lo informa).
 */
static esp_err_t leer_temperatura_y_actuar(void)
{
    int lectura = 0;
    esp_err_t err = adc_oneshot_read(manejador_adc, canal_temperatura, &lectura);
    if (err != ESP_OK) {
        return err;
    }
    if (lectura < 1) {
        lectura = 1;
    }
    if (lectura > 4094) {
        lectura = 4094;
    }

    float x = (float)lectura / resolucion_adc;
    float temperatura_K = 1.0f / (logf(x / (1.0f - x)) / beta_ntc + 1.0f / temperatura_referencia_K);
    float temperatura = temperatura_K - 273.15f;

    gpio_set_level(pin_rele_ventilador, temperatura > umbral_temperatura_C);

    lectura_t l = {.tipo = LECTURA_TEMPERATURA, .valor = temperatura, .tick = xTaskGetTickCount()};
    if (xQueueSend(cola_lecturas, &l, 0) != pdTRUE) {
        descartadas_temperatura++;
    }
    return ESP_OK;
}

#if OPT_TEMP_TIMER
/* Callback del timer: corre en la tarea de servicio de timers. Corto y sin bloqueos. */
static void callback_temperatura(TimerHandle_t temporizador)
{
    (void)leer_temperatura_y_actuar();   /* sin imprimir: imprimir esperaría el mutex */
}
#else
static void tarea_temperatura(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_temperatura] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
#if SIMULAR_ERROR_ADC
        static int camino_error_probado = 0;
        if (!camino_error_probado) {
            camino_error_probado = 1;
            imprimir_con_mutex("[T_temperatura] error simulado del ADC (prueba de stack)\n");
        }
#endif
        if (leer_temperatura_y_actuar() != ESP_OK) {
            imprimir_con_mutex("[T_temperatura] error al leer el ADC\n");
        }
        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(PERIODO_TEMPERATURA_MS));
    }
}
#endif

static void tarea_panel(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    float ultima_corriente = 0.0f;
    float ultima_temperatura = 0.0f;

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_panel] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
        /* [CAMBIO-C3] Ocupación máxima de la cola: la cola solo crece entre dos vaciados, así que su
         * nivel justo antes de vaciarla es el máximo de ese intervalo. Solo T_panel escribe esto. */
        uint32_t en_cola = (uint32_t)uxQueueMessagesWaiting(cola_lecturas);
        if (en_cola > ocupacion_maxima_cola) {
            ocupacion_maxima_cola = en_cola;
        }

        lectura_t l;
        while (xQueueReceive(cola_lecturas, &l, 0) == pdTRUE) {
            if (l.tipo == LECTURA_CORRIENTE) {
                ultima_corriente = l.valor;
            } else {
                ultima_temperatura = l.valor;
            }
        }

        int led = gpio_get_level(pin_led_alarma);
        int rele = gpio_get_level(pin_rele_ventilador);

        xSemaphoreTake(mutex_consola, portMAX_DELAY);
        printf("--- PANEL DEL TABLERO ---\n");
        printf("Corriente: %.1f A\n", (double)ultima_corriente);
        printf("Temperatura: %.1f C\n", (double)ultima_temperatura);
        printf("LED alarma: %s | Rele ventilador: %s\n",
               led ? "ENCENDIDO" : "APAGADO", rele ? "ENCENDIDO" : "APAGADO");
        if (ultima_corriente > umbral_sobrecorriente_A) {
            printf("AVISO: sobrecorriente %.1f A (limite %.1f A)\n",
                   (double)ultima_corriente, (double)umbral_sobrecorriente_A);
        }
        xSemaphoreGive(mutex_consola);

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(PERIODO_PANEL_MS));
    }
}

/*
 * [CAMBIO-C3] T_monitor — periodo 5000 ms, prioridad 1, stack STACK_T_MONITOR.
 * Solo observa: lee manejadores y contadores, nunca los escribe. Responde, para cada métrica:
 *   Stack libre mínimo : ¿a cada tarea le sobra o le falta memoria? Importa el MÍNIMO (high water
 *       mark) y no el valor actual: el stack actual es el de este instante, casi siempre vacío; el
 *       mínimo es lo más que la tarea llegó a usar, y un desborde ocurre en ese peor momento.
 *   Heap libre actual y mínimo : ¿cuánta RAM queda y cuánta quedó en el peor momento? Solo el mínimo
 *       dice si algún pico estuvo cerca de agotar la memoria.
 *   CPU por tarea : ¿cuál consume más procesador? (porcentaje acumulado desde el arranque).
 *   Ocupación máxima de la cola y lecturas descartadas : ¿la cola tiene el tamaño adecuado?
 * Primero reúne los datos y luego toma el mutex UNA vez para imprimir la tabla entera, para que no se
 * mezcle con el panel ni con los reconocimientos.
 */
static void tarea_monitor(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(PERIODO_MONITOR_MS));

        unsigned libre_min[ID_TOTAL];
        for (int i = 0; i < ID_TOTAL; i++) {
            /* En ESP-IDF este valor ya viene en BYTES. NULL = esa tarea no existe (OPT_TEMP_TIMER). */
            libre_min[i] = manejadores[i] ? (unsigned)uxTaskGetStackHighWaterMark(manejadores[i]) : 0;
        }
#if OPT_TEMP_TIMER
        unsigned libre_timers = (unsigned)uxTaskGetStackHighWaterMark(xTimerGetTimerDaemonTaskHandle());
#endif
        size_t heap_libre = heap_caps_get_free_size(MALLOC_CAP_DEFAULT);
        size_t heap_minimo = heap_caps_get_minimum_free_size(MALLOC_CAP_DEFAULT);
        uint32_t desc_i = descartadas_corriente;
        uint32_t desc_t = descartadas_temperatura;
        uint32_t ocupacion = ocupacion_maxima_cola;
        vTaskGetRunTimeStats(bufer_cpu);

        xSemaphoreTake(mutex_consola, portMAX_DELAY);
        printf("--- METRICAS (t=%lu ms) ---\n", (unsigned long)(esp_timer_get_time() / 1000));
        printf("Tarea           Stack asignado  Stack libre minimo\n");
        for (int i = 0; i < ID_TOTAL; i++) {
            if (manejadores[i]) {
                printf("%-15s %-15u %u\n", nombres[i], stacks_asignados[i], libre_min[i]);
            }
        }
#if OPT_TEMP_TIMER
        printf("%-15s %-15u %u\n", "Tmr Svc", (unsigned)CONFIG_FREERTOS_TIMER_TASK_STACK_DEPTH, libre_timers);
#endif
        printf("Heap libre: %lu B | minimo: %lu B\n", (unsigned long)heap_libre, (unsigned long)heap_minimo);
        printf("Cola: ocupacion maxima %lu de %d | descartadas: corriente=%lu temperatura=%lu\n",
               (unsigned long)ocupacion, LONG_COLA, (unsigned long)desc_i, (unsigned long)desc_t);
        printf("CPU por tarea (tarea, tiempo, porcentaje):\n%s", bufer_cpu);
        printf("--- FIN METRICAS ---\n");
        xSemaphoreGive(mutex_consola);
    }
}

void app_main(void)
{
#if OPT_LOG_WARN
    esp_log_level_set("*", ESP_LOG_WARN);   /* [CAMBIO-C3] nivel de log global en advertencias */
#endif

    cola_lecturas = xQueueCreate(LONG_COLA, sizeof(lectura_t));
    mutex_consola = xSemaphoreCreateMutex();
    if (cola_lecturas == NULL || mutex_consola == NULL) {
        printf("Error: sin memoria para crear la cola o el mutex\n");
        return;
    }

    gpio_reset_pin(pin_led_alarma);
    gpio_set_direction(pin_led_alarma, GPIO_MODE_INPUT_OUTPUT);
    gpio_set_level(pin_led_alarma, 0);

    gpio_reset_pin(pin_rele_ventilador);
    gpio_set_direction(pin_rele_ventilador, GPIO_MODE_INPUT_OUTPUT);
    gpio_set_level(pin_rele_ventilador, 0);

    gpio_config_t config_pulsador = {
        .pin_bit_mask = 1ULL << pin_pulsador,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_NEGEDGE,
    };
    ESP_ERROR_CHECK(gpio_config(&config_pulsador));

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

    /* [CAMBIO-C3] Al arrancar se imprime qué optimizaciones están activas. */
    imprimir_con_mutex("Opciones activas: OPT_TEMP_TIMER=%d OPT_COLA_CORTA=%d OPT_LOG_WARN=%d OPT_CORRIENTE_200MS=%d"
                       " (cola=%d, periodo corriente=%d ms)\n",
                       OPT_TEMP_TIMER, OPT_COLA_CORTA, OPT_LOG_WARN, OPT_CORRIENTE_200MS,
                       LONG_COLA, PERIODO_CORRIENTE_MS);

    /* [CAMBIO-C3] Se guardan los manejadores de todas las tareas. */
    xTaskCreatePinnedToCore(tarea_alarma, "T_alarma", STACK_T_ALARMA, NULL, PRIO_T_ALARMA, &manejadores[ID_ALARMA], 0);
    manejador_alarma = manejadores[ID_ALARMA];
    xTaskCreatePinnedToCore(tarea_corriente, "T_corriente", STACK_T_CORRIENTE, NULL, PRIO_T_CORRIENTE, &manejadores[ID_CORRIENTE], 0);
#if OPT_TEMP_TIMER
    /* [CAMBIO-C3] T_temperatura como software timer de 1000 ms. Primera lectura inmediata para que el
     * primer panel ya tenga temperatura, igual que cuando era una tarea. */
    (void)leer_temperatura_y_actuar();
    TimerHandle_t temporizador = xTimerCreate("tmr_temp", pdMS_TO_TICKS(PERIODO_TEMPERATURA_MS), pdTRUE, NULL,
                                              callback_temperatura);
    if (temporizador == NULL || xTimerStart(temporizador, 0) != pdPASS) {
        printf("Error: no se pudo crear o iniciar el timer de temperatura\n");
    }
#else
    xTaskCreatePinnedToCore(tarea_temperatura, "T_temperatura", STACK_T_TEMPERATURA, NULL, PRIO_T_TEMPERATURA, &manejadores[ID_TEMPERATURA], 0);
#endif
    xTaskCreatePinnedToCore(tarea_panel, "T_panel", STACK_T_PANEL, NULL, PRIO_T_PANEL, &manejadores[ID_PANEL], 0);
    xTaskCreatePinnedToCore(tarea_monitor, "T_monitor", STACK_T_MONITOR, NULL, PRIO_T_MONITOR, &manejadores[ID_MONITOR], 0);

    ESP_ERROR_CHECK(gpio_install_isr_service(0));
    ESP_ERROR_CHECK(gpio_isr_handler_add(pin_pulsador, isr_pulsador, NULL));
}
