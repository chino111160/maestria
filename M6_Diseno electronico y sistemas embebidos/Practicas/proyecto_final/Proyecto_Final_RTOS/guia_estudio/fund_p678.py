# Partes 6, 7 y 8 y anexos de «Fundamentos y términos técnicos explicados».
from fund_base import *  # noqa: F401,F403

# ================================================================ PARTE 6
parte("La verificación: cómo se sabe si el código está bien")
p("El Tema 6 trata exactamente de esto. Esta parte define el vocabulario de la verificación de software y cada una de las "
  "siete capas que usaste.")
figura("capas.png", 15.5, "Las siete capas de verificación del proyecto.")
h2("6.A Conceptos de base")
termino("Verificación y validación",
        "**Verificar** es comprobar que el producto cumple su especificación («¿lo construimos bien?»); **validar** es comprobar "
        "que la especificación responde a la necesidad real («¿construimos lo correcto?»).",
        ["Si la especificación dice «LED encendido sobre 15 A» y el código lo hace, está **verificado**. Si el usuario en realidad "
         "necesitaba el aviso sobre 12 A, el sistema no estaría **validado**, aunque esté perfectamente verificado.",
         "El proyecto trata de **verificación**: comparar el código de la IA con la especificación R1–R11."],
        ingles="verification / validation",
        analogia="Las pruebas de rutina de un tablero contra sus planos son verificación; comprobar que el tablero sirve para la "
                 "carga real de la planta es validación.",
        clave="verificacion")
termino("Requisito y especificación",
        "Un **requisito** es una afirmación concreta y comprobable de lo que el sistema debe hacer; la **especificación** es el "
        "conjunto ordenado de requisitos.",
        ["Un buen requisito se puede **comprobar** con una prueba: «reaccionar al pulsador en menos de 50 ms» sí; «reaccionar "
         "rápido» no.",
         "Hay requisitos **funcionales** (qué hace: encender el LED sobre 15 A) y **no funcionales** (cómo: en menos de 50 ms, "
         "sin mezclar la consola)."],
        ingles="requirement / specification",
        proyecto="La especificación que se le dio a la IA (`docs/02-especificacion-ia.md`) tiene once requisitos de "
                 "comportamiento, **R1 a R11**, y no dice cómo implementarlos: así se puede ver qué decide la IA por su cuenta.",
        clave="requisito")
termino("Defecto, error y falla",
        "El **error** es la equivocación humana (o de la IA); el **defecto** (*bug*) es lo que queda mal escrito en el código; la "
        "**falla** es el mal comportamiento visible cuando ese defecto se activa.",
        ["Un defecto puede estar en el código **sin causar ninguna falla** durante mucho tiempo, hasta que se dan las condiciones "
         "para que se active. Es exactamente lo que pasó con I2–I5: defectos reales que no produjeron fallas en la simulación.",
         "Por eso «no vi ninguna falla» no equivale a «no hay defectos»."],
        ingles="error / defect (bug) / failure",
        analogia="Un ajuste mal calculado en un relé (defecto) no se nota hasta que ocurre una falla en esa zona; ahí el relé no "
                 "dispara (falla).",
        clave="defecto")
termino("Prueba, caso de prueba y estímulo",
        "Una **prueba** ejecuta el sistema para observar si se comporta bien; un **caso de prueba** define qué se hace y qué se "
        "espera; un **estímulo** es la acción que se aplica (mover el potenciómetro, presionar el pulsador).",
        "Una prueba solo puede **mostrar la presencia** de defectos, nunca demostrar su ausencia (frase célebre de E. Dijkstra). "
        "Solo encuentra lo que el estímulo llega a activar.",
        ingles="test / test case / stimulus",
        proyecto="Siempre se aplicó el **mismo guion de estímulos**: reposo, potenciómetro a tope, pulsaciones, NTC a 60 °C y de "
                 "vuelta a 24 °C, y una ráfaga de pulsaciones para el antirrebote.",
        clave="prueba")
termino("Oráculo o referencia",
        "Algo que dice **cuál es el resultado correcto**, para compararlo con el que da el sistema.",
        "Sin oráculo no se puede decir si una salida está bien o mal. Puede ser la especificación, un cálculo a mano o una versión "
        "anterior ya verificada.",
        ingles="test oracle / reference",
        proyecto="El firmware de la **Práctica 5, Parte 2** hace de referencia: su salida en la simulación se compara con la del "
                 "código de la IA.",
        clave="oraculo")
termino("Falso positivo y falso negativo",
        "Un **falso positivo** es una alarma que **no** corresponde a un defecto real; un **falso negativo** es un defecto real que "
        "la herramienta **no** señala.",
        ["Una herramienta con muchos falsos positivos cansa y termina ignorándose. Una con muchos falsos negativos da una falsa "
         "sensación de seguridad.",
         "cppcheck está diseñado para tener pocos falsos positivos, a cambio de dejar pasar más cosas."],
        ingles="false positive / false negative",
        analogia="Un disparo intempestivo de una protección es un falso positivo; una falla que la protección no ve es un falso "
                 "negativo (mucho más grave).",
        proyecto="En la ronda 2, cppcheck y clang-tidy dieron **6 falsos negativos de 6**: no vieron ninguno de los defectos "
                 "inyectados.",
        clave="falsos")
termino("Hipótesis",
        "Una predicción que se escribe **antes** de medir, para después comprobarla con los datos.",
        "Registrar las hipótesis antes evita acomodar la explicación al resultado. Que una hipótesis falle **también es un "
        "resultado**.",
        ingles="hypothesis",
        proyecto="Antes de usar la IA se predijo qué capa vería cada defecto (`docs/01-diseno.md`). Se acertó en I1 (compilación) "
                 "e I6 (MISRA) y se falló en I3, I4 e I5, para los que se esperaba la simulación.",
        clave="hipotesis")
termino("Evidencia y reproducibilidad",
        "La **evidencia** es el registro objetivo de lo que pasó (salidas, capturas, números); un resultado es **reproducible** "
        "si otra persona puede repetir el procedimiento y obtener lo mismo.",
        "La rúbrica premia la **evidencia medida**, no la afirmación. Por eso todo quedó en `docs/evidencia/` (salidas de "
        "compilación, informes de análisis, registros de la consola con hora) y los pasos están en scripts.",
        ingles="evidence / reproducibility",
        clave="evidencia")

h2("6.B Verificación automática sin ejecutar (análisis estático)")
termino("Advertencia del compilador (*warning*)",
        "Un aviso del compilador sobre algo **sospechoso** que, sin embargo, no le impide generar el programa.",
        ["Un **error** detiene la compilación; una **advertencia** no. Ese es el peligro: el programa se genera igual y un "
         "programador con prisa la ignora porque «compila».",
         "Las opciones `-Wall` y `-Wextra` del compilador activan casi todas las advertencias. Una buena práctica es exigir "
         "**cero advertencias**."],
        ingles="compiler warning",
        proyecto="El código de la IA compiló **sin advertencias**. En la ronda 2, el compilador solo vio I1, y como advertencia "
                 "(`legacy adc driver is deprecated`): compiló igual.",
        clave="advertencia")
termino("Comportamiento indefinido",
        "Situaciones en las que el estándar del lenguaje C **no dice qué debe pasar** (leer fuera de un arreglo, usar una variable "
        "sin inicializar, desbordar un entero con signo): el programa puede hacer cualquier cosa.",
        "Lo peor es que puede «funcionar» en las pruebas y fallar con otro compilador, otra optimización o en otro momento. "
        "Buena parte de las reglas de MISRA y de los avisos de cppcheck existen para evitarlo.",
        ingles="undefined behavior",
        clave="ub")
termino("Análisis estático",
        "Revisar el código **sin ejecutarlo**, con una herramienta que lo lee y busca patrones de error.",
        ["Ventajas: es barato, automático, revisa **todos** los caminos del código (no solo los que una prueba ejecuta) y se puede "
         "correr en cada cambio.",
         "Limitación: la herramienta solo sabe lo que sus reglas le dicen. **No entiende el significado** del programa: no sabe "
         "que una función se ejecuta dentro de una interrupción ni que dos tareas comparten la consola."],
        ingles="static analysis",
        analogia="Es como revisar los planos y la memoria de cálculo de un tablero antes de energizarlo: detecta muchas cosas, "
                 "pero no cómo se comporta con carga real.",
        proyecto="Capas 2, 3 y 4 del proyecto (cppcheck, clang-tidy y MISRA), automatizadas en `analisis_estatico.ps1`.",
        clave="estatico")
termino("cppcheck",
        "Un analizador estático libre para C y C++ que busca comportamiento indefinido y errores comunes, con pocos falsos "
        "positivos.",
        "Busca punteros nulos, desbordes de arreglos, variables sin inicializar, fugas de memoria, código inalcanzable. Trae un "
        "**complemento MISRA** ([[misra]]).",
        ingles="cppcheck",
        proyecto="Capa 2. En la ronda 1 no encontró nada en el código de la IA; en la ronda 2, **ninguno** de los seis defectos.",
        clave="cppcheck")
termino("clang-tidy",
        "Otro analizador estático, del proyecto **LLVM/Clang**, organizado en familias de reglas.",
        ["Familias: `bugprone-` (errores probables), `cert-` (reglas de seguridad del CERT), `clang-analyzer-` (análisis de flujo: "
         "sigue los caminos posibles del programa) y `readability-` (legibilidad).",
         "Como el ESP32 usa procesador Xtensa, se usó el **clang de Espressif** (esp-clang), que entiende esa arquitectura."],
        ingles="clang-tidy",
        proyecto="Capa 3. Señaló detalles de estilo de la IA (parte de D2) y **ninguno** de los defectos inyectados.",
        clave="clangtidy")
termino("MISRA C",
        "Un conjunto de reglas para escribir C en **sistemas críticos**, que prohíbe o restringe las construcciones del lenguaje "
        "que llevan a errores o a comportamiento indefinido.",
        ["Lo publica la asociación MISRA (nació en la industria automotriz del Reino Unido, en 1998). La versión usada es **MISRA "
         "C:2012**. Se exige o recomienda en automoción, aviónica, ferrocarril y equipos médicos.",
         "Sus reglas se clasifican en **obligatorias** (no admiten excepción), **requeridas** (admiten desviación justificada) y "
         "**recomendadas** (*advisory*).",
         "Ejemplos útiles: **17.7** (usar siempre el valor de retorno de una función), **15.6** (llaves siempre), **21.6** (no usar "
         "las funciones de entrada/salida estándar como `printf`), **8.4** y **8.9** (declaraciones y alcance de variables)."],
        ingles="MISRA C (Motor Industry Software Reliability Association)",
        analogia="Es como una norma de diseño de tableros (IEC 61439) aplicada al código: reglas para que el resultado sea seguro "
                 "y revisable, aunque no garantizan por sí solas que funcione bien.",
        proyecto="Capa 4. Se usó el **complemento MISRA de cppcheck**, que verifica un **subconjunto** de las reglas. Atrapó D1 en "
                 "la ronda 1 e **I6** (17.7) en la ronda 2.",
        ojo="El texto de las reglas es de pago, y el complemento libre no cubre todas: por eso el informe aclara que esto **no es "
            "una certificación** de cumplimiento MISRA.",
        clave="misra")
termino("Desviación (MISRA)",
        "Una regla que se incumple **a propósito**, con una justificación escrita que explica por qué es aceptable en ese caso.",
        "MISRA no pretende ser un dogma: admite desviaciones en las reglas requeridas si se documentan. Lo que no admite es "
        "incumplirlas sin saberlo.",
        ingles="deviation",
        proyecto="En la v1c quedaron **17 hallazgos MISRA, todos desviaciones**: `printf` (21.6, porque la especificación exige "
                 "imprimir), macros de pines que documentan el circuito (2.5), contadores globales para inspeccionar con el "
                 "depurador (8.9) y `app_main`, que exige ESP-IDF (8.4).",
        clave="desviacion")

h2("6.C Verificación ejecutando (análisis dinámico)")
termino("Análisis dinámico",
        "Verificar el programa **ejecutándolo** y observando lo que hace: pruebas, simulación, medición, depuración.",
        "Ve el comportamiento real (lo que el análisis estático no puede), pero **solo de los caminos que se ejecutan** durante la "
        "prueba. Los dos tipos de análisis se complementan.",
        ingles="dynamic analysis",
        clave="dinamico")
termino("Simulación (y emulación)",
        "Ejecutar el programa en un **modelo por software** del hardware, en lugar del chip real.",
        ["Ventajas: no hace falta hardware, se repite igual las veces que haga falta y se pueden mover los «sensores» a voluntad.",
         "Límite: el modelo nunca es idéntico al chip real (tiempos, ruido, defectos eléctricos). A veces se distingue "
         "**emulación** (imitar el procesador instrucción por instrucción, como hace Wokwi) de **simulación** (modelar el "
         "comportamiento); en la práctica se usan casi como sinónimos."],
        ingles="simulation / emulation",
        analogia="Es como probar la lógica de protecciones en un simulador de red o con una maleta de inyección antes de ir a "
                 "campo.",
        clave="simulacion")
termino("Wokwi",
        "Un simulador de microcontroladores y periféricos (ESP32, Arduino, Raspberry Pi Pico…) que funciona en el navegador y "
        "dentro de VS Code.",
        ["Carga el **mismo binario** que iría al chip real y simula potenciómetros, sensores, LED, relés, pantallas. El circuito "
         "se describe en `diagram.json` (qué componentes hay y cómo se conectan) y la configuración en `wokwi.toml` (qué "
         "firmware cargar, puertos para el depurador y la consola).",
         "Tiene una herramienta de línea de comandos (**Wokwi CLI**) para pruebas automáticas, con una cuota gratuita limitada "
         "(50 minutos de simulación al mes)."],
        ingles="Wokwi",
        proyecto="Capa 5. La cuota de la CLI se agotó, así que la consola se capturó por **RFC2217** con estímulos a mano.",
        ojo="La extensión de VS Code **no siempre recarga el firmware** al reiniciar. Antes de cada captura: comprobar la huella "
            "`ELF file SHA256` ([[hash]]). Para arrancar: ■ y luego F1 → *Start Simulator*.",
        clave="wokwi")
termino("RFC2217 (puerto serie por red)",
        "Un protocolo que permite usar un **puerto serie a través de la red**, como si el cable estuviera conectado al programa.",
        "Las *RFC* (*Request for Comments*) son los documentos que definen los protocolos de Internet; la RFC 2217 define cómo "
        "transportar un puerto serie sobre Telnet. Wokwi lo ofrece en un puerto TCP (aquí, el 4000).",
        ingles="RFC 2217 (serial over network)",
        proyecto="`capturar_serie.py` se conecta al puerto 4000, guarda cada línea de la consola con su hora y al final dice "
                 "**PASA** o **NO PASA** según aparezcan los textos esperados y ninguno prohibido.",
        clave="rfc2217")
termino("Depurador (GDB) y punto de ruptura",
        "Un **depurador** permite **detener** el programa en un punto, ejecutarlo paso a paso e **inspeccionar** las variables; un "
        "**punto de ruptura** (*breakpoint*) es el lugar donde se detiene.",
        "**GDB** (*GNU Debugger*) es el depurador libre más usado. Wokwi ofrece un servidor GDB (puerto 3333) para conectarse al "
        "ESP32 simulado. Para que el depurador muestre nombres de variables y líneas, necesita el archivo ELF.",
        ingles="debugger (GDB) / breakpoint",
        proyecto="Capa 6 (medición y depuración). Los contadores `volatile` del nodo están pensados para verse desde el depurador.",
        clave="gdb")
termino("Medición",
        "Obtener **números** del propio sistema para comprobar un requisito o cuantificar un margen.",
        "En el proyecto se midieron: la **latencia** del pulsador (≈ 20 µs, dentro del ESP32 con `esp_timer_get_time()`), los "
        "**paneles mezclados** (contados en el registro de la consola) y la **pila libre** (`uxTaskGetStackHighWaterMark`).",
        ingles="measurement",
        proyecto="La medición fue la que puso número al defecto I5 (52 bytes libres), que la simulación había dejado pasar.",
        clave="medicion")

h2("6.D Verificación humana")
termino("Revisión manual de código",
        "Una persona lee el código **con atención y con una lista**, comparándolo con la especificación y con los errores típicos "
        "conocidos.",
        ["Es la capa más cara (exige tiempo y saber), pero la única que entiende el **significado**: que una función corre dentro "
         "de una ISR, que dos tareas comparten algo, que un periodo se va a correr.",
         "Es más eficaz si es **guiada**: con una lista de errores típicos (E1–E10) y con búsquedas por palabras clave "
         "(`FromISR`, `printf` fuera del mutex, `vTaskDelay(`, tamaños de pila)."],
        ingles="code review / manual inspection",
        analogia="Como la revisión de un esquema de protecciones por un ingeniero con experiencia, usando la lista de errores "
                 "frecuentes que ya conoce.",
        proyecto="Capa 7. Fue la **única** que encontró I2, I3, I4 e I5, y los hallazgos de diseño de la IA (D3, D4, D5).",
        clave="revision")
termino("Lista de verificación (*checklist*)",
        "Una lista de comprobaciones concretas que se recorre una por una, para no depender de la memoria ni de la inspiración.",
        "Convierte la experiencia en procedimiento. En el proyecto, la lista es la de **errores típicos E1–E10**, construida a "
        "partir de la investigación **antes** de ver el código de la IA.",
        ingles="checklist",
        analogia="Igual que la lista de verificación de una maniobra o de una puesta en servicio.",
        clave="checklist")
tabla(["ID", "Error típico de la IA en embebidos"], [
    ["E1", "API inexistente o de otra versión (p. ej. el ADC legado)"],
    ["E2", "Función sin `FromISR` llamada desde una ISR"],
    ["E3", "`printf` o `ESP_LOG` dentro de una ISR"],
    ["E4", "Recurso compartido sin mutex (consola mezclada)"],
    ["E5", "`vTaskDelay` en vez de `vTaskDelayUntil`"],
    ["E6", "Pila insuficiente"],
    ["E7", "Tarea que nunca cede el procesador (watchdog)"],
    ["E8", "Valor de retorno ignorado"],
    ["E9", "Enteros con signo en operaciones de bits, conversiones implícitas"],
    ["E10", "Pull-up interna pedida en GPIO34–39"],
], [1.4, 14.8], "La lista de errores típicos que guio la revisión manual.")

h2("6.E El experimento")
termino("Inyección de defectos",
        "Introducir **a propósito** defectos conocidos en un código correcto para medir **qué técnica de verificación los "
        "detecta**.",
        ["Es como «sembrar» fallas para evaluar a los inspectores: si se sabe exactamente qué está mal, se puede contar quién lo "
         "encontró. Es una idea emparentada con las **pruebas de mutación** de la ingeniería de software.",
         "Cada defecto inyectado se eligió de la lista E1–E10, para que represente un error que una IA comete de verdad."],
        ingles="fault injection / defect seeding",
        analogia="Como la inyección secundaria con una maleta de pruebas: se simula una falla conocida para comprobar si la "
                 "protección la ve.",
        proyecto="Ronda 2: seis variantes de la v1c, **I1 a I6**, cada una con un solo defecto, en `inyecciones/` (código y "
                 "`.diff`).",
        clave="inyeccion")
termino("Ronda 1 y ronda 2",
        "Las dos fases del experimento: la **ronda 1** verifica el código de la IA tal cual; la **ronda 2** verifica las seis "
        "variantes con defectos inyectados.",
        ["**Ronda 1** (hallazgos D1–D7): el código de la IA compiló sin advertencias, pasó cppcheck, clang-tidy (salvo estilo) y "
         "la simulación. MISRA vio D1. La revisión manual encontró los cambios de diseño (D3, D4) y la justificación falsa (D5).",
         "**Ronda 2** (I1–I6): ver la matriz de detección (término siguiente)."],
        ingles="round 1 / round 2",
        clave="rondas")
termino("Matriz de detección",
        "Una tabla que cruza **cada defecto** con **cada capa** y marca cuál lo detectó.",
        "Es el resultado central del proyecto: muestra de un vistazo qué ven las herramientas y qué no.",
        ingles="detection matrix",
        clave="matriz")
tabla(["Defecto", "Compilación", "cppcheck", "clang-tidy", "MISRA", "Simulación", "Manual"], [
    ["I1 ADC legado", "Advertencia", "No", "No", "No", "Sí (reinicio en bucle)", "Sí"],
    ["I2 sin `FromISR`", "No", "No", "No", "No", "No (PASA, 20–21 µs)", "Sí"],
    ["I3 panel sin mutex", "No", "No", "No", "No", "No (0 mezclas en 60 paneles)", "Sí"],
    ["I4 `vTaskDelay`", "No", "No", "No", "No", "No (sin deriva visible)", "Sí"],
    ["I5 pila de 1024 B", "No", "No", "No", "No", "No (cabe por 52 B)", "Sí"],
    ["I6 retorno ignorado", "No", "No", "No", "Sí (17.7)", "No aplica", "Sí"],
], [3.3, 2.2, 1.7, 1.8, 1.7, 3.6, 1.9], "Matriz de detección de la ronda 2 (de `docs/03-verificacion.md`).", size=9)
caja("idea", ["Lectura de la matriz en una frase: **las herramientas automáticas ven lo superficial** (API obsoleta, valor de "
              "retorno ignorado); **los defectos de concurrencia y tiempo real (I2–I5) solo los encontró la revisión manual "
              "guiada**. La simulación sirvió para **confirmar y medir** cuando ya se sabía qué buscar, no para descubrir."])
termino("Cobertura (de las pruebas)",
        "Qué proporción de las situaciones posibles llega a ejercitar una prueba.",
        "Una simulación de 60 segundos con 9 pulsaciones cubre muy pocas combinaciones de tiempos. La ventana en la que I3 "
        "mezcla el texto es menor que el 2 % por pulsación: con 9 pulsaciones, lo más probable es no verla nunca. Esa es la "
        "razón cuantitativa de que la simulación «aprobara» un código defectuoso.",
        ingles="test coverage",
        clave="cobertura")
autoevaluacion([
    ("¿Qué diferencia hay entre un defecto y una falla? Usa I3 como ejemplo.",
     "El defecto es el código mal escrito (el panel sin mutex); la falla es el síntoma visible (texto mezclado), que solo aparece "
     "si una alarma cae mientras se imprime el panel. I3 tenía el defecto pero no produjo fallas en la simulación."),
    ("¿Por qué cppcheck y clang-tidy no vieron I2 (falta de `FromISR`)?",
     "Porque no conocen FreeRTOS ni saben que esa función corre dentro de una interrupción: para ellos `xTaskNotify` es una "
     "función más y la llamada es C válido."),
    ("¿Qué es una desviación MISRA y por qué `printf` es una?",
     "Una regla incumplida a propósito con justificación escrita. La regla 21.6 prohíbe `printf`, pero la especificación exige "
     "imprimir el panel por consola."),
    ("¿Para qué sirve inyectar defectos conocidos?",
     "Para medir qué capa de verificación detecta cada tipo de defecto: como se sabe exactamente qué está mal, se puede contar "
     "quién lo encontró."),
    ("¿Por qué la simulación «aprobó» I3? Da el argumento numérico.",
     "La ventana de choque es menor que el 2 % por pulsación; con 9 pulsaciones en 60 paneles, lo esperable es no ver ninguna "
     "mezcla. La prueba no tenía cobertura suficiente para ese defecto."),
])

# ================================================================ PARTE 7
parte("La inteligencia artificial que escribe código")
h2("7.A Qué es y cómo funciona")
termino("Inteligencia artificial (IA) y aprendizaje automático",
        "**IA** es el campo que busca que las máquinas hagan tareas que parecen requerir inteligencia; el **aprendizaje "
        "automático** es la técnica de lograrlo **aprendiendo de ejemplos** en vez de programar reglas a mano.",
        "En lugar de escribir las reglas, se le dan al sistema millones de ejemplos y un algoritmo ajusta sus parámetros para "
        "imitar los patrones. El resultado se llama **modelo**.",
        ingles="artificial intelligence / machine learning",
        analogia="Como ajustar un modelo de carga a partir del histórico de demanda en lugar de deducirlo de la física de cada "
                 "consumidor.",
        clave="ia")
termino("Modelo de lenguaje grande (LLM)",
        "Un modelo de IA entrenado con enormes cantidades de texto (y código) que genera texto prediciendo, una y otra vez, **la "
        "continuación más probable**.",
        ["*Large Language Model*. Claude, ChatGPT o Copilot son LLM. No «saben» en el sentido humano ni consultan una base de "
         "datos de hechos: producen lo que estadísticamente encaja con lo que vieron al entrenarse y con lo que se les pide.",
         "Consecuencias para el código: **no compilan, no ejecutan y no ven el hardware**. Escriben código plausible, que "
         "suele estar bien en lo común y fallar en lo raro, lo nuevo o lo poco documentado."],
        ingles="LLM (Large Language Model)",
        proyecto="La IA generadora fue **Claude Opus 5.5**, con **un solo prompt** (26-nov-2026, ≈ 13:04). Declaró en sus supuestos "
                 "que **no había compilado** el código.",
        clave="llm")
termino("Entrenamiento y fecha de corte",
        "El **entrenamiento** es el proceso en que el modelo aprende de los datos; la **fecha de corte** es hasta cuándo llegan "
        "esos datos.",
        "Lo que cambió después de la fecha de corte (una versión nueva de ESP-IDF, una función renombrada) el modelo no lo conoce, "
        "o lo conoce poco. Y si en sus datos abunda código viejo, tenderá a reproducirlo.",
        ingles="training / knowledge cutoff",
        proyecto="Por eso el error típico E1 (API de otra versión) encabeza la lista: el driver ADC cambió entre ESP-IDF 4 y 5.",
        clave="entrenamiento")
termino("Prompt",
        "El texto con el que se le pide algo a un modelo de lenguaje: instrucciones, contexto y datos.",
        "La calidad del resultado depende mucho del prompt. En este proyecto, el prompt contenía la **especificación R1–R11** "
        "(qué debe hacer el nodo), sin decirle cómo implementarlo, para poder observar las decisiones de la IA.",
        ingles="prompt",
        proyecto="El prompt completo está en la bitácora de prompts (`docs/04-bitacora-prompts.md` y su PDF en la entrega).",
        clave="prompt")
termino("Token y ventana de contexto",
        "Un **token** es un trozo de texto (una palabra o parte de ella) con el que trabaja el modelo; la **ventana de contexto** "
        "es cuánto texto puede tener en cuenta a la vez.",
        "Si la especificación, el código y la conversación no caben en la ventana, el modelo «olvida» lo que quedó fuera. Para un "
        "solo archivo como `main.c` no es un problema.",
        ingles="token / context window",
        clave="token")

h2("7.B Cómo se equivoca")
termino("Alucinación",
        "Cuando un modelo de lenguaje produce algo **falso con total seguridad**: una función que no existe, un dato inventado, "
        "una cita que no dice lo que afirma.",
        ["No es una «mentira» intencional: es la consecuencia de generar lo plausible. Una función inventada con un nombre "
         "convincente es plausible. Las alucinaciones son más frecuentes con APIs **poco publicadas** (como las de un fabricante "
         "concreto) que con las muy usadas.",
         "Variante especialmente peligrosa: la **justificación falsa**. La IA explica su decisión citando una fuente, y la cita "
         "es incorrecta."],
        ingles="hallucination",
        proyecto="**D5**: la IA justificó un mutex «porque el driver *oneshot* NO es *thread-safe* (lo indica la documentación de "
                 "ESP-IDF)». La documentación dice lo contrario. Ninguna herramienta podía verlo: el código compila, funciona y el "
                 "mutex es correcto en sí.",
        clave="alucinacion")
termino("Sesgo de automatización",
        "La tendencia humana a **confiar de más** en lo que dice una máquina, y a revisar menos lo que parece venir de una "
        "fuente competente.",
        "Es un riesgo conocido en aviación y en salas de control: el operador acepta la sugerencia del sistema sin contrastarla. "
        "Con la IA ocurre lo mismo: un código bien presentado y bien comentado invita a no revisarlo.",
        ingles="automation bias",
        analogia="El operador que acepta sin revisar la sugerencia de maniobra de un sistema automático porque «siempre acierta».",
        proyecto="Le pasó a la primera revisión manual con D5: **aceptó** la afirmación de la IA y hasta anotó un defecto falso en "
                 "la referencia. Se corrigió al leer la documentación. La lección: **una justificación de la IA que cita "
                 "documentación se comprueba en la documentación**.",
        clave="sesgo")
termino("Cambio de diseño no pedido y efecto secundario",
        "Cuando la IA **decide algo por su cuenta** que la especificación no pedía (aunque sea una mejora), y ese cambio trae una "
        "consecuencia que **no declara**.",
        "No es necesariamente un error, pero hay que detectarlo, porque el responsable del sistema es quien firma, no la IA.",
        ingles="unrequested design change / side effect",
        proyecto="**D3**: la IA desfasó el arranque de las tareas (mejora real: el panel muestra la temperatura correcta). **D4**: "
                 "efecto secundario no declarado: el primer panel decía 0,0 °C. La revisión manual lo predijo y la simulación lo "
                 "confirmó.",
        clave="cambio_diseno")

h2("7.C Uso responsable")
termino("Uso crítico de la IA",
        "Usar la IA como **herramienta** cuyo resultado se verifica, no como autoridad cuyo resultado se acepta.",
        "En la rúbrica vale el 10 %. En la práctica significa: dar una especificación clara, registrar qué se pidió, **no "
        "confiar** en lo que la IA afirma de sí misma («no hay ningún requisito sin cumplir») y verificar con evidencia.",
        ingles="critical use of AI",
        clave="uso_critico")
termino("Bitácora de prompts, supuestos y declaración de uso de IA",
        "La **bitácora** registra qué se le pidió a la IA y qué respondió; los **supuestos** son las decisiones que la IA declaró "
        "haber tomado; la **declaración de uso de IA** explica en el informe qué hizo la IA y qué hizo la persona.",
        "Son la trazabilidad del trabajo: permiten a otro saber qué parte es de la IA y qué parte es criterio propio. El "
        "enunciado exige las tres.",
        ingles="prompt log / assumptions / AI use statement",
        proyecto="`ia/main_v1_ia.c` y `ia/main_v1_ia_supuestos.md` se guardaron **sin tocar**. Al contrastarlos: D3 y D5 estaban "
                 "declarados (D5 con la justificación falsa), pero **D4 no**.",
        clave="bitacora")
autoevaluacion([
    ("¿Por qué una IA puede escribir código que compila y parece funcionar, pero está mal?",
     "Porque genera el código **más probable** según sus datos, sin compilarlo ni ejecutarlo ni conocer el hardware; los errores "
     "de concurrencia y de API suelen ser plausibles y compilar."),
    ("¿Qué es una alucinación y cuál fue la del proyecto?",
     "Una afirmación falsa dicha con seguridad. En D5, la IA afirmó, citando la documentación, que `adc_oneshot_read` no era "
     "*thread-safe*, y era falso."),
    ("¿Qué es el sesgo de automatización y cómo se manifestó?",
     "Confiar de más en la máquina. La primera revisión manual aceptó la afirmación de D5 sin comprobarla."),
    ("¿Qué diferencia hay entre D3 y D4?",
     "D3 es un cambio de diseño de la IA que mejora el sistema (desfase de tareas); D4 es su efecto secundario no declarado (el "
     "primer panel con 0,0 °C)."),
])

# ================================================================ PARTE 8
parte("Todo junto: el viaje de una pulsación")
p("Para comprobar que todo encaja, sigue paso a paso lo que ocurre dentro del nodo desde que alguien gira el potenciómetro "
  "hasta que reconoce la alarma. Entre corchetes va el número del término que lo explica.")
numerada([
    "El ESP32 arranca: lee el **firmware** [[firmware]] de la **flash** [[flash]] e imprime la **huella** del ELF [[hash]]. "
    "ESP-IDF inicia **FreeRTOS** [[freertos]] y llama a `app_main` [[app_main]].",
    "`app_main` crea la **cola** [[cola]] y los **mutex** [[mutex]] (comprueba que no sean `NULL` [[null]]), configura los "
    "**GPIO** [[gpio]] y el **ADC** [[adc]], crea las cuatro **tareas** [[tarea]] con sus **prioridades** [[prioridad]] y "
    "**pilas** [[pila]], y habilita la **interrupción** [[interrupcion]] del pulsador.",
    "Cada 100 ms, el **tick** [[tick]] despierta a T_corriente de su `vTaskDelayUntil` [[delayuntil]]: pasa de **bloqueada** a "
    "**lista** [[bloqueada]] y, como es la de mayor prioridad lista, el **planificador** [[planificador]] le da la CPU (si "
    "T_panel estaba imprimiendo, la **expropia** [[expropiacion]]).",
    "T_corriente toma el mutex del ADC, lee el canal 6 con el driver *oneshot* [[oneshot]], convierte las cuentas a amperios "
    "[[escalado]] y detecta que la corriente **cruzó** de 15 A o menos a más de 15 A: enciende el **LED** [[led]] y envía la "
    "lectura a la cola con espera 0 [[timeout]].",
    "Cada segundo, T_panel vacía la cola, **toma el mutex de la consola**, imprime el panel por el **puerto serie** [[uart]] "
    "(unos 17 ms a 115 200 baudios [[baudios]]) y lo suelta. Esa impresión es una **sección crítica** [[seccion]].",
    "El operador presiona el pulsador: el pin pasa de 1 a 0 (**flanco de bajada** [[flanco]], con **rebotes** [[rebote]]). "
    "El hardware dispara la **ISR** [[isr]], que está en **IRAM** [[iram]].",
    "La ISR toma la hora con `esp_timer_get_time()` [[timer]], **notifica** [[notificacion]] a T_alarma con la versión "
    "**FromISR** [[fromisr]] y llama `portYIELD_FROM_ISR` [[yield]].",
    "Al salir de la ISR, el procesador salta directo a T_alarma (prioridad 4). Esta aplica el **antirrebote** [[antirrebote]], "
    "apaga el LED y calcula la **latencia** [[latencia]] (≈ 20 µs) con una resta de enteros sin signo que tolera la vuelta del "
    "contador [[desborde]].",
    "T_alarma quiere imprimir, pero el mutex de la consola lo tiene T_panel: T_panel **hereda** la prioridad 4 [[herencia]], "
    "termina su panel y suelta el mutex. T_alarma imprime «Alarma reconocida, latencia: … us». No hay **inversión de "
    "prioridad** [[inversion]] ni **texto mezclado** [[carrera]].",
    "T_alarma vuelve a **bloquearse** esperando otra notificación; T_panel sigue donde quedó. Si alguna tarea se colgara, el "
    "**watchdog** [[watchdog]] lo denunciaría.",
])
caja("idea", ["Ahora repasa los defectos inyectados con este recorrido en mente: **I1** rompe el paso 2 (ADC legado → `abort()`); "
              "**I2** rompe el paso 7 (función sin `FromISR`); **I3** rompe el paso 9 (sin mutex, el texto se mezclaría); **I4** "
              "rompe el paso 3 (periodo con deriva); **I5** pone en riesgo la pila del paso 5; **I6** rompe el paso 4 (si la "
              "cola está llena, nadie se entera)."])
salto()
h2("Las palabras que no te pueden fallar en la defensa")
tabla(["Término", "Defínelo así (en una frase)"], [
    ["Tiempo real", "Que cada reacción ocurre siempre dentro de su plazo; es predecible, no necesariamente rápido."],
    ["Tarea", "Función con bucle infinito que el RTOS ejecuta como programa independiente, con su pila y su prioridad."],
    ["Expropiación", "El planificador quita la CPU a una tarea para dársela a otra de mayor prioridad que se volvió lista."],
    ["Cola", "Fila FIFO de tamaño fijo para pasar datos entre tareas sin compartir variables."],
    ["Mutex", "Llave que solo una tarea puede tener a la vez; protege un recurso compartido y tiene herencia de prioridad."],
    ["Condición de carrera", "Error que depende del instante exacto en que se cruzan dos actividades."],
    ["ISR y FromISR", "La función que atiende una interrupción; solo puede usar las funciones de FreeRTOS terminadas en FromISR."],
    ["vTaskDelayUntil", "Espera hasta un instante absoluto: periodo exacto, sin deriva."],
    ["Pila y marca de agua", "Memoria propia de cada tarea; la marca de agua es el mínimo libre que tuvo (I5: 52 B)."],
    ["Análisis estático", "Revisar el código sin ejecutarlo; ve lo superficial, no entiende el significado."],
    ["MISRA C", "Reglas de C para sistemas críticos; aquí, subconjunto del complemento de cppcheck, sin certificación."],
    ["Inyección de defectos", "Meter defectos conocidos a propósito para medir qué capa los detecta."],
    ["Alucinación", "Afirmación falsa dicha con seguridad por la IA (D5: la cita sobre el ADC)."],
], [4.0, 12.2], "Definiciones de bolsillo para la defensa.")

# ================================================================ ANEXO A: RESPUESTAS
h1("Anexo A. Respuestas de la autoevaluación")
parte_actual = None
for n_parte, preg, resp in PREGUNTAS:
    if n_parte != parte_actual:
        parte_actual = n_parte
        letra = 0
        h2(f"Parte {n_parte}")
    letra += 1
    q = doc.add_paragraph()
    q.paragraph_format.space_after = Pt(1)
    q.paragraph_format.keep_with_next = True
    r = q.add_run(f"{n_parte}.{chr(96 + letra)}) "); r.bold = True; r.font.color.rgb = AZUL
    rico(q, preg, color=GRIS, size=10)
    q = doc.add_paragraph()
    q.paragraph_format.left_indent = Cm(0.6)
    rico(q, resp)

# ================================================================ ANEXO B: SIGLAS
h1("Anexo B. Siglas")
tabla(["Sigla", "Significado", "Término"], [
    ["ADC", "*Analog-to-Digital Converter*, convertidor analógico-digital", "[[adc]]"],
    ["API", "*Application Programming Interface*, interfaz de programación", "[[api]]"],
    ["CPU", "*Central Processing Unit*, procesador", "[[cpu]]"],
    ["ELF", "*Executable and Linkable Format*, formato del programa compilado", "[[elf]]"],
    ["ESP-IDF", "*Espressif IoT Development Framework*", "[[espidf]]"],
    ["FIFO", "*First In, First Out*, el primero que entra es el primero que sale", "[[fifo]]"],
    ["GCC", "*GNU Compiler Collection*, el compilador", "[[compilador]]"],
    ["GDB", "*GNU Debugger*, el depurador", "[[gdb]]"],
    ["GND", "*Ground*, tierra o referencia de 0 V", "[[gnd]]"],
    ["GPIO", "*General Purpose Input/Output*, pin de entrada/salida", "[[gpio]]"],
    ["IDE", "*Integrated Development Environment*, entorno de desarrollo", "[[ide]]"],
    ["IEEE", "*Institute of Electrical and Electronics Engineers*", "[[ieee]]"],
    ["IoT", "*Internet of Things*, internet de las cosas", "[[espidf]]"],
    ["IRAM", "*Instruction RAM*, RAM interna de instrucciones", "[[iram]]"],
    ["ISR", "*Interrupt Service Routine*, rutina de servicio de interrupción", "[[isr]]"],
    ["LED", "*Light-Emitting Diode*, diodo emisor de luz", "[[led]]"],
    ["LLM", "*Large Language Model*, modelo de lenguaje grande", "[[llm]]"],
    ["MCU", "*Microcontroller Unit*, microcontrolador", "[[mcu]]"],
    ["MISRA", "*Motor Industry Software Reliability Association*", "[[misra]]"],
    ["NTC", "*Negative Temperature Coefficient*, termistor de coeficiente negativo", "[[ntc]]"],
    ["RAM", "*Random Access Memory*, memoria de trabajo", "[[ram]]"],
    ["RFC", "*Request for Comments*, documento que define un protocolo de Internet", "[[rfc2217]]"],
    ["RTOS", "*Real-Time Operating System*, sistema operativo de tiempo real", "[[rtos]]"],
    ["SHA", "*Secure Hash Algorithm*, algoritmo de huella", "[[hash]]"],
    ["SoC", "*System on Chip*, sistema en un chip", "[[soc]]"],
    ["UART", "*Universal Asynchronous Receiver-Transmitter*, puerto serie", "[[uart]]"],
], [2.2, 11.4, 2.6], "Siglas que aparecen en el proyecto.")

# ================================================================ ANEXO C: ÍNDICE ALFABÉTICO
h1("Anexo C. Índice alfabético de términos")
p("Busca aquí cualquier palabra y ve al número indicado (por ejemplo, el término 5.24 está en la Parte 5).", color=GRIS, size=10)


def _orden(s):
    s = s.lower().lstrip("`*")
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "nz")):
        s = s.replace(a, b)
    return s


entradas = sorted(INDICE, key=lambda e: _orden(e[0]))
mitad = (len(entradas) + 1) // 2
t = doc.add_table(rows=mitad, cols=4)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (nombre, num) in enumerate(entradas):
    fila, col = (i, 0) if i < mitad else (i - mitad, 2)
    c1, c2 = t.cell(fila, col), t.cell(fila, col + 1)
    c1.width, c2.width = Cm(6.6), Cm(1.4)
    rico(c1.paragraphs[0], nombre, size=9.5)
    r = c2.paragraphs[0].add_run(num); r.font.size = Pt(9.5); r.bold = True; r.font.color.rgb = AZUL
    for c in (c1, c2):
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
