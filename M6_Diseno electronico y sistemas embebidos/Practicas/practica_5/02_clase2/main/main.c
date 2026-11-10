/*
 * Práctica 5, Parte 2 (BORRADOR PROVISIONAL) — Nodo de monitoreo de un tablero eléctrico.
 * ESP32 DevKitC, ESP-IDF v5.x, FreeRTOS. Sin APIs de Arduino.
 *
 * Resuelve las dos limitaciones intencionales de la Parte 1:
 *   1. Datos compartidos sin protección  ->  un mutex protege la estructura de datos.
 *      Las secciones críticas son cortas y nunca imprimen mientras tienen el mutex.
 *   2. Dos tareas escribiendo en la consola  ->  una sola tarea (T_consola) imprime.
 *      Las demás le envían mensajes completos por una cola, así el panel de 4 líneas
 *      sale siempre entero y nunca mezclado con un aviso.
 * Además usa el pulsador de reconocimiento (GPIO27): una interrupción con antirrebote
 * entrega un semáforo y T_corriente marca la alarma como reconocida.
 *
 * Reparto por núcleos y prioridades. La prioridad solo compite entre tareas del MISMO núcleo.
 * Rate Monotonic dentro de cada núcleo: menor periodo, mayor prioridad.
 *   Núcleo 0:  T_corriente (100 ms, prio 3)   T_consola (por eventos, prio 1; imprimir es lento)
 *   Núcleo 1:  T_panel (1 s, prio 2)          T_temperatura (30 s, prio 1)
 * Cada tarea simula además una carga de cómputo (carga_*_ms) para que las mediciones
 * de CPU de la Parte 3 tengan sentido.
 */

#include <stdarg.h>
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
static const gpio_num_t pin_led_alarma = GPIO_NUM_26;
static const gpio_num_t pin_rele_ventilador = GPIO_NUM_25;
static const gpio_num_t pin_pulsador = GPIO_NUM_27;           /* a GND; con pull-up interno */
static const adc_channel_t canal_corriente = ADC_CHANNEL_6;   /* GPIO34 (ADC1) */
static const adc_channel_t canal_temperatura = ADC_CHANNEL_7; /* GPIO35 (ADC1) */

/* ---------- Parámetros ---------- */
static const float resolucion_adc = 4095.0f;
static const float corriente_maxima_A = 20.0f;
static const float umbral_sobrecorriente_A = 15.0f;
static const float umbral_temperatura_C = 40.0f;
static const float beta_ntc = 3950.0f;
static const float temperatura_referencia_K = 298.15f;
static const int espera_mutex_ms = 5;      /* tiempo máximo esperando el mutex */
static const int antirrebote_ms = 50;      /* pulsos más juntos que esto se ignoran */

/* Periodos y cargas simuladas (ms) */
static const int periodo_corriente_ms = 100;
static const int periodo_temperatura_ms = 30000;
static const int periodo_panel_ms = 1000;
static const int carga_corriente_ms = 50;     /* cómputo simulado por ciclo de T_corriente */
static const int carga_temperatura_ms = 50;   /* cómputo simulado por ciclo de T_temperatura */

#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(5, 2, 0)
static const adc_atten_t atenuacion = ADC_ATTEN_DB_12;
#else
static const adc_atten_t atenuacion = ADC_ATTEN_DB_11;
#endif

/* ---------- Datos compartidos, protegidos por mutex_datos ---------- */
typedef struct {
    float corriente_A;
    float temperatura_C;
    int led_encendido;
    int rele_encendido;
    int alarma_reconocida;
} datos_tablero_t;

static datos_tablero_t datos;
static SemaphoreHandle_t mutex_datos;

/* ---------- Consola: una cola de mensajes completos y una sola tarea que imprime ---------- */
typedef struct {
    char texto[192];
} mensaje_t;

static QueueHandle_t cola_consola;
static volatile uint32_t mensajes_perdidos = 0;

/* ---------- Pulsador de reconocimiento ---------- */
static SemaphoreHandle_t sem_reconocimiento;
static volatile TickType_t ultimo_pulso = 0;

static adc_oneshot_unit_handle_t manejador_adc;

/*
 * Formatea un mensaje y lo encola para T_consola. No espera si la cola está llena:
 * una tarea de tiempo real no debe bloquearse por la consola; en ese caso el mensaje
 * se descarta y se cuenta (T_consola avisa de cuántos se perdieron).
 */
static void consola(const char *formato, ...) __attribute__((format(printf, 1, 2)));
static void consola(const char *formato, ...)
{
    mensaje_t m;
    va_list args;
    va_start(args, formato);
    vsnprintf(m.texto, sizeof(m.texto), formato, args);
    va_end(args);

    if (xQueueSend(cola_consola, &m, 0) != pdTRUE) {
        __atomic_fetch_add(&mensajes_perdidos, 1, __ATOMIC_RELAXED);
    }
}

/*
 * Consume 'ms' milisegundos de CPU de la tarea que la llama. Solo cuenta el tiempo en que la
 * tarea corre de verdad: si otra tarea la interrumpe, el salto de reloj es grande y no se suma.
 * (Esperar "hasta que pase cierto tiempo de reloj" contaría la interrupción como cómputo propio.)
 */
static void consumir_cpu_ms(int ms)
{
    int64_t acumulado_us = 0;
    int64_t previo_us = esp_timer_get_time();

    while (acumulado_us < (int64_t)ms * 1000) {
        int64_t ahora_us = esp_timer_get_time();
        int64_t salto_us = ahora_us - previo_us;
        previo_us = ahora_us;
        if (salto_us < 200) {
            acumulado_us += salto_us;
        }
    }
}

/* Interrupción del pulsador: antirrebote por tiempo y aviso a T_corriente por semáforo. */
static void IRAM_ATTR isr_pulsador(void *argumento)
{
    BaseType_t despertar = pdFALSE;
    TickType_t ahora = xTaskGetTickCountFromISR();

    if ((ahora - ultimo_pulso) > pdMS_TO_TICKS(antirrebote_ms)) {
        ultimo_pulso = ahora;
        xSemaphoreGiveFromISR(sem_reconocimiento, &despertar);
    }
    portYIELD_FROM_ISR(despertar);
}

/*
 * T_consola — por eventos, prioridad 1 (la más baja: imprimir es lento y no es crítico).
 * Es la única tarea que escribe en la consola.
 */
static void tarea_consola(void *parametro)
{
    mensaje_t m;
    uint32_t perdidos_avisados = 0;

    for (;;) {
        if (xQueueReceive(cola_consola, &m, pdMS_TO_TICKS(1000)) == pdTRUE) {
            printf("%s", m.texto);
        }
        uint32_t perdidos = mensajes_perdidos;
        if (perdidos != perdidos_avisados) {
            printf("[CONSOLA] mensajes perdidos: %lu\n", (unsigned long)perdidos);
            perdidos_avisados = perdidos;
        }
    }
}

/*
 * T_corriente — periodo 100 ms, prioridad 3, núcleo 0.
 * Lee la corriente, controla el LED y atiende el reconocimiento de la alarma.
 * Mientras haya sobrecorriente sin reconocer, imprime un aviso en cada ciclo.
 * Al reconocerla deja de avisar; cuando la corriente baja de 15 A se rearma.
 */
static void tarea_corriente(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    int reconocida_antes = 0;

    for (;;) {
        consola("[T_corriente] tick=%lu\n", (unsigned long)xTaskGetTickCount());

        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_corriente, &lectura) != ESP_OK) {
            consola("[T_corriente] error al leer el ADC\n");
        }
        float corriente = (float)lectura * corriente_maxima_A / resolucion_adc;
        int sobrecorriente = (corriente > umbral_sobrecorriente_A);

        /* Un pulso pendiente se consume siempre; solo vale si hay sobrecorriente. */
        int pulsado = (xSemaphoreTake(sem_reconocimiento, 0) == pdTRUE);

        int reconocida = reconocida_antes;
        if (xSemaphoreTake(mutex_datos, pdMS_TO_TICKS(espera_mutex_ms)) == pdTRUE) {
            if (!sobrecorriente) {
                datos.alarma_reconocida = 0;
            } else if (pulsado) {
                datos.alarma_reconocida = 1;
            }
            reconocida = datos.alarma_reconocida;
            datos.corriente_A = corriente;
            datos.led_encendido = sobrecorriente;
            xSemaphoreGive(mutex_datos);
        } else {
            consola("[T_corriente] no se pudo tomar el mutex de datos\n");
        }

        gpio_set_level(pin_led_alarma, sobrecorriente);

        if (reconocida && !reconocida_antes) {
            consola("RECONOCIDA: el operador confirmo la sobrecorriente\n");
        }
        reconocida_antes = reconocida;

        if (sobrecorriente && !reconocida) {
            consola("AVISO: sobrecorriente %.1f A (limite %.1f A)\n",
                    (double)corriente, (double)umbral_sobrecorriente_A);
        }

        /* La reacción (LED, aviso) va antes; el cómputo simulado, después. */
        consumir_cpu_ms(carga_corriente_ms);

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(periodo_corriente_ms));
    }
}

/*
 * T_temperatura — periodo 30 s, prioridad 1, núcleo 1 (la temperatura de un gabinete cambia despacio).
 * Lee el NTC, calcula la temperatura con la ecuación Beta y controla el relé del ventilador.
 */
static void tarea_temperatura(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();

    for (;;) {
        consola("[T_temperatura] tick=%lu\n", (unsigned long)xTaskGetTickCount());

        int lectura = 0;
        if (adc_oneshot_read(manejador_adc, canal_temperatura, &lectura) != ESP_OK) {
            consola("[T_temperatura] error al leer el ADC\n");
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
        int calor = (temperatura > umbral_temperatura_C);

        if (xSemaphoreTake(mutex_datos, pdMS_TO_TICKS(espera_mutex_ms)) == pdTRUE) {
            datos.temperatura_C = temperatura;
            datos.rele_encendido = calor;
            xSemaphoreGive(mutex_datos);
        } else {
            consola("[T_temperatura] no se pudo tomar el mutex de datos\n");
        }

        gpio_set_level(pin_rele_ventilador, calor);

        consumir_cpu_ms(carga_temperatura_ms);

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(periodo_temperatura_ms));
    }
}

/*
 * T_panel — periodo 1000 ms, prioridad 2, núcleo 1.
 * Copia los datos bajo el mutex, lo suelta y arma el panel completo en UN solo mensaje,
 * de modo que sus 4 líneas salen juntas por la consola.
 */
static void tarea_panel(void *parametro)
{
    TickType_t ultimo_despertar = xTaskGetTickCount();
    datos_tablero_t copia = {0};

    for (;;) {
        if (xSemaphoreTake(mutex_datos, pdMS_TO_TICKS(espera_mutex_ms)) == pdTRUE) {
            copia = datos;
            xSemaphoreGive(mutex_datos);
        }

        consola("[T_panel] tick=%lu\n"
                "--- PANEL DEL TABLERO ---\n"
                "Corriente: %.1f A\n"
                "Temperatura: %.1f C\n"
                "LED alarma: %s%s | Rele ventilador: %s\n",
                (unsigned long)xTaskGetTickCount(),
                (double)copia.corriente_A,
                (double)copia.temperatura_C,
                copia.led_encendido ? "ENCENDIDO" : "APAGADO",
                copia.alarma_reconocida ? " (reconocida)" : "",
                copia.rele_encendido ? "ENCENDIDO" : "APAGADO");

        vTaskDelayUntil(&ultimo_despertar, pdMS_TO_TICKS(periodo_panel_ms));
    }
}

void app_main(void)
{
    /* Objetos de sincronización antes de crear las tareas. */
    mutex_datos = xSemaphoreCreateMutex();
    cola_consola = xQueueCreate(16, sizeof(mensaje_t));
    sem_reconocimiento = xSemaphoreCreateBinary();
    if (mutex_datos == NULL || cola_consola == NULL || sem_reconocimiento == NULL) {
        printf("Error: sin memoria para crear los objetos de sincronizacion\n");
        return;
    }

    /* Salidas apagadas al arrancar. */
    gpio_reset_pin(pin_led_alarma);
    gpio_set_direction(pin_led_alarma, GPIO_MODE_OUTPUT);
    gpio_set_level(pin_led_alarma, 0);

    gpio_reset_pin(pin_rele_ventilador);
    gpio_set_direction(pin_rele_ventilador, GPIO_MODE_OUTPUT);
    gpio_set_level(pin_rele_ventilador, 0);

    /* Pulsador: entrada con pull-up e interrupción en el flanco de bajada (al pulsar). */
    gpio_config_t config_pulsador = {
        .pin_bit_mask = 1ULL << pin_pulsador,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_NEGEDGE,
    };
    ESP_ERROR_CHECK(gpio_config(&config_pulsador));
    ESP_ERROR_CHECK(gpio_install_isr_service(0));
    ESP_ERROR_CHECK(gpio_isr_handler_add(pin_pulsador, isr_pulsador, NULL));

    /* ADC1 con el driver adc_oneshot. */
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

    /* Cuatro tareas repartidas en los dos núcleos. Stack en BYTES. Argumentos:
     * función, nombre, stack, parámetro, prioridad, manejador, núcleo.
     * La consola se crea primero para que ya exista quien vacíe la cola. */
    xTaskCreatePinnedToCore(tarea_consola, "T_consola", 3072, NULL, 1, NULL, 0);
    xTaskCreatePinnedToCore(tarea_corriente, "T_corriente", 3072, NULL, 3, NULL, 0);
    xTaskCreatePinnedToCore(tarea_panel, "T_panel", 3072, NULL, 2, NULL, 1);
    xTaskCreatePinnedToCore(tarea_temperatura, "T_temperatura", 3072, NULL, 1, NULL, 1);
}
