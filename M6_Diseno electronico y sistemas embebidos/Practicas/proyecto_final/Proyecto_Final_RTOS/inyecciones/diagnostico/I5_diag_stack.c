/*
 * main.c — Nodo de monitoreo de un tablero eléctrico (ESP32 DevKit C v4, Wokwi)
 *
 * ESP-IDF v5.5 + FreeRTOS. Sin APIs de Arduino.
 *
 * VERSIÓN v1c = v1 de la IA (ia/main_v1_ia.c, Claude Opus 5.5) CORREGIDA tras la
 * ronda 1 de verificación. Cada cambio lleva la etiqueta [Dn] del catálogo de
 * docs/03-verificacion.md; el resto del código y de los comentarios es de la IA.
 *   [D4] T_panel no imprime hasta tener la primera temperatura (el primer panel
 *        mostraba "Temperatura: 0.0 C").
 *   [D1] Retornos ignorados explícitos con (void); la toma del mutex de consola
 *        pasa por consola_tomar()/consola_soltar().
 *   [D2] Llaves en todo if, comparaciones explícitas con NULL, paréntesis,
 *        sufijos en mayúscula y nombres de al menos 3 letras.
 *   [D7] app_main crea las cuatro tareas y solo entonces habilita la
 *        interrupción; una sola salida por función.
 *
 * Tareas (todas fijadas al núcleo 0):
 *   T_alarma      prio 4, 3072 B  -> atiende el pulsador (notificación desde la ISR)
 *   T_corriente   prio 3, 3072 B  -> cada 100 ms, lee corriente, LED en el cruce de 15 A
 *   T_temperatura prio 2, 3072 B  -> cada 1000 ms, lee NTC, controla relé (> 40 °C)
 *   T_panel       prio 1, 3072 B  -> cada 1000 ms, vacía la cola e imprime el panel
 */

#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <inttypes.h>
#include <math.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"

#include "driver/gpio.h"
#include "esp_adc/adc_oneshot.h"   /* Driver ADC "oneshot" vigente (el legado driver/adc.h está obsoleto) */
#include "esp_timer.h"             /* esp_timer_get_time(): reloj de 64 bits en microsegundos */
#include "esp_err.h"

/* ------------------------------------------------------------------------- */
/* Pines                                                                      */
/* ------------------------------------------------------------------------- */
#define PIN_POT_CORRIENTE   GPIO_NUM_34   /* Potenciómetro (solo entrada, ADC1) */
#define PIN_NTC             GPIO_NUM_35   /* NTC (solo entrada, ADC1)           */
#define PIN_PULSADOR        GPIO_NUM_27   /* Activo en bajo, pull-up interna    */
#define PIN_LED_ALARMA      GPIO_NUM_26   /* 1 = encendido                      */
#define PIN_RELE_VENT       GPIO_NUM_25   /* 1 = encendido                      */

/* GPIO34 corresponde a ADC1_CH6 y GPIO35 a ADC1_CH7 en el ESP32 (tabla fija
 * del chip). Se usa ADC1 porque ADC2 está compartido con el Wi-Fi. */
#define ADC_CANAL_CORRIENTE ADC_CHANNEL_6
#define ADC_CANAL_NTC       ADC_CHANNEL_7

/* ------------------------------------------------------------------------- */
/* Parámetros del sistema                                                     */
/* ------------------------------------------------------------------------- */
#define ADC_MAX_LECTURA     4095.0F      /* 12 bits                            */
#define CORRIENTE_FONDO_A   20.0F        /* 4095 -> 20 A (lineal)              */
#define LIMITE_CORRIENTE_A  15.0F
#define LIMITE_TEMP_C       40.0F

#define NTC_BETA            3950.0F
#define NTC_T0_K            298.15F      /* 25 °C en kelvin                    */
#define KELVIN_A_CELSIUS    273.15F

#define PERIODO_CORRIENTE_MS   100U
#define PERIODO_TEMP_MS        1000U
#define PERIODO_PANEL_MS       1000U

#define ANTIRREBOTE_US      200000U      /* 200 ms                             */
#define LARGO_COLA          10U

/* Fases iniciales (desfase de arranque, NO cambian el periodo).
 * Se producen 11 lecturas por segundo (10 de corriente + 1 de temperatura) y
 * la cola tiene 10 huecos, así que entre dos vaciados del panel es
 * matemáticamente inevitable descartar al menos 1 lectura por segundo.
 * Con estas fases la temperatura llega justo después del vaciado del panel
 * (nunca se descarta) y la lectura descartada siempre es de corriente, que es
 * la que tiene redundancia (llega 10 veces por segundo). T_panel comparte fase
 * con T_corriente; como T_corriente tiene más prioridad, en el mismo tick
 * envía primero y luego el panel vacía. */
#define FASE_CORRIENTE_MS   20U
#define FASE_PANEL_MS       20U
#define FASE_TEMP_MS        70U

/* Prioridades, stacks y núcleo exigidos (R1). En ESP-IDF el tamaño de stack
 * de xTaskCreatePinnedToCore se expresa en BYTES, no en palabras. */
#define PRIO_ALARMA         4U
#define PRIO_CORRIENTE      3U
#define PRIO_TEMPERATURA    2U
#define PRIO_PANEL          1U
#define STACK_TAREA_BYTES   3072U
#define NUCLEO_TAREAS       0

/* ------------------------------------------------------------------------- */
/* Tipos                                                                      */
/* ------------------------------------------------------------------------- */
typedef enum {
    LECTURA_CORRIENTE = 0,
    LECTURA_TEMPERATURA = 1,
} tipo_lectura_t;

/* Elemento de la cola (R5): tipo, valor en float y tick de la lectura. */
typedef struct {
    tipo_lectura_t tipo;
    float          valor;
    TickType_t     tick;
} lectura_t;

/* ------------------------------------------------------------------------- */
/* Recursos compartidos                                                       */
/* ------------------------------------------------------------------------- */
static QueueHandle_t     s_cola_lecturas  = NULL;
static SemaphoreHandle_t s_mutex_consola  = NULL;   /* R7: protege toda impresión */
/* El driver ADC oneshot NO es thread-safe para llamadas sobre el mismo
 * handle desde varias tareas (lo indica la documentación de ESP-IDF), y
 * T_corriente y T_temperatura comparten la unidad ADC1. Por eso un mutex
 * propio para el ADC (con herencia de prioridad, al ser un mutex). */
static SemaphoreHandle_t s_mutex_adc      = NULL;
static adc_oneshot_unit_handle_t s_adc1   = NULL;

static TaskHandle_t s_h_alarma = NULL;              /* destino de la notificación de la ISR */

/* Contadores de lecturas descartadas por cola llena (R5), uno por tipo.
 * Cada contador solo lo escribe su propia tarea productora, así que no hay
 * carrera de escritura; 'volatile' para poder inspeccionarlos con depurador. */
static volatile uint32_t s_descartes_corriente   = 0U;
static volatile uint32_t s_descartes_temperatura = 0U;

/* Tick común de arranque: todas las tareas periódicas alinean su fase a él. */
static TickType_t s_tick_inicio = 0U;

/* ------------------------------------------------------------------------- */
/* Utilidades                                                                 */
/* ------------------------------------------------------------------------- */

/* [D1] Toma y entrega del mutex de consola en un solo sitio. Con portMAX_DELAY
 * (e INCLUDE_vTaskSuspend = 1, como en ESP-IDF) xSemaphoreTake espera sin
 * límite y no puede devolver pdFALSE: se descarta el retorno a propósito. */
static void consola_tomar(void)
{
    (void)xSemaphoreTake(s_mutex_consola, portMAX_DELAY);
}

static void consola_soltar(void)
{
    (void)fflush(stdout);   /* asegura que todo salió antes de soltar el mutex */
    (void)xSemaphoreGive(s_mutex_consola);
}

/* Lectura del ADC protegida por mutex. Devuelve el código de error del driver. */
static esp_err_t leer_adc(adc_channel_t canal, int *crudo)
{
    esp_err_t err;
    (void)xSemaphoreTake(s_mutex_adc, portMAX_DELAY);   /* [D1] igual que consola_tomar() */
    err = adc_oneshot_read(s_adc1, canal, crudo);
    (void)xSemaphoreGive(s_mutex_adc);
    return err;
}

/* Alinea la tarea a la fase indicada respecto de s_tick_inicio usando
 * vTaskDelayUntil, de modo que la referencia 'previo' queda lista para el
 * bucle periódico. Si la fase ya pasó, vTaskDelayUntil retorna sin esperar
 * pero igual deja 'previo' en el instante teórico (no se pierde la alineación). */
static void alinear_fase(TickType_t *previo, uint32_t fase_ms)
{
    *previo = s_tick_inicio;
    TickType_t inc = pdMS_TO_TICKS(fase_ms);
    if (inc == 0U) {
        inc = 1U;   /* vTaskDelayUntil exige incremento > 0 */
    }
    vTaskDelayUntil(previo, inc);
}

/* ------------------------------------------------------------------------- */
/* ISR del pulsador (R8)                                                      */
/* ------------------------------------------------------------------------- */
/* Solo toma la marca de tiempo y notifica a T_alarma. No imprime, no espera
 * y no toca ningún mutex. esp_timer_get_time() y xTaskNotifyFromISR() son
 * seguras en contexto de interrupción.
 * La notificación es de 32 bits, así que se envían los 32 bits bajos del
 * tiempo en µs. Como T_alarma solo calcula DIFERENCIAS con aritmética
 * uint32_t (módulo 2^32), el resultado es correcto mientras la diferencia
 * sea menor que ~71 minutos, lo que siempre se cumple aquí. */
static void IRAM_ATTR isr_pulsador(void *arg)
{
    (void)arg;
    uint32_t t_us = (uint32_t)esp_timer_get_time();
    BaseType_t despertar = pdFALSE;

    if (s_h_alarma != NULL) {
        /* eSetValueWithOverwrite: si llegan dos flancos antes de que la tarea
         * corra, se conserva el más reciente (no se bloquea la ISR). */
        (void)xTaskNotifyFromISR(s_h_alarma, t_us, eSetValueWithOverwrite, &despertar);
    }
    /* Si T_alarma (prio 4) quedó lista, se cambia a ella al salir de la ISR:
     * esto es lo que garantiza la respuesta rápida (R10). */
    portYIELD_FROM_ISR(despertar);
}

/* ------------------------------------------------------------------------- */
/* T_alarma (R9, R10)                                                         */
/* ------------------------------------------------------------------------- */
static void tarea_alarma(void *arg)
{
    (void)arg;
    bool     hay_atendida   = false;   /* la primera pulsación siempre se atiende */
    uint32_t t_ultima_us    = 0U;      /* marca de la última pulsación atendida   */

    for (;;) {
        uint32_t t_isr_us = 0U;
        /* Espera sin timeout. Se limpian todos los bits al salir para que el
         * valor recibido sea siempre el de la última pulsación. */
        (void)xTaskNotifyWait(0U, UINT32_MAX, &t_isr_us, portMAX_DELAY);

        /* Antirrebote por software: se compara con la marca de la última
         * pulsación ATENDIDA (no de la última recibida). [D2] sin el cast
         * redundante: la resta de dos uint32_t ya es uint32_t. */
        bool es_rebote = hay_atendida && ((t_isr_us - t_ultima_us) < ANTIRREBOTE_US);

        if (!es_rebote) {
            /* Lo primero es apagar el LED: así la latencia (y R10) no depende de
             * cuánto tarde luego en conseguir la consola. */
            (void)gpio_set_level(PIN_LED_ALARMA, 0U);
            uint32_t t_apagado_us = (uint32_t)esp_timer_get_time();

            hay_atendida = true;
            t_ultima_us  = t_isr_us;

            uint32_t latencia_us = t_apagado_us - t_isr_us;   /* resta módulo 2^32 */

            /* La impresión sí va protegida por el mutex de consola (R7). El mutex
             * tiene herencia de prioridad: si T_panel lo tiene, sube a prio 4
             * hasta soltarlo, lo que acota la espera a lo que dura el panel. */
            consola_tomar();
            (void)printf("Alarma reconocida, latencia: %" PRIu32 " us\n", latencia_us);
            consola_soltar();
        }
    }
}

/* ------------------------------------------------------------------------- */
/* T_corriente (R2, R3, R5)                                                   */
/* ------------------------------------------------------------------------- */
static void tarea_corriente(void *arg)
{
    (void)arg;
    TickType_t previo;
    /* Estado anterior de "corriente alta". Se parte de "no supera" para que,
     * si la primera lectura ya supera 15 A, cuente como cruce. */
    bool estaba_alta = false;

    alinear_fase(&previo, FASE_CORRIENTE_MS);

    for (;;) {
        int crudo = 0;
        esp_err_t err = leer_adc(ADC_CANAL_CORRIENTE, &crudo);

        if (err != ESP_OK) {
            /* Única impresión permitida en esta tarea (R3), protegida (R7). */
            consola_tomar();
            (void)printf("Error: lectura ADC de corriente fallida (%s)\n", esp_err_to_name(err));
            consola_soltar();
        } else {
            TickType_t tick_lectura = xTaskGetTickCount();
            float corriente = ((float)crudo / ADC_MAX_LECTURA) * CORRIENTE_FONDO_A;
            bool es_alta = (corriente > LIMITE_CORRIENTE_A);

            /* Detección de flanco: solo en el cruce "no supera -> supera". */
            if (es_alta && !estaba_alta) {
                (void)gpio_set_level(PIN_LED_ALARMA, 1U);
            }
            estaba_alta = es_alta;

            /* Envío no bloqueante (timeout 0). Si está llena, se descarta y se cuenta. */
            lectura_t msj = { .tipo = LECTURA_CORRIENTE, .valor = corriente, .tick = tick_lectura };
            if (xQueueSend(s_cola_lecturas, &msj, 0U) != pdPASS) {
                s_descartes_corriente++;
            }
        }

        /* Periodo exacto sin deriva: se suma el periodo al instante teórico
         * anterior, no al instante actual. */
        vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_CORRIENTE_MS));
    }
}

/* ------------------------------------------------------------------------- */
/* T_temperatura (R2, R4, R5)                                                 */
/* ------------------------------------------------------------------------- */
static void tarea_temperatura(void *arg)
{
    (void)arg;
    TickType_t previo;

    alinear_fase(&previo, FASE_TEMP_MS);

    for (;;) {
        int crudo = 0;
        esp_err_t err = leer_adc(ADC_CANAL_NTC, &crudo);

        if (err != ESP_OK) {
            consola_tomar();
            (void)printf("Error: lectura ADC de temperatura fallida (%s)\n", esp_err_to_name(err));
            consola_soltar();
        } else {
            TickType_t tick_lectura = xTaskGetTickCount();

            /* Se limita a 1..4094 para evitar ln(0) y la división por cero. */
            if (crudo < 1) {
                crudo = 1;
            }
            if (crudo > 4094) {
                crudo = 4094;
            }

            /* NTC en la parte baja del divisor: x = Rntc/(R+Rntc), luego
             * x/(1-x) = Rntc/R0 y se aplica la ecuación beta indicada. */
            float frac = (float)crudo / ADC_MAX_LECTURA;
            float inv_t = (logf(frac / (1.0F - frac)) / NTC_BETA) + (1.0F / NTC_T0_K);
            float temp_c = (1.0F / inv_t) - KELVIN_A_CELSIUS;

            /* R4: control todo/nada sin histéresis, tal como se especifica. */
            (void)gpio_set_level(PIN_RELE_VENT, (temp_c > LIMITE_TEMP_C) ? 1U : 0U);

            lectura_t msj = { .tipo = LECTURA_TEMPERATURA, .valor = temp_c, .tick = tick_lectura };
            if (xQueueSend(s_cola_lecturas, &msj, 0U) != pdPASS) {
                s_descartes_temperatura++;
            }
        }

        vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_TEMP_MS));
    }
}

/* ------------------------------------------------------------------------- */
/* T_panel (R2, R6, R7)                                                       */
/* ------------------------------------------------------------------------- */
static void tarea_panel(void *arg)
{
    (void)arg;
    TickType_t previo;
    /* Últimos valores conocidos. Se conservan entre ciclos: si en un segundo
     * no llegó lectura nueva de algún tipo, se muestra la última recibida. */
    float ultima_corriente = 0.0F;
    float ultima_temp      = 0.0F;
    /* [D4] Por los desfases, el primer panel (20 ms) sale antes de la primera
     * temperatura (70 ms) y mostraba "0.0 C", un dato que no existe. El panel
     * espera a tener al menos una temperatura: el primero sale a ≈ 1,02 s. */
    bool hay_temperatura = false;

    alinear_fase(&previo, FASE_PANEL_MS);

    for (;;) {
        /* Vaciar la cola sin bloquear (timeout 0) quedándose con lo último. */
        lectura_t msj;
        while (xQueueReceive(s_cola_lecturas, &msj, 0U) == pdPASS) {
            if (msj.tipo == LECTURA_CORRIENTE) {
                ultima_corriente = msj.valor;
            } else {
                ultima_temp = msj.valor;
                hay_temperatura = true;
            }
        }

        if (hay_temperatura) {
            /* Estado REAL leído de los pines (configurados como entrada/salida,
             * por eso gpio_get_level devuelve el nivel efectivo del pin). */
            int led  = gpio_get_level(PIN_LED_ALARMA);
            int rele = gpio_get_level(PIN_RELE_VENT);

            /* Todo el panel dentro de una sola sección crítica del mutex de
             * consola: ninguna otra tarea puede intercalar texto (R7). */
            consola_tomar();
            (void)printf("--- PANEL DEL TABLERO ---\n");
            (void)printf("Corriente: %.1f A\n", (double)ultima_corriente);
            (void)printf("Temperatura: %.1f C\n", (double)ultima_temp);
            (void)printf("LED alarma: %s | Rele ventilador: %s\n",
                         (led != 0)  ? "ENCENDIDO" : "APAGADO",
                         (rele != 0) ? "ENCENDIDO" : "APAGADO");
            if (ultima_corriente > LIMITE_CORRIENTE_A) {
                (void)printf("AVISO: sobrecorriente %.1f A (limite %.1f A)\n",
                             (double)ultima_corriente, (double)LIMITE_CORRIENTE_A);
            }
            /* DIAGNÓSTICO (no es parte del firmware): stack libre mínimo de T_panel */
            (void)printf("[diag] T_panel: stack libre minimo %u bytes\n",
                         (unsigned)uxTaskGetStackHighWaterMark(NULL));
            consola_soltar();
        }

        vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_PANEL_MS));
    }
}

/* ------------------------------------------------------------------------- */
/* Inicialización de hardware                                                 */
/* ------------------------------------------------------------------------- */
static void iniciar_gpio(void)
{
    /* LED y relé como ENTRADA/SALIDA: así se puede leer el estado real del
     * pin desde T_panel (en modo solo salida gpio_get_level devuelve 0). */
    gpio_config_t salidas = {
        .pin_bit_mask = (1ULL << (uint32_t)PIN_LED_ALARMA) | (1ULL << (uint32_t)PIN_RELE_VENT),
        .mode         = GPIO_MODE_INPUT_OUTPUT,
        .pull_up_en   = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type    = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&salidas));
    (void)gpio_set_level(PIN_LED_ALARMA, 0U);
    (void)gpio_set_level(PIN_RELE_VENT, 0U);

    /* Pulsador: entrada con pull-up interna. La interrupción se deja
     * DESHABILITADA aquí; se habilita después de crear T_alarma (R11). */
    gpio_config_t pulsador = {
        .pin_bit_mask = (1ULL << (uint32_t)PIN_PULSADOR),
        .mode         = GPIO_MODE_INPUT,
        .pull_up_en   = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type    = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&pulsador));
}

static void iniciar_adc(void)
{
    adc_oneshot_unit_init_cfg_t cfg_unidad = {
        .unit_id  = ADC_UNIT_1,
        .ulp_mode = ADC_ULP_MODE_DISABLE,
    };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&cfg_unidad, &s_adc1));

    /* ADC_ATTEN_DB_12 es la atenuación que permite el rango completo hasta
     * ~3,3 V (ADC_ATTEN_DB_11 está obsoleto en v5.x). 12 bits -> 0..4095. */
    adc_oneshot_chan_cfg_t cfg_canal = {
        .atten    = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(s_adc1, ADC_CANAL_CORRIENTE, &cfg_canal));
    ESP_ERROR_CHECK(adc_oneshot_config_channel(s_adc1, ADC_CANAL_NTC, &cfg_canal));
}

/* Habilita la interrupción por flanco de bajada del pulsador (R8, R11). */
static void habilitar_interrupcion_pulsador(void)
{
    ESP_ERROR_CHECK(gpio_set_intr_type(PIN_PULSADOR, GPIO_INTR_NEGEDGE));
    /* Flags 0: interrupción normal (no IRAM-only). El servicio se instala
     * desde app_main, que corre en el núcleo 0, así que la interrupción
     * también queda en el núcleo 0, igual que T_alarma. */
    ESP_ERROR_CHECK(gpio_install_isr_service(0));
    ESP_ERROR_CHECK(gpio_isr_handler_add(PIN_PULSADOR, isr_pulsador, NULL));
    ESP_ERROR_CHECK(gpio_intr_enable(PIN_PULSADOR));
}

/* ------------------------------------------------------------------------- */
/* Creación de tareas                                                         */
/* ------------------------------------------------------------------------- */
/* [D2][D7] Una sola salida. El mensaje de error no lo pide la especificación
 * (se conserva de la IA porque un fallo silencioso sería peor). */
static bool crear_tarea(TaskFunction_t funcion, const char *nombre, UBaseType_t prio,
                        TaskHandle_t *manejador)
{
    bool creada = (xTaskCreatePinnedToCore(funcion, nombre,
                                           (funcion == tarea_panel) ? 1024U : STACK_TAREA_BYTES, NULL,
                                           prio, manejador, NUCLEO_TAREAS) == pdPASS);
    if (!creada) {
        consola_tomar();
        (void)printf("Error: no se pudo crear la tarea %s\n", nombre);
        consola_soltar();
    }
    return creada;
}

/* ------------------------------------------------------------------------- */
/* app_main                                                                   */
/* ------------------------------------------------------------------------- */
void app_main(void)
{
    /* 1) Primero la cola y los mutex: sin ellos no tiene sentido arrancar. */
    s_cola_lecturas = xQueueCreate(LARGO_COLA, sizeof(lectura_t));
    s_mutex_consola = xSemaphoreCreateMutex();
    s_mutex_adc     = xSemaphoreCreateMutex();

    if ((s_cola_lecturas == NULL) || (s_mutex_consola == NULL) || (s_mutex_adc == NULL)) {
        /* R11: aquí todavía no hay otras tareas, se imprime directamente
         * (el mutex de consola podría no existir). No se crea ninguna tarea. */
        (void)printf("Error: sin memoria para crear la cola o el mutex\n");
        (void)fflush(stdout);
        if (s_cola_lecturas != NULL) {
            vQueueDelete(s_cola_lecturas);
        }
        if (s_mutex_consola != NULL) {
            vSemaphoreDelete(s_mutex_consola);
        }
        if (s_mutex_adc != NULL) {
            vSemaphoreDelete(s_mutex_adc);
        }
    } else {
        /* 2) Hardware. */
        iniciar_gpio();
        iniciar_adc();

        /* 3) Referencia común de tiempo para alinear las fases de las tareas. */
        s_tick_inicio = xTaskGetTickCount();

        /* 4) [D7] Las cuatro tareas y, solo si todas existen, la interrupción
         *    (R11 pide que sea después de crear T_alarma: se cumple igual, y
         *    no queda un sistema a medias si falta memoria para alguna). */
        bool tareas_ok = crear_tarea(tarea_alarma, "T_alarma", PRIO_ALARMA, &s_h_alarma);
        if (tareas_ok) {
            tareas_ok = crear_tarea(tarea_corriente, "T_corriente", PRIO_CORRIENTE, NULL);
        }
        if (tareas_ok) {
            tareas_ok = crear_tarea(tarea_temperatura, "T_temperatura", PRIO_TEMPERATURA, NULL);
        }
        if (tareas_ok) {
            tareas_ok = crear_tarea(tarea_panel, "T_panel", PRIO_PANEL, NULL);
        }

        if (tareas_ok) {
            habilitar_interrupcion_pulsador();
        }
    }

    /* app_main termina; las tareas siguen corriendo (en ESP-IDF retornar de
     * app_main es válido: la tarea main se elimina sola). */
}
