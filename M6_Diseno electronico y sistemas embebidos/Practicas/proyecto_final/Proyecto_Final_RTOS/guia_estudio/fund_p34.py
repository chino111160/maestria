# Partes 3 y 4 de «Fundamentos y términos técnicos explicados».
from fund_base import *  # noqa: F401,F403

# ================================================================ PARTE 3
parte("El lenguaje C: lo justo para leer main.c")
p("No hace falta saber programar para defender el proyecto, pero sí **leer** el código y explicar una línea cualquiera. Esta "
  "parte da las piezas del lenguaje C que aparecen en `main.c`, con ejemplos sacados de ahí mismo.")
h2("3.A Ideas generales")
termino("Programa y algoritmo",
        "Un **algoritmo** es una receta de pasos para resolver algo; un **programa** es esa receta escrita en un lenguaje que "
        "una computadora puede ejecutar.",
        "«Cada 100 ms: lee el potenciómetro, conviértelo a amperios, si pasó de 15 A enciende el LED» es un algoritmo. Escrito en "
        "C, es la función `tarea_corriente` de `main.c`.",
        ingles="program / algorithm",
        analogia="Una lógica de enclavamientos o una secuencia de maniobras escrita paso a paso es un algoritmo; programada en el "
                 "PLC o en el relé, es un programa.",
        clave="programa")
termino("Lenguaje de programación y lenguaje C",
        "Un **lenguaje de programación** es un idioma con reglas estrictas para escribir programas; **C** es el lenguaje más "
        "usado en sistemas embebidos.",
        ["C nació en 1972 (Dennis Ritchie, Laboratorios Bell). Es de «bajo nivel»: deja manipular directamente la memoria y el "
         "hardware, y genera código rápido y pequeño. Por eso domina los microcontroladores.",
         "Esa misma libertad lo hace **peligroso**: C no impide leer fuera de un arreglo, usar una variable sin inicializar o "
         "ignorar un error. El resultado puede ser **comportamiento indefinido** ([[ub]]). De ahí nacen reglas como MISRA C."],
        ingles="programming language / C",
        proyecto="El enunciado exige **C con ESP-IDF** (no Arduino, que usa C++ con muchas simplificaciones).",
        clave="lenguaje_c")
termino("Código fuente",
        "El texto del programa tal como lo escribe una persona (o una IA), antes de compilarlo.",
        "Es un archivo de texto normal (`main.c`) que se puede abrir con cualquier editor. Para que el chip lo ejecute hay que "
        "compilarlo ([[compilacion]]).",
        ingles="source code",
        proyecto="Hay varias versiones del código fuente: la de la IA (`ia/main_v1_ia.c`), la corregida v1c (`main/main.c`), la "
                 "referencia (`referencia/`) y las seis variantes con defectos (`inyecciones/`).",
        clave="fuente")
termino("Sintaxis",
        "Las reglas de escritura del lenguaje: dónde van los puntos y coma, las llaves, los paréntesis.",
        "Un error de sintaxis (olvidar un `;`) hace que el compilador rechace el programa. Es el tipo de error **más fácil** de "
        "detectar, porque el compilador lo señala con el número de línea.",
        ingles="syntax",
        clave="sintaxis")
termino("Comentario",
        "Texto dentro del código que el compilador ignora; sirve para explicar a las personas qué hace el programa.",
        "En C se escriben entre `/*` y `*/` o después de `//`. Un buen comentario dice **por qué** se hizo algo, no solo qué hace. "
        "El enunciado exige código comentado.",
        ingles="comment",
        ojo="Un comentario puede estar **equivocado** y el compilador no lo nota. El hallazgo D5 empezó así: un comentario de la IA "
            "afirmaba que el driver del ADC no era *thread-safe*, y era falso.",
        clave="comentario")
termino("Lenguaje compilado frente a interpretado",
        "Un lenguaje **compilado** (C) se traduce entero a código máquina antes de ejecutarse; uno **interpretado** (Python) se "
        "va traduciendo mientras corre.",
        "Los compilados son más rápidos y se usan en el microcontrolador. Los interpretados son más cómodos para herramientas "
        "y automatización en la computadora.",
        ingles="compiled / interpreted",
        proyecto="El firmware es C (compilado). Los scripts de apoyo son Python (`capturar_serie.py`, `generar_inyecciones.py`) y "
                 "PowerShell (`compilar_v55.ps1`, `demo_variante.ps1`).",
        clave="compilado")

h2("3.B Datos")
termino("Variable",
        "Un espacio de memoria con nombre donde el programa guarda un dato que puede cambiar.",
        ["`float corriente = 12.3F;` crea una variable llamada `corriente`, de tipo `float`, con valor inicial 12,3. Después el "
         "programa puede leerla o cambiarla.",
         "Toda variable tiene un **nombre**, un **tipo** (qué clase de dato guarda) y un **alcance** (desde dónde se puede usar: "
         "[[global]])."],
        ingles="variable",
        clave="variable")
termino("Tipo de dato",
        "La clase de dato que guarda una variable: entero, decimal, verdadero/falso… y cuántos bits ocupa.",
        "El tipo le dice al compilador cuánta memoria reservar y qué operaciones son válidas.",
        ingles="data type",
        clave="tipo")
tabla(["Tipo en C", "Qué guarda", "Ejemplo en main.c"], [
    ["`int`", "Entero con signo (32 bits en el ESP32)", "`int crudo` (la lectura del ADC)"],
    ["`uint32_t`", "Entero **sin signo** de exactamente 32 bits (0 a ~4300 millones)", "`uint32_t latencia_us`"],
    ["`float`", "Número con decimales (32 bits)", "`float valor` (amperios o grados)"],
    ["`bool`", "Verdadero o falso (`true`/`false`)", "`bool es_rebote`"],
    ["`TickType_t`", "Tipo de FreeRTOS para contar ticks", "`TickType_t previo`"],
    ["`esp_err_t`", "Código de error de ESP-IDF (`ESP_OK` = todo bien)", "`esp_err_t err`"],
    ["`const char *`", "Texto (cadena de caracteres)", "`const char *nombre` («T_alarma»)"],
], [3.2, 6.8, 6.2], "Tipos de datos que aparecen en el código.")
termino("Constante y macro `#define`",
        "Un valor con nombre que **no cambia**; en C se suele definir con `#define NOMBRE valor`.",
        ["`#define LIMITE_CORRIENTE_A 15.0F` hace que en todo el programa `LIMITE_CORRIENTE_A` signifique 15,0. Antes de "
         "compilar, un paso llamado **preprocesador** reemplaza literalmente el nombre por el valor.",
         "Ventaja: el número se cambia en un solo lugar, y el nombre explica qué significa (mejor que un «15» suelto, al que se "
         "le llama «número mágico»).",
         "Los sufijos indican el tipo: `15.0F` es `float`; `100U` es entero sin signo (*unsigned*). MISRA pide ponerlos."],
        ingles="constant / macro",
        proyecto="Todas las constantes del nodo están al principio de `main.c`: pines, límites, periodos, prioridades, tamaño de "
                 "pila. Así se pueden revisar contra la especificación de un vistazo.",
        clave="define")
termino("Enumeración (`enum`)",
        "Un tipo con una lista cerrada de valores con nombre.",
        "`typedef enum { LECTURA_CORRIENTE = 0, LECTURA_TEMPERATURA = 1 } tipo_lectura_t;` define un tipo que solo puede valer "
        "«corriente» o «temperatura». Es más claro y seguro que usar 0 y 1 sueltos.",
        ingles="enumeration",
        proyecto="`tipo_lectura_t` dice de qué sensor es cada mensaje de la cola.",
        clave="enum")
termino("Estructura (`struct`) y `typedef`",
        "Una **estructura** agrupa varios datos relacionados bajo un solo nombre; `typedef` le da un nombre corto al tipo.",
        "Es como una ficha con varios campos. Se accede a cada campo con un punto: `msj.valor`, `msj.tipo`.",
        ingles="struct / typedef",
        analogia="Como un registro de evento de un relé: fecha, hora, tipo de falla y corriente, todo en un mismo paquete.",
        proyecto="El mensaje de la cola es una estructura:",
        clave="struct")
codigo("""typedef struct {
    tipo_lectura_t tipo;    /* corriente o temperatura      */
    float          valor;   /* amperios o grados            */
    TickType_t     tick;    /* instante de la lectura       */
} lectura_t;""", "main.c: el mensaje que viaja por la cola")
termino("Arreglo y cadena de texto",
        "Un **arreglo** es una fila de datos del mismo tipo, uno detrás de otro; una **cadena** es un arreglo de caracteres que "
        "forma un texto.",
        ["Los elementos de un arreglo se numeran desde 0. C **no comprueba** que el índice esté dentro del arreglo: escribir en el "
         "elemento 10 de un arreglo de 10 pisa otra memoria. Es uno de los errores clásicos que busca cppcheck.",
         "Un texto como `\"T_alarma\"` es una cadena; termina con un carácter invisible de valor 0 que marca el final."],
        ingles="array / string",
        clave="arreglo")

h2("3.C Acciones")
termino("Función",
        "Un bloque de código con nombre que hace una tarea concreta; se puede **llamar** desde otros lugares.",
        ["Una función recibe **parámetros** (datos de entrada), hace algo y puede **devolver** un resultado. Ejemplo de "
         "`main.c`: `leer_adc(canal, &crudo)` recibe el canal, lee el ADC, deja la lectura en `crudo` y devuelve un código de "
         "error.",
         "Dividir el programa en funciones lo hace legible y permite revisar cada pieza por separado."],
        ingles="function",
        analogia="Como una función de protección (50/51, 49) dentro de un relé: un bloque con entradas, una lógica y salidas.",
        clave="funcion")
codigo("""static esp_err_t leer_adc(adc_channel_t canal, int *crudo)   /* tipo devuelto, nombre, parámetros */
{
    esp_err_t err;                                            /* variable local                    */
    (void)xSemaphoreTake(s_mutex_adc, portMAX_DELAY);         /* toma el mutex del ADC             */
    err = adc_oneshot_read(s_adc1, canal, crudo);             /* lee; el resultado va a *crudo     */
    (void)xSemaphoreGive(s_mutex_adc);                        /* suelta el mutex                   */
    return err;                                               /* devuelve el código de error       */
}""", "main.c: una función completa, comentada pieza por pieza")
termino("Parámetro y argumento",
        "El **parámetro** es la variable de entrada que declara la función; el **argumento** es el valor concreto que se le pasa "
        "al llamarla.",
        "En `leer_adc(adc_channel_t canal, int *crudo)`, `canal` y `crudo` son parámetros. En la llamada "
        "`leer_adc(ADC_CANAL_NTC, &crudo)`, `ADC_CANAL_NTC` es un argumento.",
        ingles="parameter / argument",
        clave="parametro")
termino("Valor de retorno",
        "El resultado que una función **devuelve** a quien la llamó; muchas veces indica si algo salió bien o mal.",
        ["En embebidos, casi todas las funciones del sistema devuelven un código: `pdPASS` o `pdFAIL` en FreeRTOS, `ESP_OK` o un "
         "código de error en ESP-IDF. **Ignorarlo** significa no enterarse de que algo falló.",
         "Ejemplo: `xQueueSend` devuelve `pdPASS` si el mensaje entró en la cola y `errQUEUE_FULL` si estaba llena. El código del "
         "nodo lo comprueba y cuenta las lecturas descartadas."],
        ingles="return value",
        proyecto="El defecto **I6** ignoró el retorno de `xQueueSend`. Solo lo atrapó **MISRA** (regla 17.7). Es el error típico E8.",
        clave="retorno")
termino("`void` y el `(void)` delante de una llamada",
        "`void` significa «nada»: una función `void` no devuelve nada. Poner `(void)` delante de una llamada dice «ignoro el "
        "resultado **a propósito**».",
        "MISRA exige usar los valores de retorno (regla 17.7). Cuando de verdad no importan (por ejemplo, `xSemaphoreTake` con "
        "espera infinita no puede fallar), se escribe `(void)xSemaphoreTake(...)` para dejar constancia de que es una decisión "
        "y no un olvido.",
        ingles="void",
        proyecto="Esa es la corrección D1 de la v1c: `(void)` explícito en todas las llamadas cuyo retorno se ignora a propósito.",
        clave="void")
termino("Condicional `if` / `else`",
        "Ejecuta un bloque de código **solo si** se cumple una condición; si no, opcionalmente otro.",
        "`if (corriente > LIMITE_CORRIENTE_A) { encender LED } else { … }`. Las condiciones usan comparaciones (`>`, `<`, `==` "
        "igual, `!=` distinto) y operadores lógicos (`&&` «y», `||` «o», `!` «no»).",
        ingles="if / else",
        ejemplo="`bool es_rebote = hay_atendida && ((t_isr_us - t_ultima_us) < ANTIRREBOTE_US);` se lee: «es rebote si ya se "
                "atendió una pulsación **y** la nueva llegó a menos de 200 ms de aquella».",
        clave="if")
termino("Bucle e infinito `for (;;)`",
        "Un **bucle** repite un bloque de código; `for (;;)` lo repite **para siempre**.",
        ["Un bucle normal repite algo un número de veces o mientras se cumpla una condición (`while (...)`). El `for (;;)` no tiene "
         "condición de salida: es un bucle infinito.",
         "En un PC sería un error, pero en un sistema embebido es lo normal: el equipo funciona mientras tenga energía. **Toda "
         "tarea de FreeRTOS tiene un bucle infinito** adentro."],
        ingles="loop / infinite loop",
        proyecto="Las cuatro tareas tienen la forma: `for (;;) { esperar; trabajar; }`. El «esperar» es lo que hace que no "
                 "acaparen el procesador ([[bloqueada]]).",
        clave="bucle")
termino("Llaves `{ }` y bloques",
        "Las llaves agrupan varias instrucciones en un **bloque** que se trata como una unidad.",
        "C permite omitir las llaves si el `if` tiene una sola instrucción, pero eso provoca errores cuando alguien añade otra "
        "línea creyendo que también está dentro. MISRA (regla 15.6) exige llaves siempre.",
        ingles="braces / block",
        proyecto="Añadir llaves fue parte de la corrección **D2** de la v1c.",
        clave="llaves")

h2("3.D Memoria en C")
termino("Variable local y variable global",
        "Una variable **local** existe solo dentro de su función (vive en la pila); una **global** se declara fuera de las "
        "funciones y la puede usar cualquiera.",
        ["Las locales son más seguras: nadie más las ve. Las globales son cómodas pero peligrosas en un programa con varias "
         "tareas, porque **varias pueden tocarlas a la vez** (condición de carrera, [[carrera]]).",
         "En `main.c`, las globales llevan el prefijo `s_` (de *static*), una convención para reconocerlas de un vistazo."],
        ingles="local / global variable",
        proyecto="Globales del nodo: la cola `s_cola_lecturas`, los mutex `s_mutex_consola` y `s_mutex_adc`, el manejador "
                 "`s_h_alarma` y los contadores `s_descartes_…`. MISRA marcó algunas (regla 8.9) y se aceptaron como "
                 "desviación.",
        clave="global")
termino("`static`",
        "Delante de una variable global o una función, `static` significa «solo visible **dentro de este archivo**».",
        "Así se evita que otro archivo del proyecto use o cambie esa variable por error. (Dentro de una función, `static` tiene "
        "otro significado: la variable conserva su valor entre llamadas; no se usa así en `main.c`.)",
        ingles="static",
        clave="static")
termino("`volatile`",
        "Le dice al compilador: «esta variable puede cambiar por fuera de lo que ves aquí; léela siempre de la memoria».",
        ["El compilador optimiza: si ve que una variable no cambia dentro de un bucle, puede guardarla en un registro y no volver "
         "a leerla. Si en realidad la cambia una interrupción, otra tarea o un depurador, el programa no se entera. `volatile` "
         "impide esa optimización.",
         "`volatile` **no** protege contra condiciones de carrera: solo obliga a leer y escribir de verdad en memoria."],
        ingles="volatile",
        proyecto="Los contadores `s_descartes_corriente` y `s_descartes_temperatura` son `volatile` para poder inspeccionarlos "
                 "con el depurador. No hay carrera porque cada uno lo escribe una sola tarea.",
        clave="volatile")
termino("Puntero, `&` y `*`",
        "Un **puntero** es una variable que guarda la **dirección** de otra; `&x` da la dirección de `x`, y `*p` es «lo que hay "
        "en la dirección `p`».",
        ["Para qué sirve: una función en C solo puede devolver un valor. Si necesita entregar más de uno, recibe la dirección "
         "de una variable y escribe ahí. `leer_adc(canal, &crudo)` le pasa a la función **dónde** está `crudo`, y la función "
         "deja la lectura en ese lugar.",
         "También se usan para pasar datos grandes sin copiarlos y para referirse a objetos del sistema (colas, tareas)."],
        ingles="pointer",
        analogia="Un puntero es como la dirección de una subestación escrita en un papel: no es la subestación, pero dice dónde "
                 "ir a buscarla.",
        proyecto="`xQueueSend(s_cola_lecturas, &msj, 0U)` pasa la dirección del mensaje; FreeRTOS lo copia desde ahí a la cola.",
        ojo="Un puntero que apunta a un lugar inválido es una fuente clásica de caídas. `NULL` es el puntero «a ninguna parte».",
        clave="puntero")
termino("`NULL`",
        "Un valor especial de puntero que significa «no apunta a nada».",
        "Se usa para indicar «todavía no existe» o «falló la creación». Por ejemplo, `xQueueCreate` devuelve `NULL` si no hay "
        "memoria para la cola; por eso `app_main` comprueba `if (s_cola_lecturas == NULL)` antes de seguir (requisito R11).",
        ingles="null pointer",
        clave="null")
termino("Conversión de tipo (*cast*)",
        "Convertir explícitamente un valor de un tipo a otro, escribiendo el tipo entre paréntesis: `(uint32_t)x`.",
        ["`(uint32_t)esp_timer_get_time()` toma un número de 64 bits y se queda con sus 32 bits bajos. Las conversiones "
         "**implícitas** (las que hace C sin avisar) pueden perder información o cambiar el signo; MISRA y clang-tidy las vigilan "
         "(error típico E9)."],
        ingles="type cast",
        clave="cast")

h2("3.E Organización del código")
termino("Biblioteca y `#include`",
        "Una **biblioteca** es código ya escrito que se reutiliza; `#include \"archivo.h\"` trae sus declaraciones al programa.",
        ["Los archivos `.h` (*header*, cabecera) declaran qué funciones ofrece una biblioteca y cómo se llaman. `main.c` incluye, "
         "entre otros, `freertos/FreeRTOS.h`, `freertos/queue.h`, `driver/gpio.h`, `esp_adc/adc_oneshot.h` y `esp_timer.h`.",
         "El código de la biblioteca se une al programa en el paso del **enlazador** ([[enlazador]])."],
        ingles="library / include / header file",
        clave="biblioteca")
termino("API",
        "El «menú» de funciones que ofrece una biblioteca o un sistema, con sus nombres, parámetros y reglas de uso.",
        ["*Application Programming Interface*. La API de FreeRTOS incluye `xTaskCreate`, `xQueueSend`, `vTaskDelayUntil`… La de "
         "ESP-IDF, `gpio_set_level`, `adc_oneshot_read`… Usar bien una API significa respetar sus reglas: desde dónde se puede "
         "llamar, qué devuelve, qué versión la tiene.",
         "Las API **cambian entre versiones**. Una función que existía en ESP-IDF 4 puede estar obsoleta o no existir en la 5. "
         "Es terreno fértil para los errores de la IA."],
        ingles="API (Application Programming Interface)",
        analogia="Como el mapa de registros Modbus de un medidor: dice qué puedes pedir y en qué formato.",
        proyecto="«Alucinación de API» ([[alucinacion]]) es cuando una IA inventa o mezcla funciones de la API. El error típico "
                 "E1 es justamente «API inexistente o de otra versión».",
        clave="api")
termino("Driver (controlador)",
        "El software que sabe manejar un periférico concreto y ofrece funciones simples para usarlo.",
        "Configurar el ADC «a mano» exige escribir valores en registros del chip. El driver lo esconde: basta con llamar "
        "`adc_oneshot_read()`. ESP-IDF trae drivers para GPIO, ADC, UART, temporizadores, etc.",
        ingles="driver",
        clave="driver")
termino("Manejador (*handle*)",
        "Un identificador que devuelve el sistema al crear un objeto (una cola, un mutex, una tarea) y que luego se usa para "
        "referirse a él.",
        "No hace falta saber qué hay dentro: se guarda y se pasa a las funciones. Es como el número de ticket de un pedido.",
        ingles="handle",
        proyecto="`QueueHandle_t s_cola_lecturas`, `SemaphoreHandle_t s_mutex_consola`, `TaskHandle_t s_h_alarma` (la ISR lo usa "
                 "para saber **a qué tarea** notificar).",
        clave="handle")
termino("Códigos de error: `esp_err_t`, `ESP_OK` y `ESP_ERROR_CHECK`",
        "Las funciones de ESP-IDF devuelven un `esp_err_t`: `ESP_OK` si todo fue bien, otro valor si hubo error; "
        "`ESP_ERROR_CHECK(...)` **detiene el programa** si el resultado no es `ESP_OK`.",
        "Se usa en la inicialización, donde un fallo (por ejemplo, un pin mal configurado) no tiene arreglo: es mejor detenerse "
        "con un mensaje claro que seguir con el hardware mal preparado.",
        ingles="error codes",
        proyecto="`ESP_ERROR_CHECK(gpio_config(&pulsador));` en `iniciar_gpio()`.",
        clave="esp_err")
termino("`printf` y los formatos",
        "`printf` imprime texto con valores intercalados: cada `%` en el texto marca dónde va un valor y en qué formato.",
        ["`printf(\"Corriente: %.1f A\\n\", corriente)` imprime «Corriente: 12.3 A». `%.1f` es «número decimal con 1 decimal»; "
         "`\\n` es «salto de línea». `PRIu32` es el formato correcto para un `uint32_t`.",
         "`printf` es **lento** (hay que enviar cada carácter por el puerto serie) y usa **mucha pila**, sobre todo con decimales. "
         "Por eso no se usa dentro de una ISR (error típico E3) y por eso T_panel es la tarea con más pila."],
        ingles="printf / format string",
        clave="printf")
termino("*Callback* (función que llama otro)",
        "Una función que tú escribes pero que **no llamas tú**: se la entregas al sistema y el sistema la llama cuando ocurre "
        "algo.",
        "La ISR del pulsador es un *callback*: `gpio_isr_handler_add(PIN_PULSADOR, isr_pulsador, NULL)` le dice a ESP-IDF «cuando "
        "haya interrupción en este pin, llama a `isr_pulsador`». Las funciones de las tareas también: se las entregas a "
        "`xTaskCreatePinnedToCore` y FreeRTOS las ejecuta.",
        ingles="callback",
        clave="callback")
termino("`app_main`",
        "La función por la que **empieza** un programa de ESP-IDF (el equivalente de `main` en un programa de C normal).",
        "Cuando el ESP32 arranca, ESP-IDF prepara el sistema, inicia FreeRTOS y llama a `app_main`. En el nodo, `app_main` crea "
        "la cola y los mutex, configura el hardware, crea las cuatro tareas, habilita la interrupción y **termina**; las tareas "
        "siguen corriendo solas.",
        ingles="app_main",
        proyecto="MISRA marcó `app_main` (regla 8.4) porque no tiene una declaración previa; es una desviación aceptada porque "
                 "ESP-IDF exige ese nombre.",
        clave="app_main")
autoevaluacion([
    ("¿Qué significa el `(void)` en `(void)xSemaphoreTake(s_mutex_consola, portMAX_DELAY);`?",
     "Que el valor de retorno se ignora **a propósito** (con espera infinita no puede fallar). Lo exige MISRA 17.7 para "
     "distinguir una decisión de un olvido."),
    ("¿Por qué se escribe `&crudo` y no `crudo` en `leer_adc(canal, &crudo)`?",
     "Porque la función necesita **la dirección** de `crudo` para escribir ahí la lectura (un puntero)."),
    ("¿Por qué las tareas tienen un `for (;;)` y por qué eso no bloquea el sistema?",
     "Porque un equipo embebido funciona para siempre. No bloquea porque dentro del bucle cada tarea **espera** (se bloquea) y "
     "cede el procesador a las demás."),
    ("¿Qué devuelve `xQueueSend` y qué pasó en el defecto I6?",
     "`pdPASS` si el mensaje entró y un error si la cola estaba llena. I6 ignoró ese retorno: las lecturas perdidas no se "
     "contaban. Solo MISRA (17.7) lo detectó."),
    ("¿Qué es `#define LIMITE_CORRIENTE_A 15.0F` y qué significa la F?",
     "Una constante con nombre que vale 15,0; la `F` indica que es de tipo `float`."),
])

# ================================================================ PARTE 4
parte("Las herramientas: del texto al chip")
p("Esta parte explica el camino que recorre el código hasta correr en el ESP32 (o en Wokwi), y las herramientas que se "
  "usaron para trabajar, guardar versiones y entregar.")
h2("4.A El entorno de trabajo")
termino("Computadora anfitriona y objetivo",
        "La **anfitriona** (*host*) es tu computadora, donde se escribe y compila; el **objetivo** (*target*) es el ESP32, donde "
        "corre el programa.",
        "En embebidos casi nunca se compila en el mismo equipo donde corre el programa: el microcontrolador no tiene capacidad "
        "para eso. Por eso se usa un **compilador cruzado** ([[compilador]]).",
        ingles="host / target",
        clave="host")
termino("IDE y VS Code",
        "Un **IDE** (entorno de desarrollo integrado) es un editor de código con herramientas incluidas; **VS Code** es el que "
        "se usó.",
        "*Integrated Development Environment*. VS Code (Visual Studio Code, de Microsoft) es gratuito y se amplía con "
        "**extensiones**: la de ESP-IDF y la de Wokwi (*Wokwi for VS Code*), que muestra el circuito simulado dentro del editor.",
        ingles="IDE (Integrated Development Environment)",
        ojo="La extensión de ESP-IDF de tu VS Code apunta a la versión 6.1. Para este proyecto **no** se usa su botón *Build*, "
            "sino el script `compilar_v55.ps1`, que carga la v5.5.",
        clave="ide")
termino("Terminal, PowerShell y comando",
        "La **terminal** es una ventana donde se escriben órdenes de texto (**comandos**); **PowerShell** es la terminal de "
        "Windows.",
        "Un comando tiene un nombre y **argumentos**: en `demo_variante.ps1 I2`, el argumento `I2` dice qué variante compilar. Muchas "
        "herramientas de embebidos (el compilador, cppcheck, idf.py) se usan solo desde la terminal.",
        ingles="terminal / shell / command",
        clave="terminal")
termino("Script",
        "Un archivo con una lista de comandos que se ejecutan en orden, para automatizar algo repetitivo.",
        "En vez de escribir diez comandos a mano cada vez (con el riesgo de olvidar uno), se escriben una vez en un script. Eso "
        "también hace el trabajo **reproducible**: cualquiera puede repetirlo y obtener lo mismo.",
        ingles="script",
        proyecto="`compilar_v55.ps1` (compila con la v5.5), `analisis_estatico.ps1` (capas 2–4), `capturar_serie.py` (captura la "
                 "consola y dice PASA o NO PASA), `generar_inyecciones.py` (crea I1–I6), `demo_variante.ps1` (cambia de "
                 "variante para la demo).",
        clave="script")

h2("4.B Compilar")
figura("f_compilacion.png", 16.0, "El camino del código fuente al chip.")
termino("Compilación",
        "El proceso completo de convertir el código fuente en un programa que el chip puede ejecutar.",
        ["Tiene varios pasos: el **preprocesador** reemplaza las macros e incluye las cabeceras; el **compilador** traduce cada "
         "archivo `.c` a código máquina (archivo objeto `.obj`); el **enlazador** junta todo con las bibliotecas y produce el ELF.",
         "Al «compilar» la herramienta ya hace una primera verificación: rechaza lo que no es C válido y avisa de lo sospechoso. "
         "Es la **capa 1** de la verificación ([[advertencia]])."],
        ingles="build / compilation",
        clave="compilacion")
termino("Compilador (y compilador cruzado)",
        "El programa que traduce C a código máquina; uno **cruzado** corre en tu PC pero genera código para otro procesador.",
        "El compilador del ESP32 es `xtensa-esp32-elf-gcc`: es **GCC** (el compilador libre más usado del mundo) preparado para "
        "generar código Xtensa. Al conjunto de compilador, enlazador y herramientas auxiliares se le llama **toolchain** "
        "(«cadena de herramientas»).",
        ingles="compiler / cross-compiler / toolchain",
        clave="compilador")
termino("Enlazador",
        "La herramienta que **une** el código del proyecto con el de las bibliotecas y decide dónde queda cada cosa en la memoria.",
        "Tu `main.c` llama a `xQueueSend`, pero esa función no está en tu archivo: está en FreeRTOS. El enlazador la busca y la "
        "conecta. Si una función no existe en ninguna parte, el error aparece aquí («*undefined reference*»).",
        ingles="linker",
        clave="enlazador")
termino("Archivo ELF y archivos `.bin`",
        "El **ELF** es el programa compilado completo, con información para depurar; los `.bin` son la versión «pelada» que se "
        "graba en la flash.",
        ["*Executable and Linkable Format*. El ELF guarda el código máquina más los nombres de funciones y variables y las líneas "
         "del código fuente: así el depurador puede decir «estás en la línea 237 de main.c».",
         "Para grabar el chip, el ELF se convierte en imágenes `.bin` sin esa información extra."],
        ingles="ELF (Executable and Linkable Format) / binary image",
        proyecto="`build/proyecto_final_rtos.elf`. Wokwi necesita los dos: `firmware` (los `.bin` vía `flasher_args.json`) y `elf`, "
                 "ambos en `wokwi.toml`.",
        clave="elf")
termino("ESP-IDF",
        "El **kit de desarrollo oficial** de Espressif para el ESP32: compilador, bibliotecas, drivers, FreeRTOS y herramientas.",
        "*Espressif IoT Development Framework*. Es el entorno «profesional» del ESP32 (frente a Arduino, más sencillo pero que "
        "esconde detalles). Trae FreeRTOS integrado y adaptado a los dos núcleos.",
        ingles="ESP-IDF (Espressif IoT Development Framework)",
        proyecto="Se usó **ESP-IDF v5.5.6** porque el enunciado exige la versión 5.x.",
        clave="espidf")
termino("`idf.py`, CMake y ninja",
        "`idf.py` es el comando principal de ESP-IDF; por debajo usa **CMake** (que planifica qué compilar) y **ninja** (que lo "
        "ejecuta).",
        ["`idf.py build` compila; `idf.py menuconfig` abre la configuración; `idf.py flash` graba el chip. CMake lee los archivos "
         "`CMakeLists.txt` del proyecto y genera un plan; ninja lo ejecuta y **solo recompila lo que cambió** (compilación "
         "incremental)."],
        ingles="build system",
        proyecto="La compilación incremental dio un susto: `Copy-Item` conserva la fecha del archivo original, así que ninja "
                 "creía que `main.c` no había cambiado y **no recompilaba**. Solución: actualizar la fecha del archivo después "
                 "de copiar cada variante.",
        clave="idfpy")
termino("`sdkconfig` y `menuconfig`",
        "`sdkconfig` es el archivo con **todas las opciones de configuración** del firmware; `menuconfig` es el menú para "
        "editarlas.",
        "Ahí se fijan la frecuencia de la CPU (160 MHz), el tick de FreeRTOS (1000 Hz), la velocidad de la consola (115 200), el "
        "tiempo del watchdog (5 s), etc. `sdkconfig.defaults` guarda solo los valores que el proyecto cambia respecto de los de "
        "fábrica.",
        ingles="sdkconfig / menuconfig",
        clave="sdkconfig")
termino("Versión de software",
        "Un número que identifica cada edición de un programa; en `5.5.6`, el 5 es la versión mayor, el 5 la menor y el 6 la "
        "corrección.",
        "Un cambio de versión **mayor** (de 5 a 6) suele romper compatibilidad: funciones que cambian de nombre o desaparecen. Por "
        "eso importa compilar con la versión correcta.",
        ingles="version (semantic versioning)",
        proyecto="En tu computadora conviven ESP-IDF 6.1 y 5.5. El enunciado pide la 5.x.",
        clave="version")

h2("4.C Integridad y control de versiones")
termino("Hash (huella) y SHA-256",
        "Un **hash** es un «resumen» corto y único que se calcula a partir de un archivo; si el archivo cambia aunque sea en un "
        "bit, la huella cambia por completo.",
        ["**SHA-256** es un algoritmo de hash que produce 256 bits (64 caracteres hexadecimales). Es prácticamente imposible que "
         "dos archivos distintos den la misma huella. Por eso sirve para comprobar que dos archivos son idénticos sin "
         "compararlos byte por byte.",
         "El ESP32 imprime al arrancar la huella del ELF que está corriendo: `ELF file SHA256: d0cadbe81…`."],
        ingles="hash / SHA-256",
        analogia="Como el número de serie y la suma de verificación de los ajustes de un relé: con ella confirmas que el equipo "
                 "tiene cargado exactamente el archivo de ajustes aprobado.",
        proyecto="Fue **crucial**: la extensión de Wokwi a veces no recargaba el firmware nuevo, y dos capturas se invalidaron "
                 "por eso. Desde entonces, antes de cada captura o demo se compara la huella de la consola con la del archivo "
                 "compilado.",
        clave="hash")
termino("Git y repositorio",
        "**Git** es un programa que guarda el historial de cambios de un proyecto; un **repositorio** es la carpeta del proyecto "
        "con todo ese historial.",
        "Con Git se puede ver qué cambió, cuándo y por qué, y volver a cualquier versión anterior. Es la herramienta estándar en "
        "software.",
        ingles="Git / repository",
        clave="git")
termino("*Commit* y *push*",
        "Un **commit** es una «foto» guardada del proyecto con un mensaje que explica el cambio; **push** es subir esas fotos a un "
        "servidor remoto (GitHub).",
        "Los commits quedan en tu computadora hasta que haces push. Cada commit tiene su propio hash que lo identifica.",
        ingles="commit / push",
        clave="commit")
termino("GitHub, repositorio privado y colaborador",
        "**GitHub** es un servicio en la nube que guarda repositorios Git; uno **privado** solo lo ven las personas invitadas como "
        "**colaboradores**.",
        "El enunciado pide el enlace al repositorio. Como el tuyo (`chino111160/maestria`) es privado, el tutor solo podrá abrirlo "
        "si lo agregas como colaborador.",
        ingles="GitHub / private repository / collaborator",
        ojo="Tarea pendiente antes del 30-nov: agregar al tutor como colaborador en GitHub (Settings → Collaborators).",
        clave="github")
termino("`.gitignore`",
        "Un archivo que le dice a Git **qué no guardar**: archivos generados, pesados o privados.",
        "Por ejemplo, la carpeta `build/` (se regenera al compilar) o los PDF y Word generados. Por eso esta guía en Word no está "
        "en GitHub, pero el script que la genera sí.",
        ingles=".gitignore",
        clave="gitignore")
termino("*Diff* (diferencias) y parche",
        "Un **diff** muestra exactamente qué líneas cambiaron entre dos versiones de un archivo: `-` las quitadas, `+` las "
        "añadidas.",
        "Es la forma más clara de ver un cambio pequeño en un archivo grande. Un **parche** es un diff guardado en un archivo, "
        "que se puede aplicar a otra copia.",
        ingles="diff / patch",
        proyecto="Cada defecto inyectado tiene su `.diff` en `inyecciones/` (por ejemplo `I2_notify_sin_fromisr.diff`): muestra en "
                 "pocas líneas qué se rompió a propósito.",
        clave="diff")

h2("4.D Documentos de la entrega")
termino("Markdown, LaTeX y Beamer",
        "**Markdown** es texto con marcas simples (`**negrita**`, `# Título`); **LaTeX** es un sistema para componer documentos "
        "técnicos de calidad; **Beamer** es la variante de LaTeX para diapositivas.",
        "Los documentos de trabajo (`docs/*.md`, el guion) están en Markdown porque se leen bien como texto y en GitHub. El "
        "informe IEEE y la bitácora están en LaTeX y las diapositivas en Beamer; los tres se compilan a PDF.",
        ingles="Markdown / LaTeX / Beamer",
        clave="latex")
termino("Formato IEEE",
        "El estilo de artículo de la IEEE (organización internacional de ingeniería eléctrica y electrónica): dos columnas, "
        "resumen, secciones numeradas y referencias numeradas entre corchetes [1].",
        "El enunciado pide un informe de 4 a 6 páginas en este formato, en tercera persona impersonal («se midió», no «medí»), con "
        "una sección de Declaración de uso de IA y al menos 6 referencias (3 primarias).",
        ingles="IEEE format",
        clave="ieee")
termino("Fuente primaria y secundaria",
        "Una fuente **primaria** es la original (la documentación oficial, el artículo con el experimento); una **secundaria** "
        "cuenta o resume lo que dicen otras.",
        "Para afirmar cómo funciona `adc_oneshot_read`, la fuente primaria es la documentación de ESP-IDF, no un blog ni lo que "
        "diga una IA.",
        ingles="primary / secondary source",
        proyecto="El hallazgo D5 es una lección sobre esto: la IA citó la documentación, pero solo al leer la fuente primaria se "
                 "vio que decía lo contrario.",
        clave="fuente_primaria")
autoevaluacion([
    ("¿Qué hace el enlazador y qué tipo de error aparece en ese paso?",
     "Une el código del proyecto con las bibliotecas y ubica todo en memoria. Si se llama a una función que no existe en "
     "ninguna parte, aparece un error de «*undefined reference*»."),
    ("¿Para qué sirvió la huella SHA-256 del ELF en el proyecto?",
     "Para comprobar que el simulador estaba corriendo **exactamente** el programa recién compilado; la extensión de Wokwi a "
     "veces no recargaba el firmware."),
    ("¿Por qué ninja no recompilaba después de copiar una variante con `Copy-Item`?",
     "Porque `Copy-Item` conserva la fecha del archivo original y ninja decide qué recompilar mirando las fechas; creía que "
     "`main.c` no había cambiado."),
    ("¿Por qué no se usa el botón *Build* de la extensión de ESP-IDF?",
     "Porque la extensión está configurada con ESP-IDF 6.1 y el enunciado exige la 5.x; se usa el script que carga la v5.5."),
    ("¿Qué falta hacer en GitHub para que el tutor pueda abrir el repositorio?",
     "Agregarlo como **colaborador**, porque el repositorio es privado."),
])
