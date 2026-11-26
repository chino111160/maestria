# Genera la guía de estudio del proyecto final de RTOS (Tema 6) en Word.
# Uso: python figuras.py && python generar_guia.py
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
SALIDA = os.path.join(AQUI, "Guia_Estudio_Proyecto_Final_RTOS.docx")

AZUL = RGBColor(0x00, 0x46, 0x7F)
GRIS = RGBColor(0x55, 0x55, 0x55)
FUENTE = "Calibri"
MONO = "Consolas"

doc = Document()
cont = {"fig": 0, "tab": 0}

# ---------------------------------------------------------------- estilos
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for lado in ("left_margin", "right_margin"):
    setattr(sec, lado, Cm(2.3))
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = FUENTE
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12

for nivel, tam, antes, despues in ((1, 18, 18, 8), (2, 14, 14, 6), (3, 12, 10, 4)):
    st = doc.styles[f"Heading {nivel}"]
    st.font.name = FUENTE
    st.font.size = Pt(tam)
    st.font.bold = True
    st.font.color.rgb = AZUL
    rf = st.element.rPr.find(qn("w:rFonts"))
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf is not None and rf.get(qn(k)) is not None:
            del rf.attrib[qn(k)]
    st.element.rPr.rFonts.set(qn("w:ascii"), FUENTE)
    st.element.rPr.rFonts.set(qn("w:hAnsi"), FUENTE)
    st.paragraph_format.space_before = Pt(antes)
    st.paragraph_format.space_after = Pt(despues)
    st.paragraph_format.keep_with_next = True

for nombre in ("List Bullet", "List Number", "List Bullet 2"):
    doc.styles[nombre].font.name = FUENTE
    doc.styles[nombre].font.size = Pt(11)
    doc.styles[nombre].paragraph_format.space_after = Pt(3)


# ---------------------------------------------------------------- ayudantes
PATRON = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")


def rico(par, texto, size=None, color=None, negrita=False):
    """Añade texto con **negrita**, *cursiva* y `código` en línea (el código puede ir dentro de la negrita)."""
    for trozo in PATRON.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**"):
            rico(par, trozo[2:-2], size, color, negrita=True)
            continue
        elif trozo.startswith("`"):
            r = par.add_run(trozo[1:-1]); r.font.name = MONO
            r._element.rPr.rFonts.set(qn("w:hAnsi"), MONO)
            r.font.size = Pt((size or 11) - 1)
            r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
            r.bold = negrita or None
            continue
        elif trozo.startswith("*"):
            r = par.add_run(trozo[1:-1]); r.italic = True
        else:
            r = par.add_run(trozo)
        if negrita:
            r.bold = True
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return par


def h1(t, salto=True):
    if salto:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def h3(t):
    doc.add_heading(t, level=3)


def p(t, **kw):
    par = doc.add_paragraph()
    rico(par, t, **kw)
    return par


def viñetas(items, estilo="List Bullet"):
    for it in items:
        rico(doc.add_paragraph(style=estilo), it)


def numerada(items):
    # Numeración manual: así cada lista empieza en 1 sin depender de numbering.xml
    for i, it in enumerate(items, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.9)
        par.paragraph_format.first_line_indent = Cm(-0.6)
        par.paragraph_format.space_after = Pt(3)
        r = par.add_run(f"{i}. "); r.bold = True
        rico(par, it)


def sombrear(celda, color):
    tcPr = celda._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def bordes_celda(celda, color="00467F", izq=24):
    tcPr = celda._element.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for lado in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(izq if lado == "left" else 4))
        e.set(qn("w:color"), color)
        b.append(e)
    tcPr.append(b)


CAJAS = {
    "idea": ("Idea clave", "E8F0F8", "00467F"),
    "ojo": ("Ojo", "FDECEA", "B71C1C"),
    "ejemplo": ("Ejemplo", "EAF5EA", "2E7D32"),
    "analogia": ("Analogía para un ingeniero eléctrico", "FFF4E0", "E65100"),
    "defensa": ("Para la defensa", "F1E8F8", "6A1B9A"),
}


def caja(tipo, lineas, titulo=None):
    nombre, fondo, borde = CAJAS[tipo]
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    c.width = Cm(16.2)
    sombrear(c, fondo)
    bordes_celda(c, borde)
    par = c.paragraphs[0]
    r = par.add_run(titulo or nombre); r.bold = True
    r.font.color.rgb = RGBColor.from_string(borde)
    for ln in ([lineas] if isinstance(lineas, str) else lineas):
        q = c.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        rico(q, ln, size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def codigo(texto, titulo=None):
    if titulo:
        q = doc.add_paragraph()
        r = q.add_run(titulo); r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = GRIS
        q.paragraph_format.space_after = Pt(1)
        q.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    c.width = Cm(16.2)
    sombrear(c, "F4F4F4")
    bordes_celda(c, "BBBBBB", izq=4)
    lineas = texto.strip("\n").split("\n")
    par = c.paragraphs[0]
    for i, ln in enumerate(lineas):
        if i:
            par = c.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(ln if ln else " ")
        r.font.name = MONO
        r._element.rPr.rFonts.set(qn("w:hAnsi"), MONO)
        r.font.size = Pt(8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def tabla(encabezados, filas, anchos, titulo=None, size=9.5):
    if titulo:
        cont["tab"] += 1
        q = doc.add_paragraph()
        r = q.add_run(f"Tabla {cont['tab']}. "); r.bold = True; r.font.size = Pt(10)
        rico(q, titulo, size=10)
        q.paragraph_format.keep_with_next = True
        q.paragraph_format.space_after = Pt(3)
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(encabezados):
        c = t.rows[0].cells[i]
        c.width = Cm(anchos[i])
        sombrear(c, "00467F")
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for k, fila in enumerate(filas):
        celdas = t.add_row().cells
        for i, valor in enumerate(fila):
            celdas[i].width = Cm(anchos[i])
            if k % 2 == 1:
                sombrear(celdas[i], "EEF3F8")
            rico(celdas[i].paragraphs[0], str(valor), size=size)
            celdas[i].paragraphs[0].paragraph_format.space_after = Pt(0)
    # encabezado repetido si la tabla cruza de página
    trPr = t.rows[0]._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figura(archivo, ancho_cm, pie):
    cont["fig"] += 1
    q = doc.add_paragraph()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.keep_with_next = True
    q.add_run().add_picture(os.path.join(IMG, archivo), width=Cm(ancho_cm))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(f"Figura {cont['fig']}. "); r.bold = True; r.font.size = Pt(9.5)
    rico(c, pie, size=9.5, color=GRIS)


def campo(par, instr):
    r = par.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._element.append(a)
    r2 = par.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r2._element.append(it)
    r3 = par.add_run()
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r3._element.append(s)
    par.add_run("(clic derecho → Actualizar campo)")
    r4 = par.add_run()
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r4._element.append(e)


# ================================================================ PORTADA
for _ in range(5):
    doc.add_paragraph()
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = q.add_run("Guía de estudio"); r.font.size = Pt(16); r.font.color.rgb = GRIS
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = q.add_run("Verificación del firmware generado por IA"); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = AZUL
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = q.add_run("Proyecto final de Diseño Electrónico y Sistemas Embebidos — Tema 6\n"
              "Un nodo FreeRTOS en ESP32, simulado en Wokwi, explicado paso a paso desde cero")
r.font.size = Pt(13)
for _ in range(4):
    doc.add_paragraph()
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "**Efraín Adolfo Alvarado Plasencia**", size=12)
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Maestría en Ciencias de la Ingeniería Eléctrica, mención Electrónica y Control — Cohorte IV\n"
        "Universidad de Cuenca · Tutor: Ing. Juan Diego Belesaca, MsC.", size=10.5, color=GRIS)
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Noviembre de 2026 · Sustentación: lunes 30 de noviembre de 2026", size=10.5, color=GRIS)
for _ in range(5):
    doc.add_paragraph()
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "*Documento de estudio personal. No es un entregable del curso: los entregables son el informe IEEE, "
        "las diapositivas y la bitácora de prompts.*", size=9.5, color=GRIS)

# ================================================================ ÍNDICE
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
q = doc.add_paragraph()
r = q.add_run("Contenido"); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = AZUL
campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')

# ================================================================ 0. CÓMO USAR
h1("Cómo usar esta guía")
p("Esta guía explica, desde cero y en orden, **todo lo que se hizo en el proyecto final de Sistemas Embebidos (Tema 6)** "
  "y la teoría que hace falta para entenderlo. Está pensada para alguien que viene de otra rama de la ingeniería "
  "(sistemas de potencia) y que todavía no se siente cómodo con los sistemas operativos de tiempo real ni con la "
  "programación de microcontroladores.")
p("Se puede leer de corrido, pero también funciona como consulta. Este es el mapa:")
tabla(["Parte", "Qué contiene", "Cuándo leerla"], [
    ["1. El enunciado", "Qué pidió el profesor, los seis temas, la rúbrica y por qué se eligió el Tema 6.", "Primero, para saber qué se evalúa."],
    ["2. Teoría de base", "Microcontrolador, ESP32, firmware, RTOS, tareas, prioridades, colas, mutex, interrupciones, stack, ADC.", "Antes de leer el código."],
    ["3. Teoría de verificación", "Qué es verificar y las siete capas: compilador, cppcheck, clang-tidy, MISRA, simulación, medición y revisión manual.", "Antes de los resultados."],
    ["4. La IA y sus errores", "Por qué una IA se equivoca al escribir firmware y la lista de errores típicos E1–E10.", "Antes de los resultados."],
    ["5. Paso a paso", "Lo que se hizo, en el orden en que se hizo, con los problemas encontrados.", "El núcleo de la guía."],
    ["6. El código explicado", "Recorrido por `main.c` con fragmentos reales.", "Para la pregunta de la «línea al azar»."],
    ["7. Resultados", "Los números que hay que recordar y lo que significan.", "Para repasar antes de exponer."],
    ["8. La defensa", "Cómo exponer, cómo correr la demo y preguntas probables.", "La víspera."],
    ["Anexo A", "El otro proyecto final del módulo: el de PCB en Altium (aún no iniciado).", "Cuando toque ese proyecto."],
    ["Anexos B y C", "Glosario y mapa de archivos y comandos.", "Como consulta."],
], [3.2, 8.5, 4.5], "Mapa de la guía.")
caja("idea", ["La pregunta de todo el proyecto cabe en una línea: **¿qué capa de verificación detecta cada defecto del firmware que escribe una IA?** "
              "Todo lo demás (el circuito, las tareas, las herramientas, las dos rondas) existe para poder responderla con datos medidos."])
p("Convenciones: el texto `así` es código, un comando o un nombre de archivo. Las cajas de colores marcan ideas clave, "
  "advertencias, ejemplos, analogías con los tableros eléctricos y consejos para la defensa.")

# ================================================================ 1. ENUNCIADO
h1("1. Qué pedía el enunciado")
h2("1.1 La idea general del proyecto")
p("El enunciado se titula *«Investigación aplicada de FreeRTOS en ESP32 con demostración en Wokwi»* (versión 2, tutor "
  "Ing. Juan Diego Belesaca). Cada estudiante elige **uno de seis temas avanzados** de FreeRTOS, lo investiga en fuentes "
  "técnicas y lo demuestra con una simulación propia en Wokwi.")
p("El proyecto sigue **el mismo método de las clases prácticas**: *el estudiante diseña, la IA genera el código, Wokwi lo "
  "ejecuta y el estudiante verifica y defiende cada decisión*. Por eso el enunciado insiste en que la nota se centra en la "
  "comprensión, el diseño y la evidencia medida, **no en el código por sí mismo**.")
h2("1.2 Objetivos")
p("**Objetivo general:** investigar, demostrar y exponer un tema avanzado de sistemas operativos de tiempo real aplicado al "
  "ESP32, sustentando las conclusiones con una demostración propia y mediciones en simulación.")
p("Al final hay que demostrar dominio de:")
viñetas([
    "los fundamentos teóricos del tema y su relación con el **nodo de monitoreo** desarrollado en clase;",
    "el diseño de una demostración mínima (tareas, prioridades, sincronización y recursos) **definido antes de usar la IA**;",
    "la especificación precisa de requerimientos para que la IA genere código ESP-IDF verificable;",
    "la verificación del comportamiento con registros, métricas y análisis del código generado;",
    "la comunicación técnica oral y escrita, **incluida la defensa de cualquier línea del código entregado**.",
])
h2("1.3 Los seis temas")
tabla(["Tema", "Preguntas guía (resumen)", "Demostración mínima"], [
    ["1. Planificación de tiempo real", "¿Cuándo es planificable un conjunto de tareas? Cota de Liu y Layland. Prioridades fijas.", "Tres tareas con carga ajustable; mostrar el plazo incumplido."],
    ["2. Inversión de prioridad y *deadlock*", "Mars Pathfinder (1997), herencia de prioridad, condiciones de Coffman.", "Reproducir la inversión y resolverla con un mutex."],
    ["3. Gestión de memoria", "heap_1 a heap_5, heap_caps, IRAM/DRAM/PSRAM, fragmentación.", "Provocar fragmentación y resolverla."],
    ["4. Gestión de energía", "Modem/light/deep sleep, *tickless idle*, fuentes de despertar.", "Ciclo de trabajo con despertar por temporizador y GPIO."],
    ["5. Multinúcleo e interrupciones", "FreeRTOS SMP, afinidad, spinlocks, watchdogs.", "Carga en un núcleo frente a repartida."],
    ["**6. Verificación del firmware generado por IA**", "**Errores típicos de la IA en embebidos; análisis estático (cppcheck, clang-tidy); MISRA C; depuración con GDB en Wokwi; pruebas con Wokwi CLI.**", "**Flujo: código de la IA, análisis estático y simulación automática que valida la salida serie.** Variante: trazas con SystemView o Tracealyzer."],
], [4.0, 6.6, 5.6], "Temas del enunciado (Tabla 1 del enunciado, resumida).")
h2("1.4 Requisitos de la demostración")
viñetas([
    "C con **ESP-IDF v5.x** y FreeRTOS. **No se aceptan las APIs de Arduino.**",
    "Partir del circuito del curso (`diagram.json`); si se agregan componentes, justificarlo.",
    "Código comentado en los puntos que se discuten.",
    "**Evidencia medida** en Wokwi (registros con *ticks* o métricas de stack, heap o CPU), no solo afirmada.",
])
h2("1.5 Entregables")
tabla(["Entregable", "Qué exige", "Qué se hizo"], [
    ["A. Exposición", "12–15 min, máximo 12 diapositivas. Problema, fundamentos, relación con el nodo, diseño, evidencia, conclusiones.", "12 diapositivas en Beamer y guion de unos 13 min."],
    ["B. Demo en Wokwi", "5 min en vivo; repositorio con `diagram.json`, `wokwi.toml`, tabla de diseño, código comentado y README.", "Tres partes ensayadas el 26-nov: versión corregida, I1 e I2."],
    ["C. Informe", "IEEE de conferencia, 4–6 págs., tercera persona impersonal, secciones fijas, declaración de uso de IA, mínimo 6 referencias (3 primarias).", "4 páginas, 13 referencias."],
    ["D. Preguntas", "5 minutos.", "Preguntas probables en el guion y en la parte 8 de esta guía."],
    ["F. Formato", "Un ZIP con el nombre completo: diapositivas (PDF), informe (PDF) y bitácora de prompts, más el enlace al repositorio.", "`Efrain_Adolfo_Alvarado_Plasencia.zip` y repositorio en GitHub (privado)."],
], [3.0, 7.6, 5.6], "Entregables pedidos y su estado.")
h2("1.6 Rúbrica")
tabla(["Criterio", "Peso", "Qué mira el profesor"], [
    ["Dominio conceptual", "20 %", "Explicar el tema con precisión, responder las preguntas guía y relacionarlo con el nodo de clase."],
    ["Diseño de la demostración", "10 %", "Decisiones propias, justificadas y **registradas antes de usar la IA**."],
    ["Demostración y evidencia", "10 %", "Que corra en Wokwi y muestre **datos medidos**."],
    ["Uso crítico de la IA", "10 %", "Errores de la IA **detectados, corregidos y justificados**."],
    ["Comunicación y defensa", "20 %", "Exposición dentro del tiempo; responder con seguridad, **incluida la línea elegida al azar**."],
    ["Informe", "30 %", "Estructura y estilo IEEE, coherencia, figuras y tablas, referencias."],
], [4.2, 1.6, 10.4], "Rúbrica (Tabla 2 del enunciado).")
caja("ojo", ["El enunciado termina con una advertencia que conviene tomarse en serio: *responder «lo hizo la IA» no es una "
             "justificación válida; el estudiante es responsable de todo el código que entrega.* La parte 6 de esta guía "
             "existe para que puedas explicar cualquier línea de `main.c`."])
h2("1.7 Por qué se eligió el Tema 6")
viñetas([
    "Es el más cercano a tu línea de trabajo: **llevar la automatización hacia la IA** exige saber cuándo se puede confiar en el código que escribe una IA antes de que toque un controlador real.",
    "Reutiliza el **nodo de la Práctica 5**, que ya conocías y estaba verificado: eso da una **referencia** contra la que comparar.",
    "La metodología (verificar por capas) se puede reutilizar en la tesis SynchroCity, para validar scripts de SUMO o un controlador semafórico.",
    "Se preparó también un esqueleto del Tema 1 (planificación de tiempo real) como alternativa; no se usó.",
])

# ================================================================ 2. TEORÍA
h1("2. Teoría de base: del microcontrolador al RTOS")
h2("2.1 ¿Qué es un sistema embebido?")
p("Un **sistema embebido** es una computadora pequeña metida dentro de un equipo para hacer **una tarea concreta**: el "
  "control de una lavadora, un relé de protección digital, un medidor inteligente. A diferencia de un PC, no tiene pantalla "
  "ni teclado de propósito general, tiene poca memoria y casi siempre debe reaccionar **a tiempo** a lo que pasa afuera.")
p("Su corazón es un **microcontrolador**: un solo chip que reúne el procesador, la memoria (RAM y flash) y los "
  "**periféricos** (pines de entrada/salida, convertidores analógico-digitales, temporizadores, puertos serie, radio).")
caja("analogia", ["Piensa en un **relé de protección numérico** de una subestación: mide corrientes y tensiones, decide y "
                  "dispara un interruptor en milisegundos. Por dentro es exactamente esto: un microcontrolador con firmware "
                  "y un sistema de tiempo real. El nodo de este proyecto es una versión de juguete de esa idea."])
h2("2.2 El ESP32")
p("El **ESP32** (Espressif Systems) es un microcontrolador muy popular y barato. Lo que importa para este proyecto:")
viñetas([
    "**Dos núcleos** de procesador Xtensa (núcleo 0 y núcleo 1). En este proyecto todas las tareas corren en el **núcleo 0**, como pide la especificación, para simplificar el análisis.",
    "**GPIO** (*General Purpose Input/Output*): pines que se pueden configurar como entrada o salida digital. Un `1` en salida pone 3,3 V en el pin; un `0`, 0 V.",
    "**ADC** de 12 bits: convierte una tensión de 0 a ~3,3 V en un número de **0 a 4095** (2¹² − 1). Hay dos unidades: **ADC1** y **ADC2**. Se usó ADC1 porque ADC2 se comparte con el Wi-Fi.",
    "Los pines **GPIO34 a GPIO39 son solo de entrada** y **no tienen resistencia de pull-up interna**. Por eso el potenciómetro y la NTC van en 34 y 35 (solo leen), y el pulsador va en el 27, que sí tiene pull-up.",
    "La CPU corre a 160 MHz en esta configuración. Hay un *watchdog* de tareas configurado a 5 s.",
])
h2("2.3 El circuito: el nodo de monitoreo del tablero")
p("El caso de estudio es el **nodo de monitoreo de un tablero eléctrico** de la Práctica 5 (Parte 2). Simula un equipo que "
  "vigila la corriente y la temperatura de un tablero, avisa de sobrecorriente y enciende un ventilador si hace calor.")
tabla(["Elemento", "Pin", "Qué representa"], [
    ["Potenciómetro", "GPIO34 (ADC1, canal 6)", "Un sensor de corriente: girarlo de 0 a máximo equivale a 0–20 A."],
    ["Sensor NTC", "GPIO35 (ADC1, canal 7)", "Un termistor para medir la temperatura del tablero."],
    ["Pulsador", "GPIO27 (activo en bajo, pull-up interna)", "El botón con el que el operador **reconoce** la alarma."],
    ["LED rojo + resistencia de 220 Ω", "GPIO26", "La lámpara de alarma de sobrecorriente."],
    ["Módulo de relé", "GPIO25", "El contactor del ventilador del tablero."],
], [4.2, 5.0, 7.0], "Componentes del circuito y sus pines.")
figura("circuito_wokwi.png", 15.5, "El circuito en Wokwi durante el ensayo del 26-nov-2026: potenciómetro (arriba a la izquierda), "
       "NTC, pulsador verde, ESP32 al centro, LED con su resistencia y módulo de relé.")
p("Comportamiento esperado (resumen de la especificación):")
viñetas([
    "Cada segundo, la consola muestra un **panel** con la corriente, la temperatura y el estado real del LED y del relé.",
    "Si la corriente **cruza** de 15 A o menos a más de 15 A, se **enciende el LED** y el panel añade una línea `AVISO: sobrecorriente`.",
    "El LED **no se apaga solo** al bajar la corriente: lo apaga el operador con el pulsador, y el sistema imprime la **latencia** (cuánto tardó en reaccionar).",
    "Si la temperatura supera 40 °C, el **relé** del ventilador se enciende; si baja, se apaga.",
])
h2("2.4 Firmware, ESP-IDF y la compilación")
p("El **firmware** es el programa que corre dentro del microcontrolador. Se escribe en **C** y se transforma en un archivo "
  "binario que el chip ejecuta. Ese proceso se llama **compilación** y tiene varios pasos:")
numerada([
    "**Código fuente** (`main/main.c`): texto que escribe una persona (o una IA).",
    "**Compilador** (`xtensa-esp32-elf-gcc`): traduce cada archivo `.c` a código máquina (`.obj`). Aquí aparecen los **errores** (el programa no se puede generar) y las **advertencias** (*warnings*: se genera, pero algo es sospechoso).",
    "**Enlazador**: junta el código del proyecto con las bibliotecas de ESP-IDF y FreeRTOS y produce el archivo **ELF** (`proyecto_final_rtos.elf`), que contiene el programa y la información para depurar.",
    "**Imagen binaria**: el ELF se convierte en los `.bin` que se graban en la memoria flash (o que carga el simulador).",
])
p("**ESP-IDF** (*Espressif IoT Development Framework*) es el kit oficial de Espressif: compilador, bibliotecas, drivers y "
  "herramientas. El comando `idf.py build` organiza todo usando **CMake** (que planifica la compilación) y **ninja** (que "
  "la ejecuta). En este proyecto se usó **ESP-IDF v5.5.6**, porque el enunciado exige la versión 5.x.")
caja("ojo", ["En tu computadora hay **dos versiones** de ESP-IDF: la v6.1 (la que tiene configurada la extensión de VS Code) y la "
             "**v5.5** (la que exige el enunciado). Por eso **no hay que usar el botón *Build* de la extensión**, sino el script "
             "`scripts/compilar_v55.ps1` (o `demo_variante.ps1`), que carga la v5.5."])
p("Cada compilación produce una **huella** del ELF: un resumen SHA-256 que el ESP32 imprime al arrancar "
  "(`ELF file SHA256: d0cadbe81…`). Si cambias una sola letra del código, la huella cambia. Más adelante verás por qué "
  "esto resultó crucial.")
h2("2.5 ¿Por qué un sistema operativo de tiempo real (RTOS)?")
p("Un programa simple de microcontrolador es un **bucle infinito**: leer sensores, decidir, actuar, repetir. Funciona "
  "mientras haya poco que hacer. Pero el nodo tiene que hacer varias cosas **con ritmos distintos**:")
viñetas([
    "leer la corriente cada **100 ms**;",
    "leer la temperatura cada **1000 ms**;",
    "imprimir el panel cada **1000 ms** (imprimir es lento: unos 17 ms por panel);",
    "y atender el pulsador **de inmediato**, en microsegundos, aunque esté imprimiendo.",
])
p("Con un solo bucle, mientras se imprime el panel nadie atiende el pulsador. Un **RTOS** (*Real-Time Operating System*) "
  "resuelve esto: permite dividir el programa en **tareas** independientes, cada una con su propio ritmo y su **prioridad**, "
  "y se encarga de repartir el procesador entre ellas.")
caja("idea", ["«Tiempo real» **no significa rápido**: significa **predecible**. Un sistema de tiempo real garantiza que cada "
              "cosa ocurre **dentro de su plazo**. La especificación, por ejemplo, exige que la respuesta al pulsador tarde "
              "**menos de 50 ms** (requisito R10). Se midieron unos 20 µs: dos mil veces menos que el límite."])
h2("2.6 FreeRTOS: tareas, prioridades y el planificador")
p("**FreeRTOS** es el RTOS más usado en microcontroladores, y ESP-IDF lo trae incluido. Sus conceptos básicos:")
h3("Tarea")
p("Una **tarea** es una función que nunca termina (tiene un `for (;;)` adentro) y que el RTOS trata como un programa "
  "independiente. Cada tarea tiene su propia **pila** o *stack* (memoria para sus variables locales) y una **prioridad**. "
  "Se crea con `xTaskCreatePinnedToCore(...)`, que además fija el núcleo en que corre.")
h3("Estados de una tarea")
viñetas([
    "**En ejecución** (*running*): está usando el procesador.",
    "**Lista** (*ready*): podría correr, pero hay otra de mayor prioridad corriendo.",
    "**Bloqueada** (*blocked*): está esperando algo (que pase un tiempo, que llegue un dato a una cola, que se libere un mutex, una notificación). **No consume procesador.**",
    "**Suspendida**: apartada a propósito (no se usó en este proyecto).",
])
h3("Prioridades y expropiación")
p("El **planificador** (*scheduler*) aplica una regla sencilla: **siempre corre la tarea lista de mayor prioridad**. Si una "
  "tarea de prioridad alta se desbloquea (por ejemplo, porque llegó una alarma), el planificador **interrumpe** a la que está "
  "corriendo y le da el procesador a la importante. A eso se le llama **expropiación** (*preemption*). En FreeRTOS, "
  "**número más alto = más prioridad**; la prioridad 0 es la de la tarea inactiva (*idle*).")
figura("planificacion.png", 16.0, "Ejemplo de expropiación: T_panel está imprimiendo; T_corriente (prioridad 3) la interrumpe "
       "para leer; al llegar una pulsación, T_alarma (prioridad 4) se adelanta a todos.")
tabla(["Tarea", "Prioridad", "Activación", "Stack", "Qué hace"], [
    ["T_alarma", "4 (la más alta)", "Notificación desde la ISR", "3072 B", "Apaga el LED, aplica el antirrebote e imprime la latencia."],
    ["T_corriente", "3", "Cada 100 ms", "3072 B", "Lee el potenciómetro, convierte a amperios, enciende el LED en el cruce de 15 A y envía la lectura a la cola."],
    ["T_temperatura", "2", "Cada 1000 ms", "3072 B", "Lee la NTC, calcula °C, maneja el relé y envía la lectura a la cola."],
    ["T_panel", "1 (la más baja)", "Cada 1000 ms", "3072 B", "Vacía la cola, lee el estado real de los pines e imprime el panel."],
], [2.6, 2.4, 3.2, 1.6, 6.4], "Las cuatro tareas del nodo (todas en el núcleo 0).")
caja("idea", ["¿Por qué este orden de prioridades? La regla práctica es: **lo más urgente y más corto, más arriba**. La alarma "
              "es lo más urgente (la persona está esperando). Leer la corriente es frecuente y corto. Imprimir es lento y lo "
              "menos urgente: si se retrasa unos milisegundos, nadie lo nota."])
h3("El tick")
p("FreeRTOS mide el tiempo en **ticks**: interrupciones periódicas de un temporizador. En este proyecto "
  "`CONFIG_FREERTOS_HZ = 1000`, así que **1 tick = 1 ms**. La macro `pdMS_TO_TICKS(100)` convierte 100 ms en ticks.")
h2("2.7 Tareas periódicas: vTaskDelay frente a vTaskDelayUntil")
p("Para que una tarea se repita cada 100 ms hay dos formas, y la diferencia es una de las trampas típicas (el defecto "
  "inyectado **I4**):")
viñetas([
    "`vTaskDelay(100 ms)`: «duerme 100 ms **a partir de ahora**». Si la tarea trabajó 2 ms, el ciclo real dura 102 ms, y el error se **acumula**: después de 100 ciclos va 200 ms atrasada.",
    "`vTaskDelayUntil(&previo, 100 ms)`: «despierta en el instante **previo + 100 ms**». Calcula sobre el instante teórico anterior, no sobre el actual, así que el periodo es exacto y **no se acumula error**.",
])
figura("retardos.png", 16.0, "Con `vTaskDelay` el inicio de cada ciclo se va corriendo (arriba); con `vTaskDelayUntil` cada "
       "ciclo empieza exactamente en 0, 100, 200… ms (abajo). El trabajo de 30 ms está exagerado para que se vea.")
caja("analogia", ["Es como un registrador de energía que guarda una muestra cada 15 minutos. Si se programa «espera 15 minutos "
                  "después de guardar», cada muestra se corre unos segundos y al final del mes ya no cae en los cuartos de hora "
                  "exactos. Lo correcto es «guarda a las :00, :15, :30, :45», que es lo que hace `vTaskDelayUntil`."])
h2("2.8 Comunicación entre tareas: la cola")
p("Las tareas no deberían compartir variables a la ligera (ver 2.9). La forma ordenada de pasar datos es una **cola** "
  "(*queue*): una fila de mensajes de tamaño fijo. Unas tareas **envían** (productoras) y otras **reciben** (consumidoras). "
  "FreeRTOS **copia** el mensaje dentro de la cola, así que el emisor puede seguir usando su variable sin riesgo.")
viñetas([
    "En el nodo, la cola tiene **10 huecos**. Cada mensaje (`lectura_t`) lleva el **tipo** (corriente o temperatura), el **valor** en `float` y el **tick** en que se leyó.",
    "T_corriente y T_temperatura **envían** con `xQueueSend(cola, &msj, 0)`. El `0` es el tiempo de espera: si la cola está llena, **no espera**; la función devuelve error, la lectura se descarta y se cuenta en un contador.",
    "T_panel **vacía** la cola cada segundo con `xQueueReceive(..., 0)` en un bucle, quedándose con el último valor de cada tipo.",
])
caja("ejemplo", ["Cada segundo llegan **11 lecturas** (10 de corriente + 1 de temperatura) a una cola de **10** huecos. "
                 "Matemáticamente, entre dos vaciados del panel **siempre** sobra al menos una lectura. La pregunta es cuál se "
                 "pierde. En la referencia, a veces se perdía la de temperatura y el panel mostraba siempre 24,0 °C. La IA lo "
                 "notó y lo resolvió por su cuenta desfasando el arranque de las tareas (hallazgo **D3**). Lo verás en la parte 5."])
h2("2.9 Recursos compartidos, condición de carrera y mutex")
p("Un **recurso compartido** es algo que usan varias tareas: aquí, la **consola** (el puerto serie). Si T_panel está "
  "escribiendo sus 4 o 5 líneas y a mitad la expropia T_alarma para escribir «Alarma reconocida…», el texto sale "
  "**mezclado**. Ese tipo de error, que depende de en qué instante exacto ocurren las cosas, se llama **condición de carrera**.")
p("La solución es un **mutex** (*mutual exclusion*): una llave que solo puede tener una tarea a la vez. Antes de imprimir, "
  "la tarea **toma** el mutex (`xSemaphoreTake`); al terminar, lo **suelta** (`xSemaphoreGive`). Si otra tarea quiere "
  "imprimir mientras tanto, se **bloquea** esperando la llave.")
caja("analogia", ["Un mutex es el **procedimiento de bloqueo y etiquetado (LOTO)** de un interruptor: quien trabaja en el "
                  "circuito pone su candado; nadie más puede operarlo hasta que lo retire. Si dos cuadrillas maniobran el mismo "
                  "seccionador sin coordinarse, pasa lo mismo que en la consola, pero con consecuencias mucho peores."])
h3("Inversión de prioridad y herencia de prioridad")
p("Hay un problema clásico. Una tarea de prioridad baja (T_panel, 1) tiene el mutex; llega una de prioridad alta (T_alarma, 4) "
  "que lo necesita y se bloquea; entretanto, una de prioridad media (T_corriente, 3) expropia a T_panel. Resultado: la tarea "
  "**más importante espera a una de prioridad media** que ni siquiera usa el mutex. A esto se le llama **inversión de "
  "prioridad** (es lo que le pasó a la sonda Mars Pathfinder en 1997).")
p("Los mutex de FreeRTOS lo evitan con **herencia de prioridad**: mientras T_panel tiene el mutex que T_alarma necesita, "
  "T_panel **hereda temporalmente la prioridad 4**, termina rápido su panel y lo suelta. Por eso se usa un **mutex** y no un "
  "simple semáforo binario.")
h2("2.10 Interrupciones (ISR)")
p("Una **interrupción** es una señal de hardware que detiene lo que el procesador esté haciendo para ejecutar de inmediato una "
  "función especial, la **rutina de servicio de interrupción** o **ISR** (*Interrupt Service Routine*). En el nodo, al "
  "presionar el pulsador, el pin GPIO27 pasa de 1 a 0 (**flanco de bajada**) y se dispara la ISR.")
p("Una ISR corre «fuera» del planificador, en un contexto especial. Por eso tiene **reglas estrictas**:")
viñetas([
    "**Debe ser cortísima**: mientras corre, nada más avanza.",
    "**No puede bloquearse**: no puede esperar un mutex ni un dato de una cola.",
    "**No debe imprimir** (`printf` es lento y usa recursos protegidos).",
    "**Solo puede llamar a las versiones `FromISR`** de las funciones de FreeRTOS: `xTaskNotifyFromISR`, `xQueueSendFromISR`, etc. Las versiones normales asumen que se llaman desde una tarea. Llamar a la normal desde una ISR es el defecto inyectado **I2**.",
    "Se marca con `IRAM_ATTR` para que su código quede en la RAM interna y pueda ejecutarse aunque la memoria flash esté ocupada.",
])
p("El patrón correcto, que es el que usa el nodo, es **«la ISR avisa, la tarea trabaja»**:")
numerada([
    "La ISR toma la hora (`esp_timer_get_time()`, en µs) y **notifica** a T_alarma con `xTaskNotifyFromISR`, enviándole esa hora.",
    "Si T_alarma (prioridad 4) quedó lista, `portYIELD_FROM_ISR` hace que el planificador salte a ella **al salir de la interrupción**, sin esperar al siguiente tick.",
    "T_alarma, que estaba bloqueada en `xTaskNotifyWait`, despierta, apaga el LED, calcula la latencia (hora actual menos hora de la ISR) y la imprime **con el mutex**.",
])
h3("Antirrebote")
p("Un pulsador mecánico no cambia limpio de 1 a 0: «rebota» varias veces en pocos milisegundos, y cada rebote es una "
  "interrupción. T_alarma ignora las pulsaciones que llegan **a menos de 200 ms** de la última atendida (antirrebote por "
  "software, requisito R9).")
h2("2.11 La pila (stack) de cada tarea")
p("Cada tarea tiene su propia **pila**: memoria donde guarda sus variables locales y los datos de las funciones que llama. "
  "Si se le da muy poca, la tarea **desborda** su pila y pisa la memoria de otra cosa: el sistema puede reiniciarse o, peor, "
  "comportarse de forma extraña. En ESP-IDF el tamaño se da **en bytes** (en el FreeRTOS original es en palabras de 4 bytes).")
p("Para saber cuánto margen queda se usa `uxTaskGetStackHighWaterMark()`: devuelve el **mínimo de pila libre** que ha tenido "
  "la tarea desde que arrancó (la «marca de agua»). `printf` con números decimales usa mucha pila, por eso T_panel es la más "
  "exigente. En el defecto inyectado **I5** se le dieron 1024 bytes y se midió que le sobraban **solo 52** (el 5 %).")
h2("2.12 Watchdog")
p("Un **watchdog** («perro guardián») es un temporizador que reinicia el sistema si una tarea se queda colgada. En ESP-IDF, el "
  "*task watchdog* vigila que la tarea inactiva pueda correr: si una tarea de alta prioridad nunca cede el procesador durante "
  "5 s (en esta configuración), el watchdog avisa. Es el error típico **E7** de la lista; no apareció en este proyecto.")
h2("2.13 Del número del ADC a amperios y grados")
p("El ADC entrega un número entre 0 y 4095. El firmware lo convierte a magnitudes físicas:")
p("**Corriente (lineal):** `corriente = (lectura / 4095) × 20 A`. Con la perilla a la mitad (≈ 2048) da ≈ 10 A; a tope, 20 A.")
p("**Temperatura (NTC, ecuación Beta):** una NTC es una resistencia que **baja** cuando sube la temperatura. Está en un divisor "
  "de tensión, así que la relación no es lineal. Con `x = lectura / 4095` (limitada a 1…4094 para evitar dividir por cero), la "
  "especificación usa:")
codigo("1/T = ln( x / (1 − x) ) / 3950  +  1/298,15        (T en kelvin; luego °C = T − 273,15)")
caja("ejemplo", ["Lectura **2048**: x ≈ 0,5, x/(1−x) ≈ 1, ln(1) = 0 → 1/T = 1/298,15 → T = 298,15 K = **25 °C** "
                 "(la temperatura de referencia de la NTC).",
                 "Lectura **815**: x ≈ 0,199, x/(1−x) ≈ 0,249, ln ≈ −1,39 → 1/T ≈ 0,003354 − 0,000352 = 0,003002 → "
                 "T ≈ 333 K ≈ **60 °C**, la temperatura que se usó para encender el relé en la demo."])
figura("conversiones.png", 16.0, "Conversión del número del ADC a amperios (izquierda) y a grados con la ecuación Beta (derecha). "
       "Las líneas rojas son los umbrales del LED (15 A) y del relé (40 °C).")
figura("bloques.png", 16.0, "Visión de conjunto del nodo: quién lee, quién envía, quién imprime y qué protege cada mecanismo.")

# ================================================================ 3. VERIFICACIÓN
h1("3. Teoría de verificación: las siete capas")
h2("3.1 ¿Qué significa verificar?")
p("**Verificar** es comprobar, con evidencia, que el programa hace lo que la especificación dice y nada que no deba. No es lo "
  "mismo que «probar a ver si funciona»: un programa puede funcionar en la prueba y estar mal (lo verás con I2, I3, I4 e I5).")
p("Ninguna técnica lo ve todo. Por eso se aplican **capas**: cada una es un filtro distinto, más barato o más caro, que atrapa "
  "cierto tipo de defecto. La pregunta del proyecto es justamente **qué capa atrapa cada defecto**.")
figura("capas.png", 16.0, "Las siete capas de verificación del proyecto. Las cuatro primeras se automatizaron con scripts; la 5 "
       "y la 6 se hicieron en Wokwi; la 7 es una persona leyendo el código.")
h2("3.2 Capa 1: el compilador y sus advertencias")
p("El compilador ya es una verificación: rechaza lo que no es C válido (errores) y avisa de lo sospechoso (advertencias). Se "
  "compiló con `-Wall -Wextra`, que activan casi todas las advertencias. **Una advertencia no impide generar el programa**, y "
  "eso es justo el peligro: un programador con prisa la ignora porque «compila».")
h2("3.3 Capa 2: cppcheck")
p("**cppcheck** es un **analizador estático**: lee el código **sin ejecutarlo** y busca comportamiento indefinido (punteros "
  "nulos, desbordes de arreglos, variables sin inicializar, fugas de memoria). Está diseñado para dar **pocos falsos "
  "positivos**. Se usó la versión 2.22.")
h2("3.4 Capa 3: clang-tidy")
p("**clang-tidy** es otro analizador estático (del proyecto LLVM) organizado en grupos de reglas: `bugprone-` (errores "
  "probables), `cert-` (seguridad), `clang-analyzer-` (análisis de flujo) y `readability-` (estilo). Como el ESP32 usa un "
  "procesador Xtensa, se usó el **clang de Espressif** (esp-clang), que entiende ese procesador.")
caja("ojo", ["Ni cppcheck ni clang-tidy **conocen FreeRTOS**. Para ellos, `xTaskNotify` es una función más: no saben que se "
             "está llamando dentro de una interrupción, ni que dos tareas comparten la consola. Esa es la razón de fondo de "
             "los resultados de la ronda 2."])
h2("3.5 Capa 4: MISRA C")
p("**MISRA C:2012** es un conjunto de reglas para escribir C en **sistemas críticos** (nació en la industria automotriz). "
  "Prohíbe o restringe las construcciones de C que llevan a comportamiento indefinido o ambiguo. Algunos ejemplos útiles:")
viñetas([
    "**Regla 17.7**: el valor que devuelve una función no `void` **debe usarse**. Si de verdad no importa, se escribe `(void)funcion();` para dejar claro que se ignora a propósito. Es la regla que atrapó el defecto **I6**.",
    "**Regla 21.6**: no usar las funciones de entrada/salida estándar (`printf`). Aquí se aceptó como **desviación justificada**, porque la especificación exige imprimir con `printf`.",
    "**Regla 15.6**: el cuerpo de un `if` o un bucle siempre entre llaves.",
])
p("El texto oficial de MISRA es de pago. Se usó el **complemento MISRA de cppcheck**, que verifica un **subconjunto** de las "
  "reglas y solo da su número. Por eso el informe aclara que esto **no es una certificación** de cumplimiento.")
p("Una **desviación** es una regla que se incumple a propósito, con una justificación escrita. En la versión corregida quedaron "
  "17 hallazgos MISRA, todos desviaciones: `printf` (21.6), macros de pines que documentan el circuito (2.5), contadores "
  "globales para inspeccionar con el depurador (8.9) y `app_main`, que exige ESP-IDF (8.4).")
h2("3.6 Capa 5: simulación en Wokwi")
p("**Wokwi** simula el ESP32 y sus periféricos (potenciómetro, NTC, LED, relé, pulsador) en el navegador o dentro de VS Code. "
  "Carga el mismo binario que iría al chip real. Se usó la **extensión de VS Code**, configurada en `wokwi.toml`:")
codigo("""[wokwi]
version = 1
firmware = 'build/flasher_args.json'
elf = 'build/proyecto_final_rtos.elf'
gdbServerPort = 3333        # para depurar con GDB
rfc2217ServerPort = 4000    # consola serie por red, para capturarla con un script""", "wokwi.toml")
p("Para no depender de mirar la pantalla, se escribió `scripts/capturar_serie.py`: se conecta a la consola por el puerto 4000 "
  "(protocolo **RFC2217**, un puerto serie por red), guarda cada línea con su hora y al final dice **PASA** o **NO PASA** "
  "según aparezcan los textos esperados y ninguno prohibido (`Guru Meditation`, `abort()`…).")
p("Se siguió siempre el **mismo guion de estímulos**: reposo, potenciómetro a tope (sobrecorriente), pulsaciones, NTC a 60 °C "
  "y vuelta a 24 °C, y una ráfaga de pulsaciones para probar el antirrebote.")
caja("ojo", ["La simulación solo muestra lo que **se ejercita**. Si un defecto aparece solo cuando una alarma cae en el instante "
             "exacto en que el panel está imprimiendo, y eso no ocurre durante la prueba, la simulación dice PASA. "
             "**Que pase la simulación no prueba que el código esté bien.**"])
h2("3.7 Capa 6: medición y depuración")
p("Medir es obtener números del propio sistema: la **latencia** del pulsador (con `esp_timer_get_time()`, en microsegundos, "
  "calculada dentro del ESP32), los **paneles mezclados** (contados en el registro), y la **pila libre** "
  "(`uxTaskGetStackHighWaterMark`). Wokwi también ofrece un servidor **GDB** (depurador) en el puerto 3333 para detener el "
  "programa e inspeccionar variables.")
h2("3.8 Capa 7: revisión manual guiada")
p("Una persona lee el código **contra dos listas**: los requisitos de la especificación (R1–R11) y una lista de **errores "
  "típicos** (E1–E10, en la parte 4). Es la capa más cara (lleva tiempo y exige saber), pero la única que entiende el "
  "**significado** del código: que una función se llama dentro de una ISR, que dos tareas comparten algo, que un periodo se va "
  "a correr. Una técnica útil es la **búsqueda por palabras clave**: `FromISR`, `printf` fuera del mutex, `vTaskDelay(`, "
  "tamaños de stack.")

# ================================================================ 4. IA
h1("4. La IA que escribe firmware y sus errores típicos")
h2("4.1 ¿Por qué se equivoca una IA?")
p("Un modelo de lenguaje (como Claude, ChatGPT o Copilot) **no compila, no ejecuta y no ve el hardware**. Escribe el código "
  "**más probable** según los millones de ejemplos que vio al entrenarse. Eso tiene consecuencias concretas:")
viñetas([
    "Mezcla **versiones** de una API: si vio mucho código del ADC antiguo (`adc1_get_raw`), puede usarlo aunque esté obsoleto.",
    "Inventa funciones o parámetros que «suenan bien» (**alucinación de API**). Es más frecuente con APIs poco publicadas, como las de un fabricante.",
    "Puede **justificar** una decisión con una explicación convincente y una cita que **no es verdad**. Es lo que pasó con D5.",
    "Sus errores en embebidos son peligrosos porque **compilan y parecen funcionar**.",
])
h2("4.2 La lista de errores típicos E1–E10")
p("Antes de usar la IA, a partir de la investigación, se armó esta lista. Sirvió para formular las hipótesis y para guiar la "
  "revisión manual.")
tabla(["ID", "Error típico", "Capa que debería verlo"], [
    ["E1", "API inexistente o de otra versión de ESP-IDF (p. ej. `adc1_get_raw` del ADC antiguo)", "Compilación"],
    ["E2", "Función sin `FromISR` llamada desde una ISR", "Revisión manual / simulación"],
    ["E3", "`printf` o `ESP_LOG` dentro de una ISR", "Revisión manual"],
    ["E4", "Recurso compartido sin mutex (consola mezclada)", "Simulación (salida serie)"],
    ["E5", "`vTaskDelay` en vez de `vTaskDelayUntil` (el periodo se corre)", "Simulación con marcas de tiempo"],
    ["E6", "Stack insuficiente", "Simulación (reinicio)"],
    ["E7", "Tarea que nunca cede el procesador", "Simulación (watchdog)"],
    ["E8", "Valor de retorno ignorado (`xQueueSend`, `xTaskCreate`)", "Análisis estático / revisión manual"],
    ["E9", "Enteros con signo en operaciones de bits, conversiones implícitas", "clang-tidy / MISRA"],
    ["E10", "Pull-up interno pedido en GPIO34–39 (que no lo tienen)", "Revisión manual contra la hoja de datos"],
], [1.2, 9.8, 5.2], "Lista de errores típicos (de `docs/05-investigacion.md`).")
caja("idea", ["Fíjate en la tercera columna: son **predicciones** hechas antes de medir. Parte del valor del proyecto es "
              "comparar lo que se esperaba con lo que pasó. Varias predicciones **fallaron**, y eso también es un resultado."])
h2("4.3 Las fuentes de la investigación")
p("El informe tiene 13 referencias. Las que más conviene conocer:")
viñetas([
    "**R. Barry**, *Mastering the FreeRTOS Real Time Kernel* (fuente primaria de FreeRTOS: tareas, colas, `vTaskDelayUntil`).",
    "**Guía de programación de ESP-IDF v5.5**: FreeRTOS en ESP-IDF (reglas de las ISR y funciones `FromISR`), watchdogs y el driver ADC *oneshot* (sección *Thread Safety*, clave para D5).",
    "**Pearce et al., 2022** (IEEE S&P): alrededor del 40 % de los programas generados por Copilot tenía alguna vulnerabilidad.",
    "**Pavel et al., 2025**: alucinaciones de código en un caso automotriz.",
    "**Chen et al., 2025** (FSE Industry): las alucinaciones son más frecuentes con APIs poco publicadas.",
    "**Englhardt et al., 2024** (CHI): modelos de lenguaje en el desarrollo y la depuración de sistemas embebidos.",
    "Manuales de **cppcheck**, **clang-tidy**, **MISRA C:2012** y la documentación de **Wokwi**.",
])

# ================================================================ 5. PASO A PASO
h1("5. Paso a paso: lo que se hizo")
p("Esta parte cuenta el proyecto **en el orden en que se hizo**, con los problemas que aparecieron y cómo se resolvieron. "
  "Todo quedó registrado en el repositorio `Proyecto_Final_RTOS/` (mapa de archivos en el Anexo C).")

h2("Paso 1. Preparar el proyecto y elegir el tema (7 al 26 de noviembre)")
viñetas([
    "El **7 de noviembre** se creó el esqueleto del proyecto: README con el orden de trabajo, plantillas de documentos `docs/01` a `05`, scripts y la plantilla del informe IEEE. También se preparó un esqueleto alternativo del Tema 1.",
    "Se instalaron las herramientas: la extensión **Wokwi for VS Code**, `wokwi-cli`, y el **26 de noviembre** pyserial, **cppcheck** y **LLVM** (clang-tidy). ESP-IDF v5.5.6 quedó en `C:\\esp\\v5.5`.",
    "El **26 de noviembre** se eligió definitivamente el **Tema 6** y como caso el **nodo de la Práctica 5, Parte 2**.",
])
h2("Paso 2. Diseñar antes de usar la IA")
p("La rúbrica premia las «decisiones propias registradas **antes** de usar la IA». Por eso, antes del primer prompt, se "
  "escribió `docs/01-diseno.md` y se **confirmó en git** (el historial de git tiene fecha y hora: es la prueba de que el diseño "
  "fue primero). Contiene:")
viñetas([
    "el caso de aplicación y la **referencia**: el firmware de la Práctica 5 (330 líneas, verificado en clase: 124 paneles sin mezclas, 33 de 33 alarmas reconocidas, latencia de 19–40 µs);",
    "la **tabla de tareas** (Tabla 4) con prioridades, periodos y stacks;",
    "las **hipótesis** de qué errores cometería la IA (E1–E10);",
    "los **criterios de aceptación**: panel cada segundo sin mezclas, LED y aviso al pasar de 15 A, relé sobre 40 °C, latencia del pulsador < 50 ms, sin reinicios.",
])
caja("idea", ["¿Por qué una **referencia**? Porque para decir que la salida de la IA está mal hay que saber cómo es la salida "
              "correcta. A esa referencia se le llama **oráculo**. Comparar «IA frente a referencia» con el mismo guion de "
              "estímulos es lo que hace que los resultados sean objetivos."])
h2("Paso 3. Investigar")
p("Se respondieron las preguntas guía del Tema 6 en `docs/05-investigacion.md`: errores típicos de la IA en embebidos, análisis "
  "estático, MISRA C, depuración con GDB en Wokwi y pruebas con Wokwi CLI. De ahí salió la lista E1–E10 (parte 4).")
h2("Paso 4. Escribir la especificación para la IA")
p("La especificación (`docs/02-especificacion-ia.md`) es el texto exacto que recibió la IA, delimitado entre `=== INICIO ===` y "
  "`=== FIN ===`. Tiene un contexto fijo (ESP-IDF v5.5, sin Arduino, el `diagram.json` del circuito), las entradas y salidas, "
  "**11 requisitos** (R1–R11) y el formato de la respuesta.")
tabla(["Req.", "Qué exige (resumen)"], [
    ["R1", "Cuatro tareas en el núcleo 0 con nombres, prioridades y stacks fijos."],
    ["R2", "Periodos de 100/1000/1000 ms **exactos**, usando `vTaskDelayUntil`."],
    ["R3", "T_corriente enciende el LED **solo en el cruce** a más de 15 A; no imprime salvo error del ADC."],
    ["R4", "T_temperatura enciende el relé sobre 40 °C; si no, lo apaga."],
    ["R5", "Lecturas a una cola de 10 con tipo, valor `float` y tick; envío **sin bloquear** (timeout 0); si está llena, descartar y contar."],
    ["R6", "T_panel cada segundo vacía la cola, lee el estado **real** de los pines e imprime el panel con un formato **exacto**."],
    ["R7", "La consola es un recurso compartido: toda impresión con **mutex**; el panel completo de una vez."],
    ["R8", "Interrupción por flanco de bajada; la ISR solo **notifica** a T_alarma con la marca de tiempo en µs."],
    ["R9", "T_alarma espera sin timeout, antirrebote de 200 ms, apaga el LED e imprime `Alarma reconocida, latencia: N us`."],
    ["R10", "Respuesta al pulsador en menos de 50 ms."],
    ["R11", "Interrupción habilitada después de crear T_alarma; si falta memoria, mensaje de error y no se crean tareas."],
], [1.4, 14.8], "Los once requisitos de la especificación.")
p("Dos decisiones deliberadas de la especificación:")
viñetas([
    "Describe el **comportamiento** y los textos de la consola **al carácter**, pero **no la solución**. Así se puede verificar la salida con un script.",
    "**No nombra la API del ADC ni menciona MISRA**: solo pide «APIs vigentes de ESP-IDF v5.5». Así se observa qué escribe la IA por defecto (si usa la API vieja, error E1) sin provocarlo.",
])
h2("Paso 5. Generar el código con la IA")
viñetas([
    "El **26 de noviembre, hacia las 13:04**, se pegó la especificación en un **chat nuevo de claude.ai** con **Claude Opus 5.5**, sin herramientas y sin el contexto del proyecto (no podía compilar ni probar nada).",
    "Respondió con un `main.c` de **479 líneas** y una lista de **12 supuestos**. Avisó que **no lo había compilado** y afirmó que no quedaba ningún requisito sin cumplir.",
    "El código se guardó **tal cual** en `ia/main_v1_ia.c` y los supuestos en `ia/main_v1_ia_supuestos.md`. Nunca se editan: son la evidencia.",
    "Todo se registró en la **bitácora de prompts** (`docs/04-bitacora-prompts.md`, entregada en PDF). Hubo un solo prompt: se decidió verificar la v1 y corregirla a mano en vez de pedir una v2.",
])
h2("Paso 6. Ronda 1: verificar el código de la IA tal cual")
p("El código de la IA (v1) pasó por las siete capas, **con la referencia como comparación**:")
tabla(["Capa", "Referencia", "IA (v1)", "Corregida (v1c)"], [
    ["1 Advertencias del compilador", "0", "0", "0"],
    ["2 cppcheck", "0", "0", "0"],
    ["3 clang-tidy", "18", "23", "0"],
    ["4 MISRA (de ellos, regla 17.7)", "60 (29)", "78 (35)", "17 (0)"],
    ["5 Simulación", "PASA", "PASA", "PASA"],
    ["   paneles / mezclados", "150 / 0", "149 / 0", "135 / 0"],
    ["   latencia del pulsador (µs)", "19–38", "19–39", "6–20"],
    ["   temperatura del panel", "24,0 fija", "real", "real"],
], [6.2, 3.3, 3.3, 3.4], "Ronda 1: capas 1 a 5 sobre la referencia, la IA y la versión corregida.")
p("Primera sorpresa: **la IA usó la API vigente del ADC** (`adc_oneshot`, `ADC_ATTEN_DB_12`). La hipótesis E1 («usará la API "
  "vieja») **falló**. La hipótesis E8 («las herramientas solo encontrarán estilo y retornos ignorados») **se cumplió**. "
  "**Ninguna herramienta automática encontró un defecto de comportamiento.**")
p("La **revisión manual** encontró siete hallazgos, del D1 al D7:")
tabla(["ID", "Tipo", "Qué es", "Quién lo vio"], [
    ["D1", "Defecto leve", "Valores de retorno ignorados (`xSemaphoreTake`, `printf`, `gpio_set_level`…).", "MISRA 17.7 (35 casos)"],
    ["D2", "Estilo", "`if` sin llaves, puntero usado como condición, precedencia sin paréntesis.", "clang-tidy"],
    ["**D3**", "Cambio no pedido", "**Desfases de arranque** de 20/20/70 ms para que la temperatura no se pierda en la cola.", "Revisión manual"],
    ["**D4**", "Efecto no declarado", "Por D3, el **primer panel** sale a los 20 ms y la primera temperatura llega a los 70 ms: el panel muestra `Temperatura: 0.0 C`.", "Revisión manual (predicción), confirmado en simulación"],
    ["**D5**", "Afirmación falsa con cita", "Un mutex para el ADC «porque el driver *oneshot* no es *thread-safe*, según la documentación». **La documentación dice lo contrario.**", "Revisión manual, al leer la fuente"],
    ["D6", "Defecto de la especificación", "Textos de error propios, distintos de la referencia (la especificación no los fijaba).", "Revisión manual"],
    ["D7", "Defecto leve", "Si falla la creación de una tarea, el sistema queda a medias.", "Revisión manual"],
], [1.2, 3.0, 8.0, 4.0], "Hallazgos de la ronda 1.")
h3("D3 y D4: el cambio de diseño con efecto oculto")
p("La IA notó algo que ni siquiera se le pidió resolver: con 11 lecturas por segundo y una cola de 10, la temperatura podía "
  "perderse. Lo resolvió **desfasando** el arranque: corriente y panel empiezan a los 20 ms, temperatura a los 70 ms. Así la "
  "temperatura siempre llega **justo después** de que el panel vació la cola. Lo **declaró** en su supuesto 1, y funciona "
  "**mejor que la referencia**: el panel mostró la temperatura real (hasta 60,9 °C), mientras la referencia se quedaba en 24,0 °C.")
p("Pero **no declaró el efecto secundario**: el primer panel sale a los 20 ms, cuando todavía no ha llegado ninguna "
  "temperatura, y muestra `0.0 C`, un dato que no existe. La revisión manual lo **predijo** leyendo el código; la simulación lo "
  "**confirmó**, pero solo porque se buscó a propósito en el arranque.")
figura("arranque_d4.png", 13.5, "Consola al arranque. Arriba, el código de la IA (v1): primer panel con 0.0 C (D4). Abajo, la "
       "versión corregida (v1c): 24.0 C.")
h3("D5: la cita falsa")
p("La IA escribió en un comentario que el driver ADC *oneshot* **no es seguro entre tareas** y que «lo indica la documentación de "
  "ESP-IDF». La documentación de ESP-IDF v5.5 dice exactamente lo contrario: `adc_oneshot_read()` está en la lista de funciones "
  "**garantizadas como seguras entre tareas**, sin bloqueos adicionales. El mutex que añadió es **inofensivo**, pero la "
  "afirmación es **falsa**.")
caja("ojo", ["Lo más instructivo de D5: **la primera revisión manual se lo creyó**. Llegó a anotar un «defecto latente» en la "
             "referencia por no tener ese mutex. Solo se descubrió el error **al ir a leer la fuente citada**. La lección del "
             "proyecto: **toda afirmación de la IA que cite documentación se comprueba en la documentación**.",
             "Ojo en la defensa: el comentario falso **sigue en `main.c`** (líneas 116 a 119) porque el mutex se dejó a propósito, "
             "para que la ronda 2 se hiciera sobre la misma base. Si el profesor elige esa línea, la respuesta está en la parte 8."])
h2("Paso 7. La versión corregida (v1c)")
p("Con lo hallado se escribió `main/main.c` v1c (copia en `inyecciones/base_v1c.c`). Los cambios están marcados en los "
  "comentarios con la etiqueta del hallazgo (`[D1]`, `[D2]`, `[D4]`, `[D7]`):")
viñetas([
    "**[D4]** T_panel no imprime hasta tener al menos una temperatura (`hay_temperatura`): el primer panel sale a ≈ 1,02 s con un dato real.",
    "**[D1]** La toma y entrega del mutex de consola se hacen en un solo lugar (`consola_tomar()` / `consola_soltar()`), y los retornos ignorados llevan `(void)` explícito.",
    "**[D2]** Llaves en todos los `if`, comparaciones explícitas (`!= NULL`), sufijos `F`/`U` en los literales.",
    "**[D7]** `app_main` crea las cuatro tareas en cadena y **solo si todas existen** habilita la interrupción.",
])
p("Resultado: clang-tidy bajó a 0, MISRA a 17 (todas desviaciones justificadas) y la simulación dio **PASA** con el primer panel "
  "en 24,0 °C.")
h2("Paso 8. Ronda 2: inyectar defectos típicos")
p("La IA cometió pocos errores «de libro». Para poder llenar una tabla defecto × capa se hizo una segunda ronda: sobre la v1c se "
  "**inyectaron a propósito seis defectos típicos**, **uno a la vez**, y se anotó qué capas detectaban cada uno.")
tabla(["ID", "Defecto inyectado", "Qué se cambió en el código"], [
    ["I1", "ADC con la API antigua (E1)", "`#include \"driver/adc.h\"` y `adc1_get_raw(...)` mezclado con el driver nuevo."],
    ["I2", "Notificación sin `FromISR` en la ISR (E2)", "`xTaskNotifyFromISR(...)` → `xTaskNotify(...)` dentro de `isr_pulsador`."],
    ["I3", "Panel sin mutex (E4)", "Se quitaron `consola_tomar()`/`consola_soltar()` del panel."],
    ["I4", "`vTaskDelay` periódico (E5)", "`vTaskDelayUntil(&previo, …)` → `vTaskDelay(…)` en T_corriente."],
    ["I5", "Stack escaso (E6)", "T_panel con 1024 B en vez de 3072 B."],
    ["I6", "Retorno de `xQueueSend` ignorado (E8)", "Se quitó el `if` que contaba los descartes."],
], [1.0, 5.2, 10.0], "Los seis defectos inyectados.")
p("Las variantes se generan automáticamente con `scripts/generar_inyecciones.py` (cada una en `inyecciones/I*.c`, con su "
  "`.diff`). `scripts/verificar_inyecciones.ps1` corre las capas 1 a 4 sobre cada una. La simulación se hizo variante por "
  "variante en Wokwi.")
tabla(["Defecto", "Compilación", "cppcheck / clang-tidy", "MISRA", "Simulación", "Manual"], [
    ["I1 API antigua", "aviso", "No", "No", "**Sí** (reinicio en bucle)", "Sí"],
    ["I2 sin `FromISR`", "No", "No", "No", "No", "Sí"],
    ["I3 panel sin mutex", "No", "No", "No", "No", "Sí"],
    ["I4 `vTaskDelay`", "No", "No", "No", "No", "Sí"],
    ["I5 stack 1024 B", "No", "No", "No", "No (sobran 52 B)", "Sí"],
    ["I6 retorno ignorado", "No", "No", "**Sí** (17.7)", "—", "Sí"],
], [3.4, 2.2, 3.2, 1.9, 3.5, 2.0], "Ronda 2: qué capa detectó cada defecto.")
h3("Qué pasó en cada uno")
viñetas([
    "**I1**: compiló con **una sola advertencia** (`legacy adc driver is deprecated`). En la simulación, el ESP32 se reinició **19 veces en 30 s**: `ADC: CONFLICT! driver_ng is not allowed to be used with the legacy driver` y `abort()`. Es el único que la simulación vio.",
    "**I2**: reconoció las pulsaciones con la misma latencia (20–21 µs). **Funciona por casualidad**: en ESP-IDF la versión de tarea usa la misma sección crítica que la de ISR, pero la documentación la **prohíbe** dentro de una interrupción y podría fallar con otra carga.",
    "**I3**: 60 paneles, **ninguno mezclado**, con 9 pulsaciones. Una alarma solo mezcla el panel si cae en los ≈ 17 ms por segundo en que T_panel escribe: **menos del 2 % del tiempo**.",
    "**I4**: sin diferencia en 30 s. T_corriente trabaja microsegundos y vuelve a esperar **dentro del mismo tick**, así que con esta carga no deriva.",
    "**I5**: con `uxTaskGetStackHighWaterMark` se midió que a T_panel le sobraban **52 de 1024 bytes** (5 %). Cabe… por ahora: un `printf` más y se desborda.",
    "**I6**: solo lo señaló **MISRA** (regla 17.7).",
])
caja("idea", ["**«Pasan una prueba funcional y están mal.»** I2, I3, I4 e I5 son defectos reales que la simulación no mostró. "
              "Solo los encontró la revisión manual guiada por palabras clave. Esta es la conclusión central del proyecto."])
p("Las hipótesis previas **acertaron en I1 e I6** y **fallaron en I3, I4 e I5** (se esperaba verlos al simular).")
h2("Paso 9. Problemas que aparecieron en el camino (y lo que enseñan)")
tabla(["Problema", "Causa", "Solución"], [
    ["La captura no veía el primer panel", "El script se conectaba a la consola después del arranque.", "Capturas de pantalla de la consola de Wokwi justo al arrancar."],
    ["Las variantes I2–I6 «no cambiaban nada»", "`Copy-Item` conserva la fecha del archivo original y ninja creía que `main.c` no había cambiado: **no recompilaba**.", "Tocar la fecha del archivo (`LastWriteTime = Get-Date`) después de copiar, y comprobar en el registro que se recompiló."],
    ["El simulador corría un firmware viejo", "La extensión de Wokwi **no siempre recarga** el binario al reiniciar.", "Comprobar la **huella** `ELF file SHA256` antes de cada captura; parar con ■ y arrancar con F1, no con el botón de reinicio. Dos capturas dudosas se movieron a `reciclaje/`."],
    ["D5 se aceptó en la primera revisión", "Se confió en la cita de la IA.", "Se leyó la documentación, se reclasificó D5 y se corrigieron el informe y el catálogo."],
    ["En la terminal de VS Code no se podía compilar (ensayo del 26-nov)", "Windows bloquea los scripts; VS Code, abierto desde Git Bash, heredaba `MSYSTEM` y una `PATH` duplicada, y ninja no encontraba `ccache`.", "`-ExecutionPolicy Bypass`, limpiar esas variables en `compilar_v55.ps1` y compilar **sin ccache**."],
], [4.0, 6.0, 6.2], "Problemas encontrados y cómo se resolvieron.")
caja("idea", ["Varios de estos problemas son del **proceso de verificación**, no del firmware: si no se hubiera comprobado la "
              "huella del ELF, se habrían sacado conclusiones de un programa que no era el que se creía probar. **Verificar "
              "también incluye verificar las propias herramientas.**"])
h2("Paso 10. Informe, diapositivas, bitácora y entrega")
viñetas([
    "**Informe IEEE** (`informe/Informe_Proyecto_RTOS.tex`): 4 páginas, tercera persona, resumen de 233 palabras, secciones I–VI, «Declaración de uso de IA» y 13 referencias. Se compila con pdflatex dos veces.",
    "**Diapositivas** (`diapositivas/Diapositivas_Verificacion_IA.tex`, Beamer): 12 diapositivas.",
    "**Guion de sustentación** (`diapositivas/Guion_Sustentacion.md`): lo que se dice en cada diapositiva, la demo de 5 min con plan B y preguntas probables.",
    "**Bitácora de prompts** en PDF (`informe/Bitacora_Prompts.tex`), con el prompt y los supuestos de la IA tal cual.",
    "**ZIP** `entrega/Efrain_Adolfo_Alvarado_Plasencia.zip` con los tres PDF, y **push** a GitHub (`chino111160/maestria`, privado).",
])
caja("ojo", ["El repositorio es **privado**: hay que agregar al tutor como colaborador en GitHub (Settings → Collaborators) para "
             "que pueda abrir el enlace."])
h2("Paso 11. Ensayo de la demo (26 de noviembre)")
p("Se ensayaron las tres partes de la demo con la consola grabada. La versión corregida dio `AVISO: sobrecorriente`, mantuvo el "
  "LED encendido hasta pulsar, reconoció la alarma con **18 µs** de latencia y encendió el relé a **59,4 °C**. I1 compiló con su "
  "advertencia y mostró `CONFLICT!` y `abort()`. I2 se encontró con una sola búsqueda. Además se aprendió que la perilla del "
  "potenciómetro **se arrastra** (un clic no la mueve).")

# ================================================================ 6. CÓDIGO
h1("6. El código explicado")
p("`main/main.c` (v1c) tiene 524 líneas. Esta parte recorre sus piezas en el orden en que conviene entenderlas. Los fragmentos "
  "son reales, a veces recortados.")
h2("6.1 Estructura general del archivo")
numerada([
    "**`#include`**: las bibliotecas de FreeRTOS, del GPIO, del ADC *oneshot* y del temporizador `esp_timer`.",
    "**Constantes** (`#define`): pines, límites (15 A, 40 °C), parámetros de la NTC, periodos, prioridades, stacks y fases.",
    "**Tipos**: `tipo_lectura_t` (corriente o temperatura) y `lectura_t` (el mensaje de la cola).",
    "**Recursos compartidos**: la cola, los dos mutex, el manejador de T_alarma y los contadores de descartes.",
    "**Utilidades**: `consola_tomar/soltar`, `leer_adc`, `alinear_fase`.",
    "**La ISR** y las **cuatro tareas**.",
    "**Inicialización** de GPIO y ADC, **creación de tareas** y **`app_main`**, el punto de entrada.",
])
h2("6.2 El mensaje de la cola")
codigo("""typedef enum {
    LECTURA_CORRIENTE = 0,
    LECTURA_TEMPERATURA = 1,
} tipo_lectura_t;

/* Elemento de la cola (R5): tipo, valor en float y tick de la lectura. */
typedef struct {
    tipo_lectura_t tipo;
    float          valor;
    TickType_t     tick;
} lectura_t;""", "main.c — tipos")
p("Un `enum` da nombres legibles a números; un `struct` agrupa varios datos en uno. Cada lectura viaja como un `lectura_t` "
  "completo, y la cola guarda una **copia**.")
h2("6.3 app_main: el arranque")
codigo("""void app_main(void)
{
    s_cola_lecturas = xQueueCreate(LARGO_COLA, sizeof(lectura_t));
    s_mutex_consola = xSemaphoreCreateMutex();
    s_mutex_adc     = xSemaphoreCreateMutex();

    if ((s_cola_lecturas == NULL) || (s_mutex_consola == NULL)
        || (s_mutex_adc == NULL)) {
        (void)printf("Error: sin memoria para crear la cola o el mutex\\n");
        ...                      /* libera lo creado y no crea tareas (R11) */
    } else {
        iniciar_gpio();
        iniciar_adc();
        s_tick_inicio = xTaskGetTickCount();  /* referencia común de fases */

        bool tareas_ok = crear_tarea(tarea_alarma, "T_alarma", ...);
        if (tareas_ok) { tareas_ok = crear_tarea(tarea_corriente, ...); }
        if (tareas_ok) { tareas_ok = crear_tarea(tarea_temperatura, ...); }
        if (tareas_ok) { tareas_ok = crear_tarea(tarea_panel, ...); }

        if (tareas_ok) {
            habilitar_interrupcion_pulsador();  /* [D7] solo con las 4 */
        }
    }
}""", "main.c — app_main (resumido)")
p("Orden lógico: primero los **mecanismos** (cola y mutex), porque sin ellos no tiene sentido arrancar; luego el **hardware**; "
  "luego las **tareas**; y al final la **interrupción**, porque su ISR necesita que T_alarma ya exista. `app_main` termina y "
  "las tareas siguen corriendo solas: en ESP-IDF eso es válido.")
caja("defensa", ["¿Por qué la cadena de `if (tareas_ok)` y no `a && b && c`? Porque MISRA (regla 13.5) desaconseja `&&` con "
                 "operandos que tienen efectos secundarios (crear una tarea es un efecto). Con `if` encadenados queda explícito "
                 "que cada tarea solo se crea si la anterior se creó."])
h2("6.4 La ISR del pulsador")
codigo("""static void IRAM_ATTR isr_pulsador(void *arg)
{
    (void)arg;
    uint32_t t_us = (uint32_t)esp_timer_get_time();
    BaseType_t despertar = pdFALSE;

    if (s_h_alarma != NULL) {
        (void)xTaskNotifyFromISR(s_h_alarma, t_us,
                                 eSetValueWithOverwrite, &despertar);
    }
    portYIELD_FROM_ISR(despertar);
}""", "main.c — ISR (sin comentarios)")
viñetas([
    "`IRAM_ATTR`: el código va en la RAM interna, para que la ISR funcione aunque la flash esté ocupada.",
    "`esp_timer_get_time()` devuelve microsegundos desde el arranque (64 bits). Se envían los **32 bits bajos**: alcanza, porque T_alarma solo calcula **diferencias**, y una resta de `uint32_t` es correcta mientras la diferencia sea menor de ~71 minutos.",
    "`xTaskNotifyFromISR(..., eSetValueWithOverwrite, ...)`: envía la marca de tiempo como valor de la notificación; si llegan dos flancos antes de que la tarea corra, queda el más reciente. **Es la línea que I2 cambia por `xTaskNotify`.**",
    "`despertar` queda en `pdTRUE` si T_alarma se desbloqueó y tiene más prioridad que la tarea interrumpida; `portYIELD_FROM_ISR` hace el cambio de contexto **al salir** de la interrupción.",
    "`(void)arg;` le dice al compilador «sé que no uso este parámetro».",
])
h2("6.5 T_alarma")
codigo("""for (;;) {
    uint32_t t_isr_us = 0U;
    (void)xTaskNotifyWait(0U, UINT32_MAX, &t_isr_us, portMAX_DELAY);

    bool es_rebote = hay_atendida && ((t_isr_us - t_ultima_us) < ANTIRREBOTE_US);

    if (!es_rebote) {
        (void)gpio_set_level(PIN_LED_ALARMA, 0U);          /* primero, apagar */
        uint32_t t_apagado_us = (uint32_t)esp_timer_get_time();
        hay_atendida = true;
        t_ultima_us  = t_isr_us;
        uint32_t latencia_us = t_apagado_us - t_isr_us;

        consola_tomar();
        (void)printf("Alarma reconocida, latencia: %" PRIu32 " us\\n", latencia_us);
        consola_soltar();
    }
}""", "main.c — T_alarma (bucle)")
viñetas([
    "`xTaskNotifyWait(..., portMAX_DELAY)`: la tarea **duerme sin límite** hasta que la ISR la notifique. No gasta procesador mientras espera.",
    "El antirrebote compara con la última pulsación **atendida**, no con la última recibida.",
    "**Primero apaga el LED** y después imprime. Así la latencia medida no incluye el tiempo de esperar la consola.",
    "La impresión va **dentro del mutex** (R7). Si T_panel tiene la consola, hereda prioridad 4 hasta soltarla.",
    "`PRIu32` es la forma portable de imprimir un `uint32_t` con `printf`.",
])
h2("6.6 T_corriente")
codigo("""alinear_fase(&previo, FASE_CORRIENTE_MS);           /* empieza a los 20 ms */
for (;;) {
    int crudo = 0;
    esp_err_t err = leer_adc(ADC_CANAL_CORRIENTE, &crudo);
    if (err != ESP_OK) {
        consola_tomar();
        (void)printf("Error: lectura ADC de corriente fallida (%s)\\n", ...);
        consola_soltar();
    } else {
        float corriente = ((float)crudo / ADC_MAX_LECTURA) * CORRIENTE_FONDO_A;
        bool es_alta = (corriente > LIMITE_CORRIENTE_A);
        if (es_alta && !estaba_alta) {                     /* solo en el cruce */
            (void)gpio_set_level(PIN_LED_ALARMA, 1U);
        }
        estaba_alta = es_alta;

        lectura_t msj = { .tipo  = LECTURA_CORRIENTE,
                          .valor = corriente,
                          .tick  = xTaskGetTickCount() };
        if (xQueueSend(s_cola_lecturas, &msj, 0U) != pdPASS) {
            s_descartes_corriente++;             /* cola llena: se cuenta */
        }
    }
    vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_CORRIENTE_MS));
}""", "main.c — T_corriente (resumido)")
viñetas([
    "**Detección de flanco**: `es_alta && !estaba_alta` es verdadero **solo en el instante del cruce**. Por eso el LED no se «reenciende» después de que el operador lo apagó, aunque la corriente siga alta (R3).",
    "`xQueueSend(..., 0U)`: timeout 0 = **no bloquear nunca**. Comprobar el retorno es lo que **I6** elimina.",
    "`vTaskDelayUntil`: periodo exacto de 100 ms. **Es la línea que I4 cambia por `vTaskDelay`.**",
])
h2("6.7 T_temperatura")
p("Es igual que T_corriente, con dos diferencias: convierte con la **ecuación Beta** (parte 2.13) y maneja el relé con un control "
  "**todo/nada**: `gpio_set_level(PIN_RELE_VENT, (temp_c > 40) ? 1 : 0)`. No tiene histéresis porque la especificación no la pide "
  "(en un equipo real convendría, para que el relé no «tiemble» cerca de 40 °C).")
h2("6.8 T_panel")
codigo("""for (;;) {
    lectura_t msj;
    /* vaciar la cola sin bloquear */
    while (xQueueReceive(s_cola_lecturas, &msj, 0U) == pdPASS) {
        if (msj.tipo == LECTURA_CORRIENTE) { ultima_corriente = msj.valor; }
        else { ultima_temp = msj.valor; hay_temperatura = true; }
    }
    if (hay_temperatura) {                              /* [D4] */
        int led  = gpio_get_level(PIN_LED_ALARMA);      /* estado REAL del pin */
        int rele = gpio_get_level(PIN_RELE_VENT);
        consola_tomar();                                /* el panel de una vez */
        (void)printf("--- PANEL DEL TABLERO ---\\n");
        (void)printf("Corriente: %.1f A\\n", (double)ultima_corriente);
        (void)printf("Temperatura: %.1f C\\n", (double)ultima_temp);
        (void)printf("LED alarma: %s | Rele ventilador: %s\\n", ...);
        if (ultima_corriente > LIMITE_CORRIENTE_A) {
            (void)printf("AVISO: sobrecorriente ...\\n", ...);
        }
        consola_soltar();
    }
    vTaskDelayUntil(&previo, pdMS_TO_TICKS(PERIODO_PANEL_MS));
}""", "main.c — T_panel (resumido)")
viñetas([
    "Vacía la cola **entera** cada segundo y se queda con el **último** valor de cada tipo.",
    "`hay_temperatura` es la corrección de **D4**: no imprime hasta tener un dato real.",
    "Lee el estado **real** de los pines con `gpio_get_level`. Para que eso funcione, el LED y el relé se configuraron como **entrada/salida** (en modo solo salida, `gpio_get_level` devuelve 0).",
    "Todo el panel va **dentro de un solo mutex**: ninguna otra tarea puede intercalar texto. **I3** quita este mutex.",
    "`(double)` en los argumentos `float` de `printf`: `printf` promueve los `float` a `double`; el *cast* lo deja explícito (MISRA).",
])
h2("6.9 Las utilidades")
codigo("""static void consola_tomar(void)
{
    (void)xSemaphoreTake(s_mutex_consola, portMAX_DELAY);
}

static void consola_soltar(void)
{
    (void)fflush(stdout);   /* asegura que todo salió antes de soltar el mutex */
    (void)xSemaphoreGive(s_mutex_consola);
}""", "main.c — ayudantes del mutex de consola [D1]")
p("Con `portMAX_DELAY`, `xSemaphoreTake` espera **sin límite** y no puede fallar; por eso se descarta su retorno con `(void)`, "
  "a propósito y documentado. `fflush(stdout)` vacía el búfer de la consola antes de soltar la llave, para que el texto salga "
  "completo dentro de la sección protegida.")
p("`alinear_fase()` usa `vTaskDelayUntil` desde un tick común (`s_tick_inicio`) para que cada tarea empiece en su fase "
  "(20, 20 o 70 ms) y luego mantenga el periodo exacto. Es la implementación de **D3**.")

# ================================================================ 7. RESULTADOS
h1("7. Resultados y conclusiones: lo que hay que recordar")
h2("7.1 Los números clave")
tabla(["Dato", "Valor", "Significado"], [
    ["Líneas del código de la IA", "479", "Generado en un solo prompt por Claude Opus 5.5."],
    ["Advertencias del compilador (v1)", "0", "El código de la IA compiló limpio."],
    ["Hallazgos de cppcheck (todas las rondas)", "0", "No detectó ningún defecto en ninguna ronda."],
    ["Paneles mezclados en la simulación", "0", "Ni en la referencia, ni en la IA, ni en v1c, ni en I3."],
    ["Latencia del pulsador", "19–39 µs (v1), 6–20 µs (v1c), 18 µs (ensayo)", "Muy por debajo del límite de 50 ms (R10)."],
    ["Temperatura máxima mostrada (v1)", "60,9 °C", "D3 funciona: la temperatura es la real, no 24,0 fija."],
    ["Primer panel de la IA", "0.0 C", "D4: dato falso en el primer segundo."],
    ["Reinicios de I1", "19 en 30 s", "`CONFLICT!` + `abort()`: el único inyectado que vio la simulación."],
    ["Pila libre de T_panel con 1024 B (I5)", "52 B (5 %)", "Cabe, pero al borde."],
    ["Defectos inyectados vistos por cppcheck / clang-tidy", "0 de 6", "Las herramientas no entienden FreeRTOS."],
    ["Defectos inyectados vistos por la revisión manual", "6 de 6", "La única capa que los vio todos."],
], [5.4, 4.6, 6.2], "Números que conviene tener en la cabeza.")
h2("7.2 Las conclusiones")
numerada([
    "El firmware de la IA **compiló, pasó lo automático y pasó la simulación**, y aun así tenía un efecto secundario no declarado (D4) y una justificación falsa (D5). **Que el código funcione no prueba que esté bien.**",
    "cppcheck y clang-tidy no detectaron ningún defecto de comportamiento; la compilación y MISRA, uno cada uno. Son **necesarios, pero insuficientes**.",
    "Los cuatro defectos de **concurrencia y tiempo real** (I2–I5) pasaron todas las capas automáticas **y la simulación**. Solo los encontró la **revisión manual** guiada por una lista de errores típicos.",
    "La simulación sirve más para **confirmar o medir** un defecto que ya se sospecha (D4, I1, I5) que para descubrirlo.",
    "Receta para usar IA en firmware de tiempo real: **especificar el comportamiento**, **conservar una referencia**, **revisar contra una lista de errores típicos** y **comprobar en la fuente cada cita de la IA**.",
])
h2("7.3 Las limitaciones (dilas antes de que te las pregunten)")
viñetas([
    "La cuota de **Wokwi CLI** se agotó: se usó el simulador de VS Code con estímulos a mano. El guion fue el mismo, pero los tiempos no son idénticos.",
    "**Sin trazas** de SystemView o Tracealyzer (la variante del tema): Wokwi no las documenta. Se usaron marcas de tiempo propias y la medición del stack.",
    "**Tiempos simulados ≠ hardware real**: I2 e I3 podrían fallar en un ESP32 físico.",
    "**MISRA como subconjunto**, sin los textos: no es una certificación.",
    "**Una sola generación** de la IA y defectos elegidos por el autor: no se generaliza en porcentajes.",
])
h2("7.4 La conexión con automatización + IA y con la tesis")
p("El flujo **especificar → generar → verificar por capas → comparar con una referencia** sirve igual para cualquier código que "
  "escriba una IA y que vaya a tocar un proceso real: un PLC, un controlador de un variador, o un controlador semafórico de "
  "SynchroCity entrenado con aprendizaje por refuerzo. La lección de D5 (comprobar las citas) aplica también a la escritura de "
  "la tesis.")

# ================================================================ 8. DEFENSA
h1("8. Preparación para la defensa")
h2("8.1 La exposición")
p("Son 12 diapositivas para 12–15 minutos (unos 13 con el guion). El guion completo, con lo que se dice en cada una, está en "
  "`diapositivas/Guion_Sustentacion.md`. La estructura:")
tabla(["#", "Diapositiva", "Mensaje en una frase"], [
    ["0", "Portada", "Verificación del firmware generado por IA en un nodo FreeRTOS."],
    ["1", "El problema y la pregunta", "Los errores de la IA en embebidos compilan y parecen funcionar. ¿Qué capa los detecta?"],
    ["2", "El caso", "El nodo de la Práctica 5: cuatro tareas, cola, mutex e ISR, con una referencia verificada."],
    ["3", "Método", "Una especificación, siete capas, dos rondas."],
    ["4", "Ronda 1", "El código de la IA pasa todo lo automático."],
    ["5", "D3 y D4", "Un cambio de diseño con un efecto oculto (0.0 C)."],
    ["6", "D5", "Una justificación con cita falsa; la comprobé leyendo la fuente."],
    ["7", "Ronda 2", "cppcheck y clang-tidy: 0 de 6; solo la revisión manual los vio todos."],
    ["8", "¿Por qué la simulación no los vio?", "Pasan una prueba funcional y están mal."],
    ["9", "Demo en vivo", "Versión corregida, I1 e I2."],
    ["10", "Limitaciones", "Simulador manual, sin trazas, simulación ≠ hardware, MISRA parcial."],
    ["11", "Conclusiones", "La receta: especificar, referencia, lista de errores y comprobar las citas."],
], [0.8, 4.8, 10.6], "Las diapositivas y su mensaje.")
h2("8.2 La demo en vivo (5 minutos)")
p("**Antes de empezar**, sin público: en una terminal **powershell** de VS Code (no en la *Wokwi Terminal*):")
codigo("powershell -ExecutionPolicy Bypass -File .\\scripts\\demo_variante.ps1 base")
p("Anota la huella que imprime. Arranca el simulador con **F1 → Wokwi: Start Simulator** y comprueba que la línea "
  "`ELF file SHA256:` empieza igual. Baja la perilla y deja la NTC en temperatura ambiente.")
numerada([
    "**Versión corregida (≈ 2 min):** arrastra la perilla al máximo → LED y `AVISO`; bájala → el LED **sigue** encendido; pulsa el botón verde → `Alarma reconocida, latencia: NN us`; NTC a 60 °C → relé `ENCENDIDO`.",
    "**I1 (≈ 2 min):** para el simulador (■), ejecuta `powershell -ExecutionPolicy Bypass -File .\\scripts\\demo_variante.ps1 I1` (unos 30 s). Señala el aviso amarillo. Arranca con F1 y señala `ADC: CONFLICT!` y `abort()`.",
    "**I2 (≈ 1 min):** `Get-Content -Encoding UTF8 inyecciones\\I2_notify_sin_fromisr.diff` y luego `Select-String -Encoding UTF8 -Path inyecciones\\I2_notify_sin_fromisr.c -Pattern 'IRAM_ATTR','xTaskNotify'`. Señala la línea 186 (la ISR) y la 195 (`xTaskNotify` sin `FromISR`).",
])
caja("ojo", ["Si algo falla en vivo, **no lo arregles delante del público**: usa el plan B (los registros guardados en "
             "`docs/evidencia/`, por ejemplo `ronda2/I1/serial-20261126-143145.log`). Al terminar, deja el proyecto en la "
             "versión corregida con `demo_variante.ps1 base`."])
h2("8.3 Preguntas probables")
tabla(["Pregunta", "Respuesta corta"], [
    ["¿Por qué no usaste hardware real?", "El enunciado pide demo en Wokwi. Los defectos I2 e I3 dependen del tiempo y en hardware podrían aparecer; está en las limitaciones."],
    ["¿Por qué solo una generación de la IA?", "Es un estudio de caso, no una estadística. El valor está en la matriz capa × defecto, que se puede repetir con otro modelo usando los mismos scripts."],
    ["¿Entonces MISRA no sirve?", "Detectó el único retorno ignorado (I6) y obliga a revisar los retornos. No ve concurrencia ni tiempos."],
    ["¿Quién eligió los defectos inyectados?", "Yo, a partir de errores típicos documentados (E1–E10). Es un sesgo declarado."],
    ["¿La IA mintió en D5?", "No tiene intención: generó una justificación plausible con una cita que no comprobó. Por eso la lección es comprobar la fuente."],
    ["¿Qué hiciste tú y qué la IA?", "Opus 5.5 generó el firmware. Claude Code me asistió en el método, los scripts y la redacción. Yo di los estímulos, revisé y respondo por el resultado. Está declarado en el informe y en la bitácora."],
    ["¿Por qué la latencia de v1c es menor?", "No se investigó la causa. Es simulación con pocas pulsaciones; todas quedan en decenas de µs, muy por debajo de 50 ms, y no cambia ninguna conclusión."],
    ["¿Por qué `vTaskDelayUntil` y no `vTaskDelay`?", "Porque calcula sobre el instante teórico anterior: el periodo es exacto y el error no se acumula (figura 4)."],
    ["¿Por qué un mutex y no un semáforo binario?", "Porque el mutex tiene herencia de prioridad: evita que T_alarma espere a una tarea de prioridad media mientras T_panel tiene la consola."],
    ["¿Qué pasa si se llena la cola?", "`xQueueSend` con timeout 0 no espera: devuelve error, la lectura se descarta y se cuenta. Con 11 lecturas por segundo y 10 huecos, siempre se pierde al menos una; los desfases (D3) hacen que la perdida sea de corriente, que llega 10 veces por segundo."],
], [5.2, 11.0], "Preguntas probables y respuestas cortas.")
h2("8.4 Si te toca «la línea al azar»")
p("Un método en tres pasos para cualquier línea:")
numerada([
    "**¿En qué función está y qué hace esa función?** (tarea, ISR, utilidad, `app_main`).",
    "**¿Qué hace la línea?** Dilo en castellano, sin leer el código en voz alta.",
    "**¿Por qué está así y qué requisito cumple?** Casi todas las líneas importantes tienen un requisito (R1–R11) o una corrección (`[D1]`…`[D7]`) en el comentario de al lado.",
])
caja("defensa", ["**Si cae en el comentario del mutex del ADC (líneas 116–119):** «Ese comentario es de la IA y es **falso**: es el "
                 "hallazgo D5. La documentación de ESP-IDF v5.5 garantiza que `adc_oneshot_read()` es segura entre tareas. Dejé el "
                 "mutex porque es inofensivo y para que la ronda 2 se hiciera sobre la misma base; en una versión final lo "
                 "quitaría o corregiría el comentario.»",
                 "**Si cae en `(void)xSemaphoreTake(..., portMAX_DELAY)`:** «Con espera infinita la función no puede fallar, así que "
                 "descarto el retorno a propósito; el `(void)` lo deja explícito para MISRA 17.7.»",
                 "**Si cae en `portYIELD_FROM_ISR(despertar)`:** «Si la notificación despertó a T_alarma, que tiene más prioridad, "
                 "el cambio a ella ocurre al salir de la interrupción, sin esperar al siguiente tick. Eso garantiza la respuesta "
                 "rápida de R10.»"])

# ================================================================ ANEXO A: PCB
h1("Anexo A. El otro proyecto final: diseño de una PCB con ESP32")
caja("ojo", ["Este proyecto **todavía no se ha empezado**: falta saber qué esquemático de referencia te asignó el profesor y la "
             "fecha. El plazo es de **dos semanas desde la asignación**. Este anexo explica qué pide el enunciado y la teoría "
             "necesaria, para que llegues preparado."])
h2("A.1 Qué pide el enunciado")
p("*«Diseño de un Sistema Electrónico basado en ESP32»* (versión 2, mismo tutor). A partir de un **esquemático de referencia** "
  "asignado (basado en un **ESP32-C6, ESP32-S3 o ESP32-H2**; los cinco posibles están en `Esquematicos para PCBs.zip`), hay que "
  "hacer en **Altium Designer** el esquemático final, una **PCB de dos capas** y la documentación para fabricarla. Reproduce el "
  "flujo de un diseño profesional: análisis del circuito, captura del esquemático, selección de componentes, reglas de diseño, "
  "ubicación y ruteo, verificación (DRC) y archivos de manufactura.")
tabla(["Bloque mínimo", "Qué debe incluir"], [
    ["Alimentación", "Fuente principal, regulación a 3,3 V, conector de batería, cargador y protección."],
    ["Microcontrolador ESP32", "Conexiones de UART, EN, BOOT y GPIO."],
    ["Comunicación", "Conector UART o conversor USB-UART (CH340, CP2102, FTDI)."],
    ["Etiquetas y *net names*", "Correctas, legibles y coherentes."],
], [4.6, 11.6], "Bloques mínimos del proyecto de PCB.")
tabla(["Criterio", "Peso", "Qué se evalúa"], [
    ["Diseño esquemático", "30 %", "Claridad, bloques jerárquicos, componentes, *net names* y conexiones."],
    ["Diseño PCB", "40 %", "Trazado profesional, reglas de diseño, planos o polígonos, DRC y ubicación."],
    ["Tamaño de la PCB", "10 %", "Justificación y uso eficiente del espacio; **puntos extra si es la más compacta** sin violar las reglas del fabricante."],
    ["Informe técnico", "20 %", "Decisiones de diseño, cálculos eléctricos y diagramas."],
], [4.0, 1.6, 10.6], "Rúbrica del proyecto de PCB.")
p("**Entregables:** informe técnico (portada, resumen, descripción del sistema, diseño electrónico con justificación de "
  "componentes y cálculos, diseño de la PCB con imagen 3D y reglas, BoM, conclusiones y referencias); proyecto completo de "
  "Altium (esquemáticos, PCB y *OutputJobs*); Gerbers y BoM; PDF del esquemático, de la PCB y del reporte DRC; todo en un ZIP "
  "con tu nombre completo.")
h2("A.2 Conceptos que hay que dominar")
h3("Esquemático jerárquico")
p("En vez de un solo plano enorme, el circuito se divide en **hojas** por bloque (alimentación, MCU, USB-UART) unidas por una "
  "hoja superior con **símbolos de hoja** y **puertos**. Es lo que ya hiciste en la Práctica 3 (cinco hojas). Los *net names* "
  "(nombres de red como `3V3`, `GND`, `TXD0`, `EN`) conectan señales entre hojas sin dibujar cables largos.")
h3("Huella (footprint) y encapsulado")
p("Cada símbolo del esquemático tiene una **huella**: el dibujo de cobre de sus pads en la PCB. Elegir el encapsulado "
  "(0402, 0603, SOT-23, QFN…) decide el tamaño de la placa y la facilidad de soldar. Para ganar los puntos de compacidad, los "
  "pasivos en 0402 o 0603 ayudan, siempre que el fabricante los admita.")
h3("PCB de dos capas")
viñetas([
    "**Capa superior (Top)**: componentes y la mayoría de las pistas.",
    "**Capa inferior (Bottom)**: casi entera como **plano de GND continuo**, con algunas pistas cortas.",
    "**Vías**: agujeros metalizados que unen las capas. Las **vías térmicas** bajo el pad de un regulador o del ESP32 llevan el calor al plano.",
    "**Plano de GND continuo**: da un camino de retorno corto a las corrientes y reduce el ruido (compatibilidad electromagnética). Evita cortarlo con pistas largas en la capa inferior.",
])
h3("Reglas de diseño y el fabricante (JLCPCB)")
p("Las **reglas de diseño** fijan anchos mínimos de pista, separaciones, diámetros de vía y distancias al borde. Deben salir de "
  "las **capacidades del fabricante**: para dos capas, JLCPCB trabaja con pistas y separaciones del orden de 0,1–0,15 mm "
  "(4–6 mil) y taladros de vía de unos 0,3 mm. **Confirma los valores en la página de capacidades de JLCPCB** y cítala en el "
  "informe: la rúbrica pide justificarlas.")
h3("Ancho de pista según la corriente (IPC-2221)")
p("Una pista se calienta con la corriente. La norma **IPC-2221** da una fórmula empírica para capas externas:")
codigo("I = k · ΔT^0,44 · A^0,725\n\nk = 0,048 (capa externa) · ΔT en °C · A = sección de cobre en mil²")
caja("ejemplo", ["¿Qué ancho necesita una pista de **1 A** con un calentamiento de **10 °C** y cobre de **1 oz** (35 µm = 1,378 mil)?",
                 "A = (1 / (0,048 · 10^0,44))^(1/0,725) = (1 / 0,1322)^1,379 ≈ **16,3 mil²**.",
                 "Ancho = 16,3 / 1,378 ≈ **11,8 mil ≈ 0,30 mm**. Para las líneas de alimentación conviene ir más ancho "
                 "(0,4–0,5 mm); para las señales, el mínimo del fabricante basta."])
caja("analogia", ["Es el mismo razonamiento con que dimensionas un conductor por **ampacidad**: sección suficiente para que el "
                  "calentamiento quede dentro de lo admisible. Solo cambia la escala: milésimas de pulgada en vez de mm²."])
h3("DRC, Gerbers y BoM")
viñetas([
    "**DRC** (*Design Rule Check*): Altium revisa la PCB contra tus reglas. El enunciado exige **corregir todas las violaciones** y entregar el reporte en PDF. (En la Práctica 2 quedaste con 0 violaciones eléctricas y 4 cosméticas de serigrafía: aquí hay que llegar a 0.)",
    "**Gerbers**: un archivo por capa (cobre, máscara, serigrafía, contorno) más el de taladros. Es lo que se envía al fabricante.",
    "**BoM** (*Bill of Materials*): la lista de componentes con referencia, valor, encapsulado, cantidad y número de parte.",
    "**OutputJobs** (`.OutJob`): un archivo de Altium que genera todos esos documentos de una vez.",
])
h2("A.3 Los bloques del circuito, explicados")
h3("Alimentación")
viñetas([
    "**Regulador a 3,3 V**: normalmente un **LDO** (regulador lineal de baja caída). Debe aguantar los **picos de corriente del radio** del ESP32 (del orden de cientos de mA con Wi-Fi). Revisa en la hoja de datos su corriente máxima y su caída de tensión.",
    "**Cargador de batería**: un circuito integrado que carga una celda de litio (LiPo) desde los 5 V del USB con corriente y tensión controladas.",
    "**Protección**: contra inversión de polaridad, sobrecorriente (fusible) y descargas electrostáticas en el conector USB (diodos TVS).",
    "**Capacitores de desacople**: cerca de cada pin de alimentación del ESP32 y del regulador, **lo más cerca posible** del pin.",
])
h3("El microcontrolador: EN y BOOT")
viñetas([
    "**EN** (*enable*): el reinicio del chip. Lleva una resistencia de *pull-up* y un capacitor a GND (un circuito RC que retrasa el arranque hasta que la alimentación se estabiliza), y un botón de RESET.",
    "**BOOT**: un pin de arranque (*strapping pin*) que, en bajo durante el reinicio, pone al chip en **modo de programación**. Cuál es depende del chip: **revisa la hoja de datos del ESP32 asignado** (no es el mismo pin en todas las variantes).",
    "**Antena**: si el chip o el módulo tiene antena impresa, **no pongas cobre** (ni plano de GND) debajo ni cerca de ella, y déjala en el borde de la placa.",
])
h3("Comunicación USB-UART")
p("Un conversor USB-UART (CH340, CP2102, FTDI) traduce el USB del PC al puerto serie (TX/RX) del ESP32. Los diseños de "
  "referencia de Espressif agregan un **circuito de autoprogramación** con dos transistores sobre las señales DTR y RTS, que "
  "manejan EN y BOOT para que el PC pueda grabar el firmware sin presionar botones. Fíjate en él dentro de tu esquemático de "
  "referencia.")
h2("A.4 Recomendaciones del enunciado (y un orden de trabajo sugerido)")
numerada([
    "Leer la **hoja de datos** del ESP32 asignado y el **diseño de referencia de Espressif** antes de conectar nada.",
    "Analizar el esquemático asignado bloque por bloque y anotar el rol de cada componente (eso va al informe).",
    "Capturar el esquemático **jerárquico** con *net names* claros; compilar el proyecto en Altium sin errores.",
    "Definir las **reglas de diseño** a partir de JLCPCB y de los cálculos de ancho de pista.",
    "Ubicar primero los componentes críticos (ESP32 y antena, regulador, conector USB) y **mantener cortas las líneas de alimentación**.",
    "Rutear las señales, verter el **plano de GND continuo** y poner las vías térmicas.",
    "Correr el **DRC** hasta 0 violaciones; generar Gerbers, BoM y PDFs con un *OutputJob*; vista 3D para el informe.",
    "Justificar el **tamaño** de la placa: cada esquemático de referencia tiene una PCB publicada que sirve como punto de comparación.",
])

# ================================================================ ANEXO B: GLOSARIO
h1("Anexo B. Glosario")
tabla(["Término", "Significado"], [
    ["ADC", "Convertidor analógico-digital: tensión → número (0–4095 en 12 bits)."],
    ["API", "Conjunto de funciones que ofrece una biblioteca (p. ej. la del ADC de ESP-IDF)."],
    ["Alucinación", "Cuando una IA inventa una función, un dato o una cita que no existe."],
    ["Antirrebote", "Ignorar los cambios rapidísimos de un pulsador mecánico (aquí, 200 ms)."],
    ["Análisis estático", "Revisar el código sin ejecutarlo (cppcheck, clang-tidy, MISRA)."],
    ["Condición de carrera", "Error que depende del instante exacto en que ocurren dos cosas."],
    ["Desviación (MISRA)", "Regla incumplida a propósito y con justificación escrita."],
    ["ELF", "Archivo del programa compilado, con información de depuración."],
    ["ESP-IDF", "Kit de desarrollo oficial de Espressif para el ESP32."],
    ["Expropiación", "Cuando el planificador quita el procesador a una tarea para dárselo a otra de mayor prioridad."],
    ["Firmware", "Programa que corre dentro de un microcontrolador."],
    ["FromISR", "Sufijo de las funciones de FreeRTOS que se pueden llamar desde una interrupción."],
    ["GDB", "Depurador: detiene el programa e inspecciona variables."],
    ["GPIO", "Pin de entrada/salida digital de propósito general."],
    ["Herencia de prioridad", "La tarea que tiene un mutex sube temporalmente a la prioridad de quien lo espera."],
    ["Huella (hash) del ELF", "Resumen SHA-256 que identifica un binario; cambia con cualquier cambio del código."],
    ["ISR", "Rutina de servicio de interrupción: la función que corre cuando llega una interrupción."],
    ["Latencia", "Tiempo entre un evento (pulsación) y la reacción (LED apagado)."],
    ["MISRA C", "Reglas de C para sistemas críticos."],
    ["Mutex", "Llave de exclusión mutua: solo una tarea a la vez usa un recurso."],
    ["Notificación de tarea", "Mecanismo ligero de FreeRTOS para despertar una tarea y pasarle un valor de 32 bits."],
    ["Oráculo / referencia", "Versión conocida y verificada que define la salida correcta."],
    ["Planificador", "Parte del RTOS que decide qué tarea corre en cada momento."],
    ["Prioridad", "Importancia de una tarea; en FreeRTOS, número más alto = más prioridad."],
    ["RFC2217", "Protocolo para usar un puerto serie a través de la red."],
    ["RTOS", "Sistema operativo de tiempo real: reparte el procesador entre tareas de forma predecible."],
    ["Stack (pila)", "Memoria propia de cada tarea para sus variables locales."],
    ["Tarea", "Función que el RTOS ejecuta como un programa independiente, con su pila y su prioridad."],
    ["Tick", "Interrupción periódica que marca el tiempo del RTOS (aquí, 1 ms)."],
    ["vTaskDelayUntil", "Espera hasta un instante absoluto: periodo exacto sin deriva."],
    ["Watchdog", "Temporizador que reinicia o avisa si el sistema se cuelga."],
    ["Wokwi", "Simulador de microcontroladores y periféricos."],
], [4.4, 11.8], "Glosario.")

# ================================================================ ANEXO C: ARCHIVOS
h1("Anexo C. Mapa de archivos y comandos")
tabla(["Ruta (dentro de Proyecto_Final_RTOS/)", "Qué contiene"], [
    ["`main/main.c`", "El firmware actual (versión corregida v1c)."],
    ["`ia/main_v1_ia.c` y `ia/main_v1_ia_supuestos.md`", "El código y los supuestos de la IA, sin tocar."],
    ["`referencia/`", "El firmware de referencia (Práctica 5, Parte 2)."],
    ["`inyecciones/`", "`base_v1c.c`, las variantes I1–I6 (`.c` y `.diff`) y las de diagnóstico."],
    ["`docs/01-diseno.md`", "Diseño, hipótesis y criterios (registrados antes de usar la IA)."],
    ["`docs/02-especificacion-ia.md`", "La especificación R1–R11 entregada a la IA."],
    ["`docs/03-verificacion.md`", "Las dos rondas, el catálogo D1–D7 y la matriz de la ronda 2."],
    ["`docs/04-bitacora-prompts.md`", "La bitácora de prompts."],
    ["`docs/05-investigacion.md`", "La investigación, E1–E10 y las referencias."],
    ["`docs/evidencia/`", "Toda la evidencia: compilaciones, análisis estático, registros de consola y capturas."],
    ["`scripts/`", "`compilar_v55.ps1`, `analisis_estatico.ps1`, `capturar_serie.py`, `generar_inyecciones.py`, `verificar_inyecciones.ps1`, `demo_variante.ps1`."],
    ["`informe/`", "El informe IEEE y la bitácora en LaTeX (y sus PDF)."],
    ["`diapositivas/`", "Las diapositivas en Beamer y el guion de sustentación."],
    ["`entrega/`", "El ZIP de entrega."],
    ["`guia_estudio/`", "Esta guía y los scripts que la generan."],
    ["`diagram.json` y `wokwi.toml`", "El circuito de Wokwi y la configuración del simulador."],
], [6.4, 9.8], "Archivos del proyecto.")
tabla(["Para…", "Comando (en PowerShell, desde la carpeta del proyecto)"], [
    ["Compilar una variante y ver su huella", "`powershell -ExecutionPolicy Bypass -File .\\scripts\\demo_variante.ps1 I1` (o `base`, `I2`…`I6`)"],
    ["Análisis estático (capas 2–4)", "`powershell -ExecutionPolicy Bypass -File .\\scripts\\analisis_estatico.ps1 -Etiqueta prueba`"],
    ["Capturar la consola del simulador", "`python scripts\\capturar_serie.py --segundos 60 --espera \"PANEL DEL TABLERO\"`"],
    ["Ver un defecto inyectado", "`Get-Content -Encoding UTF8 inyecciones\\I2_notify_sin_fromisr.diff`"],
    ["Arrancar el simulador", "En VS Code: F1 → `Wokwi: Start Simulator` (parar antes con ■)"],
], [5.0, 11.2], "Comandos útiles.")
caja("idea", ["Regla de oro antes de cualquier captura o demo: **la huella `ELF file SHA256` de la consola debe coincidir con la "
              "que imprime el script**. Si no coincide, el simulador está corriendo otro programa."])

# ---------------------------------------------------------------- pie de página
for s in doc.sections:
    s.different_first_page_header_footer = True
    q = s.footer.paragraphs[0]
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rico(q, "Guía de estudio — Proyecto final RTOS, Tema 6 · página ", size=8.5, color=GRIS)
    campo(q, "PAGE")

doc.save(SALIDA)
print("Guardado:", SALIDA, "| figuras:", cont["fig"], "| tablas:", cont["tab"])
