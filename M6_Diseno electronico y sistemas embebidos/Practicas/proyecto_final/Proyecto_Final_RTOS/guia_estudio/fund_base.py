# Base del documento «Fundamentos y términos técnicos explicados»: estilos, ayudantes, portada y «cómo leer».
# No se ejecuta solo: lo importa generar_fundamentos.py.
import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
SALIDA = os.path.join(AQUI, "Fundamentos_Explicados_Proyecto_RTOS.docx")

AZUL = RGBColor(0x00, 0x46, 0x7F)
GRIS = RGBColor(0x55, 0x55, 0x55)
NARANJA = RGBColor(0xE6, 0x51, 0x00)
VERDE = RGBColor(0x2E, 0x7D, 0x32)
ROJO = RGBColor(0xB7, 0x1C, 0x1C)
MORADO = RGBColor(0x6A, 0x1B, 0x9A)
FUENTE = "Calibri"
MONO = "Consolas"

doc = Document()
cont = {"fig": 0, "tab": 0, "parte": 0, "term": 0}
INDICE = []        # (término, número)
PREGUNTAS = []     # (parte, pregunta, respuesta)
CLAVES = {}        # clave corta -> número del término (para las referencias cruzadas [[clave]])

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

for nivel, tam, antes, despues in ((1, 18, 18, 8), (2, 14, 16, 6), (3, 12, 12, 3)):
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


def salto():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def h1(t, saltar=True):
    if saltar:
        salto()
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def p(t, **kw):
    par = doc.add_paragraph()
    rico(par, t, **kw)
    return par


def viñetas(items, estilo="List Bullet"):
    for it in items:
        rico(doc.add_paragraph(style=estilo), it)


def numerada(items):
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


# Orden de los hijos de w:pPr según el esquema (para insertar borde y sombreado sin romper el XML)
_DESPUES_PBDR = ("w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                 "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd", "w:snapToGrid",
                 "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
                 "w:textDirection", "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle",
                 "w:rPr", "w:sectPr", "w:pPrChange")


def frase(t):
    """Definición en una frase: párrafo sombreado con barra azul a la izquierda."""
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.25)
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.keep_with_next = True
    pPr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for lado, sz, col in (("left", "24", "00467F"),):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), sz); e.set(qn("w:space"), "6"); e.set(qn("w:color"), col)
        bdr.append(e)
    pPr.insert_element_before(bdr, *_DESPUES_PBDR)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "E8F0F8")
    pPr.insert_element_before(shd, *_DESPUES_PBDR[1:])
    r = par.add_run("En una frase: "); r.bold = True; r.font.color.rgb = AZUL
    rico(par, t)


def etiqueta(lbl, color, t):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.4)
    r = par.add_run(lbl + ": "); r.bold = True; r.font.color.rgb = color
    rico(par, t)


def parte(titulo):
    cont["parte"] += 1
    cont["term"] = 0
    h1(f"Parte {cont['parte']}. {titulo}")


def termino(nombre, definicion, explicacion=(), ingles=None, analogia=None, proyecto=None, ojo=None, ejemplo=None,
            alias=(), clave=None):
    """Una entrada del diccionario: título numerado, frase, explicación, analogía, dónde aparece y advertencias.
    Otras entradas la citan escribiendo [[clave]], que se reemplaza por su número al final."""
    cont["term"] += 1
    numero = f"{cont['parte']}.{cont['term']}"
    CLAVES[clave or nombre] = numero
    INDICE.append((nombre, numero))
    for a in alias:
        INDICE.append((a, numero))
    h = doc.add_heading("", level=3)
    rico(h, f"{numero}  {nombre}")
    if ingles:
        q = doc.add_paragraph()
        q.paragraph_format.space_after = Pt(2)
        q.paragraph_format.keep_with_next = True
        rico(q, f"En inglés: *{ingles}*", size=9.5, color=GRIS)
    frase(definicion)
    for t in ([explicacion] if isinstance(explicacion, str) else explicacion):
        p(t)
    if ejemplo:
        etiqueta("Ejemplo", VERDE, ejemplo)
    if analogia:
        etiqueta("Analogía", NARANJA, analogia)
    if proyecto:
        etiqueta("En tu proyecto", MORADO, proyecto)
    if ojo:
        etiqueta("Ojo", ROJO, ojo)


def resolver_referencias():
    """Reemplaza cada [[clave]] por el número del término en todo el documento."""
    patron = re.compile(r"\[\[([^\]]+)\]\]")
    faltan = set()

    def sustituir(m):
        if m.group(1) not in CLAVES:
            faltan.add(m.group(1))
            return "?"
        return CLAVES[m.group(1)]

    def parrafos(contenedor):
        for par in contenedor.paragraphs:
            yield par
        for t in contenedor.tables:
            for fila in t.rows:
                for c in fila.cells:
                    yield from parrafos(c)

    for par in parrafos(doc):
        for r in par.runs:
            if "[[" in r.text:
                r.text = patron.sub(sustituir, r.text)
    if faltan:
        raise SystemExit("Referencias sin término: " + ", ".join(sorted(faltan)))


def autoevaluacion(items):
    h2("Autoevaluación")
    p("Intenta responder sin mirar. Las respuestas están en el Anexo A.", color=GRIS, size=10)
    for preg, resp in items:
        PREGUNTAS.append((cont["parte"], preg, resp))
    for i, (preg, _) in enumerate(items, 1):
        q = doc.add_paragraph()
        q.paragraph_format.left_indent = Cm(0.9)
        q.paragraph_format.first_line_indent = Cm(-0.6)
        r = q.add_run(f"{cont['parte']}.{chr(96 + i)}) "); r.bold = True; r.font.color.rgb = AZUL
        rico(q, preg)


# ================================================================ PORTADA
for _ in range(5):
    doc.add_paragraph()
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Fundamentos y términos técnicos explicados", size=26, color=AZUL, negrita=True)
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Un diccionario comentado, desde cero, para entender el proyecto final de RTOS", size=14, color=GRIS)
doc.add_paragraph()
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Complemento de la *Guía de estudio del proyecto final RTOS*", size=12)
q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
rico(q, "Tema 6: Verificación del firmware generado por IA", size=12, negrita=True)
for _ in range(6):
    doc.add_paragraph()
for linea in ("M6 · Diseño electrónico y sistemas embebidos",
              "Maestría en Ciencias de la Ingeniería Eléctrica, mención Electrónica y Control (Cohorte IV)",
              "Universidad de Cuenca",
              "Efraín Alvarado · noviembre de 2026"):
    q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.space_after = Pt(2)
    rico(q, linea, size=11, color=GRIS)

# ================================================================ ÍNDICE
salto()
q = doc.add_paragraph()
rico(q, "Contenido", size=18, color=AZUL, negrita=True)
campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')

# ================================================================ CÓMO USAR
h1("Cómo leer este documento")
p("La guía de estudio cuenta **qué se hizo** en el proyecto. Este documento explica **qué significa cada palabra técnica** "
  "que aparece allí. Está pensado para alguien que viene de los sistemas de potencia y que nunca programó un "
  "microcontrolador: no da nada por sabido.")
p("Cada término tiene siempre la misma forma:")
viñetas([
    "**Número y nombre** (por ejemplo, *[[mutex]] Mutex*). El número sirve para buscarlo en el índice alfabético del final (Anexo C).",
    "**En una frase**: la definición más corta y simple posible. Si solo tienes un minuto, lee eso.",
    "**Explicación**: el porqué, cómo funciona y los detalles que importan.",
    "**Analogía**: casi siempre con algo de tu mundo (subestaciones, relés de protección, tableros, SCADA).",
    "**En tu proyecto**: dónde aparece ese término en tu código, en tus resultados o en la defensa.",
    "**Ojo**: la confusión o trampa típica.",
])
p("Las partes van **de lo más básico a lo más específico**. Cada una se apoya en las anteriores:")
tabla(["Parte", "De qué trata", "Por qué la necesitas"], [
    ["1. La computadora por dentro", "Bits, bytes, procesador, memoria, microcontrolador.", "Es el vocabulario de todo lo demás."],
    ["2. El hardware del nodo", "Pines, ADC, sensores, LED, relé, pulsador, puerto serie.", "Para entender el circuito y qué mide cada número."],
    ["3. El lenguaje C", "Variables, tipos, funciones, punteros, bibliotecas.", "Para poder leer `main.c` (y defender la «línea al azar»)."],
    ["4. Las herramientas", "Compilador, ESP-IDF, VS Code, Git, hash.", "Para entender cómo el texto se vuelve un programa que corre."],
    ["5. El RTOS", "Tareas, prioridades, colas, mutex, interrupciones, pila.", "Es el corazón técnico del proyecto."],
    ["6. La verificación", "Análisis estático, MISRA, simulación, inyección de defectos.", "Es el tema del proyecto (Tema 6)."],
    ["7. La IA", "Modelos de lenguaje, prompt, alucinación.", "Para el «uso crítico de la IA» de la rúbrica."],
    ["8. Todo junto", "El viaje de una pulsación, de principio a fin.", "Para comprobar que todo encaja."],
], [4.0, 6.4, 5.8], "Mapa del documento.")
figura("f_mapa.png", 14.5, "Cómo se relacionan los grandes bloques de conceptos del proyecto.")
caja("idea", ["No intentes memorizar todo de una vez. Una buena estrategia: lee primero **solo las frases** de cada parte "
              "(los recuadros azules); después vuelve y lee las explicaciones de los términos que más se usan en la defensa: "
              "**tarea, prioridad, expropiación, cola, mutex, condición de carrera, ISR, FromISR, pila, vTaskDelayUntil, "
              "análisis estático, MISRA, simulación, inyección de defectos y alucinación**."])
caja("analogia", ["A lo largo del documento se compara el nodo con un **relé de protección numérico** o con un **RTU de "
                  "subestación**. No es casualidad: esos equipos son, por dentro, exactamente sistemas embebidos con un "
                  "sistema operativo de tiempo real. Todo lo que aprendas aquí lo vas a reconocer en ellos."])
