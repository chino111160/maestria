# Genera Diapositivas_Verificacion_IA.pptx: la misma presentación en lenguaje sencillo que la versión
# Beamer (Diapositivas_Verificacion_IA.tex), con las notas del orador tomadas de Guion_Sustentacion.md.
# Uso (desde esta carpeta):  python generar_pptx.py
# Requiere python-pptx. La figura se toma del informe (../informe/img/arranque_d4.png).
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

AQUI = Path(__file__).resolve().parent
# Opcional: ruta de salida distinta como primer argumento (útil si el .pptx está abierto en PowerPoint).
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "Diapositivas_Verificacion_IA.pptx"
FIGURA = AQUI.parent / "informe" / "img" / "arranque_d4.png"

# Paleta: azul institucional dominante; verde = "lo encontró / pasa"; rojo = "no lo encontró / alerta".
AZUL = RGBColor(0x00, 0x46, 0x7F)
AZUL_OSC = RGBColor(0x0B, 0x24, 0x3D)
AZUL_CLARO = RGBColor(0xE3, 0xEE, 0xF8)
VERDE = RGBColor(0x14, 0x78, 0x2C)
VERDE_CLARO = RGBColor(0xE2, 0xF2, 0xE5)
ROJO = RGBColor(0xB4, 0x1E, 0x1E)
ROJO_CLARO = RGBColor(0xF8, 0xE3, 0xE3)
GRIS = RGBColor(0x5F, 0x67, 0x70)
GRIS_CLARO = RGBColor(0xF2, 0xF4, 0xF6)
TINTA = RGBColor(0x1F, 0x25, 0x2B)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
TITULO_F = "Cambria"
CUERPO_F = "Calibri"
TOTAL = 12

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
VACIA = prs.slide_layouts[6]


# ---------------------------------------------------------------- utilidades
def run(p, texto, size=16, bold=False, color=TINTA, font=CUERPO_F, italic=False):
    r = p.add_run()
    r.text = texto
    f = r.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.name = font
    f.color.rgb = color
    return r


def partes(p, texto, size, color, font=CUERPO_F):
    """Texto con **negritas** al estilo markdown."""
    for i, trozo in enumerate(texto.split("**")):
        if trozo:
            run(p, trozo, size=size, bold=(i % 2 == 1), color=color, font=font)


def vineta(p, nivel=0, color=AZUL):
    pPr = p._p.get_or_add_pPr()
    mar = 0.32 + 0.3 * nivel
    pPr.set("marL", str(int(Inches(mar))))
    pPr.set("indent", str(int(-Inches(0.26))))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    clr = etree.SubElement(pPr, qn("a:buClr"))
    s = etree.SubElement(clr, qn("a:srgbClr"))
    s.set("val", str(color))
    fnt = etree.SubElement(pPr, qn("a:buFont"))
    fnt.set("typeface", "Arial")
    ch = etree.SubElement(pPr, qn("a:buChar"))
    ch.set("char", "•" if nivel == 0 else "–")


def caja_texto(sl, x, y, w, h, nombre=None, anchor=MSO_ANCHOR.TOP, margen=0.05):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, lado, Inches(margen))
    if nombre:
        tb.name = nombre
    return tb, tf


def texto(sl, x, y, w, h, lineas, size=16, color=TINTA, bullets=False, espacio=8, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, font=CUERPO_F, nombre=None, margen=0.05):
    """lineas: lista de str (con **negritas**) o tuplas (str, nivel)."""
    _, tf = caja_texto(sl, x, y, w, h, nombre, anchor, margen)
    for i, ln in enumerate(lineas):
        nivel = 0
        if isinstance(ln, tuple):
            ln, nivel = ln
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(espacio)
        # prefijos: "~" = nota en cursiva gris; "^" = conclusión en verde y negrita
        estilo = ln[:1] if ln[:1] in ("~", "^") else ""
        if estilo:
            ln = ln[1:]
        partes(p, ln, size - 2 * nivel, {"~": GRIS, "^": VERDE}.get(estilo, color), font)
        for r in p.runs:
            if estilo == "~":
                r.font.italic = True
            elif estilo == "^":
                r.font.bold = True
        if bullets:
            vineta(p, nivel)
    return tf


def rect(sl, x, y, w, h, relleno, borde=None, redondo=True, nombre=None, sombra=False):
    forma = MSO_SHAPE.ROUNDED_RECTANGLE if redondo else MSO_SHAPE.RECTANGLE
    s = sl.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if redondo:
        s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = relleno
    if borde is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = borde
        s.line.width = Pt(1.25)
    if not sombra:
        s.shadow.inherit = False
    if nombre:
        s.name = nombre
    return s


def tarjeta(sl, x, y, w, h, titulo, cuerpo, tono="azul", size=15, nombre=None):
    """Recuadro con fondo suave y encabezado en color (equivale a los block de Beamer)."""
    fondo, color = {"azul": (AZUL_CLARO, AZUL), "verde": (VERDE_CLARO, VERDE), "rojo": (ROJO_CLARO, ROJO),
                    "gris": (GRIS_CLARO, AZUL_OSC)}[tono]
    rect(sl, x, y, w, h, fondo, nombre=nombre)
    texto(sl, x + 0.2, y + 0.12, w - 0.4, 0.45, [titulo], size=size + 2, color=color, font=TITULO_F)
    lineas = cuerpo if isinstance(cuerpo, list) else [cuerpo]
    texto(sl, x + 0.2, y + 0.6, w - 0.4, h - 0.7, lineas, size=size, espacio=4)


def circulo(sl, x, y, d, etiqueta, relleno=AZUL, color=BLANCO, size=16):
    c = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = relleno
    c.line.fill.background()
    c.shadow.inherit = False
    tf = c.text_frame
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, lado, 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, etiqueta, size=size, bold=True, color=color, font=TITULO_F)
    return c


def flecha(sl, x1, y1, x2, y2, color=GRIS):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(1.5)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    return c


def tabla(sl, x, y, w, filas, anchos, size=14, alto_fila=0.4, colores=None, negrita_col0=False,
          enc_colores=None, fondo_filas=None, fondo_cols=None):
    """filas[0] es el encabezado. colores: dict (fila, col) -> RGBColor del texto.
    enc_colores: color de fondo del encabezado por columna; fondo_filas / fondo_cols: dict índice -> fondo."""
    nf, nc = len(filas), len(filas[0])
    gf = sl.shapes.add_table(nf, nc, Inches(x), Inches(y), Inches(w), Inches(alto_fila * nf))
    t = gf.table
    # sin estilo de tabla con bandas: colores puestos a mano
    tblPr = t._tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "0")
    for j, a in enumerate(anchos):
        t.columns[j].width = Inches(a)
    for i in range(nf):
        t.rows[i].height = Inches(alto_fila)
        for j in range(nc):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = enc_colores[j] if enc_colores else AZUL
            elif fondo_filas and i in fondo_filas:
                c.fill.fore_color.rgb = fondo_filas[i]
            elif fondo_cols and j in fondo_cols:
                c.fill.fore_color.rgb = fondo_cols[j]
            else:
                c.fill.fore_color.rgb = BLANCO if i % 2 else GRIS_CLARO
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            val = filas[i][j]
            if i == 0:
                partes(p, val, size, BLANCO)
                for r in p.runs:
                    r.font.bold = True
            else:
                col = (colores or {}).get((i, j), TINTA)
                partes(p, val, size, col)
                if negrita_col0 and j == 0:
                    for r in p.runs:
                        r.font.bold = True
    return t


def diapositiva(n, titulo, notas, oscura=False):
    sl = prs.slides.add_slide(VACIA)
    fondo = sl.background.fill
    fondo.solid()
    fondo.fore_color.rgb = AZUL_OSC if oscura else BLANCO
    if titulo:
        # motivo: el número de la diapositiva en un círculo junto al título
        circulo(sl, 0.6, 0.48, 0.62, str(n), relleno=BLANCO if oscura else AZUL,
                color=AZUL_OSC if oscura else BLANCO, size=20)
        texto(sl, 1.42, 0.38, 11.3, 0.85, [titulo], size=30, color=BLANCO if oscura else AZUL_OSC,
              font=TITULO_F, anchor=MSO_ANCHOR.MIDDLE, nombre="Título")
        sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    if n:
        texto(sl, 11.9, 6.95, 0.9, 0.35, [f"{n}/{TOTAL - 1}"], size=11,
              color=RGBColor(0xB8, 0xC4, 0xD0) if oscura else GRIS, align=PP_ALIGN.RIGHT)
    sl.notes_slide.notes_text_frame.text = notas.strip()
    return sl


# ---------------------------------------------------------------- portada
sl = diapositiva(0, None, """
PORTADA (0:00 — 40 s)

Decir:
«Buenos días. Mi tema es cómo saber si un programa escrito por una inteligencia artificial está bien.
Lo probé en un equipo de monitoreo de un tablero eléctrico, hecho con una ESP32 y FreeRTOS.
Estos siete círculos son los siete métodos de revisión que comparé. Los azules leen el código sin ejecutarlo, los verdes lo prueban en el simulador Wokwi y el rojo es una persona revisando con una lista de errores típicos.
La pregunta es: ¿cuál de estos métodos encuentra cada error que comete la IA? Al final verán que el rojo fue el único que encontró todos los errores de tiempo real.»

Mientras hablas de los círculos, señálalos por grupos (azules, verdes, rojo); la leyenda de la derecha repite los colores.

Si preguntan por una palabra:
• Firmware: el programa que vive dentro del equipo (aquí, dentro de la ESP32).
• Por capas: varios métodos de revisión, uno tras otro, como filtros.
• Nodo: un equipo pequeño que mide y avisa (el monitor del tablero).
• FreeRTOS: el «organizador» que reparte el procesador entre tareas; lo urgente va primero.
• ESP32: el chip (microcontrolador) que ejecuta el programa.

Los siete métodos, en una línea cada uno:
1 Compilar: traduce el código a lenguaje de máquina y avisa si algo está mal escrito.
2 cppcheck: lee el código sin ejecutarlo y busca errores comunes.
3 clang-tidy: otro lector automático, más de estilo y buenas prácticas.
4 MISRA: revisar contra un reglamento de buenas prácticas de autos e industria.
5 Simular: hacer correr el programa en un equipo virtual (Wokwi).
6 Medir: tomar tiempos y memoria mientras corre la simulación.
7 Manual: una persona lee el código con una lista de errores típicos.

Recordatorio: antes de empezar, la versión corregida ya está compilada y corriendo en Wokwi, con la huella comprobada, el potenciómetro abajo y la NTC a temperatura ambiente.
""", oscura=True)
texto(sl, 0.8, 1.2, 11.7, 1.9, ["¿Cómo saber si el firmware escrito por una IA está bien?"], size=40,
      color=BLANCO, font=TITULO_F)
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
texto(sl, 0.8, 3.05, 11.7, 0.6, ["Verificación por capas en un nodo FreeRTOS con ESP32 (Tema 6)"], size=22,
      color=RGBColor(0xBF, 0xD7, 0xEE))
# siete círculos: los siete métodos de revisión, motivo de toda la presentación
metodos = ["Compilar", "cppcheck", "clang-tidy", "MISRA", "Simular", "Medir", "Manual"]
tonos = [AZUL] * 4 + [VERDE] * 2 + [ROJO]
for i, (m, tono) in enumerate(zip(metodos, tonos)):
    cx = 0.8 + i * 1.18
    circulo(sl, cx, 4.0, 0.55, str(i + 1), relleno=tono, size=16)
    texto(sl, cx - 0.3, 4.6, 1.15, 0.35, [m], size=12, color=RGBColor(0xBF, 0xD7, 0xEE), align=PP_ALIGN.CENTER)
# leyenda de colores a la derecha de los círculos (se repiten en las diapositivas 3 y 7)
leyenda = [(AZUL, "Leen el código, sin ejecutarlo"), (VERDE, "En el simulador Wokwi"),
           (ROJO, "Una persona, con una lista de errores")]
for k, (tono, etq) in enumerate(leyenda):
    y = 3.95 + k * 0.38
    circulo(sl, 9.0, y + 0.06, 0.22, "", relleno=tono)
    sl.shapes[-1].line.color.rgb = RGBColor(0xBF, 0xD7, 0xEE)
    sl.shapes[-1].line.width = Pt(0.75)
    texto(sl, 9.32, y, 3.5, 0.34, [etq], size=13, color=RGBColor(0xBF, 0xD7, 0xEE), anchor=MSO_ANCHOR.MIDDLE)
texto(sl, 0.8, 5.35, 11.7, 1.6, [
    "**Efraín Adolfo Alvarado Plasencia**",
    "Diseño Electrónico y Sistemas Embebidos — Tutor: Ing. Juan Diego Belesaca, MsC.",
    "Maestría en Ciencias de la Ingeniería Eléctrica, Cohorte IV — Universidad de Cuenca · 30 de noviembre de 2026",
], size=15, color=BLANCO, espacio=3)

# ---------------------------------------------------------------- 1
sl = diapositiva(1, "El problema y la pregunta", """
1. EL PROBLEMA Y LA PREGUNTA (llegar en 0:40 — durar 1 min)

Decir:
«Hoy una IA ya puede escribir el programa de un equipo electrónico. Pero la IA no prueba lo que escribe: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.
Por eso sus errores son traicioneros: el programa arranca, parece funcionar en una prueba sencilla y aun así está mal. Abajo están los errores típicos de este tipo de programas; los vamos a volver a ver en la segunda ronda.
Entonces la pregunta es: ¿qué método de revisión encuentra cada error? Y la respuesta no es una opinión: está medida en el simulador Wokwi y todo el registro está guardado en el repositorio.»

Qué señalar: las tres viñetas, el recuadro azul de la pregunta y la franja roja de abajo.

Si preguntan:
• «Escribe lo más probable»: la IA arma el texto que, según lo que aprendió, suele venir después. No razona como un ingeniero que prueba.
• «Todo está en el repositorio»: registros de consola, capturas, scripts y el programa original de la IA están en git; cualquiera puede repetir las pruebas.
""")
texto(sl, 0.7, 1.6, 6.6, 3.6, [
    "Hoy una IA puede escribir el programa de un equipo electrónico.",
    "Pero **no lo prueba**: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.",
    "Sus errores suelen **pasar desapercibidos**: el programa funciona en una prueba sencilla y aun así está mal.",
], size=20, bullets=True, espacio=14)
rect(sl, 7.8, 1.6, 4.85, 2.75, AZUL, nombre="Pregunta")
texto(sl, 8.15, 1.78, 4.2, 0.45, ["PREGUNTA"], size=14, color=RGBColor(0xBF, 0xD7, 0xEE))
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
texto(sl, 8.15, 2.25, 4.2, 2.0, ["¿Qué **método de revisión** encuentra cada error del programa escrito por la IA?"],
      size=24, color=BLANCO, font=TITULO_F)
texto(sl, 7.8, 4.45, 4.85, 0.7, ["Respondida con pruebas en el simulador Wokwi; todo el registro está en el repositorio."],
      size=14, color=GRIS)
texto(sl, 0.6, 5.3, 12.1, 0.4, ["**Errores típicos que compilan y parecen funcionar** (se prueban en la Ronda 2):"],
      size=15, color=ROJO)
errores = ["I1 · Usar una función antigua", "I2 · Función prohibida en una interrupción",
           "I3 · Algo compartido sin candado", "I4 · Una espera que se atrasa", "I5 · Dejar muy poca memoria"]
for k, e in enumerate(errores):
    x = 0.6 + k * 2.45
    rect(sl, x, 5.78, 2.3, 0.82, ROJO_CLARO, borde=ROJO)
    texto(sl, x + 0.08, 5.78, 2.14, 0.82, [e], size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, espacio=0)

# ---------------------------------------------------------------- 2
sl = diapositiva(2, "El caso: nodo de monitoreo del tablero", """
2. EL CASO (llegar en 1:40 — durar 1 min 15 s)

Decir:
«Este es el equipo que usé: vigila un tablero eléctrico. Entra la corriente, que aquí la simula un potenciómetro; la temperatura, con un sensor NTC; y un pulsador para que el operador reconozca la alarma. Si la corriente pasa de 15 amperios se enciende un LED de alarma; si la temperatura pasa de 40 grados, un ventilador; y cada segundo se imprime un panel en la consola.
El programa tiene cuatro tareas, y FreeRTOS reparte el procesador por prioridad: primero la alarma, luego la corriente cada 100 milisegundos, después la temperatura y el panel cada segundo. Se comunican con una cola, que es como un buzón, y con un candado para que dos tareas no escriban a la vez en la consola.
Dos cosas del método: el programa de la Práctica 5, ya revisado en clase, sirve de referencia para comparar; y el diseño y mis predicciones los guardé en git antes de usar la IA, para no acomodar los resultados después.»

Si preguntan:
• NTC: resistencia que cambia con la temperatura (al calentarse, baja su resistencia).
• Relé: interruptor que maneja el chip; aquí enciende el ventilador.
• Prioridad: si dos tareas quieren el procesador a la vez, gana la de número más alto.
• Cola: buzón de 10 lugares; corriente y temperatura dejan ahí sus lecturas y el panel las recoge (sale en D3).
• Candado (mutex): solo una tarea a la vez escribe en la consola (sale en I3).
• Interrupción: el pulsador corta lo que se esté haciendo y despierta a T_alarma con un aviso (sale en I2).
• «Guardado antes»: las hipótesis quedaron en git antes de usar la IA; por eso puedo decir «mi predicción falló».
""")
entradas = ["Potenciómetro\n(corriente)", "Sensor NTC\n(temperatura)", "Pulsador\n(reconocer alarma)"]
salidas = ["LED alarma\n> 15 A", "Ventilador\n> 40 °C", "Consola\n(panel cada 1 s)"]


def bloque(sl, x, y, w, h, etiqueta, relleno, color=TINTA, size=14, bold=False):
    s = rect(sl, x, y, w, h, relleno, borde=AZUL)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for lado in ("margin_left", "margin_right"):
        setattr(tf, lado, Inches(0.05))
    for k, linea in enumerate(etiqueta.split("\n")):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        run(p, linea, size=size if k == 0 else size - 2, bold=(k == 0) or bold, color=color)
    return s


for k, e in enumerate(entradas):
    y = 1.85 + k * 1.25
    bloque(sl, 0.6, y, 1.9, 0.95, e, AZUL_CLARO)
    flecha(sl, 2.5, y + 0.475, 3.0, 3.3 + (k - 1) * 0.6)
bloque(sl, 3.0, 2.2, 1.55, 2.2, "ESP32\n+ FreeRTOS\n(4 tareas)", AZUL, color=BLANCO, size=16)
for k, s_ in enumerate(salidas):
    y = 1.85 + k * 1.25
    flecha(sl, 4.55, 3.3 + (k - 1) * 0.6, 5.05, y + 0.475)
    bloque(sl, 5.05, y, 1.9, 0.95, s_, AZUL_CLARO)
tabla(sl, 7.45, 1.85, 5.25, [
    ["Tarea", "Prioridad", "Trabaja"],
    ["T_alarma", "4 (máx.)", "al pulsar"],
    ["T_corriente", "3", "cada 100 ms"],
    ["T_temperatura", "2", "cada 1000 ms"],
    ["T_panel", "1 (mín.)", "cada 1000 ms"],
], [1.95, 1.4, 1.9], size=14, alto_fila=0.42)
texto(sl, 7.45, 4.1, 5.25, 2.75, [
    "**FreeRTOS** reparte el procesador: lo urgente primero.",
    "Se comunican con una **cola** (buzón de 10 lugares) y un **candado** para la consola.",
    "**Referencia**: el programa de la Práctica 5, ya revisado en clase.",
    "El diseño y las predicciones se **guardaron antes** de usar la IA.",
], size=16, bullets=True, espacio=6)

# ---------------------------------------------------------------- 3
sl = diapositiva(3, "Método: siete formas de revisar, dos rondas", """
3. MÉTODO (llegar en 2:55 — durar 1 min 30 s)

Decir:
«Comparé siete formas de revisar un programa, de la más barata a la más cara. Las cuatro azules leen el código sin ejecutarlo: el compilador, dos programas revisores, cppcheck y clang-tidy, y las reglas MISRA, que son un reglamento de buenas prácticas de la industria automotriz. Las corre un script, en segundos. Las dos verdes ejecutan el programa en el simulador Wokwi: simular y medir tiempos y memoria. Y la roja es una persona revisando con una lista de errores típicos.
A la IA le di once requisitos que dicen qué debe hacer el equipo, no cómo programarlo; a propósito no le dije qué funciones usar. Se los pasé a Claude Opus 5.5 en una conversación nueva, y su programa se guardó sin tocar.
Hubo dos rondas. En la primera revisé el programa de la IA tal cual. En la segunda le metí a propósito seis errores típicos, uno a la vez, como cuando se prueba un relé de protección inyectándole una falla conocida. En las dos rondas anoté qué método encontró primero cada error.»

Qué hace cada método (por si preguntan):
1 Compilar: traduce a lenguaje de máquina; avisa si algo está mal escrito o es antiguo.
2 cppcheck: busca errores comunes (variables sin valor inicial, salirse de una lista…).
3 clang-tidy: busca malas prácticas; sobre todo estilo.
4 MISRA: reglamento de autos e industria; p. ej., comprobar lo que devuelve cada función.
5 Simular: hacer funcionar el equipo en Wokwi (perilla, pulsador, temperatura).
6 Medir: tiempo de respuesta, memoria sobrante de cada tarea y paneles mezclados.
7 Manual: lista de errores típicos: ¿FromISR en la interrupción? ¿candado en lo compartido? ¿alcanza la memoria?

Si preguntan:
• ¿Por qué a la versión corregida? Para que cada error inyectado sea el único presente.
• ¿Por qué uno a la vez? Es un experimento controlado: se cambia una sola cosa por prueba.
• «Sin herramientas»: la IA no podía compilar ni probar su código.
• El programa original de la IA está en la carpeta ia/ y la conversación completa en la bitácora de prompts.
""")
grupos = [("Leen el código, sin ejecutarlo", 0, 4, AZUL, AZUL_CLARO), ("En Wokwi", 4, 6, VERDE, VERDE_CLARO),
          ("Una persona", 6, 7, ROJO, ROJO_CLARO)]
nombres = ["Compilar", "cppcheck", "clang-tidy", "Reglas\nMISRA", "Simular", "Medir", "Revisión\nmanual"]
ancho, paso, x0 = 1.55, 1.7, 0.75
for etq, a, b, color, claro in grupos:
    texto(sl, x0 + a * paso, 1.5, (b - a) * paso - 0.15, 0.4, [etq], size=14, color=color,
          align=PP_ALIGN.CENTER)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    for i in range(a, b):
        x = x0 + i * paso
        rect(sl, x, 1.95, ancho, 1.35, claro, borde=color)
        circulo(sl, x + ancho / 2 - 0.22, 2.05, 0.44, str(i + 1), relleno=color, size=15)
        texto(sl, x, 2.53, ancho, 0.75, nombres[i].split("\n"), size=15, align=PP_ALIGN.CENTER, espacio=0,
              anchor=MSO_ANCHOR.MIDDLE)
x_fin = x0 + 6 * paso + ancho
flecha(sl, x0, 3.5, x_fin, 3.5, color=GRIS)
texto(sl, x0, 3.55, 4.0, 0.32, ["más rápido y barato"], size=12, color=GRIS, margen=0)
texto(sl, x_fin - 4.0, 3.55, 4.0, 0.32, ["más lento y caro"], size=12, color=GRIS, align=PP_ALIGN.RIGHT, margen=0)
tarjeta(sl, 0.75, 4.0, 5.8, 2.6, "Lo que recibió la IA (R1–R11)", [
    "Una descripción de **qué** debe hacer el equipo, no de **cómo** programarlo.",
    "Ej.: R10 pide responder al pulsador en menos de 50 ms.",
    "La recibió **Claude Opus 5.5** en una conversación nueva; su programa se guardó **sin tocar**.",
], tono="azul", size=16)
tarjeta(sl, 6.85, 4.0, 5.75, 2.6, "Dos rondas", [
    "**1.** Revisar el programa de la IA tal cual.",
    "**2.** Meterle a propósito **6 errores típicos** a la versión corregida, **uno a la vez**.",
    "Para cada error se anota **qué método lo encontró**.",
], tono="gris", size=16)

# ---------------------------------------------------------------- 4
sl = diapositiva(4, "Ronda 1: el programa de la IA pasa todo", """
4. RONDA 1 (llegar en 4:25 — durar 1 min 30 s)

Decir:
«Esta es la primera ronda. Las columnas son: mi programa de referencia, el de la IA tal cual y la versión corregida. Ninguno tiene avisos al compilar, y cppcheck no encuentra nada. clang-tidy y MISRA sí marcan cosas, pero todo es estilo o resultados que no se comprueban; los 17 de la corregida están justificados, por ejemplo el uso de printf, que los propios requisitos pedían.
En la simulación, las tres pasan: ningún panel mezclado, y la alarma responde en microsegundos, más de mil veces más rápido que el límite de 50 milisegundos.
Una sorpresa: yo predije que la IA usaría funciones antiguas del fabricante, y no lo hizo. Mi predicción falló, y lo dejo dicho.
O sea: si yo solo usara herramientas y simulación, daría este programa por bueno. Ninguna herramienta encontró un error de comportamiento. Lo interesante lo encontró la revisión manual.»

Cómo leer la tabla: la columna IA (sombreada) es la protagonista. «Avisos» = cuántas cosas marcó cada herramienta. µs = millonésimas de segundo; 50 ms = 50 000 µs.

Si preguntan:
• ¿Por qué 150, 149 y 135 paneles? Cada prueba a mano duró un poco distinto.
• «Aceptado con justificación»: se sabe que el aviso está y se explica por qué (MISRA desaconseja printf, pero los requisitos piden imprimir el panel).
• ¿Por qué la referencia muestra 24,0 fija? Su lectura de temperatura se perdía en la cola; la IA lo evitó (D3, siguiente diapositiva).
• «Resultado no comprobado»: como mandar a abrir un interruptor y no verificar que abrió.
• ¿Por qué la corregida responde más rápido? No se investigó; todas están muy por debajo de 50 ms.
""")
verde_real = {(8, 2): VERDE, (8, 3): VERDE, (5, 1): VERDE, (5, 2): VERDE, (5, 3): VERDE}
tabla(sl, 0.6, 1.55, 7.0, [
    ["Método", "Referencia", "IA", "Corregida"],
    ["Avisos al compilar", "0", "0", "0"],
    ["cppcheck", "0", "0", "0"],
    ["clang-tidy (estilo)", "18", "23", "0"],
    ["Avisos MISRA", "60", "78", "17 *"],
    ["Simulación", "pasa", "pasa", "pasa"],
    ["Paneles mezclados", "0/150", "0/149", "0/135"],
    ["Respuesta al pulsador (µs)", "19–38", "19–39", "6–20"],
    ["Temp. en el panel", "24,0 fija", "**real**", "real"],
], [2.9, 1.4, 1.3, 1.4], size=15, alto_fila=0.48, colores=verde_real, fondo_cols={2: AZUL_CLARO})
texto(sl, 0.6, 5.95, 7.0, 0.75, [
    "* Aceptados con justificación (p. ej. printf, que se pidió usar).",
    "Avisos = cuántas cosas marcó cada herramienta · µs = millonésimas de segundo.",
], size=12, color=GRIS, espacio=2)
texto(sl, 8.1, 1.55, 4.6, 5.0, [
    "Usó las funciones **actuales** del fabricante: mi predicción de que usaría funciones antiguas **falló**.",
    "Las herramientas solo vieron **estilo** y resultados no comprobados.",
    "Responde al pulsador en menos de 40 µs; el límite era 50 ms (**más de mil veces más**).",
    "Lo interesante lo encontró la **revisión manual** →",
], size=17, bullets=True, espacio=12)

# ---------------------------------------------------------------- 5
sl = diapositiva(5, "Hallazgo: la IA cambió el diseño y no avisó un efecto", """
5. HALLAZGO D3/D4 (llegar en 5:55 — durar 1 min 30 s)

Decir:
«El primer hallazgo tiene dos partes. D3: la IA cambió el diseño por su cuenta. Retrasó unos milisegundos el arranque de algunas tareas, para que no se despertaran todas juntas y no se perdiera la lectura de temperatura, que en mi referencia se perdía en la cola. Es como escalonar el arranque de varios motores. Lo avisó, y además es una mejora: el panel muestra la temperatura real, mientras que mi referencia se quedaba siempre en 24 grados.
D4: lo que no avisó fue el efecto secundario. Con ese retraso, el primer panel se imprime antes de la primera lectura, y sale 0.0 grados. Aquí arriba, el programa de la IA; abajo, la versión corregida, con 24.
La revisión manual lo predijo leyendo el código, y la simulación lo confirmó. Ninguna herramienta lo ve, porque no es un error de escritura: es un error de orden en el tiempo.»

Qué señalar: el recuadro rojo de la captura de arriba (0.0 C) y luego la de abajo (24.0 C).

Si preguntan:
• ¿Es grave D4? Es pequeño (un panel al encender), pero muestra que la IA no revisa las consecuencias de sus propios cambios; un registro u operador podría tomar ese 0.0 como real.
• ¿Por qué D3 es mejora si causó D4? Arregla un defecto real de la referencia; solo había que cuidar el arranque.
• ¿Cómo lo predijiste? Leyendo en qué orden arrancan las tareas.
• ¿Qué es «I (258)»? Milisegundos desde que se encendió el chip: el programa terminó de arrancar a los 258 ms.
• Retrasos usados por la IA: 20, 20 y 70 ms.
""")
tarjeta(sl, 0.6, 1.55, 5.6, 2.2, "D3 · Cambio de diseño (avisado)", [
    "Retrasó unos milisegundos el arranque de algunas tareas para no perder la temperatura.",
    "Es una mejora: el panel muestra **60,9 °C**; la referencia, siempre 24,0 °C.",
], tono="verde", size=15)
tarjeta(sl, 0.6, 3.95, 5.6, 2.55, "D4 · Efecto no avisado", [
    "El primer panel se imprime **antes** de la primera lectura: muestra **0.0 C**.",
    "La revisión manual lo **predijo** leyendo el código; la simulación lo **confirmó**. Ninguna herramienta lo ve: es un error de **orden en el tiempo**.",
], tono="rojo", size=15)
fx, fy, fw = 6.75, 1.85, 5.95
esc = fw / 660                      # pulgadas por píxel de la figura (660 x 276 px)
alto_fig = 276 * esc
pic = sl.shapes.add_picture(str(FIGURA), Inches(fx), Inches(fy), Inches(fw), Inches(alto_fig))
pic.name = "Arranque D4"
pic.line.color.rgb = RGBColor(0xC9, 0xD2, 0xDB)
pic.line.width = Pt(1)


def marco(sl, x, y, w, h, color, grosor=2.25):
    m = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    m.fill.background()
    m.line.color.rgb = color
    m.line.width = Pt(grosor)
    m.shadow.inherit = False
    return m


def etiqueta(sl, x, y, w, h, txt, relleno):
    s = rect(sl, x, y, w, h, relleno)
    tf = s.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, lado, 0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, txt, size=13, bold=True, color=BLANCO)


# recuadros sobre la línea de temperatura de cada captura (coordenadas en píxeles de la figura)
marco(sl, fx + 1 * esc, fy + 65 * esc, 194 * esc, 27 * esc, ROJO, grosor=1.75)
marco(sl, fx + 1 * esc, fy + 205 * esc, 202 * esc, 27 * esc, VERDE, grosor=1.5)
etiqueta(sl, fx + 505 * esc, fy + 8 * esc, 145 * esc, 32 * esc, "IA", ROJO)
etiqueta(sl, fx + 505 * esc, fy + 148 * esc, 145 * esc, 32 * esc, "Corregida", VERDE)
texto(sl, fx, fy + alto_fig + 0.15, fw, 0.7,
      ["Arriba: programa de la IA, **0.0 C**. Abajo: versión corregida, 24.0 C."], size=14, color=GRIS)

# ---------------------------------------------------------------- 6
sl = diapositiva(6, "Hallazgo: una explicación falsa de la IA", """
6. HALLAZGO D5 (llegar en 7:25 — durar 1 min 30 s)

Decir:
«El segundo hallazgo es distinto: no es un error del programa, es una explicación falsa. La IA escribió que la función que lee los sensores no es segura si la usan varias tareas a la vez, y que eso lo dice la documentación del fabricante. Por eso le puso un candado.
Pero la documentación oficial dice lo contrario: esa función está garantizada como segura. El candado no hace daño; lo que es falso es la afirmación, y viene con una cita que suena creíble. A esto se le llama alucinación.
Y lo digo con honestidad: mi primera revisión se lo creyó. Llegué a anotar un fallo en mi propia referencia por no tener ese candado. Lo descubrí solo cuando fui a leer la documentación que la IA citaba.
Lo peligroso es el caso al revés: que la IA diga que algo es seguro cuando no lo es. Por eso la lección es: todo lo que la IA diga que está en la documentación, se comprueba en la documentación.»

Si preguntan:
• ¿La IA mintió? No tiene intención: produjo una explicación creíble con una cita que no comprobó.
• ¿Por qué importa si el candado no hace daño? Por el caso al revés (faltaría un candado necesario) y porque la cita me convenció a mí.
• Thread-safe: «seguro para que varias tareas lo usen a la vez».
• La función es adc_oneshot_read(); la fuente es la documentación oficial de ESP-IDF v5.5.
• Alucinación: cuando una IA produce información creíble pero falsa.
""")
tarjeta(sl, 0.6, 1.55, 6.0, 2.35, "Lo que escribió la IA (D5)",
        "«La función que lee los sensores **no es segura** si la usan varias tareas a la vez (lo dice la "
        "documentación del fabricante)». Por eso le puso un **candado** (mutex).", tono="azul", size=16)
tarjeta(sl, 0.6, 4.1, 6.0, 2.35, "Lo que dice la documentación oficial", [
    "Esa función está **garantizada como segura** para varias tareas, sin candados adicionales.",
    "~Fuente: documentación oficial ESP-IDF v5.5, lectura del ADC en modo oneshot.",
], tono="verde", size=16)
for y_, simb, tono in ((1.67, "✗", ROJO), (4.22, "✓", VERDE)):
    circulo(sl, 5.98, y_, 0.46, simb, relleno=tono, size=18)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.name = "Segoe UI Symbol"
texto(sl, 7.0, 1.55, 5.7, 2.95, [
    "El candado no hace daño; la **afirmación es falsa**.",
    "Ninguna herramienta puede verlo: el programa funciona.",
    "Mi primera revisión **se lo creyó**: llegué a anotar un fallo falso en la referencia.",
    "Se descubrió solo al **leer la documentación**.",
    "Esto se llama **alucinación**: la IA produce algo creíble pero falso.",
], size=16, bullets=True, espacio=7)
tarjeta(sl, 7.0, 4.7, 5.7, 1.75, "Lección",
        "Todo lo que la IA diga que «está en la documentación» se comprueba en la documentación.",
        tono="rojo", size=16)

# ---------------------------------------------------------------- 7
sl = diapositiva(7, "Ronda 2: seis errores metidos a propósito", """
7. RONDA 2 (llegar en 8:55 — durar 1 min 30 s)

Decir:
«En la segunda ronda le metí a propósito seis errores típicos a la versión corregida, uno a la vez. Cada fila es un error y cada columna un método; "Sí" en verde quiere decir que ese método lo encontró.
I1 mezcla la forma antigua y la nueva de leer los sensores: el compilador da solo un aviso, y en la simulación el equipo se reinicia sin parar. I6 no comprueba si un dato entró en el buzón: lo encontró MISRA.
Pero los otros cuatro, de I2 a I5, son errores de tiempo real: una función prohibida dentro de una interrupción, el panel sin candado, una espera que se va atrasando y muy poca memoria. Ninguna herramienta los vio, y también pasaron la simulación.
El resultado: cppcheck y clang-tidy, cero de seis. El compilador y MISRA, uno cada uno. Solo la revisión manual los encontró todos. Y lo digo también: mis predicciones fallaron en I3, I4 e I5, porque yo esperaba que la simulación los mostrara.»

Los seis errores, en una línea (están en la carpeta inyecciones/, cada uno con su .diff):
I1 función antigua de los sensores mezclada con la nueva → ADC: CONFLICT! y reinicio en bucle (19 en 30 s).
I2 xTaskNotify sin FromISR dentro de la interrupción del pulsador.
I3 el panel imprime sin candado: los textos se podrían mezclar.
I4 vTaskDelay en vez de vTaskDelayUntil: el ritmo se va corriendo.
I5 memoria de trabajo (stack) del panel reducida a 1024 bytes: sobran 52.
I6 no se revisa si el dato entró en la cola (MISRA, regla 17.7).

Si preguntan:
• Stack: la memoria de trabajo de cada tarea, como la mesa donde apoya sus papeles.
• vTaskDelay vs vTaskDelayUntil: «100 ms después de terminar» vs «a las 0, 100, 200 ms», como un reloj de pared.
• La raya (—) de I6 en Simular: no se evaluó en la simulación.
• Colores de los encabezados: los mismos de la portada (azul = leen el código, verde = simulador, rojo = persona).
""")
SI, NO = "Sí", "No"
filas = [
    ["Error introducido", "Compilar", "cppcheck y clang-tidy", "MISRA", "Simular", "Manual"],
    ["I1  Función antigua (sensores)", "aviso", NO, NO, "Sí (reinicia)", SI],
    ["I2  Falta FromISR", NO, NO, NO, NO, SI],
    ["I3  Panel sin candado (mutex)", NO, NO, NO, NO, SI],
    ["I4  Espera que se atrasa (vTaskDelay)", NO, NO, NO, NO, SI],
    ["I5  Poca memoria (panel)", NO, NO, NO, "No (52 B libres)", SI],
    ["I6  Dato sin comprobar", NO, NO, SI, "—", SI],
]
col = {}
for i in range(1, len(filas)):
    for j in range(1, 6):
        v = filas[i][j]
        col[(i, j)] = VERDE if v.startswith("Sí") else ROJO if v.startswith("No") else GRIS
TINTE_TR = RGBColor(0xFB, 0xEE, 0xEE)   # filas de tiempo real (I2 a I5)
t = tabla(sl, 0.6, 1.5, 12.1, filas, [4.35, 1.2, 2.25, 1.15, 2.0, 1.15], size=15, alto_fila=0.47, colores=col,
          enc_colores=[AZUL_OSC, AZUL, AZUL, AZUL, VERDE, ROJO],
          fondo_filas={2: TINTE_TR, 3: TINTE_TR, 4: TINTE_TR, 5: TINTE_TR})
for i in range(1, len(filas)):
    for j in range(1, 6):
        if filas[i][j].startswith("Sí"):
            for r in t.cell(i, j).text_frame.paragraphs[0].runs:
                r.font.bold = True
texto(sl, 0.6, 4.85, 12.1, 0.32, [
    "Filas rosadas = errores de **tiempo real** (I2 a I5) · Sí = ese método lo encontró · — = no se evaluó"],
    size=12, color=GRIS)
cifras = [("0 de 6", "cppcheck y clang-tidy", ROJO, ROJO_CLARO), ("1 de 6", "compilar", AZUL, AZUL_CLARO),
          ("1 de 6", "reglas MISRA", AZUL, AZUL_CLARO), ("6 de 6", "revisión manual", VERDE, VERDE_CLARO)]
for k, (num, etq, color, claro) in enumerate(cifras):
    x = 0.6 + k * 3.1
    rect(sl, x, 5.3, 2.8, 1.15, claro)
    texto(sl, x, 5.3, 2.8, 0.7, [num], size=32, color=color, font=TITULO_F, align=PP_ALIGN.CENTER)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x, 5.98, 2.8, 0.4, [etq], size=14, color=TINTA, align=PP_ALIGN.CENTER)
texto(sl, 0.6, 6.52, 11.2, 0.42,
      ["Los cuatro errores de **tiempo real** (I2 a I5) pasaron también la **simulación**."], size=15, color=TINTA)

# ---------------------------------------------------------------- 8
sl = diapositiva(8, "¿Por qué la simulación no los vio?", """
8. ¿POR QUÉ LA SIMULACIÓN NO LOS VIO? (llegar en 10:25 — durar 1 min 30 s)

Decir:
«¿Por qué la simulación no los vio? Porque una simulación solo prueba las situaciones que uno provoca, y estos errores dependen de coincidencias o de márgenes.
I2 funciona por casualidad: con un solo pulsador casi nunca coincide con nada, pero la documentación lo prohíbe. I3 solo mezcla el texto si la alarma cae en los 17 milisegundos de cada segundo en que se imprime el panel: menos del 2 % del tiempo. I4 no se nota porque la tarea trabaja tan poco que el atraso no alcanza a acumularse. Y a I5 le sobran solo 52 bytes de memoria: es como un interruptor dimensionado al 95 % de la carga; hoy no dispara, mañana sí.
En resumen: pasan una prueba sencilla y aun así están mal.»

Idea de fondo: es como una falla intermitente; solo aparece cuando coinciden dos condiciones. Dijkstra: «las pruebas pueden mostrar la presencia de errores, nunca su ausencia».

Si preguntan:
• ¿Entonces la simulación no sirve? Sí: para confirmar y medir lo que ya se sospecha (I1, D4 e I5).
• ¿Cómo los habrías visto? Pruebas de estrés (mucha carga y muchas alarmas), equipo real, trazas tipo SystemView y detección de desbordamiento de memoria.
• Tick: la unidad de tiempo de FreeRTOS; aquí, 1 ms. La tarea trabaja microsegundos y vuelve a esperar en el mismo tick.
• I2: una función normal dentro de una interrupción puede desordenar a FreeRTOS si coincide con un cambio de tarea.
""")
casos = [
    ("I2 · Falta FromISR", "Funciona **por casualidad** en este caso sencillo; la documentación lo prohíbe y puede fallar con más carga.",
     "~Para verlo haría falta… más interrupciones y más carga."),
    ("I3 · Panel sin candado", "El texto solo se mezcla si la alarma llega mientras se imprime el panel: **17 ms de cada 1000**, menos del 2 %. 60 paneles, 0 mezclados.",
     "~Para verlo haría falta… muchas más alarmas (prueba de estrés)."),
    ("I4 · Espera que se atrasa", "La tarea trabaja muy poco antes de volver a esperar: con esta carga **no se nota** el atraso.",
     "~Para verlo haría falta… una tarea que trabaje más tiempo."),
    ("I5 · Poca memoria", "Se midió: de 1024 bytes le sobran **52** (5 %). Funciona… al límite.",
     "~Para verlo haría falta… un mensaje un poco más largo."),
]
for k, (tit, cuerpo, falta) in enumerate(casos):
    x = 0.6 + (k % 2) * 6.15
    y = 1.5 + (k // 2) * 2.2
    tarjeta(sl, x, y, 5.95, 2.05, tit, [cuerpo, falta], tono="azul", size=15)
rect(sl, 0.6, 6.0, 12.1, 0.75, AZUL_OSC)
texto(sl, 0.6, 6.0, 12.1, 0.75, ["Pasan una prueba sencilla y aun así están mal."], size=22, color=BLANCO,
      font=TITULO_F, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True

# ---------------------------------------------------------------- 9
sl = diapositiva(9, "Demostración en vivo (Wokwi)", """
9. DEMOSTRACIÓN EN VIVO (llegar en 11:55 — 15 s aquí, luego 5 min en VS Code)

Decir:
«Ahora lo voy a mostrar en vivo, en tres partes. Primero, la versión corregida funcionando. Segundo, el error I1, que sí ve la simulación. Y tercero, el error I2, que solo encuentra una persona revisando. Antes de cada prueba compruebo la huella del programa, porque el simulador no siempre carga la versión nueva; me pasó en las pruebas y por eso descarté dos capturas.»

Al volver de la demo: «Volvemos a la presentación. Para cerrar, las limitaciones del trabajo.»

TRUCOS: Alt+Tab para ir a VS Code y volver. Si saliste de la presentación con Esc, Mayús+F5 retoma desde la diapositiva actual. Ctrl + + agranda la letra en VS Code (Ctrl+0 la restablece). Entre la Parte 1 y la 2, solo parar el simulador con ■, no cerrarlo.

PARTE 1 — versión corregida (≈ 2 min):
1) Señalar «ELF file SHA256:»: la huella coincide con la del programa compilado.
2) Potenciómetro al máximo (se ARRASTRA en círculo): LED rojo, «Corriente: 20.0 A», «AVISO: sobrecorriente».
3) Bajarlo: el LED SIGUE encendido («solo lo apaga el operador»).
4) Pulsador: «Alarma reconocida, latencia: NN us» y el LED se apaga.
5) NTC (clic → deslizador) a 60 °C: «Temperatura: 60.x C» y «Rele ventilador: ENCENDIDO». «Es la mejora D3 funcionando.»

PARTE 2 — I1, función antigua (≈ 2 min):
1) Parar el simulador (■). En la terminal powershell (la del +, no la Wokwi Terminal):
   powershell -ExecutionPolicy Bypass -File .\\scripts\\demo_variante.ps1 I1
2) Mientras compila (~30 s): «esta versión mezcla la forma antigua de leer los sensores con la nueva».
3) Señalar el aviso amarillo: compila bien, con un solo aviso.
4) F1 → Wokwi: Start Simulator; comprobar la huella.
5) Señalar «ADC: CONFLICT!», «abort()» y el reinicio en bucle. «Este error sí lo ve la simulación.»
   (Si las líneas marcan miles de ms, como I (16685), es un rearranque del bucle.)
PLAN B: abrir docs/evidencia/ronda2/I1/serial-20261126-143145.log (19 reinicios en 30 s).

PARTE 3 — I2, revisión manual (≈ 1 min):
1) Get-Content -Encoding UTF8 inyecciones\\I2_notify_sin_fromisr.diff
2) Señalar: xTaskNotifyFromISR pasó a ser xTaskNotify dentro de la interrupción.
3) Select-String -Encoding UTF8 -Path inyecciones\\I2_notify_sin_fromisr.c -Pattern 'IRAM_ATTR','xTaskNotify'
   Línea 186: isr_pulsador (empieza la interrupción). Línea 195: xTaskNotify sin FromISR.
   «Ninguna herramienta lo vio, ni la simulación. Una persona con una lista lo ve en una línea.»
PLAN B: mostrar la pestaña del .diff que dejaste abierta.

Si algo falla: plan B, no arreglar nada en vivo. Al final (sin público): demo_variante.ps1 base.
""")
demos = [
    ("1", "Versión corregida|≈ 2 min", "Corriente alta → LED y aviso; pulsador → «Alarma reconocida» en microsegundos; 60 °C → relé encendido.",
     "→ El equipo funciona.", VERDE, VERDE_CLARO),
    ("2", "I1: función antigua|≈ 2 min", "Compila con un simple aviso… y al encender: ADC: CONFLICT! y el equipo **se reinicia sin parar**.",
     "→ Un error que sí ve la simulación.", AZUL, AZUL_CLARO),
    ("3", "Revisión manual|≈ 1 min", "Buscar la palabra FromISR en I2: lo que ninguna herramienta vio, encontrado en una línea.",
     "→ Un error que solo ve una persona.", ROJO, ROJO_CLARO),
]
for k, (num, tit, cuerpo, demuestra, color, claro) in enumerate(demos):
    x = 0.6 + k * 4.1
    rect(sl, x, 1.55, 3.85, 3.55, claro)
    circulo(sl, x + 0.25, 1.75, 0.6, num, relleno=color, size=20)
    nombre_, tiempo_ = tit.split("|")
    texto(sl, x + 1.0, 1.65, 2.75, 0.85, [nombre_, "~" + tiempo_], size=17, color=color, font=TITULO_F,
          anchor=MSO_ANCHOR.MIDDLE, espacio=0)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x + 0.25, 2.6, 3.4, 2.45, [cuerpo, demuestra], size=17, espacio=10)
    p_dem = sl.shapes[-1].text_frame.paragraphs[1]
    for r in p_dem.runs:
        r.font.bold = True
        r.font.color.rgb = color
rect(sl, 0.6, 5.35, 12.1, 1.0, GRIS_CLARO)
texto(sl, 0.85, 5.35, 11.6, 1.0, [
    "Antes de cada prueba se comprueba la **huella del programa** (ELF file SHA256): el simulador no siempre carga "
    "la versión nueva. **Si la huella no coincide, se para y se vuelve a arrancar.**"],
    size=16, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 10
sl = diapositiva(10, "Limitaciones", """
10. LIMITACIONES (llegar en 12:10 — durar 1 min)

Decir:
«Estas son las limitaciones. Se agotó la cuota de pruebas automáticas de Wokwi, así que probé a mano, siempre con la misma secuencia. El simulador no siempre cargaba el programa nuevo, y por eso compruebo la huella. Wokwi no ofrece trazas detalladas, así que usé mis propias mediciones de tiempo y de memoria. Un simulador no es el equipo real: I2 e I3 podrían fallar en el equipo, o sea, el riesgo real es mayor. MISRA se revisó solo en parte, así que no es una certificación. Y la IA escribió el programa una sola vez, y los errores los elegí yo, así que no doy porcentajes generales. Dentro de este caso, ninguna cambia el resultado principal; sí limitan cuánto se puede generalizar.»

Si preguntan:
• Traza: registro de cada cambio de tarea con su hora exacta (SystemView, Tracealyzer); es como el registrador de fallas (oscilógrafo) de una subestación.
• ¿Por qué el equipo real es más riesgoso? Tiene dos núcleos, ruido eléctrico e interrupciones de otras partes del chip (Wi-Fi).
• MISRA tiene más de 150 reglas y su texto oficial es de pago; se usó la revisión automática de una parte.
• La IA es probabilística: si se le pide de nuevo, puede escribir otro programa con otros errores.

TRABAJO FUTURO: repetir con varias generaciones y otras IA (mismos scripts); probar en una ESP32 real; pruebas de estrés; trazas en el hardware; MISRA completa con la licencia oficial.
""")
lims = [
    ("Pruebas a mano", "Se agotó la cuota gratuita de las pruebas automáticas de Wokwi.",
     "^→ Misma secuencia escrita de antemano; tiempos no idénticos."),
    ("Carga del programa", "El simulador no siempre cargaba el programa nuevo.",
     "^→ Huella antes de cada prueba; 2 capturas descartadas."),
    ("Sin trazas detalladas", "Wokwi no ofrece el registro de cada cambio de tarea.",
     "^→ Mediciones propias de tiempo y de memoria."),
    ("No es el equipo real", "Un simulador no es el hardware: I2 e I3 podrían fallar en el equipo.",
     "^→ En el equipo real el riesgo es mayor, no menor."),
    ("MISRA solo en parte", "Se revisó un subconjunto de reglas.",
     "^→ Sirve para comparar; no es una certificación."),
    ("Una sola generación", "La IA escribió el programa una vez y los errores los elegí yo.",
     "^→ Sin porcentajes, pero el método se puede repetir."),
]
for k, (tit, cuerpo, efecto) in enumerate(lims):
    x = 0.6 + (k % 3) * 4.1
    y = 1.5 + (k // 3) * 2.45
    rect(sl, x, y, 3.85, 2.3, GRIS_CLARO)
    circulo(sl, x + 0.2, y + 0.18, 0.5, "!", relleno=AZUL, size=18)
    texto(sl, x + 0.85, y + 0.18, 2.85, 0.5, [tit], size=17, color=AZUL_OSC, font=TITULO_F, anchor=MSO_ANCHOR.MIDDLE)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x + 0.2, y + 0.8, 3.45, 1.45, [cuerpo, efecto], size=15, espacio=6)
texto(sl, 0.6, 6.4, 11.2, 0.45, [
    "**Dentro de este caso, ninguna cambia el resultado principal; sí limitan cuánto se puede generalizar.**"],
    size=15, color=AZUL_OSC)

# ---------------------------------------------------------------- 11
sl = diapositiva(11, "Conclusiones", """
11. CONCLUSIONES (llegar en 13:10 — durar 1 min; final ≈ 14:10)

Decir:
«En conclusión: el programa de la IA compiló, pasó las herramientas y pasó la simulación, y aun así tenía un efecto no avisado y una explicación falsa.
Las herramientas automáticas ven lo superficial: funciones antiguas, resultados no comprobados y estilo.
Los errores de tiempo real solo los encontró la revisión manual, guiada por una lista de errores típicos. Y la simulación sirve para confirmar o medir lo que ya se sospecha, no para descubrirlo.
Por eso, para usar IA en programas de tiempo real, propongo cuatro pasos: describir bien lo que se quiere, tener una versión de referencia, revisar con una lista de errores típicos y comprobar en la documentación lo que afirme la IA.
La IA escribe rápido, pero verificar sigue siendo trabajo del ingeniero. Gracias. Quedo atento a sus preguntas.»

Cada paso de la receta sale del trabajo: 1) requisitos R1–R11 (qué, no cómo); 2) la Práctica 5, que reveló D3 y D4 al comparar; 3) la lista que encontró I2 a I5 (FromISR, candado, vTaskDelay, memoria); 4) D5, la cita falsa.

PREGUNTAS PROBABLES (respuesta corta):
• ¿Por qué no el equipo real? El enunciado pide Wokwi; I2 e I3 podrían aparecer en el equipo (está en limitaciones).
• ¿Por qué una sola generación? Es un estudio de un caso; la tabla error × método se puede repetir con otra IA usando los mismos scripts.
• ¿MISRA sirve? Sí: encontró I6 y obliga a revisar resultados; no ve errores de tiempo ni de orden.
• ¿Quién eligió los errores? Yo, a partir de errores típicos documentados de FreeRTOS y ESP32; es una limitación declarada.
• ¿La IA mintió en D5? No tiene intención: dio una explicación creíble con una cita sin comprobar. Lección: comprobar la fuente.
• ¿Qué hiciste tú y qué la IA? Opus 5.5 escribió el programa; Claude Code me ayudó con el método, los scripts y la redacción; yo hice las pruebas, revisé y respondo por el resultado (declarado en el informe y la bitácora).
• ¿Por qué la corregida responde más rápido? No se investigó; todas responden en microsegundos, muy por debajo de 50 ms: no cambia ninguna conclusión.
• ¿Cómo se aplica esto en la industria? La IA como asistente que escribe borradores; el ingeniero verifica con referencia, lista de errores típicos y fuentes oficiales.
""", oscura=True)
texto(sl, 0.6, 1.5, 6.9, 4.3, [
    "El programa de la IA **compiló, pasó las herramientas y pasó la simulación**… y tenía un efecto no avisado (D4) y una explicación falsa (D5).",
    "Las herramientas automáticas ven lo **superficial**: funciones antiguas, resultados no comprobados, estilo.",
    "Los errores de **tiempo real** solo los encontró la **revisión manual** con una lista de errores típicos.",
    "La simulación sirve para **confirmar o medir** lo que ya se sospecha.",
], size=18, color=BLANCO, bullets=True, espacio=12)
texto(sl, 0.6, 5.9, 6.9, 0.8, ["La IA escribe rápido; **verificar sigue siendo trabajo del ingeniero.**"],
      size=20, color=RGBColor(0xBF, 0xD7, 0xEE), font=TITULO_F)
for r in sl.shapes[-1].text_frame.paragraphs[0].runs:
    r.font.italic = True
rect(sl, 7.9, 1.5, 4.8, 5.2, BLANCO, nombre="Receta")
texto(sl, 8.2, 1.65, 4.3, 0.8, ["Para usar IA en programas de tiempo real"], size=19, color=ROJO, font=TITULO_F)
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
pasos = [("Describir bien lo que se quiere", "En este trabajo: requisitos R1–R11"),
         ("Tener una versión de referencia", "La Práctica 5: reveló D3 y D4"),
         ("Revisar con una lista de errores típicos", "Encontró I2 a I5"),
         ("Comprobar en la documentación lo que afirme la IA", "Así se descubrió D5")]
for k, (paso_, ejemplo) in enumerate(pasos):
    y = 2.6 + k * 1.0
    circulo(sl, 8.2, y + 0.05, 0.5, str(k + 1), relleno=ROJO, size=16)
    texto(sl, 8.9, y - 0.08, 3.65, 0.95, [paso_, "~" + ejemplo], size=15, espacio=1)

prs.core_properties.title = "¿Cómo saber si el firmware escrito por una IA está bien?"
prs.core_properties.author = "Efraín Adolfo Alvarado Plasencia"
prs.core_properties.subject = "Proyecto final RTOS, Tema 6 — Verificación del firmware generado por IA"
prs.save(SALIDA)
print("Guardado:", SALIDA, "| diapositivas:", len(prs.slides))
