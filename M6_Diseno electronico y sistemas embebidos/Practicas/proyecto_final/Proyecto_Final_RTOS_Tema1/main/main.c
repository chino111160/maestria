/*
 * Tema 1 - Planificacion de tiempo real (Liu-Layland / RTA) en ESP-IDF + FreeRTOS.
 * Diseno: docs/01-diseno.md. Un solo nucleo (CONFIG_FREERTOS_UNICORE), tick de 1 ms.
 *
 * Tres tareas periodicas con prioridades unicas Rate Monotonic y una cuarta (tLog) de
 * menor prioridad que imprime el resumen. El potenciometro fija factor = 0.5 + 1.5*pos,
 * que escala el computo C de las tres tareas.
 *
 * Supuestos (listados al final de la especificacion):
 *  - Liberacion teorica = t0 + k*T en esp_timer (us). t0 se toma una vez, comun.
 *  - C se consume con un bucle de iteraciones calibrado (no con reloj de pared).
 */
#include <stdio.h>
#include <stdint.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_timer.h"
#include "esp_adc/adc_oneshot.h"

#define N_TAREAS 3

typedef struct {
    const char *nombre;
    uint32_t C_us, T_us, D_us;      /* nominales (factor 1) */
    UBaseType_t prio;
    volatile int64_t r_max_us;      /* maximo R desde el ultimo resumen */
    volatile uint32_t inst, miss;   /* instancias y plazos incumplidos del intervalo */
} tarea_t;

static tarea_t T[N_TAREAS] = {
    { "tSensor",  2000, 10000, 10000, 4, 0, 0, 0 },
    { "tControl", 5000, 25000, 25000, 3, 0, 0, 0 },
    { "tReporte", 12000, 60000, 60000, 2, 0, 0, 0 },
};

static volatile float g_factor = 1.0f;
static volatile float g_pos = 0.5f;
static uint32_t g_iter_por_ms;               /* calibracion */
static volatile uint32_t g_sumidero;         /* evita que el compilador elimine el bucle */
static int64_t g_t0_us;
static TickType_t g_t0_tick;
static adc_oneshot_unit_handle_t g_adc;

/* Consume 'ms' de CPU contando iteraciones: si la tarea es interrumpida, el C consumido no cambia. */
static void consumir(float ms)
{
    uint32_t n = (uint32_t)(ms * (float)g_iter_por_ms);
    uint32_t acc = 0;
    for (uint32_t i = 0; i < n; i++) {
        acc += i ^ (acc << 1);
    }
    g_sumidero = acc;
}

/* Calibracion con una sola tarea corriendo (las demas aun no existen). */
static void calibrar(void)
{
    const uint32_t N = 2000000;
    int64_t a = esp_timer_get_time();
    uint32_t acc = 0;
    for (uint32_t i = 0; i < N; i++) {
        acc += i ^ (acc << 1);
    }
    g_sumidero = acc;
    int64_t us = esp_timer_get_time() - a;
    g_iter_por_ms = (uint32_t)((int64_t)N * 1000 / us);
    printf("CALIBRACION: %u iteraciones/ms (N=%u en %lld us)\n",
           (unsigned)g_iter_por_ms, (unsigned)N, (long long)us);
}

static void registrar(tarea_t *t, int64_t liberacion_us)
{
    int64_t r = esp_timer_get_time() - liberacion_us;
    if (r > t->r_max_us) t->r_max_us = r;
    t->inst++;
    if (r > (int64_t)t->D_us) t->miss++;
}

static void tarea_periodica(void *arg)
{
    tarea_t *t = (tarea_t *)arg;
    TickType_t last = g_t0_tick;
    uint32_t k = 0;
    const TickType_t periodo = pdMS_TO_TICKS(t->T_us / 1000);
    for (;;) {
        vTaskDelayUntil(&last, periodo);              /* liberacion absoluta, sin deriva */
        k++;
        int64_t lib = g_t0_us + (int64_t)k * t->T_us; /* instante teorico de liberacion */
        if (t == &T[0]) {                             /* tSensor: lee el potenciometro */
            int raw = 0;
            if (adc_oneshot_read(g_adc, ADC_CHANNEL_6, &raw) == ESP_OK) {
                float pos = (float)raw / 4095.0f;
                g_pos = 0.8f * g_pos + 0.2f * pos;    /* filtro IIR simple */
                g_factor = 0.5f + 1.5f * g_pos;
            }
        }
        consumir((float)t->C_us / 1000.0f * g_factor);
        registrar(t, lib);
    }
}

static void tarea_log(void *arg)
{
    (void)arg;
    for (;;) {
        vTaskDelay(pdMS_TO_TICKS(1000));
        float f = g_factor, u = 0;
        for (int i = 0; i < N_TAREAS; i++) u += f * (float)T[i].C_us / (float)T[i].T_us;
        printf("[%lld ms] pos=%.2f factor=%.2f U=%.3f\n",
               (long long)(esp_timer_get_time() / 1000), g_pos, f, u);
        for (int i = 0; i < N_TAREAS; i++) {
            printf("  %-8s inst=%u Rmax=%.2f ms D=%u ms incumple=%u%s\n", T[i].nombre,
                   (unsigned)T[i].inst, (double)T[i].r_max_us / 1000.0,
                   (unsigned)(T[i].D_us / 1000), (unsigned)T[i].miss,
                   T[i].miss ? "  <== PLAZO INCUMPLIDO" : "");
            T[i].r_max_us = 0; T[i].inst = 0; T[i].miss = 0;
        }
    }
}

void app_main(void)
{
    adc_oneshot_unit_init_cfg_t ucfg = { .unit_id = ADC_UNIT_1 };
    ESP_ERROR_CHECK_WITHOUT_ABORT(adc_oneshot_new_unit(&ucfg, &g_adc));
    adc_oneshot_chan_cfg_t ccfg = { .atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12 };
    ESP_ERROR_CHECK_WITHOUT_ABORT(adc_oneshot_config_channel(g_adc, ADC_CHANNEL_6, &ccfg));

    calibrar();
    printf("ARRANQUE: tres tareas RM, tick=%d Hz\n", (int)configTICK_RATE_HZ);

    g_t0_tick = xTaskGetTickCount();
    g_t0_us = esp_timer_get_time();
    for (int i = 0; i < N_TAREAS; i++) {
        xTaskCreate(tarea_periodica, T[i].nombre, 3072, &T[i], T[i].prio, NULL);
    }
    xTaskCreate(tarea_log, "tLog", 4096, NULL, 1, NULL);
    vTaskDelete(NULL);   /* app_main (prioridad 1) ya no hace falta */
}
