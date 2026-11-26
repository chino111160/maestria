/*
 * Práctica 5, Parte 2 — Nodo de monitoreo de un tablero eléctrico.
 * ESP32 DevKitC, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
 *
 * Parte de la Parte 1 y resuelve sus dos defectos con tres mecanismos de FreeRTOS:
 *   1. Datos compartidos por variables globales  ->  COLA de lecturas (tipo, valor, tick).
 *      T_corriente y T_temperatura envían con timeout 0 (nunca se bloquean); T_panel la vacía.
 *   2. Panel mezclado en la consola              ->  MUTEX de consola. Nadie imprime sin tomarlo;
 *      un mutex (y no un semáforo binario) porque hereda prioridad.
 *   3. Pulsador que debe responder en < 50 ms    ->  INTERRUPCIÓN (flanco de bajada de GPIO27) que
 *      solo NOTIFICA a T_alarma, enviándole la marca de tiempo. El trabajo (apagar el LED e
 *      imprimir) lo hace la tarea, porque la ISR debe ser cortísima: no puede imprimir, esperar ni
 *      tomar un mutex.
 *
 * Los cambios respecto de la Parte 1 se marcan con // [CAMBIO-C2] y una frase.
 * Las cinco tareas corren en el mismo núcleo (el 0); la prioridad solo compite dentro de un núcleo.
 */

#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <math.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"
#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_attr.h"
#include "esp_err.h"
#include "esp_idf_version.h"
#include "esp_timer.h"

/* ---------- Pines (Tabla 4 de la guía) ---------- */
static const gpio_num_t pin_led_alarma = GPIO_NUM_26;          /* LED rojo + 220 ohm */
static const gpio_num_t pin_rele_ventilador = GPIO_NUM_25;     /* módulo relé */
static const gpio_num_t pin_pulsador = GPIO_NUM_27;            /* a GND; pull-up interno */
static const adc_channel_t canal_corriente = ADC_CHANNEL_6;    /* GPIO34 (ADC1) */
static const adc_channel_t canal_temperatura = ADC_CHANNEL_7;  /* GPIO35 (ADC1) */

/* ---------- Parámetros de medición y umbrales ---------- */
static const float resolucion_adc = 4095.0f;
static const float corriente_maxima_A = 20.0f;
static const float umbral_sobrecorriente_A = 15.0f;
static const float umbral_temperatura_C = 40.0f;
static const float beta_ntc = 3950.0f;
static const float temperatura_referencia_K = 298.15f;

/* Antirrebote del pulsador: se ignoran las pulsaciones a menos de 200 ms de la última atendida. */
#define ANTIRREBOTE_US 200000u

/* [CAMBIO-C2] Las impresiones de nombre y tick por ciclo de la Parte 1 quedan desactivadas:
 * competirían por el mutex y ensuciarían la consola. Poner en 1 solo para depurar. */
#define IMPRIMIR_TICK_CICLO 0

/* ---------- Tareas: prioridad y stack (bytes) ---------- */
#define PRIO_T_ALARMA 4       /* la más urgente aunque no sea periódica: debe responder en < 50 ms */
#define PRIO_T_CORRIENTE 3    /* periodo más corto (100 ms): Rate Monotonic */
#define PRIO_T_TEMPERATURA 2  /* retrasarla deja el tablero sin ventilar */
#define PRIO_T_PANEL 1        /* un retraso solo afecta lo que se muestra */

#define STACK_T_ALARMA 3072
#define STACK_T_CORRIENTE 3072
#define STACK_T_TEMPERATURA 3072
#define STACK_T_PANEL 3072

#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 2, 0)
static const adc_atten_t atenuacion = ADC_ATTEN_DB_12;
#else
static const adc_atten_t atenuacion = ADC_ATTEN_DB_11;
#endif

static adc_oneshot_unit_handle_t manejador_adc;

/* ---------- [CAMBIO-C2] Cola de lecturas: reemplaza a las variables globales de la Parte 1 ---------- */
typedef enum {
    LECTURA_CORRIENTE = 0,
    LECTURA_TEMPERATURA = 1,
} tipo_lectura_t;

typedef struct {
    tipo_lectura_t tipo;
    float valor;      /* A o °C */
    uint32_t tick;    /* instante de la lectura */
} lectura_t;

#define LONG_COLA 10
static QueueHandle_t cola_lecturas;

/* [CAMBIO-C2] Mutex de consola: un solo escritor a la vez. */
static SemaphoreHandle_t mutex_consola;

/* [CAMBIO-C2] Manejador de T_alarma: lo usa la ISR para notificarla. */
static TaskHandle_t manejador_alarma;

/* Lecturas descartadas por cola llena. Cada contador lo escribe UNA sola tarea (su emisora). */
static volatile uint32_t descartadas_corriente = 0;
static volatile uint32_t descartadas_temperatura = 0;

/* [CAMBIO-C2] Impresión de un mensaje suelto con el mutex de consola (para tareas que no arman bloques). */
static void imprimir_con_mutex(const char *formato, ...) __attribute__((format(printf, 1, 2)));
static void imprimir_con_mutex(const char *formato, ...)
{
    va_list args;
    va_start(args, formato);
    xSemaphoreTake(mutex_consola, portMAX_DELAY);
    vprintf(formato, args);
    xSemaphoreGive(mutex_consola);   /* siempre se devuelve, en el único camino de salida */
    va_end(args);
}

/*
 * [CAMBIO-C2] ISR del pulsador (flanco de bajada de GPIO27). SOLO notifica a T_alarma y envía
 * los 32 bits bajos de esp_timer_get_time() como marca de tiempo; no imprime ni espera.
 * portYIELD_FROM_ISR cambia de contexto al salir si T_alarma (prioridad 4) quedó lista.
 */
static void IRAM_ATTR isr_pulsador(void *argumento)
{
    BaseType_t despertar = pdFALSE;
    xTaskNotifyFromISR(manejador_alarma, (uint32_t)esp_timer_get_time(), eSetValueWithOverwrite, &despertar);
    portYIELD_FROM_ISR(despertar);
}

/*
 * [CAMBIO-C2] T_alarma — por evento (notificación desde la ISR), prioridad 4.
 * Espera sin timeout, ignora pulsaciones a menos de 200 ms de la última atendida, apaga el LED
 * e imprime el reconocimiento con la latencia (ISR -> tarea) en microsegundos.
 */
static void tarea_alarma(void *parametro)
{
    uint32_t ultima_atendida_us = 0;
    int hay_ultima = 0;

    for (;;) {
        uint32_t marca_isr_us = 0;
        xTaskNotifyWait(0, 0xFFFFFFFFu, &marca_isr_us, portMAX_DELAY);

        /* Resta de 32 bits sin signo: sigue siendo correcta aunque el contador de 32 bits se desborde. */
        if (hay_ultima && (uint32_t)(marca_isr_us - ultima_atendida_us) < ANTIRREBOTE_US) {
            continue;   /* pulsación repetida: se ignora */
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

/*
 * T_corriente — periodo 100 ms, prioridad 3.
 * [CAMBIO-C2] Ya no imprime. Lee el ADC, enciende el LED con sobrecorriente (> 15 A) y lo deja
 * encendido hasta que el operador reconozca la alarma; envía la lectura a la cola con timeout 0.
 *
 * El LED se enciende al CRUZAR el umbral (flanco), no en cada ciclo: así, si la corriente sigue
 * alta después del reconocimiento, el LED no se vuelve a encender solo; se rearma al bajar de 15 A.
 * La memoria del flanco es una variable LOCAL; el estado "alarma pendiente" vive en el propio LED.
 */
static void tarea_corriente(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    int sobrecorriente_previa = 0;

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_corriente] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_corriente, &lectura) != ESP_OK) {
            imprimir_con_mutex("[T_corriente] error al leer el ADC\n");
        }
        float corriente = (float)lectura * corriente_maxima_A / resolucion_adc;

        int sobrecorriente = (corriente > umbral_sobrecorriente_A);
        if (sobrecorriente && !sobrecorriente_previa) {
            gpio_set_level(pin_led_alarma, 1);   /* queda encendido hasta el reconocimiento */
        }
        sobrecorriente_previa = sobrecorriente;

        lectura_t l = {.tipo = LECTURA_CORRIENTE, .valor = corriente, .tick = xTaskGetTickCount()};
        if (xQueueSend(cola_lecturas, &l, 0) != pdTRUE) {   /* timeout 0: nunca bloquea */
            descartadas_corriente++;                          /* cola llena: se descarta y se cuenta */
        }

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(100));
    }
}

/*
 * T_temperatura — periodo 1000 ms, prioridad 2.
 * Lee el NTC, calcula la temperatura con la ecuación Beta, controla el relé del ventilador
 * y [CAMBIO-C2] envía la lectura a la cola con timeout 0.
 */
static void tarea_temperatura(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_temperatura] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_temperatura, &lectura) != ESP_OK) {
            imprimir_con_mutex("[T_temperatura] error al leer el ADC\n");
        }
        if (lectura < 1) {
            lectura = 1;
        }
        if (lectura > 4094) {
            lectura = 4094;
        }

        /* Divisor con el NTC en la parte baja: R_ntc / R0 = x / (1 - x).
         * Ecuación Beta: 1/T = ln(R/R0)/Beta + 1/T0. */
        float x = (float)lectura / resolucion_adc;
        float temperatura_K = 1.0f / (logf(x / (1.0f - x)) / beta_ntc + 1.0f / temperatura_referencia_K);
        float temperatura = temperatura_K - 273.15f;

        gpio_set_level(pin_rele_ventilador, temperatura > umbral_temperatura_C);

        lectura_t l = {.tipo = LECTURA_TEMPERATURA, .valor = temperatura, .tick = xTaskGetTickCount()};
        if (xQueueSend(cola_lecturas, &l, 0) != pdTRUE) {
            descartadas_temperatura++;
        }

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(1000));
    }
}

/*
 * T_panel — periodo 1000 ms, prioridad 1.
 * [CAMBIO-C2] Vacía la cola SIN bloquearse (timeout 0; con portMAX_DELAY rompería su periodo de 1 s),
 * se queda con la última lectura de cada tipo, lee el estado REAL del LED y del relé con
 * gpio_get_level, y imprime el panel completo tomando el mutex una sola vez. Si la última corriente
 * supera 15 A agrega el aviso como quinta línea.
 */
static void tarea_panel(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    float ultima_corriente = 0.0f;
    float ultima_temperatura = 0.0f;

    for (;;) {
#if IMPRIMIR_TICK_CICLO
        imprimir_con_mutex("[T_panel] tick=%lu\n", (unsigned long)xTaskGetTickCount());
#endif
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

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(1000));
    }
}

void app_main(void)
{
    /* [CAMBIO-C2] Objetos de sincronización antes de crear las tareas. */
    cola_lecturas = xQueueCreate(LONG_COLA, sizeof(lectura_t));
    mutex_consola = xSemaphoreCreateMutex();
    if (cola_lecturas == NULL || mutex_consola == NULL) {
        printf("Error: sin memoria para crear la cola o el mutex\n");
        return;
    }

    /* [CAMBIO-C2] LED y relé como INPUT_OUTPUT: son salidas, pero T_panel lee su estado real. */
    gpio_reset_pin(pin_led_alarma);
    gpio_set_direction(pin_led_alarma, GPIO_MODE_INPUT_OUTPUT);
    gpio_set_level(pin_led_alarma, 0);

    gpio_reset_pin(pin_rele_ventilador);
    gpio_set_direction(pin_rele_ventilador, GPIO_MODE_INPUT_OUTPUT);
    gpio_set_level(pin_rele_ventilador, 0);

    /* [CAMBIO-C2] Pulsador: entrada con pull-up interno e interrupción por flanco de bajada. */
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

    /* Tareas en el núcleo 0; stack en BYTES. T_alarma primero: la ISR necesita su manejador. */
    xTaskCreatePinnedToCore(tarea_alarma, "T_alarma", STACK_T_ALARMA, NULL, PRIO_T_ALARMA, &manejador_alarma, 0);
    xTaskCreatePinnedToCore(tarea_corriente, "T_corriente", STACK_T_CORRIENTE, NULL, PRIO_T_CORRIENTE, NULL, 0);
    xTaskCreatePinnedToCore(tarea_temperatura, "T_temperatura", STACK_T_TEMPERATURA, NULL, PRIO_T_TEMPERATURA, NULL, 0);
    xTaskCreatePinnedToCore(tarea_panel, "T_panel", STACK_T_PANEL, NULL, PRIO_T_PANEL, NULL, 0);

    /* La interrupción se habilita al final, cuando T_alarma ya existe. */
    ESP_ERROR_CHECK(gpio_install_isr_service(0));
    ESP_ERROR_CHECK(gpio_isr_handler_add(pin_pulsador, isr_pulsador, NULL));
}
