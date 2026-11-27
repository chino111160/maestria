# Parte 5 de «Fundamentos y términos técnicos explicados»: el RTOS.
from fund_base import *  # noqa: F401,F403

parte("El sistema operativo de tiempo real (RTOS y FreeRTOS)")
p("Esta es la parte **más importante para la defensa**. El tema del proyecto es verificar firmware, pero los defectos que "
  "importaron (I2 a I5) son todos de este mundo: tareas, prioridades, interrupciones, mutex, periodos y pila. Si entiendes "
  "esta parte, entiendes por qué las herramientas automáticas no los vieron.")

h2("5.A Por qué hace falta un RTOS")
termino("Superlazo (programa sin sistema operativo)",
        "La forma más simple de programar un microcontrolador: un único bucle infinito que hace todo en orden, una y otra vez.",
        ["`for (;;) { leer_corriente(); leer_temperatura(); imprimir_panel(); revisar_pulsador(); }`. Es fácil de entender, pero "
         "tiene un problema: **todo va en fila**. Si imprimir tarda 17 ms, durante esos 17 ms nadie mira el pulsador. Y si cada "
         "cosa necesita un ritmo distinto (corriente cada 100 ms, temperatura cada 1000 ms), hay que hacer malabares con "
         "contadores.",
         "Cuando el sistema crece, el superlazo se vuelve frágil y difícil de garantizar en tiempos."],
        ingles="superloop / bare-metal loop",
        analogia="Es como un operador que recorre el tablero siempre en el mismo orden: si se entretiene anotando una lectura "
                 "larga, no ve la alarma que se encendió en el otro extremo.",
        clave="superlazo")
termino("Multitarea, concurrencia y paralelismo",
        "**Multitarea** es tener varias actividades en marcha; con un solo núcleo se **turnan** el procesador (concurrencia); con "
        "varios núcleos pueden correr **a la vez de verdad** (paralelismo).",
        ["Con un núcleo, el RTOS alterna entre tareas tan rápido que parece que todas avanzan juntas. En realidad, en cada instante "
         "corre **una sola**. Esa alternancia es la **concurrencia**.",
         "La concurrencia trae un problema nuevo: una tarea puede ser **interrumpida a mitad** de algo por otra. De ahí salen las "
         "condiciones de carrera ([[carrera]]) y la necesidad de mutex."],
        ingles="multitasking / concurrency / parallelism",
        proyecto="Las cuatro tareas están en el núcleo 0, así que el nodo es **concurrente, no paralelo**.",
        clave="concurrencia")
termino("RTOS (sistema operativo de tiempo real)",
        "Un sistema operativo pequeño que reparte el procesador entre tareas de forma **predecible**, para que cada una cumpla "
        "sus plazos.",
        ["*Real-Time Operating System*. Ofrece tres cosas: **tareas** (dividir el programa en actividades independientes), un "
         "**planificador** que decide quién corre según prioridades, y **mecanismos de comunicación** (colas, mutex, "
         "notificaciones) para que las tareas cooperen sin pisarse.",
         "Se diferencia de Windows en que su prioridad no es el rendimiento promedio ni la comodidad, sino el **determinismo**: "
         "saber de antemano cuánto puede tardar, como máximo, una reacción."],
        ingles="RTOS (Real-Time Operating System)",
        analogia="Es el «despachador» de un centro de control: decide qué atiende primero según la urgencia, con reglas fijas y "
                 "conocidas.",
        clave="rtos")
termino("Tiempo real (duro y blando)",
        "Un sistema es de **tiempo real** cuando una respuesta correcta pero **tardía** es una respuesta incorrecta.",
        ["«Tiempo real» **no significa rápido**: significa **a tiempo, siempre**. Un sistema que responde en 1 ms casi siempre "
         "pero a veces en 2 segundos no es de tiempo real; uno que responde siempre en menos de 50 ms, sí.",
         "**Duro** (*hard*): incumplir un plazo es una falla grave (el disparo de una protección, el airbag). **Blando** (*soft*): "
         "incumplirlo degrada el servicio pero no es catastrófico (un video que se congela)."],
        ingles="real-time (hard / soft)",
        analogia="El tiempo de despeje de una protección es tiempo real duro: si el interruptor abre tarde, el daño ya ocurrió "
                 "aunque «haya funcionado».",
        proyecto="El nodo tiene un requisito de tiempo real: reaccionar al pulsador en menos de **50 ms** (R10). Por su "
                 "naturaleza (un aviso al operador) sería tiempo real blando.",
        clave="tiempo_real")
termino("Plazo y determinismo",
        "El **plazo** (*deadline*) es el tiempo máximo permitido para una reacción; un sistema es **determinista** cuando ese "
        "tiempo se puede predecir y acotar.",
        "Para un sistema de tiempo real no basta con que el promedio sea bueno: interesa el **peor caso**. Por eso se evitan las "
        "cosas impredecibles (esperas sin límite en lugares críticos, imprimir en una interrupción).",
        ingles="deadline / determinism",
        clave="plazo")
termino("FreeRTOS",
        "El RTOS más usado en microcontroladores: libre, pequeño y portado a cientos de procesadores. ESP-IDF lo trae integrado.",
        ["Lo creó Richard Barry en 2003; hoy lo mantiene Amazon (AWS). Su manual de referencia, *Mastering the FreeRTOS Real Time "
         "Kernel*, es una de las fuentes primarias del informe.",
         "En las funciones de FreeRTOS, la primera letra del nombre indica qué devuelven: `x` (un valor de tipo `BaseType_t`, "
         "normalmente `pdPASS`/`pdFAIL`), `v` (nada, `void`), `ux` (un entero sin signo), `pd` (macros «portables»: `pdMS_TO_TICKS`, "
         "`pdTRUE`)."],
        ingles="FreeRTOS",
        ojo="La versión de ESP-IDF tiene diferencias con la original: el tamaño de pila va **en bytes** (no en palabras) y existen "
            "funciones propias como `xTaskCreatePinnedToCore` para los dos núcleos.",
        clave="freertos")

h2("5.B Tareas y planificación")
termino("Tarea",
        "Una función que el RTOS ejecuta como si fuera un programa independiente, con **su propia pila** y **su propia "
        "prioridad**.",
        ["Una tarea es, en el código, una función normal con un bucle infinito. Lo especial es que el RTOS la «envuelve»: le da "
         "memoria propia (pila), la pone a correr, la detiene, la retoma justo donde quedó. Para la tarea, es como si tuviera el "
         "procesador para ella sola.",
         "La forma típica de una tarea periódica es: **esperar** hasta el próximo periodo, **trabajar** (leer, calcular, enviar) "
         "y volver a esperar."],
        ingles="task",
        analogia="Cada tarea es como una función de protección dentro del relé (sobrecorriente, térmica, registro de eventos): "
                 "cada una con su lógica y su urgencia, compartiendo el mismo procesador.",
        proyecto="Cuatro tareas: **T_alarma** (prioridad 4), **T_corriente** (3), **T_temperatura** (2) y **T_panel** (1).",
        clave="tarea")
tabla(["Tarea", "Prioridad", "Se activa", "Qué hace"], [
    ["T_alarma", "4 (la más alta)", "Por notificación de la ISR", "Apaga el LED, aplica el antirrebote e imprime la latencia."],
    ["T_corriente", "3", "Cada 100 ms", "Lee el potenciómetro, enciende el LED al cruzar 15 A, envía la lectura a la cola."],
    ["T_temperatura", "2", "Cada 1000 ms", "Lee la NTC, calcula °C, maneja el relé, envía la lectura a la cola."],
    ["T_panel", "1 (la más baja)", "Cada 1000 ms", "Vacía la cola, lee el estado real de los pines e imprime el panel."],
], [2.7, 2.6, 3.6, 7.3], "Las cuatro tareas del nodo (todas en el núcleo 0, 3072 bytes de pila cada una).")
termino("Crear una tarea: `xTaskCreatePinnedToCore`",
        "La función de ESP-IDF que crea una tarea y la fija a un núcleo.",
        ["Recibe: la función de la tarea, un nombre (para depurar), el tamaño de pila en bytes, un parámetro opcional, la "
         "prioridad, dónde guardar el manejador (*handle*) y el núcleo. Devuelve `pdPASS` si pudo crearla.",
         "Puede **fallar** si no hay memoria para la pila. Por eso el nodo comprueba el resultado (requisito R11) y, si falla una "
         "tarea, no sigue con un sistema a medias."],
        ingles="task creation",
        proyecto="En `main.c` se envuelve en `crear_tarea(...)`. Solo después de crear las cuatro se habilita la interrupción "
                 "(corrección D7).",
        clave="crear_tarea")
termino("Estados de una tarea",
        "En cada instante una tarea está **en ejecución** (usa la CPU), **lista** (quiere correr pero hay otra más prioritaria) "
        "o **bloqueada** (esperando algo); existe también **suspendida** (apartada a propósito).",
        ["Lo más importante: una tarea **bloqueada no consume procesador**. Está esperando un evento: que pase un tiempo, que "
         "llegue un dato a una cola, que se libere un mutex o que llegue una notificación. Cuando ocurre, pasa a **lista**.",
         "Gracias a esto, una tarea con un bucle infinito no acapara el procesador: la mayor parte del tiempo está bloqueada."],
        ingles="task states: running, ready, blocked, suspended",
        proyecto="T_alarma pasa casi toda su vida **bloqueada** en `xTaskNotifyWait`, esperando que alguien presione el pulsador.",
        clave="bloqueada")
figura("f_estados.png", 13.5, "Los estados de una tarea y qué provoca cada transición.")
termino("Planificador (*scheduler*)",
        "La parte del RTOS que decide, en cada momento, **qué tarea usa el procesador**.",
        ["La regla de FreeRTOS es simple: **siempre corre la tarea lista de mayor prioridad**. El planificador revisa esa regla en "
         "cada tick y cada vez que algo cambia (una tarea se bloquea, otra se desbloquea, llega una interrupción).",
         "A este esquema se le llama **planificación por prioridades fijas con expropiación**: las prioridades las pone el "
         "programador y no cambian solas (salvo por herencia, [[herencia]])."],
        ingles="scheduler",
        clave="planificador")
termino("Prioridad",
        "Un número que indica la **importancia** de una tarea; en FreeRTOS, **número más alto = más prioridad**.",
        ["La regla práctica para asignarlas es: **lo más urgente y más corto, más arriba**. La alarma es lo más urgente (la persona "
         "está esperando una respuesta). Leer la corriente es frecuente y corto. Imprimir es lento y lo menos urgente.",
         "Hay una teoría formal para esto (*Rate Monotonic*: a menor periodo, mayor prioridad), que coincide con lo elegido para "
         "T_corriente (100 ms) frente a T_temperatura y T_panel (1000 ms)."],
        ingles="priority",
        ojo="En algunos otros sistemas (y en las prioridades de interrupción de ciertos procesadores) es al revés: número más bajo "
            "= más urgente. En FreeRTOS, más alto es más urgente.",
        clave="prioridad")
termino("Expropiación (*preemption*)",
        "Cuando una tarea de mayor prioridad se vuelve lista, el planificador **le quita el procesador** a la que está corriendo, "
        "sin esperar a que termine.",
        ["La tarea expropiada no pierde nada: queda «congelada» en el punto exacto donde estaba y, cuando vuelva a ser la de mayor "
         "prioridad lista, sigue desde ahí como si nada.",
         "La expropiación es lo que garantiza que lo urgente se atienda rápido. Pero también es lo que hace posibles las "
         "condiciones de carrera: una tarea puede ser interrumpida **a mitad de imprimir**."],
        ingles="preemption",
        analogia="Un despacho de carga que interrumpe una maniobra programada para atender una contingencia, y luego retoma la "
                 "maniobra donde quedó.",
        clave="expropiacion")
figura("planificacion.png", 16.0, "Ejemplo de expropiación en el nodo: T_panel imprime; T_corriente (prioridad 3) la interrumpe para "
       "leer; al llegar una pulsación, T_alarma (prioridad 4) se adelanta a todas.")
termino("Cambio de contexto",
        "La operación con la que el RTOS **guarda el estado** de la tarea que deja de correr y **restaura** el de la que empieza.",
        "El «contexto» es todo lo que la CPU tiene en ese instante para esa tarea: sus registros y por dónde iba el programa. Se "
        "guarda en la pila de la tarea. Un cambio de contexto tarda microsegundos; por eso el RTOS puede alternar miles de veces "
        "por segundo.",
        ingles="context switch",
        clave="contexto")
termino("Tarea inactiva (*idle*)",
        "Una tarea que crea el propio FreeRTOS con la **prioridad mínima (0)**; corre cuando ninguna otra tiene nada que hacer.",
        "Además de «rellenar» el tiempo libre, hace limpieza interna. El watchdog de tareas de ESP-IDF vigila que la tarea "
        "inactiva pueda correr de vez en cuando: si nunca corre, significa que alguna tarea está acaparando el procesador "
        "([[watchdog]]).",
        ingles="idle task",
        clave="idle")
termino("Turnos entre tareas de igual prioridad",
        "Si dos tareas listas tienen la **misma** prioridad, FreeRTOS les va dando el procesador por turnos, un tick cada una.",
        "Se le llama *round robin* o *time slicing*. En el nodo no ocurre, porque las cuatro tareas tienen prioridades distintas.",
        ingles="round robin / time slicing",
        clave="roundrobin")
termino("Tick",
        "La interrupción periódica que marca el «reloj» del RTOS; en el nodo, **1 tick = 1 ms**.",
        ["Un temporizador interrumpe al procesador a ritmo fijo (`CONFIG_FREERTOS_HZ = 1000`, es decir 1000 veces por segundo). "
         "En cada tick, FreeRTOS suma uno a su contador de tiempo, despierta a las tareas cuyo tiempo de espera venció y revisa "
         "si debe cambiar de tarea.",
         "Todos los tiempos de FreeRTOS se expresan en ticks. `pdMS_TO_TICKS(100)` convierte 100 ms a ticks (aquí, 100). "
         "`TickType_t` es el tipo de número que cuenta ticks, y `xTaskGetTickCount()` da el valor actual."],
        ingles="tick",
        ojo="La **resolución** de las esperas es de un tick: no se puede esperar 0,5 ms con `vTaskDelay`. Para medir con precisión "
            "fina se usa `esp_timer_get_time()` (µs).",
        clave="tick")

h2("5.C El tiempo en las tareas")
termino("Periodo y fase",
        "El **periodo** es cada cuánto se repite una tarea; la **fase** (o desfase) es cuánto se corre su arranque respecto de un "
        "instante común.",
        ["T_corriente tiene periodo de 100 ms; T_temperatura y T_panel, de 1000 ms. Si todas arrancan en el mismo instante, "
         "compiten a la vez cada segundo. Desfasarlas (arrancar una 20 ms después, otra 70 ms después) ordena quién llega "
         "primero.",
         "En `main.c`, `alinear_fase()` usa un tick de arranque común (`s_tick_inicio`) y las constantes `FASE_…_MS`."],
        ingles="period / phase (offset)",
        proyecto="El desfase fue una decisión **de la IA** (hallazgo **D3**): resolvió que el panel a veces mostrara siempre 24,0 °C "
                 "(porque la lectura de temperatura se perdía en la cola llena). Fue una mejora real, pero no pedida, y tuvo un "
                 "efecto secundario no declarado: el primer panel decía 0,0 °C (**D4**).",
        clave="fase")
termino("`vTaskDelay` (espera relativa)",
        "«Duerme **N ms a partir de ahora**». La tarea queda bloqueada ese tiempo y luego vuelve a estar lista.",
        "Si la tarea trabajó 2 ms y luego llama `vTaskDelay(100 ms)`, el ciclo real dura 102 ms. Ese error se **acumula**: tras "
        "100 ciclos, la tarea va 200 ms atrasada. Además, si una tarea más prioritaria la retrasa, el retraso también se suma.",
        ingles="relative delay",
        proyecto="El defecto inyectado **I4** cambió `vTaskDelayUntil` por `vTaskDelay` en T_corriente. Es el error típico E5. "
                 "Pasó compilación, análisis estático y simulación: solo lo vio la revisión manual.",
        clave="vtaskdelay")
termino("`vTaskDelayUntil` (espera absoluta)",
        "«Despierta en el instante **anterior + N ms**». Calcula sobre el instante teórico, no sobre el actual, así que el periodo "
        "es exacto y **no acumula error**.",
        "Recibe una variable (`previo`) donde guarda el último instante teórico de despertar, y la actualiza sola en cada "
        "llamada. Aunque la tarea haya trabajado 2 ms o 5 ms, despierta siempre en 0, 100, 200, 300… ms.",
        ingles="absolute delay / periodic delay",
        analogia="Es como un registrador que guarda una muestra a las :00, :15, :30 y :45 exactas, en lugar de «15 minutos después "
                 "de la anterior», que se iría corriendo.",
        proyecto="Lo usan T_corriente, T_temperatura y T_panel. Es la forma correcta de hacer tareas periódicas.",
        clave="delayuntil")
figura("retardos.png", 16.0, "Con `vTaskDelay` el inicio de cada ciclo se va corriendo (arriba); con `vTaskDelayUntil` empieza "
       "exactamente cada 100 ms (abajo).")
termino("Deriva",
        "El error de tiempo que se **acumula** ciclo tras ciclo cuando el periodo no se mantiene exacto.",
        "Un error de 2 ms por ciclo parece nada, pero en una hora son 72 segundos. Para un registro de datos o un control, eso "
        "desalinea todo.",
        ingles="drift",
        clave="deriva")
termino("Latencia y tiempo de respuesta",
        "La **latencia** es el tiempo entre un evento y el inicio de la reacción; el **tiempo de respuesta**, hasta que la "
        "reacción termina.",
        "En el nodo se midió la latencia **desde que la ISR registra la pulsación hasta que el LED se apaga**. Se midió dentro "
        "del propio ESP32, con `esp_timer_get_time()`, y dio unos **20 µs**, frente al límite de 50 ms.",
        ingles="latency / response time",
        analogia="El tiempo de operación de un relé: desde que la corriente supera el ajuste hasta que cierra su contacto de "
                 "disparo.",
        ojo="Esa latencia no incluye el rebote mecánico ni el tiempo de imprimir el mensaje, que va después. Por eso T_alarma "
            "**apaga el LED primero** y recién después toma la consola.",
        clave="latencia")
termino("Jitter (fluctuación)",
        "La **variación** de un tiempo que debería ser constante: si una tarea de 100 ms se ejecuta a veces a los 100 ms y a veces "
        "a los 103 ms, tiene 3 ms de jitter.",
        "Lo provocan las tareas más prioritarias y las interrupciones que se cruzan. Una tarea de prioridad alta tiene poco "
        "jitter; una de prioridad baja (T_panel) puede tener más, y no importa porque nadie nota si el panel sale unos ms tarde.",
        ingles="jitter",
        clave="jitter")

h2("5.D Comunicación y sincronización entre tareas")
termino("Recurso compartido",
        "Cualquier cosa que **varias tareas usan**: una variable global, un periférico, la consola.",
        "El problema no es compartir, sino compartir **sin orden**: si dos tareas usan el mismo recurso al mismo tiempo, el "
        "resultado puede ser un desastre. Hay que **proteger** el recurso (con un mutex) o **evitar compartirlo** (pasando datos "
        "por una cola).",
        ingles="shared resource",
        analogia="Un seccionador que pueden maniobrar dos cuadrillas distintas.",
        proyecto="Recursos compartidos del nodo: la **consola** (todas las tareas imprimen) y la **unidad ADC1** (dos tareas leen).",
        clave="recurso")
termino("Condición de carrera",
        "Un error que aparece o no **según el instante exacto** en que se cruzan dos actividades: el resultado depende de «quién "
        "llega primero».",
        ["Ejemplo del nodo sin mutex: T_panel escribe «Corriente:», justo entonces la expropia T_alarma y escribe «Alarma "
         "reconocida…», y luego T_panel sigue con «12.3 A». En la consola queda un texto mezclado.",
         "Lo peligroso es que **casi nunca ocurre**: necesita que la pulsación caiga en los pocos milisegundos en que el panel "
         "está imprimiendo. En una prueba corta puede no aparecer nunca, y el defecto queda escondido."],
        ingles="race condition",
        proyecto="El defecto inyectado **I3** quitó el mutex de la consola en T_panel. **Pasó la simulación**: la mezcla solo "
                 "aparece si la alarma cae justo en esa ventana. Solo lo vio la revisión manual. Es el error típico E4.",
        clave="carrera")
figura("f_mutex.png", 15.5, "Arriba: sin protección, el texto de la alarma se mete en medio del panel. Abajo: con mutex, T_alarma "
       "espera a que T_panel termine.")
termino("Sección crítica",
        "Un trozo de código que usa un recurso compartido y que **no debe ser interrumpido** por otra tarea que use el mismo "
        "recurso.",
        "Imprimir las líneas del panel es una sección crítica respecto de la consola. Se protege tomando un mutex al entrar y "
        "soltándolo al salir. (FreeRTOS también tiene secciones críticas «fuertes» que desactivan las interrupciones, para "
        "trozos cortísimos; el nodo no las necesita.)",
        ingles="critical section",
        clave="seccion")
termino("Mutex",
        "Una «llave» que solo puede tener **una tarea a la vez**: quien quiere usar el recurso la **toma**; al terminar, la "
        "**suelta**; si otra la quiere mientras tanto, **espera** bloqueada.",
        ["*Mutual exclusion* (exclusión mutua). En FreeRTOS: `xSemaphoreCreateMutex()` lo crea; `xSemaphoreTake(mutex, espera)` "
         "lo toma; `xSemaphoreGive(mutex)` lo suelta.",
         "Regla de oro: **quien toma el mutex lo suelta**, y lo tiene el menor tiempo posible. Un mutex olvidado sin soltar "
         "bloquea para siempre a todas las demás tareas que lo necesiten."],
        ingles="mutex (mutual exclusion)",
        analogia="Es el **bloqueo y etiquetado (LOTO)**: quien trabaja pone su candado; nadie más opera el equipo hasta que lo "
                 "retire.",
        proyecto="`s_mutex_consola` protege toda impresión (R7), a través de `consola_tomar()` y `consola_soltar()`. "
                 "`s_mutex_adc` protege la lectura del ADC (ver D5 en [[threadsafe]]).",
        clave="mutex")
termino("Semáforo (binario y contador)",
        "Un contador que las tareas usan para **señalizarse** o para limitar cuántas usan algo a la vez. El **binario** vale 0 o 1; "
        "el **contador**, hasta N.",
        ["Un semáforo binario sirve, por ejemplo, para que una interrupción «avise» a una tarea. Se parece a un mutex, pero **no "
         "tiene dueño** ni **herencia de prioridad**: por eso, para proteger un recurso, se usa un mutex.",
         "Un semáforo contador sirve para administrar N recursos iguales (por ejemplo, 3 búferes)."],
        ingles="semaphore (binary / counting)",
        ojo="En FreeRTOS el mutex se maneja con las mismas funciones que el semáforo (`xSemaphoreTake/Give`), y eso confunde. La "
            "diferencia está en cómo se **crea**: `xSemaphoreCreateMutex` frente a `xSemaphoreCreateBinary`.",
        clave="semaforo")
termino("Inversión de prioridad",
        "Situación anómala en la que una tarea de **prioridad alta** queda esperando a una de **prioridad media** que ni siquiera "
        "usa el recurso en disputa.",
        ["Paso a paso: T_panel (prioridad 1) tiene el mutex de la consola. T_alarma (4) lo necesita y se bloquea. Entonces "
         "T_corriente (3) se vuelve lista y, como tiene más prioridad que T_panel, la expropia. Resultado: T_alarma espera a "
         "T_panel, que a su vez espera a T_corriente. **La más urgente espera a una de prioridad media.**",
         "Es un problema histórico: le ocurrió a la sonda **Mars Pathfinder** en 1997, que se reiniciaba en Marte hasta que se "
         "activó la herencia de prioridad por software desde la Tierra."],
        ingles="priority inversion",
        clave="inversion")
termino("Herencia de prioridad",
        "Mientras una tarea tiene un mutex que otra más prioritaria está esperando, **hereda temporalmente** la prioridad de "
        "esa tarea, para terminar rápido y soltarlo.",
        "Con herencia, en el ejemplo anterior T_panel sube a prioridad 4 mientras tiene el mutex que espera T_alarma: "
        "T_corriente ya no puede expropiarla, T_panel termina su panel, suelta el mutex, vuelve a su prioridad 1 y T_alarma "
        "corre. Los mutex de FreeRTOS la incluyen automáticamente.",
        ingles="priority inheritance",
        proyecto="Es la razón técnica por la que la consola se protege con un **mutex** y no con un semáforo binario. Pregunta "
                 "probable en la defensa.",
        clave="herencia")
figura("f_inversion.png", 15.5, "Arriba: inversión de prioridad. Abajo: con herencia, T_panel sube a prioridad 4 y la espera de "
       "T_alarma queda acotada.")
termino("Interbloqueo (*deadlock*)",
        "Dos o más tareas quedan esperándose **mutuamente para siempre**: cada una tiene algo que la otra necesita.",
        "Ejemplo: la tarea A tiene el mutex 1 y espera el 2; la tarea B tiene el 2 y espera el 1. Ninguna avanza. Se evita "
        "tomando los mutex **siempre en el mismo orden** o no tomando dos a la vez.",
        ingles="deadlock",
        analogia="Dos interruptores con enclavamiento cruzado mal diseñado: cada uno espera que el otro abra primero.",
        proyecto="En el nodo no ocurre: ninguna tarea toma los dos mutex (consola y ADC) al mismo tiempo.",
        clave="deadlock")
termino("Cola (*queue*)",
        "Una fila de mensajes de tamaño fijo por la que unas tareas **envían** datos y otras los **reciben**, en orden de llegada.",
        ["Es la forma ordenada de pasar datos entre tareas sin compartir variables. FreeRTOS **copia** el mensaje dentro de la "
         "cola, así que quien envía puede seguir usando su variable sin riesgo. La cola ya trae su propia protección: no hace "
         "falta un mutex para usarla.",
         "Funciones: `xQueueCreate(largo, tamaño)` la crea; `xQueueSend(cola, &msj, espera)` envía; `xQueueReceive(cola, &msj, "
         "espera)` recibe."],
        ingles="queue",
        analogia="Como la cola de eventos de un SCADA: los RTU depositan eventos y el servidor los va procesando en orden.",
        proyecto="La cola del nodo tiene **10 huecos** de tipo `lectura_t`. T_corriente y T_temperatura envían; T_panel vacía la "
                 "cola cada segundo. Cada segundo llegan 11 lecturas, así que alguna se descarta: el código las cuenta.",
        clave="cola")
figura("f_cola.png", 15.5, "La cola como fila FIFO entre dos productoras y una consumidora.")
termino("FIFO y productor–consumidor",
        "**FIFO** (*First In, First Out*): el primero que entra es el primero que sale. **Productor–consumidor** es el patrón en "
        "que unas tareas generan datos y otra los procesa, conectadas por una cola.",
        "Este patrón **desacopla** los ritmos: las productoras no esperan a que el panel imprima, y el panel no tiene que "
        "estar pendiente de cada lectura.",
        ingles="FIFO / producer–consumer",
        clave="fifo")
termino("Tiempo de espera: `0` y `portMAX_DELAY`",
        "Casi todas las funciones que pueden esperar reciben un **tiempo máximo de espera** en ticks: `0` es «no esperes» y "
        "`portMAX_DELAY` es «espera lo que haga falta».",
        ["`xQueueSend(cola, &msj, 0)`: si la cola está llena, **no espera**; devuelve error al instante. Así T_corriente nunca se "
         "queda trabada por culpa del panel.",
         "`xSemaphoreTake(mutex, portMAX_DELAY)`: espera indefinidamente hasta conseguir el mutex. Con esa espera, la función no "
         "puede devolver error; por eso su retorno se ignora con `(void)`."],
        ingles="timeout",
        clave="timeout")
termino("Notificación de tarea",
        "Un mecanismo ligero de FreeRTOS para **despertar** a una tarea concreta y pasarle un **número de 32 bits**.",
        ["Cada tarea tiene un «buzón» de notificación incorporado. Es más rápido y gasta menos memoria que una cola o un semáforo. "
         "La tarea espera con `xTaskNotifyWait(...)` (bloqueada) y otra tarea o una ISR la despierta con `xTaskNotify(...)` o "
         "`xTaskNotifyFromISR(...)`.",
         "El modo `eSetValueWithOverwrite` escribe el valor aunque ya hubiera uno sin leer: si llegan dos pulsaciones antes de que "
         "la tarea corra, se queda con la más reciente."],
        ingles="task notification",
        proyecto="La ISR notifica a T_alarma enviándole la **hora de la pulsación** en microsegundos.",
        clave="notificacion")
termino("Seguro para hilos (*thread-safe*)",
        "Una función es *thread-safe* cuando **varias tareas pueden llamarla a la vez** sin que se estropee nada, sin tener que "
        "protegerla con un mutex propio.",
        ["Algunas funciones de una biblioteca ya traen su protección interna; otras no, y entonces el programador debe "
         "protegerlas. La documentación de cada función lo dice.",
         "Ojo: que una función sea *thread-safe* (entre tareas) no significa que se pueda llamar **desde una interrupción**; eso "
         "es otra cosa ([[fromisr]])."],
        ingles="thread-safe",
        proyecto="Es el centro del hallazgo **D5**. La IA puso un mutex al ADC afirmando, «según la documentación de ESP-IDF», que "
                 "`adc_oneshot_read` **no** era *thread-safe*. La documentación de la v5.5 (sección *Thread Safety*) dice lo "
                 "contrario: está garantizada como segura. El mutex sobra (es inofensivo y se dejó en la v1c para no invalidar la "
                 "ronda 2), pero el comentario es falso. La primera revisión manual se lo creyó; solo se detectó al leer la "
                 "documentación.",
        clave="threadsafe")

h2("5.E Interrupciones")
termino("Interrupción",
        "Una señal de hardware que **detiene** lo que el procesador esté haciendo para atender de inmediato un evento, y luego "
        "lo deja seguir donde estaba.",
        ["Sin interrupciones, el programa tendría que revisar el pulsador una y otra vez («sondeo» o *polling*), gastando tiempo y "
         "con riesgo de perder pulsaciones cortas. Con interrupciones, el hardware avisa solo, en el instante exacto.",
         "Las interrupciones están **por encima de todas las tareas**: incluso la tarea de prioridad 4 se detiene si llega una "
         "interrupción."],
        ingles="interrupt",
        analogia="Es como un disparo por protección: no espera a que el operador revise el tablero; actúa en cuanto ocurre la "
                 "falla.",
        proyecto="El flanco de bajada del pulsador en GPIO27 genera una interrupción.",
        clave="interrupcion")
termino("ISR (rutina de servicio de interrupción)",
        "La función que se ejecuta automáticamente cuando llega una interrupción.",
        ["*Interrupt Service Routine*. Corre en un **contexto especial**, fuera del planificador, y por eso tiene reglas estrictas:",
         "1) **Cortísima**: mientras corre, nada más avanza. 2) **No puede bloquearse**: no puede esperar un mutex, una cola ni "
         "un tiempo. 3) **No debe imprimir**: `printf` es lento y usa un recurso protegido (error típico E3). 4) **Solo puede "
         "llamar a funciones `FromISR`** de FreeRTOS ([[fromisr]])."],
        ingles="ISR (Interrupt Service Routine)",
        proyecto="`isr_pulsador` hace solo dos cosas: toma la hora con `esp_timer_get_time()` y notifica a T_alarma con "
                 "`xTaskNotifyFromISR`. Luego llama `portYIELD_FROM_ISR`.",
        clave="isr")
termino("Funciones `FromISR`",
        "Versiones especiales de las funciones de FreeRTOS que **sí se pueden llamar desde una ISR**: `xTaskNotifyFromISR`, "
        "`xQueueSendFromISR`, `xSemaphoreGiveFromISR`…",
        ["Las funciones normales asumen que las llama una **tarea**: pueden bloquearla o cambiar de tarea en ese momento. Dentro "
         "de una ISR no hay «tarea que bloquear», así que hacerlo corrompe el estado interno del RTOS. Las versiones `FromISR` "
         "nunca bloquean y, en vez de cambiar de tarea, **avisan** (con un parámetro) si hace falta cambiar.",
         "El error de llamar a la versión normal desde una ISR suele **no notarse** en pruebas cortas: el sistema puede funcionar "
         "durante horas y fallar de forma rara un día."],
        ingles="interrupt-safe API (FromISR)",
        proyecto="El defecto inyectado **I2** cambió `xTaskNotifyFromISR` por `xTaskNotify` dentro de la ISR. Compiló sin "
                 "advertencias, cppcheck y clang-tidy no dijeron nada, y **pasó la simulación**. Solo lo vio la revisión manual "
                 "buscando la palabra `FromISR`. Es el error típico E2.",
        clave="fromisr")
termino("`portYIELD_FROM_ISR`",
        "La instrucción que, al final de la ISR, le pide al planificador **cambiar de tarea en cuanto termine la interrupción** si "
        "se despertó una tarea más prioritaria.",
        "`xTaskNotifyFromISR` deja en la variable `despertar` un `pdTRUE` si T_alarma quedó lista y tiene más prioridad que la "
        "tarea interrumpida. `portYIELD_FROM_ISR(despertar)` hace que, al salir de la ISR, el procesador salte **directamente** a "
        "T_alarma, sin esperar al siguiente tick (hasta 1 ms). Es lo que hace la latencia tan baja.",
        ingles="yield from ISR",
        clave="yield")
termino("`IRAM_ATTR`",
        "Una marca que hace que una función se guarde en la **RAM interna de instrucciones** (IRAM) en vez de en la flash.",
        "Mientras el ESP32 escribe en su flash, no puede leer código de ella. Una ISR que esté en flash no podría ejecutarse en "
        "ese momento. Con `IRAM_ATTR` la ISR queda en RAM y siempre está disponible y rápida. Es una buena práctica en ESP-IDF "
        "para las ISR.",
        ingles="IRAM attribute",
        proyecto="`static void IRAM_ATTR isr_pulsador(void *arg)`.",
        clave="iram")
termino("Patrón «la ISR avisa, la tarea trabaja»",
        "La ISR hace lo mínimo (registrar y avisar) y **delega** el trabajo a una tarea de alta prioridad, que sí puede esperar, "
        "usar mutex e imprimir.",
        ["Así se respetan las reglas de las ISR sin renunciar a una respuesta rápida: la ISR dura microsegundos, y gracias a "
         "`portYIELD_FROM_ISR` la tarea empieza inmediatamente después.",
         "En la literatura se le llama **procesamiento diferido** de interrupciones."],
        ingles="deferred interrupt processing",
        proyecto="ISR → notifica con la hora → T_alarma despierta → aplica antirrebote → apaga LED → calcula latencia → toma el "
                 "mutex → imprime → suelta el mutex.",
        clave="diferido")
figura("f_isr.png", 15.5, "La ISR interrumpe a T_panel, registra la hora y notifica; T_alarma corre de inmediato; luego T_panel "
       "continúa donde quedó.")

h2("5.F Memoria y salud del sistema")
termino("Pila (*stack*) de una tarea",
        "La memoria propia de cada tarea donde se guardan sus **variables locales**, los datos de las funciones que llama y su "
        "contexto cuando la expropian.",
        ["Funciona como una pila de platos: cada función que se llama apoya sus datos encima; al terminar, los retira. Cuantas "
         "más funciones anidadas y más variables locales, más alta crece la pila.",
         "El tamaño se fija al crear la tarea. En ESP-IDF se da **en bytes** (en el FreeRTOS original, en palabras de 4 bytes: "
         "confundir las unidades es un error clásico)."],
        ingles="stack",
        proyecto="Cada tarea del nodo tiene **3072 bytes** (`STACK_TAREA_BYTES`).",
        clave="pila")
termino("Desbordamiento de pila",
        "Cuando una tarea necesita más pila de la que tiene y **escribe fuera** de su espacio, pisando la memoria de otra cosa.",
        ["Las consecuencias van desde un reinicio inmediato (si el sistema lo detecta) hasta un comportamiento extraño y "
         "aleatorio mucho después (si pisó datos de otra tarea). ESP-IDF tiene una protección que detecta muchos desbordes y "
         "reinicia con un mensaje, pero no todos.",
         "Lo traicionero: una tarea puede usar poca pila casi siempre y mucha solo en un caso raro (un `printf` largo, una rama "
         "del código que casi nunca se ejecuta)."],
        ingles="stack overflow",
        proyecto="El defecto **I5** bajó la pila de T_panel a **1024 bytes**. No se cayó en la simulación, pero al medir quedaban "
                 "solo **52 bytes libres** (5 %): un `printf` un poco más largo la haría desbordar. Es el error típico E6.",
        clave="desborde_pila")
termino("Marca de agua de la pila (*high water mark*)",
        "El **mínimo de pila libre** que ha tenido una tarea desde que arrancó; dice cuánto margen le sobró en su peor momento.",
        "Se obtiene con `uxTaskGetStackHighWaterMark(tarea)`. El nombre viene de la marca que deja el agua en la pared tras una "
        "crecida: indica hasta dónde llegó, aunque ya haya bajado. Si el valor es muy pequeño, hay que dar más pila.",
        ingles="stack high water mark",
        analogia="Como el indicador de demanda máxima de un medidor: no te dice la carga actual, sino el pico alcanzado.",
        proyecto="Así se midieron los 52 bytes del defecto I5 (capa 6, medición).",
        clave="watermark")
termino("Montón (*heap*)",
        "La zona de RAM de donde el sistema saca memoria **bajo demanda** mientras el programa corre.",
        "Cuando se crea una tarea, una cola o un mutex, FreeRTOS pide la memoria al *heap*. Si no queda, la creación falla y "
        "devuelve `NULL` o `pdFAIL`. Por eso el nodo comprueba cada creación en `app_main` (requisito R11).",
        ingles="heap",
        clave="heap")
termino("Watchdog (perro guardián)",
        "Un temporizador que vigila que el sistema siga vivo; si no recibe señales de vida a tiempo, avisa o **reinicia** el "
        "equipo.",
        ["En ESP-IDF, el **watchdog de tareas** comprueba que la tarea inactiva ([[idle]]) consiga correr al menos cada cierto "
         "tiempo (5 s en esta configuración). Si una tarea de alta prioridad entra en un bucle sin esperar nunca, la inactiva no "
         "corre y el watchdog lo denuncia.",
         "Es una red de seguridad, no una solución: indica que hay un error de diseño."],
        ingles="watchdog timer",
        analogia="Es el equivalente de un relé de vigilancia de la alimentación auxiliar o de la «señal de vida» de un RTU: si "
                 "deja de llegar, se da alarma.",
        proyecto="Corresponde al error típico **E7** (tarea que nunca cede el procesador). No apareció en el proyecto.",
        clave="watchdog")
termino("Pánico, *Guru Meditation Error* y `abort()`",
        "Cuando el ESP32 detecta un error grave del que no puede recuperarse, entra en **pánico**: imprime un informe "
        "(*Guru Meditation Error* o `abort() was called`) y se **reinicia**.",
        ["El informe incluye el motivo y un *backtrace*: la lista de direcciones de las funciones que se estaban ejecutando, para "
         "saber dónde ocurrió. Con el ELF, esas direcciones se traducen a nombres de funciones y líneas.",
         "Si el error ocurre en cada arranque, el equipo queda en un **reinicio en bucle** (*boot loop*)."],
        ingles="panic / Guru Meditation Error / abort",
        proyecto="El defecto **I1** (ADC legado) provoca `abort()` en cada arranque: reinicio en bucle. `capturar_serie.py` "
                 "marca NO PASA si ve `Guru Meditation` o `abort()` en la consola.",
        clave="panico")
figura("bloques.png", 16.0, "Visión de conjunto del nodo: quién lee, quién envía, quién imprime y qué protege cada mecanismo.")
caja("defensa", ["Si te piden explicar el nodo en un minuto, usa este orden: **cuatro tareas con prioridades fijas** (alarma 4, "
                 "corriente 3, temperatura 2, panel 1); las lecturas viajan por una **cola** de 10; la consola se protege con un "
                 "**mutex** (con herencia de prioridad); el pulsador genera una **interrupción** cuya ISR solo toma la hora y "
                 "**notifica** a T_alarma con la versión **FromISR**; las tareas periódicas usan **vTaskDelayUntil** para no "
                 "acumular deriva; y cada tarea tiene **3072 bytes de pila**."])
autoevaluacion([
    ("¿Qué significa «tiempo real» y por qué no es lo mismo que «rápido»?",
     "Que cada reacción ocurre **siempre dentro de su plazo** (predecible); un sistema rápido en promedio pero con retrasos "
     "ocasionales grandes no es de tiempo real."),
    ("¿Qué regla usa el planificador de FreeRTOS para decidir qué tarea corre?",
     "Siempre corre la tarea **lista** de mayor prioridad; si se vuelve lista una más prioritaria, expropia a la actual."),
    ("¿Por qué una tarea con `for (;;)` no acapara el procesador?",
     "Porque dentro del bucle se **bloquea** (espera un tiempo, una cola, un mutex o una notificación) y mientras está bloqueada "
     "no consume procesador."),
    ("Explica con tus palabras qué es la inversión de prioridad y cómo la evita el mutex.",
     "La tarea alta espera un mutex que tiene la baja, y una media expropia a la baja: la alta acaba esperando a la media. Con "
     "**herencia de prioridad**, la baja sube temporalmente a la prioridad de la alta, termina y suelta el mutex."),
    ("¿Por qué I2 (`xTaskNotify` en la ISR) y I3 (panel sin mutex) pasaron la simulación?",
     "Porque sus efectos dependen de coincidencias de tiempo raras (o corrompen el RTOS de forma silenciosa) que no se dieron "
     "durante la prueba. Que pase la simulación no prueba que el código esté bien."),
    ("¿Qué diferencia hay entre `vTaskDelay` y `vTaskDelayUntil`? ¿Qué defecto inyectado se basa en eso?",
     "`vTaskDelay` espera desde «ahora» y acumula deriva; `vTaskDelayUntil` despierta en instantes absolutos y mantiene el "
     "periodo exacto. Es el defecto **I4**."),
    ("¿Qué midió la marca de agua de la pila en I5 y por qué es un problema aunque no se cayera?",
     "Que a T_panel con 1024 bytes le sobraban solo **52 bytes** (5 %); cualquier `printf` algo más largo la desbordaría."),
])
