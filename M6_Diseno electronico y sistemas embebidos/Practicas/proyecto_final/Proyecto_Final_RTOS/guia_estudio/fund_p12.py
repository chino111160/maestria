# Partes 1 y 2 de «Fundamentos y términos técnicos explicados».
from fund_base import *  # noqa: F401,F403

# ================================================================ PARTE 1
parte("La computadora por dentro (desde cero)")
p("Antes de hablar de tareas o de interrupciones, hace falta un vocabulario mínimo sobre cómo una máquina guarda y procesa "
  "información. Esta parte lo da.")
h2("1.A La información digital")
termino("Digital (frente a analógico)",
        "Una señal **analógica** puede tomar cualquier valor (2,371 V); una señal **digital** solo toma unos pocos valores "
        "permitidos, normalmente dos: «alto» y «bajo».",
        ["El mundo físico es analógico: la corriente de un alimentador, la temperatura de un transformador. Una computadora, en "
         "cambio, solo trabaja con dos estados eléctricos: tensión **alta** (en el ESP32, unos 3,3 V) o tensión **baja** (0 V). "
         "Se escriben como **1** y **0**.",
         "Trabajar con solo dos estados hace a los circuitos muy robustos frente al ruido: da igual si el «1» llega como 3,1 V o "
         "como 3,3 V; se sigue leyendo como 1. Para que la computadora entienda una magnitud analógica hace falta "
         "**convertirla** a números: eso lo hace el ADC ([[adc]])."],
        analogia="Un contacto auxiliar de un interruptor es digital: abierto o cerrado. La corriente que mide un TC es analógica: "
                 "cualquier valor entre 0 y el máximo.",
        proyecto="El pulsador, el LED y el relé son digitales (0 o 1). El potenciómetro y la NTC son analógicos y pasan por el ADC.",
        clave="digital")
termino("Bit",
        "La unidad mínima de información: un solo **0** o **1**.",
        ["La palabra viene de *binary digit* (dígito binario). Un bit es como un interruptor: encendido o apagado. Con un bit "
         "se puede representar cualquier cosa que tenga dos estados: LED encendido/apagado, pulsador presionado/suelto, "
         "verdadero/falso.",
         "Juntando bits se representan cosas más ricas. Con **n** bits hay **2ⁿ** combinaciones posibles: con 2 bits hay 4 "
         "(00, 01, 10, 11); con 8 bits, 256; con 12 bits, **4096**; con 32 bits, unos 4300 millones."],
        ingles="bit (binary digit)",
        proyecto="El ADC del ESP32 es «de 12 bits»: entrega números entre 0 y 2¹² − 1 = **4095**. De ahí sale el `4095.0F` "
                 "que ves en `main.c`.",
        clave="bit")
termino("Byte",
        "Un grupo de **8 bits**. Es la unidad con la que se mide la memoria.",
        ["Un byte puede guardar un número de 0 a 255, o una letra (en la tabla ASCII, la «A» es el 65). Los múltiplos son: "
         "**kilobyte (KB)** ≈ 1000 bytes (en memoria, a menudo 1024) y **megabyte (MB)** ≈ un millón de bytes.",
         "No confundir **bit** (b minúscula) con **byte** (B mayúscula): «115 200 bit/s» no es lo mismo que «115 200 B/s»."],
        ingles="byte",
        proyecto="La pila de cada tarea se da en bytes: `3072U` son 3072 bytes = 3 KB. En el defecto I5 se redujo a 1024 bytes "
                 "(1 KB) y le sobraron solo 52 bytes.",
        clave="byte")
termino("Sistema binario y hexadecimal",
        "Formas de escribir números: el **binario** usa solo 0 y 1 (base 2); el **hexadecimal** usa 0–9 y A–F (base 16) y es "
        "una forma compacta de escribir binario.",
        ["Nosotros contamos en **decimal** (base 10). La computadora «cuenta» en **binario**: 0, 1, 10, 11, 100… "
         "(el 5 decimal es 101 en binario). Como los números binarios son larguísimos, los programadores usan "
         "**hexadecimal**: cada dígito hexadecimal equivale exactamente a 4 bits. Así, 1111 1111 (binario) = FF (hexadecimal) "
         "= 255 (decimal).",
         "En C, un número hexadecimal se escribe con el prefijo `0x`: `0xFF` es 255. Las direcciones de memoria y las huellas "
         "(hash) se muestran casi siempre en hexadecimal."],
        ingles="binary / hexadecimal",
        ejemplo="La huella `ELF file SHA256: d0cadbe81…` que imprime el ESP32 está en hexadecimal: cada letra o cifra son 4 bits.",
        proyecto="Cuando el ESP32 se cae, imprime direcciones como `0x400d1234`: son posiciones de memoria en hexadecimal.",
        clave="hex")
termino("Tamaño de un número y desbordamiento",
        "Cada número en la computadora ocupa una cantidad fija de bits; si un resultado no cabe, **se desborda** y «da la "
        "vuelta» como un odómetro.",
        ["Un número de 32 bits sin signo va de 0 a 4 294 967 295. Si se le suma 1 al máximo, vuelve a **0**, igual que un "
         "odómetro de 5 cifras pasa de 99 999 a 00 000. A esto se le llama **desbordamiento** (*overflow*) o «vuelta».",
         "No siempre es un error: si solo se calculan **diferencias** entre dos valores, la vuelta se compensa sola "
         "(«aritmética modular»). Pero si no se tiene en cuenta, produce resultados absurdos."],
        ingles="overflow / wrap-around",
        analogia="El registrador electromecánico de un medidor de energía: al llegar a 99 999 kWh vuelve a 0, y la facturación "
                 "se calcula restando lecturas, así que sigue funcionando.",
        proyecto="La ISR guarda la hora en microsegundos en un `uint32_t` (32 bits). Ese contador da la vuelta cada "
                 "2³² µs ≈ **71 minutos**. Como T_alarma solo calcula la **diferencia** (hora de apagado − hora de la ISR), el "
                 "resultado es correcto aunque haya dado la vuelta. Lo explica el comentario de `isr_pulsador`.",
        clave="desborde")
termino("Número entero y número con decimales (coma flotante)",
        "Un **entero** no tiene decimales (3, −7, 4095); un número en **coma flotante** (*float*) sí los tiene (12,37), con "
        "precisión limitada.",
        ["La computadora guarda los enteros de forma exacta. Los números con decimales se guardan en un formato llamado "
         "**coma flotante**, parecido a la notación científica (1,237 × 10¹), que en el caso de `float` (32 bits) tiene unas 7 "
         "cifras significativas. Es suficiente para mostrar 12,3 A o 24,0 °C.",
         "Las operaciones con decimales son más lentas que con enteros, e **imprimirlas** con `printf` usa bastante memoria de "
         "pila ([[pila]])."],
        ingles="integer / floating point",
        proyecto="La lectura del ADC es un entero (`int`, 0–4095). La corriente y la temperatura convertidas son `float`. "
                 "Por eso T_panel, que imprime `float`, es la tarea que más pila consume.",
        clave="float")

h2("1.B La máquina")
termino("Procesador (CPU)",
        "El «cerebro» que ejecuta, una tras otra, las instrucciones del programa.",
        ["La **CPU** (*Central Processing Unit*) solo sabe hacer cosas muy simples: sumar, comparar, copiar un dato de un "
         "lugar a otro, saltar a otra parte del programa. Lo hace **muy rápido**: cientos de millones de veces por segundo. "
         "Todo lo complejo (calcular una temperatura, imprimir un panel) se construye con miles de esas operaciones simples.",
         "Una CPU ejecuta **una instrucción a la vez** (por núcleo). Esto es clave para entender el RTOS: si hay cuatro tareas, "
         "en realidad se van **turnando** el procesador."],
        ingles="CPU (Central Processing Unit)",
        proyecto="El ESP32 tiene una CPU de arquitectura **Xtensa** (de Tensilica, hoy Cadence), configurada a 160 MHz.",
        clave="cpu")
termino("Núcleo",
        "Cada una de las CPU independientes que hay dentro de un mismo chip.",
        ["Un procesador con **dos núcleos** puede ejecutar dos cosas **a la vez de verdad** (en paralelo). El ESP32 tiene dos: "
         "el núcleo 0 (llamado PRO_CPU) y el núcleo 1 (APP_CPU).",
         "Con dos núcleos el análisis de tiempos se complica, porque dos tareas pueden correr simultáneamente y competir por "
         "recursos de formas más difíciles de prever."],
        ingles="core",
        proyecto="Por simplicidad, la especificación fija **todas las tareas en el núcleo 0** (`NUCLEO_TAREAS 0`). Así el nodo "
                 "se comporta como un sistema de un solo procesador, que es el modelo clásico de la teoría de tiempo real.",
        clave="nucleo")
termino("Reloj y frecuencia (MHz)",
        "El «metrónomo» del procesador: cada pulso del reloj avanza un paso; la frecuencia dice cuántos pasos por segundo.",
        ["**160 MHz** (megahercios) significa 160 millones de pulsos por segundo. Cada instrucción simple tarda uno o pocos "
         "pulsos. Un ciclo de reloj a 160 MHz dura 6,25 nanosegundos.",
         "No confundir este reloj (muy rápido, de hardware) con el **tick** del RTOS ([[tick]]), que es mucho más lento "
         "(1 ms) y lo usa el sistema operativo para medir el tiempo."],
        ingles="clock / frequency",
        analogia="Igual que los 60 Hz de la red marcan el ritmo de todo el sistema eléctrico, el reloj marca el ritmo de todo el "
                 "chip, pero millones de veces más rápido.",
        proyecto="`CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ=160` en el archivo `sdkconfig`.",
        clave="reloj")
termino("Instrucción y código máquina",
        "Una **instrucción** es una orden elemental para la CPU; el **código máquina** es el programa escrito en esas órdenes, "
        "como números binarios.",
        ["La CPU no entiende C. Solo entiende instrucciones binarias propias de su arquitectura (Xtensa, ARM, x86…). Por eso un "
         "programa escrito en C tiene que **traducirse** (compilarse, [[compilacion]]) a código máquina antes de poder "
         "ejecutarse.",
         "El código máquina de un procesador no sirve para otro: el de tu PC (x86) no corre en el ESP32 (Xtensa)."],
        ingles="instruction / machine code",
        clave="codigomaquina")
termino("Memoria RAM",
        "Memoria rápida donde el programa guarda los datos **que cambian** mientras corre; se borra al apagar.",
        ["**RAM** (*Random Access Memory*) es la «mesa de trabajo»: ahí viven las variables, las pilas de las tareas, las colas, "
         "los mensajes. Es rápida pero **volátil**: al quitar la alimentación se pierde todo.",
         "El ESP32 tiene unos 520 KB de RAM interna, poquísimo comparado con un PC (miles de millones de bytes). Por eso en "
         "embebidos se cuenta cada byte, y por eso el tamaño de la pila importa."],
        ingles="RAM (Random Access Memory)",
        proyecto="La palabra **IRAM** (en `IRAM_ATTR`, [[iram]]) es una zona de esta RAM interna donde se guarda código que debe "
                 "poder ejecutarse siempre, sin depender de la flash.",
        clave="ram")
termino("Memoria flash",
        "Memoria **no volátil** donde se guarda el programa: no se borra al apagar.",
        ["La **flash** es como un disco pequeño: guarda el firmware (el programa compilado) de forma permanente. Al encender el "
         "ESP32, el programa se lee desde la flash. Es más lenta que la RAM y no admite escrituras muy frecuentes.",
         "Cuando se habla de «**flashear**» un microcontrolador, se refiere a grabar el programa en esta memoria."],
        ingles="flash memory",
        analogia="Es como los ajustes guardados en un relé de protección: siguen ahí después de un corte de la alimentación auxiliar.",
        proyecto="En Wokwi no hay chip real, pero el simulador carga el mismo contenido que iría a la flash (los archivos `.bin` "
                 "que describe `build/flasher_args.json`).",
        clave="flash")
termino("Dirección de memoria",
        "El «número de casa» de cada byte de memoria; con él se sabe dónde está guardado un dato.",
        ["La memoria es como una calle larguísima con casas numeradas. Cada byte tiene una dirección (un número, normalmente "
         "escrito en hexadecimal). Para leer o escribir un dato, la CPU necesita su dirección.",
         "Este concepto es la base de los **punteros** del lenguaje C ([[puntero]]): un puntero es simplemente una variable que "
         "guarda una dirección."],
        ingles="memory address",
        clave="direccion")
termino("Bus",
        "El conjunto de «cables» internos por los que viajan los datos entre la CPU, la memoria y los periféricos.",
        "Dentro del chip, la CPU se comunica con la memoria y con los periféricos por buses (de datos, de direcciones y de "
        "control). Para el proyecto basta saber que existe y que, si dos partes quieren usar algo a la vez, alguien tiene que "
        "ordenar el acceso.",
        ingles="bus",
        analogia="Como la barra colectora (*busbar*) de una subestación: un punto común al que se conectan varios elementos.",
        clave="bus")
termino("Periférico",
        "Un bloque de hardware dentro del chip que hace una función específica de entrada o salida: pines, ADC, temporizadores, "
        "puerto serie, radio.",
        "La CPU solo calcula. Para **interactuar con el mundo** necesita periféricos: el ADC mide tensiones, los GPIO encienden "
        "LED, el UART envía texto, los temporizadores miden el tiempo. Cada periférico se configura escribiendo en unos registros "
        "especiales, cosa que en la práctica se hace con las funciones del **driver** ([[driver]]).",
        ingles="peripheral",
        clave="periferico")
figura("f_micro.png", 14.5, "Lo que hay dentro de un microcontrolador como el ESP32: CPU, memoria y periféricos en un solo chip.")

h2("1.C Tipos de sistemas")
termino("Microprocesador y microcontrolador",
        "Un **microprocesador** es solo la CPU (necesita memoria y periféricos externos); un **microcontrolador** lo reúne todo "
        "en un solo chip.",
        "El procesador de tu laptop es un microprocesador: muy potente, pero necesita chips aparte de memoria, disco, etc. Un "
        "**microcontrolador** (MCU) es más modesto pero autónomo: CPU, RAM, flash y periféricos juntos, barato y de bajo "
        "consumo. Es lo que se usa para controlar un equipo.",
        ingles="microprocessor / microcontroller (MCU)",
        proyecto="El ESP32 es un microcontrolador (más exactamente, un SoC: término siguiente).",
        clave="mcu")
termino("SoC (sistema en un chip)",
        "Un chip que integra un sistema completo: procesador, memoria, periféricos y a veces radio.",
        "El ESP32 se describe como SoC porque, además de lo típico de un microcontrolador, trae **Wi-Fi y Bluetooth** integrados. "
        "En el proyecto no se usa la radio, pero por ella se eligió el ADC1 en lugar del ADC2, que lo comparte el Wi-Fi.",
        ingles="SoC (System on Chip)",
        clave="soc")
termino("Sistema embebido",
        "Una computadora metida **dentro** de un equipo para hacer una tarea concreta, normalmente con restricciones de tiempo, "
        "memoria y consumo.",
        ["Ejemplos: el control de una lavadora, un medidor inteligente, un variador de frecuencia, un relé de protección, la "
         "unidad de control de un automóvil. No tiene teclado ni pantalla de propósito general, y su programa rara vez cambia.",
         "Lo que lo distingue de un PC no es la potencia, sino que **interactúa con el mundo físico** y casi siempre tiene que "
         "hacerlo **a tiempo**."],
        ingles="embedded system",
        analogia="Un RTU de una subestación o un relé numérico son sistemas embebidos de libro.",
        proyecto="El «nodo de monitoreo del tablero» es un sistema embebido de juguete: mide corriente y temperatura, avisa y actúa.",
        clave="embebido")
termino("Firmware",
        "El programa que vive dentro de un sistema embebido, grabado en su memoria flash.",
        "Se le llama así (*firm*, firme) porque está entre el hardware (fijo) y el software (que cambia fácilmente): se actualiza "
        "poco y controla directamente el hardware. En este proyecto, el firmware es todo lo que sale de compilar `main/main.c` "
        "junto con ESP-IDF y FreeRTOS.",
        ingles="firmware",
        proyecto="El título del tema es «Verificación del **firmware** generado por IA»: el objeto que se verifica es este programa.",
        clave="firmware")
termino("Sistema operativo",
        "Un programa base que administra el hardware y reparte los recursos (procesador, memoria) entre los demás programas.",
        "En tu PC, Windows es el sistema operativo: decide qué programa usa el procesador, gestiona la memoria y los archivos. Un "
        "microcontrolador puede funcionar sin sistema operativo (*bare metal*, «metal desnudo») o con uno pequeño y "
        "especializado: un **RTOS** ([[rtos]]).",
        ingles="operating system (OS)",
        proyecto="ESP-IDF incluye **FreeRTOS**, que es el sistema operativo de tiempo real del nodo.",
        clave="so")
autoevaluacion([
    ("¿Cuántos valores distintos puede entregar un ADC de 12 bits, y cuál es el mayor?",
     "2¹² = 4096 valores, del 0 al **4095**."),
    ("¿Qué diferencia hay entre la RAM y la flash? ¿Dónde está el programa y dónde las variables?",
     "La RAM es rápida y se borra al apagar: ahí están las variables, las pilas y las colas. La flash no se borra: ahí está el "
     "programa (el firmware)."),
    ("El contador de microsegundos de la ISR es de 32 bits y da la vuelta cada ~71 minutos. ¿Por qué la latencia sigue "
     "saliendo bien?",
     "Porque solo se calcula una **diferencia** entre dos lecturas del mismo contador; con enteros sin signo, la vuelta se "
     "compensa sola mientras la diferencia sea menor que 71 minutos."),
    ("¿Por qué se dice que el ESP32 es un microcontrolador (o SoC) y no un microprocesador?",
     "Porque integra en un solo chip la CPU, la memoria y los periféricos (y además radio Wi-Fi/Bluetooth)."),
    ("¿Por qué las tareas del proyecto se fijaron en un solo núcleo?",
     "Para que el sistema se comporte como uno de un solo procesador, que es más fácil de analizar y es el modelo clásico de la "
     "teoría de tiempo real."),
])

# ================================================================ PARTE 2
parte("El hardware del nodo (electrónica básica)")
p("Esta parte explica los componentes del circuito y cómo el microcontrolador «siente» y «actúa» sobre ellos. Aquí tu "
  "formación eléctrica es una ventaja: casi todo es ley de Ohm y divisores de tensión.")
figura("circuito_wokwi.png", 15.0, "El circuito del nodo en Wokwi (ensayo del 26-nov-2026).")
h2("2.A Niveles y referencias")
termino("Nivel lógico",
        "La tensión que representa un 1 o un 0 en un pin digital; en el ESP32, unos **3,3 V = 1** y **0 V = 0**.",
        ["Un pin digital interpreta la tensión con umbrales: por encima de cierto valor la lee como 1 (alto) y por debajo de "
         "otro, como 0 (bajo). Entre ambos hay una zona indefinida que hay que evitar.",
         "El ESP32 trabaja a **3,3 V**, no a 5 V como los Arduino clásicos. Aplicarle 5 V a un pin puede dañarlo."],
        ingles="logic level",
        analogia="Como una entrada binaria de un relé de protección: por encima de cierto umbral de la tensión de control, la "
                 "entrada se considera activada.",
        clave="nivel")
termino("GND (tierra o referencia común)",
        "El punto de **0 V** contra el que se miden todas las tensiones del circuito.",
        "Toda tensión es una **diferencia** entre dos puntos. En electrónica se toma un punto común como referencia, llamado "
        "**GND** (*ground*). Todos los componentes deben compartirlo: si un sensor y el microcontrolador no tienen la misma "
        "referencia, las lecturas no tienen sentido.",
        ingles="ground",
        analogia="Es la barra de tierra o el neutro de referencia de un tablero: el cero común de todas las mediciones.",
        ojo="Es la primera causa de circuitos que «no funcionan». En la práctica de M7 con el EPC te pasó justamente eso con el "
            "AGND del myDAQ.",
        clave="gnd")
h2("2.B Los pines")
termino("GPIO (pin de entrada/salida de propósito general)",
        "Un pin del chip que el programa puede configurar como **entrada** (leer si hay 0 o 1) o como **salida** (poner 0 o 1).",
        ["*General Purpose Input/Output*. Como **salida**, el programa decide la tensión del pin: `gpio_set_level(pin, 1)` pone "
         "3,3 V y `gpio_set_level(pin, 0)` pone 0 V. Como **entrada**, el programa lee qué tensión le llega: "
         "`gpio_get_level(pin)` devuelve 0 o 1.",
         "Un pin de salida entrega poca corriente (unas decenas de mA como máximo). Alcanza para un LED, pero **no** para la "
         "bobina de un relé o un motor: para eso se usa un transistor o un módulo ([[rele]])."],
        ingles="GPIO (General Purpose Input/Output)",
        proyecto="GPIO26 (LED) y GPIO25 (relé) son salidas; GPIO27 (pulsador) es entrada; GPIO34 y GPIO35 son entradas "
                 "analógicas del ADC. Se configuran en `iniciar_gpio()` con la estructura `gpio_config_t`.",
        clave="gpio")
termino("Pines solo de entrada (GPIO34–39)",
        "En el ESP32, los pines 34 a 39 **solo pueden leer**: no pueden ser salidas ni tienen resistencia pull-up interna.",
        "Es una particularidad del hardware del ESP32, documentada en su hoja de datos. Sirven perfectamente para el ADC o para "
        "leer señales que ya vienen con su propia polarización.",
        proyecto="Por eso el potenciómetro y la NTC están en 34 y 35 (solo se leen) y el pulsador está en el 27, que sí tiene "
                 "pull-up. Pedir pull-up interna en GPIO34–39 es el error típico **E10** de tu lista.",
        ojo="Una IA puede escribir sin problema `pull_up_en = GPIO_PULLUP_ENABLE` para el pin 34: compila, pero no hace nada, y "
            "el pin queda «flotando».",
        clave="solo_entrada")
termino("Resistencia pull-up (y pull-down)",
        "Una resistencia que lleva un pin a **3,3 V** (pull-up) o a **0 V** (pull-down) cuando nada más lo está forzando, para "
        "que nunca quede indefinido.",
        ["Un pin de entrada sin conectar a nada queda **flotando**: capta ruido y su lectura salta al azar entre 0 y 1. Una "
         "resistencia de pull-up (de valor alto, decenas de kΩ) lo «tira hacia arriba» suavemente: mientras el pulsador está "
         "suelto, el pin lee 1. Al presionar, el pulsador conecta el pin directamente a GND y la lectura pasa a 0. La "
         "resistencia limita la corriente para que eso no sea un cortocircuito.",
         "El ESP32 tiene pull-ups **internas** (dentro del chip) que se activan por software, así que no hace falta montar la "
         "resistencia en la placa."],
        ingles="pull-up / pull-down resistor",
        proyecto="El pulsador en GPIO27 usa la pull-up interna: `.pull_up_en = GPIO_PULLUP_ENABLE` en `iniciar_gpio()`.",
        clave="pullup")
termino("Activo en bajo",
        "Una señal es «activa en bajo» cuando el evento importante ocurre con **0 V** (un 0), no con un 1.",
        ["Con la pull-up, el pulsador **suelto** da 1 y **presionado** da 0. Entonces «presionar» corresponde a un nivel bajo: "
         "el pulsador es activo en bajo. Es la forma más común de conectar pulsadores porque solo necesita un cable a GND.",
         "Lo contrario, «activo en alto», es cuando el 1 significa «activado», como el LED: `1 = encendido`."],
        ingles="active low",
        proyecto="El comentario de `main.c` lo dice: `PIN_PULSADOR … Activo en bajo, pull-up interna`.",
        clave="activo_bajo")
termino("Flanco (de subida y de bajada)",
        "El **instante del cambio** de una señal digital: de 0 a 1 es un flanco de subida; de 1 a 0, un flanco de bajada.",
        "Muchas veces no interesa el nivel (si está en 0 o en 1) sino el **momento en que cambia**. Una interrupción se puede "
        "configurar para que se dispare en el flanco de subida, en el de bajada o en ambos.",
        ingles="rising edge / falling edge",
        proyecto="La interrupción del pulsador se configura en flanco de bajada: `gpio_set_intr_type(PIN_PULSADOR, "
                 "GPIO_INTR_NEGEDGE)`. *NEGEDGE* (*negative edge*) es el flanco de bajada: el instante en que se presiona.",
        clave="flanco")
termino("Rebote",
        "Cuando un contacto mecánico se cierra, no lo hace limpio: **vibra** y produce varias transiciones 0/1 muy rápidas "
        "durante unos milisegundos.",
        "Las láminas metálicas de un pulsador «rebotan» al chocar, como una pelota. Para una persona es una sola pulsación, pero "
        "el microcontrolador, que es rapidísimo, puede ver 5 o 10 flancos y creer que se presionó varias veces.",
        ingles="contact bounce",
        analogia="Es el mismo rebote de contactos que conoces en interruptores y contactores.",
        clave="rebote")
termino("Antirrebote",
        "Técnica para que los rebotes cuenten como **una sola** pulsación.",
        "Se puede hacer por hardware (un condensador) o por **software**: tras atender una pulsación, el programa ignora todas las "
        "que lleguen durante un tiempo de guarda.",
        ingles="debounce",
        proyecto="T_alarma ignora las pulsaciones que lleguen a menos de **200 ms** de la última atendida "
                 "(`ANTIRREBOTE_US 200000U`, requisito R9). Se probó con una ráfaga de pulsaciones en la simulación.",
        clave="antirrebote")
figura("f_pullup.png", 15.5, "Izquierda: el pulsador con pull-up interna. Derecha: la tensión en el pin; al presionar hay un flanco "
       "de bajada (con rebotes) y al soltar, uno de subida.")

h2("2.C Medir: el ADC y los sensores")
termino("ADC (convertidor analógico-digital)",
        "El periférico que convierte una **tensión** en un **número** que el programa puede usar.",
        ["*Analog-to-Digital Converter*. Toma la tensión de un pin (por ejemplo 1,65 V) y entrega un número proporcional "
         "(≈ 2048 en un ADC de 12 bits que mide hasta ≈ 3,3 V). Es el puente entre el mundo analógico y el programa.",
         "Cada conversión es una **muestra**: una «foto» de la tensión en un instante. Leer el ADC cada 100 ms es muestrear a "
         "10 muestras por segundo."],
        ingles="ADC (Analog-to-Digital Converter)",
        analogia="Es lo mismo que hace la entrada analógica de un relé numérico o de un PLC: muestrear la señal del TC o del TP "
                 "y convertirla a números.",
        proyecto="T_corriente lee el ADC cada 100 ms (potenciómetro) y T_temperatura cada 1000 ms (NTC).",
        clave="adc")
termino("Resolución y cuantización",
        "La **resolución** es cuántos escalones distintos puede dar el ADC (12 bits = 4096); la **cuantización** es el redondeo "
        "de la tensión real al escalón más cercano.",
        ["Un ADC no da cualquier número: da escalones. Con 12 bits y un rango de ~3,3 V, cada escalón vale unos 0,8 mV. Una "
         "tensión de 1,0004 V y otra de 1,0007 V pueden dar el mismo número. Ese pequeño error inevitable es el **error de "
         "cuantización**.",
         "Más bits significa escalones más finos, es decir, más resolución."],
        ingles="resolution / quantization",
        clave="resolucion")
figura("f_adc.png", 14.0, "Cómo un ADC convierte una tensión continua en escalones. Con pocos bits se ven los escalones; con 12 bits "
       "son tan finos que la curva parece continua.")
termino("Atenuación del ADC",
        "Un ajuste del ADC del ESP32 que define **qué rango de tensión** puede medir.",
        ["Internamente el ADC solo mide tensiones pequeñas (del orden de 1 V). Para medir más, el ESP32 tiene un **atenuador** "
         "que reduce la tensión de entrada. Con la atenuación máxima (`ADC_ATTEN_DB_12`) se cubre casi todo el rango, desde "
         "0 V hasta unos 3 V.",
         "En versiones anteriores de ESP-IDF esa opción se llamaba `ADC_ATTEN_DB_11`; en la v5.x ese nombre está **obsoleto**. "
         "Es un ejemplo de por qué una IA entrenada con código viejo puede usar nombres que ya no corresponden."],
        ingles="attenuation",
        analogia="Como poner un divisor resistivo o un TP antes de un instrumento para adaptar la tensión a su escala.",
        proyecto="`.atten = ADC_ATTEN_DB_12` en `iniciar_adc()`.",
        clave="atenuacion")
termino("Unidad y canal del ADC (ADC1, ADC2)",
        "El ESP32 tiene dos convertidores (**unidades** ADC1 y ADC2); cada uno tiene varias entradas (**canales**), cada una "
        "ligada a un pin.",
        "Un solo convertidor atiende varios pines, uno a la vez, conmutando entre canales. El **ADC2** lo usa el Wi-Fi cuando "
        "está activo, por eso conviene usar el **ADC1**.",
        ingles="ADC unit / channel",
        proyecto="GPIO34 es ADC1 canal 6 (`ADC_CHANNEL_6`); GPIO35 es ADC1 canal 7. Como las dos tareas usan la misma unidad "
                 "ADC1, surge la pregunta de si el driver es *thread-safe* ([[threadsafe]] y hallazgo D5).",
        clave="canal")
termino("Driver ADC *oneshot* (y el driver legado)",
        "El conjunto de funciones de ESP-IDF v5 para hacer **lecturas sueltas** del ADC («un disparo»), que reemplaza al driver "
        "antiguo.",
        ["ESP-IDF tiene dos formas de usar el ADC: *oneshot* (pides una lectura y te la da) y *continuous* (el ADC muestrea solo "
         "y deja los datos en memoria). Además existe el **driver legado** (*legacy*), de versiones anteriores, con funciones "
         "como `adc1_get_raw()`.",
         "Los dos drivers **no pueden convivir**: si un programa mezcla el nuevo con el legado, ESP-IDF lo detecta al arrancar, "
         "imprime `ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver` y aborta."],
        ingles="oneshot driver / legacy driver",
        proyecto="El código usa `adc_oneshot_new_unit`, `adc_oneshot_config_channel` y `adc_oneshot_read`. El defecto inyectado "
                 "**I1** cambió una lectura por la función legada `adc1_get_raw`: el compilador solo dio una advertencia de "
                 "función obsoleta, y en la simulación el ESP32 se reiniciaba en bucle.",
        clave="oneshot")
termino("Potenciómetro",
        "Una resistencia variable con una perilla; conectada como **divisor de tensión**, entrega una tensión entre 0 V y la "
        "alimentación según cuánto se gire.",
        "Tiene tres terminales: los extremos van a 3,3 V y a GND, y el del medio (el cursor) entrega una fracción de la tensión. "
        "Girar la perilla mueve esa fracción de 0 a 1.",
        ingles="potentiometer",
        proyecto="Simula un **sensor de corriente**: el firmware interpreta 0–4095 como 0–20 A de forma lineal "
                 "(`corriente = lectura / 4095 × 20`). A media perilla da ≈ 10 A; por encima de ≈ 3071 cuentas supera los 15 A.",
        clave="potenciometro")
termino("Divisor de tensión",
        "Dos resistencias en serie: la tensión en el punto medio es una fracción de la total que depende de la relación entre "
        "ellas.",
        "V_salida = V_entrada × R2 / (R1 + R2). Si una de las resistencias cambia (porque es una NTC que depende de la "
        "temperatura), la tensión de salida cambia, y el ADC puede medirla.",
        ingles="voltage divider",
        analogia="Es exactamente el principio de un divisor resistivo de medida de tensión.",
        proyecto="La NTC está en un divisor con una resistencia fija; por eso la relación entre lectura y temperatura no es lineal.",
        clave="divisor")
termino("NTC (termistor)",
        "Un **termistor** es una resistencia que cambia mucho con la temperatura; en una **NTC** la resistencia **baja** cuando "
        "la temperatura **sube**.",
        "*Negative Temperature Coefficient*: coeficiente de temperatura negativo. Es barata y sensible, pero **no lineal**: no se "
        "puede usar una regla de tres. Se usa una ecuación (término siguiente).",
        ingles="NTC thermistor",
        analogia="Cumple el papel de las sondas de temperatura de aceite o de devanado de un transformador (aunque esas suelen ser "
                 "RTD tipo PT100, cuya resistencia sube con la temperatura).",
        proyecto="La NTC simula la temperatura del tablero; si supera 40 °C, se enciende el relé del ventilador.",
        clave="ntc")
termino("Ecuación Beta y la escala Kelvin",
        "Una fórmula que relaciona la resistencia de la NTC con la temperatura usando un solo parámetro (**β**); trabaja en "
        "**kelvin** (K = °C + 273,15).",
        ["La ecuación es 1/T = 1/T₀ + (1/β)·ln(R/R₀), con T₀ = 298,15 K (25 °C), R₀ la resistencia a 25 °C y β = 3950 (dato del "
         "fabricante). En el circuito, la relación R/R₀ se obtiene a partir de la lectura del ADC; por eso en el código aparece "
         "`ln(x / (1 − x))` con x = lectura/4095.",
         "Se usa **kelvin** porque la física de la NTC depende de la temperatura absoluta; al final se restan 273,15 para "
         "mostrar °C."],
        ingles="Beta equation / Kelvin",
        ejemplo="Lectura 2048 → x ≈ 0,5 → ln(1) = 0 → T = 298,15 K = 25 °C. Lectura 815 → ≈ 60 °C (la que se usó en la demo).",
        proyecto="Constantes `NTC_BETA 3950.0F`, `NTC_T0_K 298.15F` y `KELVIN_A_CELSIUS 273.15F`. La lectura se limita a "
                 "1…4094 para no calcular ln(0) ni dividir por cero.",
        clave="beta")
termino("Escalado o conversión de unidades",
        "Transformar el número crudo del ADC en una magnitud física (amperios, grados) con una fórmula.",
        "El ADC no sabe de amperios: da cuentas. El programa aplica la fórmula del sensor. Si la fórmula está mal (por ejemplo, "
        "4096 en lugar de 4095, o una constante mal copiada), todo el sistema decide mal aunque «funcione».",
        ingles="scaling / unit conversion",
        analogia="Es la relación de transformación de un TC: el relé mide 5 A en el secundario, pero muestra 600 A primarios.",
        clave="escalado")
figura("conversiones.png", 15.5, "Conversión de cuentas del ADC a amperios (lineal) y a grados (ecuación Beta).")

h2("2.D Actuar: LED y relé")
termino("LED y su resistencia limitadora",
        "Un **LED** es un diodo que emite luz; necesita una **resistencia en serie** para limitar su corriente.",
        "Un LED, como todo diodo, conduce en un solo sentido y tiene una caída de tensión casi fija (≈ 2 V uno rojo). Si se conecta "
        "directo a 3,3 V, la corriente sube sin control y se daña él o el pin. Con 220 Ω: (3,3 − 2) / 220 ≈ 6 mA, suficiente para "
        "que brille.",
        ingles="LED (Light-Emitting Diode)",
        analogia="Es la lámpara de señalización de alarma de un tablero.",
        proyecto="LED rojo en GPIO26 con 220 Ω: es la **alarma de sobrecorriente**. Se enciende al cruzar 15 A y solo se apaga con "
                 "el pulsador.",
        clave="led")
termino("Relé y módulo de relé",
        "Un **relé** es un interruptor accionado por un electroimán; un **módulo de relé** trae además el transistor y el diodo "
        "necesarios para manejarlo desde un pin de 3,3 V.",
        ["La bobina de un relé necesita más corriente de la que da un GPIO. Por eso se usa un **módulo**: el pin del ESP32 solo "
         "activa un transistor, y el transistor alimenta la bobina. Un **diodo** en paralelo con la bobina protege contra el pico "
         "de tensión que aparece al desconectarla (la energía guardada en la inductancia).",
         "Los contactos del relé pueden manejar cargas mucho mayores (un ventilador de 220 V), aisladas del microcontrolador."],
        ingles="relay / relay module",
        analogia="Es un contactor en miniatura con su relé de interposición: la salida del control no mueve la carga directamente.",
        proyecto="Módulo de relé en GPIO25: el **ventilador** del tablero. Se enciende si la temperatura supera 40 °C.",
        clave="rele")

h2("2.E Comunicarse y medir el tiempo")
termino("Puerto serie (UART)",
        "Una forma de enviar datos **bit a bit por un solo cable**, a una velocidad acordada; es por donde el ESP32 «habla» con "
        "la computadora.",
        "*UART* (*Universal Asynchronous Receiver-Transmitter*) es el periférico que envía y recibe bytes en serie. Del lado de la "
        "computadora, un conversor USB-serie lo presenta como un puerto COM. Todo lo que el programa imprime con `printf` sale "
        "por aquí.",
        ingles="serial port / UART",
        analogia="Es como un enlace RS-232 o RS-485 con un medidor o un relé (Modbus RTU, DNP3 serie): un hilo de datos a una "
                 "velocidad acordada.",
        clave="uart")
termino("Baudios (velocidad del puerto serie)",
        "Cuántos símbolos (aquí, bits) por segundo se envían por el puerto serie; ambos extremos deben usar la misma velocidad.",
        "A **115 200 baudios**, cada byte (con sus bits de inicio y de parada) tarda unos 87 µs. Un panel de unos 200 caracteres "
        "tarda entonces del orden de **17 ms** en salir. Para el procesador eso es una eternidad: por eso imprimir es lo más lento "
        "del nodo y va en la tarea de menor prioridad.",
        ingles="baud rate",
        proyecto="`CONFIG_ESP_CONSOLE_UART_BAUDRATE=115200`. Si el monitor serie usa otra velocidad, se ven caracteres basura.",
        clave="baudios")
termino("Consola y monitor serie",
        "La **consola** es la salida de texto del programa; el **monitor serie** es la ventana de la computadora donde se lee.",
        "En un sistema embebido sin pantalla, la consola serie es la principal herramienta para saber qué está pasando: mensajes "
        "de arranque, errores, resultados. En Wokwi aparece como una terminal debajo del circuito.",
        ingles="console / serial monitor",
        proyecto="El panel del tablero, los avisos de sobrecorriente, la latencia de la alarma y la línea `ELF file SHA256:` salen "
                 "todos por la consola. La consola es también un **recurso compartido** ([[recurso]]).",
        clave="consola")
termino("Temporizador y `esp_timer_get_time()`",
        "Un **temporizador** es un contador de hardware que avanza a ritmo fijo; `esp_timer_get_time()` devuelve los "
        "**microsegundos** transcurridos desde el arranque.",
        "Los temporizadores permiten medir el tiempo con precisión y generar eventos periódicos (el tick del RTOS se genera con "
        "uno). `esp_timer_get_time()` devuelve un número de 64 bits en µs y se puede llamar incluso desde una interrupción.",
        ingles="timer",
        proyecto="Se usa para medir la **latencia**: la ISR guarda la hora al presionar y T_alarma la vuelve a leer al apagar el "
                 "LED. La diferencia medida fue de unos **20 µs**.",
        clave="timer")
termino("Unidades de tiempo: s, ms, µs, ns",
        "1 segundo = 1000 **milisegundos** (ms) = 1 000 000 **microsegundos** (µs) = 1 000 000 000 **nanosegundos** (ns).",
        "Para dimensionar: un ciclo de 60 Hz dura 16,7 ms; un tick del RTOS, 1 ms; la latencia del pulsador fue de 20 µs; un "
        "ciclo de reloj del ESP32, 6,25 ns.",
        proyecto="El requisito R10 pide reaccionar en **menos de 50 ms**; se midieron **≈ 20 µs**, unas 2500 veces menos.",
        clave="unidades_t")
autoevaluacion([
    ("¿Por qué el pulsador está en GPIO27 y no en GPIO34?",
     "Porque GPIO34–39 son solo de entrada y **no tienen pull-up interna**; el pulsador necesita la pull-up para no quedar "
     "flotando."),
    ("Con la pull-up activada, ¿qué lee el pin cuando el pulsador está suelto y cuando está presionado? ¿Qué flanco dispara la "
     "interrupción?",
     "Suelto: 1 (3,3 V). Presionado: 0. La interrupción se dispara en el **flanco de bajada** (`GPIO_INTR_NEGEDGE`)."),
    ("¿Qué pasó cuando el defecto I1 mezcló el driver legado del ADC con el nuevo?",
     "Compiló con solo una advertencia de función obsoleta, pero al arrancar ESP-IDF detectó el conflicto (`ADC: CONFLICT!`), "
     "abortó y el ESP32 se reinició en bucle."),
    ("¿Por qué imprimir el panel tarda unos 17 ms?",
     "Porque el puerto serie va a 115 200 baudios: cada byte tarda ~87 µs y el panel tiene unos 200 caracteres."),
    ("¿Por qué la temperatura necesita una ecuación (Beta) y la corriente no?",
     "Porque la NTC no es lineal (su resistencia cambia de forma exponencial con la temperatura y está en un divisor), mientras "
     "que el potenciómetro se interpreta linealmente como 0–20 A."),
])
