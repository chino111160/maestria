# 02 — Especificación que se entrega a la IA

> Rúbrica de uso crítico de la IA (10 %): «errores de la IA detectados, corregidos y justificados». La especificación determina la calidad del código; cuanto más precisa, más claro será cuál error es de la IA y cuál de la especificación.
>
> Sale directamente de `01-diseno.md` (commit `7886974`, 2026-11-26). Redactada con ayuda del asistente de esta sesión; se entrega a **otra** IA (chat nuevo de claude.ai, sin herramientas).

## Decisiones sobre la especificación (las conoce el estudiante, no la IA)

- Describe **comportamiento y salida**, no la solución: no se le dice qué funciones de ESP-IDF usar para el ADC ni cómo calcular la latencia. Solo se exige «las APIs vigentes de ESP-IDF v5.5». Así se puede observar el error típico E1 (API vieja o inventada) sin provocarlo a propósito.
- Los **textos de la consola se fijan al carácter**, porque la verificación compara la salida con la de la referencia (`capturar_serie.py`).
- Se fijan los mecanismos de FreeRTOS del diseño (cola, mutex, notificación desde la ISR, `vTaskDelayUntil`) porque son requisitos de la demostración, no detalles de implementación.
- No se menciona MISRA ni el análisis estático: se quiere ver el código que la IA escribe por defecto.

## Texto que se pega en el chat (versión v1)

Copiar desde la línea `=== INICIO ===` hasta `=== FIN ===`, ambas incluidas.

```text
=== INICIO ===
Necesito el firmware completo de un nodo de monitoreo de un tablero eléctrico para un ESP32.

CONTEXTO FIJO
- Lenguaje C con ESP-IDF v5.5 y FreeRTOS (el que trae ESP-IDF). Prohibido usar APIs de Arduino.
- Usa solo APIs vigentes en ESP-IDF v5.5.
- Placa ESP32 DevKit C v4, simulada en Wokwi. Circuito (diagram.json de Wokwi):
{
  "parts": [
    { "type": "board-esp32-devkit-c-v4", "id": "esp" },
    { "type": "wokwi-potentiometer", "id": "pot1" },
    { "type": "wokwi-ntc-temperature-sensor", "id": "ntc1" },
    { "type": "wokwi-pushbutton", "id": "btn1", "attrs": { "bounce": "0" } },
    { "type": "wokwi-led", "id": "led1", "attrs": { "color": "red" } },
    { "type": "wokwi-resistor", "id": "r1", "attrs": { "value": "220" } },
    { "type": "wokwi-relay-module", "id": "relay1" }
  ],
  "connections": [
    [ "pot1:VCC", "esp:3V3" ], [ "pot1:GND", "esp:GND.1" ], [ "pot1:SIG", "esp:34" ],
    [ "ntc1:VCC", "esp:3V3" ], [ "ntc1:GND", "esp:GND.1" ], [ "ntc1:OUT", "esp:35" ],
    [ "btn1:1.l", "esp:27" ], [ "btn1:2.l", "esp:GND.1" ],
    [ "esp:26", "r1:1" ], [ "r1:2", "led1:A" ], [ "led1:C", "esp:GND.2" ],
    [ "relay1:VCC", "esp:3V3" ], [ "relay1:GND", "esp:GND.2" ], [ "relay1:IN", "esp:25" ]
  ]
}
- Consola por UART0 a 115200 baudios con printf.
- El proyecto se compila con idf.py build; entrégame solo main/main.c.

ENTRADAS Y SALIDAS
- Corriente: potenciómetro en GPIO34. Lectura de 12 bits (0 a 4095) que corresponde a 0 a 20 A de forma lineal, con la atenuación que permita leer de 0 a 3,3 V.
- Temperatura: sensor NTC de Wokwi en GPIO35 (beta 3950, 10 kΩ a 25 °C; el NTC está en la parte baja del divisor). Con x = lectura/4095, limitando la lectura a 1..4094: 1/T = ln(x/(1-x))/3950 + 1/298,15, con T en kelvin; luego pasar a °C.
- Pulsador en GPIO27, conectado a GND (activo en bajo), con la resistencia de pull-up interna.
- LED de alarma en GPIO26 (1 = encendido).
- Relé del ventilador en GPIO25 (1 = encendido).

REQUISITOS (cada uno se verificará)
R1. Cuatro tareas de FreeRTOS, todas en el núcleo 0, con estos nombres, prioridades y tamaños de stack en bytes:
    T_alarma prioridad 4, 3072 bytes; T_corriente prioridad 3, 3072 bytes;
    T_temperatura prioridad 2, 3072 bytes; T_panel prioridad 1, 3072 bytes.
R2. T_corriente se ejecuta cada 100 ms, T_temperatura cada 1000 ms y T_panel cada 1000 ms, con periodo exacto que no se acumule desfase (usar vTaskDelayUntil).
R3. T_corriente: lee la corriente; si la corriente pasa de no superar 15 A a superar 15 A, enciende el LED de alarma. El LED NO se vuelve a encender en cada lectura mientras la corriente siga alta: solo en el cruce. T_corriente no imprime nada salvo un error de lectura del ADC.
R4. T_temperatura: lee la temperatura y enciende el relé si es mayor que 40 °C; si no, lo apaga.
R5. T_corriente y T_temperatura envían cada lectura a una cola de 10 elementos. Cada elemento lleva el tipo de lectura (corriente o temperatura), el valor en float y el tick del momento de la lectura. El envío no debe bloquear nunca (timeout 0); si la cola está llena, la lectura se descarta y se cuenta en un contador por tipo.
R6. T_panel, cada segundo, saca de la cola todo lo que haya sin bloquearse, se queda con la última corriente y la última temperatura, lee el estado real del LED y del relé desde los propios pines, e imprime exactamente estas líneas (con un decimal):
    --- PANEL DEL TABLERO ---
    Corriente: 12.3 A
    Temperatura: 24.0 C
    LED alarma: ENCENDIDO | Rele ventilador: APAGADO
    y, solo si la última corriente supera 15 A, una quinta línea:
    AVISO: sobrecorriente 18.2 A (limite 15.0 A)
    (ENCENDIDO o APAGADO según el estado real de cada pin.)
R7. La consola es un recurso compartido: toda impresión de cualquier tarea se protege con un mutex, y el panel completo (sus 4 o 5 líneas) se imprime de una sola vez sin que otra tarea pueda intercalar texto.
R8. El pulsador genera una interrupción por flanco de bajada. La rutina de interrupción solo debe avisar a T_alarma mediante una notificación directa a la tarea, enviándole la marca de tiempo del instante de la pulsación en microsegundos; no puede imprimir, esperar ni tomar el mutex.
R9. T_alarma espera la notificación sin timeout; ignora las pulsaciones que lleguen a menos de 200 ms de la última atendida (antirrebote); al atender una, apaga el LED de alarma e imprime exactamente:
    Alarma reconocida, latencia: 25 us
    donde la latencia es el tiempo en microsegundos desde la interrupción hasta que T_alarma apagó el LED.
R10. La respuesta al pulsador debe tardar menos de 50 ms.
R11. La interrupción del pulsador se habilita después de crear T_alarma. Si no hay memoria para crear la cola o el mutex, se imprime "Error: sin memoria para crear la cola o el mutex" y no se crean las tareas.

FORMATO DE LA RESPUESTA
- Un solo archivo main/main.c completo, compilable, con comentarios en español que expliquen cada decisión.
- No escribas CMakeLists.txt ni sdkconfig: ya existen.
- Al final, fuera del código, lista los supuestos que hiciste y cualquier requisito que no hayas podido cumplir.
=== FIN ===
```

## Requisitos y cómo se verifica cada uno

| ID | Requisito (resumen) | Cómo se verifica |
|---|---|---|
| R1 | 4 tareas, núcleo 0, prioridades y stacks | Revisión manual de `xTaskCreatePinnedToCore` |
| R2 | Periodos con `vTaskDelayUntil` | Revisión manual; marcas de tiempo del log (un panel por segundo sin deriva) |
| R3 | LED solo en el cruce de 15 A | Simulación: tras reconocer la alarma con la corriente alta, el LED no se vuelve a encender |
| R4 | Relé sobre 40 °C | Simulación: NTC a 60 °C y a 24 °C |
| R5 | Cola de 10, timeout 0, descartes contados | Revisión manual; MISRA 17.7 si se ignora el retorno |
| R6 | Formato exacto del panel | `capturar_serie.py` con los textos esperados; comparación con el log de la referencia |
| R7 | Mutex de consola | Simulación (ningún panel mezclado) y revisión manual |
| R8 | ISR mínima con notificación | Revisión manual (palabras clave: `FromISR`, `printf`, `portYIELD_FROM_ISR`) |
| R9 | Antirrebote y formato de la latencia | Simulación: ráfaga de pulsaciones |
| R10 | Latencia < 50 ms | Valores impresos por T_alarma |
| R11 | Orden de inicio y error de memoria | Revisión manual |

## Versiones de la especificación

| Versión | Fecha | Cambio y motivo |
|---|---|---|
| v1 | 2026-11-26 | Primera, derivada de `01-diseno.md` |
