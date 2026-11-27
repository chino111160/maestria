# Genera Diapositivas_Verificacion_IA.pptx: la misma presentación en lenguaje sencillo que la versión
# Beamer (Diapositivas_Verificacion_IA.tex), con las notas del orador tomadas de Guion_Sustentacion.md.
# Uso (desde esta carpeta):  python generar_pptx.py
# Requiere python-pptx. La figura se toma del informe (../informe/img/arranque_d4.png).
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "Diapositivas_Verificacion_IA.pptx"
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
        partes(p, ln, size - 2 * nivel, color, font)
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


def tabla(sl, x, y, w, filas, anchos, size=14, alto_fila=0.4, colores=None, negrita_col0=False):
    """filas[0] es el encabezado. colores: dict (fila, col) -> RGBColor del texto."""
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
                c.fill.fore_color.rgb = AZUL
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
PORTADA (0:00 — 20 s)

Decir: «Buenos días. Mi tema es cómo saber si un programa escrito por una inteligencia artificial está bien. Lo probé en un equipo de monitoreo hecho con una ESP32, y la pregunta es: ¿qué método de revisión encuentra cada error que comete la IA?»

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
texto(sl, 0.8, 5.35, 11.7, 1.6, [
    "**Efraín Adolfo Alvarado Plasencia**",
    "Diseño Electrónico y Sistemas Embebidos — Tutor: Ing. Juan Diego Belesaca, MsC.",
    "Maestría en Ciencias de la Ingeniería Eléctrica, Cohorte IV — Universidad de Cuenca · 30 de noviembre de 2026",
], size=15, color=BLANCO, espacio=3)

# ---------------------------------------------------------------- 1
sl = diapositiva(1, "El problema y la pregunta", """
1. EL PROBLEMA Y LA PREGUNTA (llegar en 0:20 — durar 1 min)

• Hoy una IA ya puede escribir el programa de un equipo electrónico.
• Pero la IA NO PRUEBA lo que escribe: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.
• Por eso sus errores son traicioneros: el programa funciona en una prueba sencilla y aun así está mal.
• Leer la pregunta del recuadro: «¿Qué método de revisión encuentra cada error del programa escrito por la IA?»
• Cerrar con: «Y la respuesta no es una opinión: está medida en el simulador Wokwi y todo el registro está guardado en el repositorio.»
""")
texto(sl, 0.7, 1.75, 6.6, 4.5, [
    "Hoy una IA puede escribir el programa de un equipo electrónico.",
    "Pero **no lo prueba**: no lo compila, no lo ejecuta y no conoce el equipo. Escribe lo que le parece más probable.",
    "Sus errores suelen **pasar desapercibidos**: el programa funciona en una prueba sencilla y aun así está mal.",
], size=20, bullets=True, espacio=18)
rect(sl, 7.8, 1.75, 4.85, 2.9, AZUL, nombre="Pregunta")
texto(sl, 8.15, 1.95, 4.2, 0.5, ["PREGUNTA"], size=14, color=RGBColor(0xBF, 0xD7, 0xEE))
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
texto(sl, 8.15, 2.45, 4.2, 2.5, ["¿Qué **método de revisión** encuentra cada error del programa escrito por la IA?"],
      size=24, color=BLANCO, font=TITULO_F)
texto(sl, 7.8, 4.9, 4.85, 0.9, ["Respondida con pruebas en el simulador Wokwi; todo el registro está en el repositorio."],
      size=14, color=GRIS)

# ---------------------------------------------------------------- 2
sl = diapositiva(2, "El caso: nodo de monitoreo del tablero", """
2. EL CASO (llegar en 1:20 — durar 1 min)

• Señalar el dibujo: es un equipo que vigila un tablero eléctrico (el de la Práctica 5).
  – Entradas: un potenciómetro que hace de corriente, un sensor NTC de temperatura y un pulsador para reconocer la alarma.
  – Salidas: un LED de alarma si la corriente pasa de 15 A, un ventilador si la temperatura pasa de 40 °C y un panel de texto en la consola cada segundo.
• Señalar la tabla: el programa tiene cuatro tareas. «FreeRTOS reparte el procesador: primero la alarma, después la corriente cada 100 ms, luego la temperatura y el panel cada segundo.»
• Dos cosas importantes del método:
  – El programa de la Práctica 5, ya revisado en clase, sirve de REFERENCIA para comparar.
  – El diseño y mis predicciones se GUARDARON ANTES de usar la IA, para no acomodar los resultados después.

Si preguntan: FreeRTOS = un organizador que reparte el procesador entre tareas; tarea = una parte del programa que hace un solo trabajo.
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
texto(sl, 7.45, 4.15, 5.25, 2.4, [
    "**FreeRTOS** reparte el procesador: lo urgente primero.",
    "**Referencia**: el programa de la Práctica 5, ya revisado en clase.",
    "El diseño y las predicciones se **guardaron antes** de usar la IA.",
], size=16, bullets=True, espacio=8)

# ---------------------------------------------------------------- 3
sl = diapositiva(3, "Método: siete formas de revisar, dos rondas", """
3. MÉTODO (llegar en 2:20 — durar 1,5 min)

• Recorrer la fila de cajas de izquierda a derecha, de la más barata a la más cara:
  – 1 a 4 LEEN EL CÓDIGO sin ejecutarlo: compilar, cppcheck, clang-tidy y las reglas MISRA. Las corre un script, solas.
  – 5 y 6 se hacen EN WOKWI: simular el equipo y medir tiempos y memoria.
  – 7 es UNA PERSONA revisando con una lista de errores típicos.
• Recuadro izquierdo: a la IA le di una descripción de QUÉ debe hacer el equipo (requisitos R1 a R11), NO DE CÓMO programarlo. A propósito no le dije qué funciones usar, para ver qué elegía sola.
  – «Se la pasé a Claude Opus 5.5 en una conversación nueva, y su programa se guardó sin tocar.»
• Recuadro derecho, las dos rondas:
  1) Revisar el programa de la IA tal cual.
  2) Meterle a propósito seis errores típicos, uno a la vez, a la versión corregida.
• En las dos rondas se anota QUÉ MÉTODO ENCONTRÓ PRIMERO cada error.

Si preguntan: cppcheck y clang-tidy = programas que leen el código y avisan de errores comunes; MISRA = reglamento de buenas prácticas usado en autos e industria.
""")
grupos = [("Leen el código, sin ejecutarlo", 0, 4, AZUL, AZUL_CLARO), ("En Wokwi", 4, 6, VERDE, VERDE_CLARO),
          ("Una persona", 6, 7, ROJO, ROJO_CLARO)]
nombres = ["Compilar", "cppcheck", "clang-tidy", "Reglas\nMISRA", "Simular", "Medir", "Revisión\nmanual"]
ancho, paso, x0 = 1.55, 1.7, 0.75
for etq, a, b, color, claro in grupos:
    texto(sl, x0 + a * paso, 1.55, (b - a) * paso - 0.15, 0.4, [etq], size=14, color=color,
          align=PP_ALIGN.CENTER)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    for i in range(a, b):
        x = x0 + i * paso
        rect(sl, x, 2.0, ancho, 1.35, claro, borde=color)
        circulo(sl, x + ancho / 2 - 0.22, 2.1, 0.44, str(i + 1), relleno=color, size=15)
        texto(sl, x, 2.58, ancho, 0.75, nombres[i].split("\n"), size=15, align=PP_ALIGN.CENTER, espacio=0,
              anchor=MSO_ANCHOR.MIDDLE)
tarjeta(sl, 0.75, 3.85, 5.8, 2.5, "Lo que recibió la IA (R1–R11)", [
    "Una descripción de **qué** debe hacer el equipo, no de **cómo** programarlo.",
    "La recibió **Claude Opus 5.5** en una conversación nueva; su programa se guardó **sin tocar**.",
], tono="azul", size=17)
tarjeta(sl, 6.85, 3.85, 5.75, 2.5, "Dos rondas", [
    "**1.** Revisar el programa de la IA tal cual.",
    "**2.** Meterle a propósito **6 errores típicos**, uno a la vez.",
    "Para cada error se anota **qué método lo encontró**.",
], tono="gris", size=17)

# ---------------------------------------------------------------- 4
sl = diapositiva(4, "Ronda 1: el programa de la IA pasa todo", """
4. RONDA 1 (llegar en 3:50 — durar 1,5 min)

• Explicar las columnas: REFERENCIA (Práctica 5), IA (tal cual la escribió) y CORREGIDA (la IA con los arreglos).
• Recorrer la tabla:
  – Ninguna versión tiene avisos al compilar, y cppcheck no encuentra nada.
  – clang-tidy y MISRA sí marcan cosas, pero todo es ESTILO y resultados que no se comprueban.
  – Las tres pasan la simulación: cero paneles mezclados y responden al pulsador en microsegundos (el límite era 50 ms, unas mil veces más).
• Primera sorpresa: yo predije que la IA usaría funciones antiguas del fabricante, y NO LO HIZO: usó las actuales. «Mi predicción falló, y lo dejo dicho.»
• El asterisco en «Corregida»: los 17 avisos MISRA que quedan están ACEPTADOS CON JUSTIFICACIÓN; por ejemplo, el uso de printf, que la propia descripción pedía.
• Transición: «Ninguna herramienta encontró un error de comportamiento. Lo interesante lo encontró la revisión manual.»
""")
verde_real = {(8, 2): VERDE, (8, 3): VERDE, (5, 1): VERDE, (5, 2): VERDE, (5, 3): VERDE}
tabla(sl, 0.6, 1.6, 7.0, [
    ["Método", "Referencia", "IA", "Corregida"],
    ["Avisos al compilar", "0", "0", "0"],
    ["cppcheck", "0", "0", "0"],
    ["clang-tidy (estilo)", "18", "23", "0"],
    ["Avisos MISRA", "60", "78", "17 *"],
    ["Simulación", "pasa", "pasa", "pasa"],
    ["Paneles mezclados", "0/150", "0/149", "0/135"],
    ["Respuesta (µs)", "19–38", "19–39", "6–20"],
    ["Temp. en el panel", "24,0 fija", "**real**", "real"],
], [2.5, 1.5, 1.4, 1.6], size=15, alto_fila=0.48, colores=verde_real)
texto(sl, 0.6, 6.0, 7.0, 0.5, ["* Todos aceptados con justificación (p. ej. printf, que se pidió usar)."],
      size=12, color=GRIS)
texto(sl, 8.1, 1.6, 4.6, 4.9, [
    "Usó las funciones **actuales** del fabricante: mi predicción de que usaría funciones antiguas **falló**.",
    "Las herramientas solo vieron **estilo** y resultados no comprobados.",
    "Responde al pulsador en microsegundos; el límite era 50 ms.",
    "Lo interesante lo encontró la **revisión manual** →",
], size=17, bullets=True, espacio=14)

# ---------------------------------------------------------------- 5
sl = diapositiva(5, "Hallazgo: la IA cambió el diseño y no avisó un efecto", """
5. HALLAZGO D3/D4 (llegar en 5:20 — durar 1,5 min)

• D3: la IA CAMBIÓ EL DISEÑO POR SU CUENTA. Retrasó unos milisegundos (20, 20 y 70 ms) el arranque de algunas tareas, para que no se perdiera la lectura de temperatura.
  – Lo avisó, y además es una MEJORA: el panel muestra la temperatura real (60,9 °C), mientras que la referencia se quedaba siempre en 24,0 °C.
• D4: lo que NO AVISÓ fue el efecto secundario. El primer panel se imprime ANTES de la primera lectura, así que dice 0.0 C.
  – Señalar la figura: «Arriba, el programa de la IA con 0.0 C; abajo, la versión corregida con 24.0 C.»
• Mensaje: «La revisión manual lo predijo leyendo el código, y la simulación lo confirmó. Ninguna herramienta lo ve, porque no es un error de escritura: es un error de orden en el tiempo.»
""")
tarjeta(sl, 0.6, 1.6, 5.6, 2.15, "D3 · Cambio de diseño (avisado)", [
    "Retrasó unos milisegundos el arranque de algunas tareas para no perder la temperatura.",
    "Es una mejora: el panel muestra **60,9 °C**; la referencia, siempre 24,0 °C.",
], tono="verde", size=15)
tarjeta(sl, 0.6, 3.95, 5.6, 2.15, "D4 · Efecto no avisado", [
    "El primer panel se imprime **antes** de la primera lectura: muestra **0.0 C**.",
    "La revisión manual lo **predijo**; la simulación lo **confirmó**.",
], tono="rojo", size=15)
alto_fig = 5.95 / (660 / 276)
pic = sl.shapes.add_picture(str(FIGURA), Inches(6.75), Inches(1.85), Inches(5.95), Inches(alto_fig))
pic.name = "Arranque D4"
pic.line.color.rgb = RGBColor(0xC9, 0xD2, 0xDB)
pic.line.width = Pt(1)
texto(sl, 6.75, 1.85 + alto_fig + 0.15, 5.95, 0.7,
      ["Arriba: programa de la IA, **0.0 C**. Abajo: versión corregida, 24.0 C."], size=14, color=GRIS)

# ---------------------------------------------------------------- 6
sl = diapositiva(6, "Hallazgo: una explicación falsa de la IA", """
6. HALLAZGO D5 (llegar en 6:50 — durar 1,5 min)

• Leer el recuadro azul: la IA escribió que la función que lee los sensores NO ES SEGURA si la usan varias tareas a la vez, y que ESO LO DICE LA DOCUMENTACIÓN del fabricante. Por eso le puso un candado (mutex).
• Leer el recuadro verde: la documentación oficial dice LO CONTRARIO: esa función está garantizada como segura para varias tareas.
• El candado no hace daño; el problema es que la afirmación es FALSA y viene con una cita que suena creíble.
• Decirlo con honestidad: «Mi primera revisión se lo creyó. Llegué a anotar un fallo en la referencia por no tener ese candado. Lo descubrí solo cuando fui a leer la documentación que la IA citaba.»
• Lección (recuadro rojo): «Todo lo que la IA diga que está en la documentación, se comprueba en la documentación.»

Si preguntan: candado (mutex) = permiso para que una sola tarea use algo a la vez.
""")
tarjeta(sl, 0.6, 1.6, 6.0, 2.3, "Lo que escribió la IA (D5)",
        "«La función que lee los sensores **no es segura** si la usan varias tareas a la vez (lo dice la "
        "documentación del fabricante)». Por eso le puso un **candado** (mutex).", tono="azul", size=16)
tarjeta(sl, 0.6, 4.15, 6.0, 1.75, "Lo que dice la documentación oficial",
        "Esa función está **garantizada como segura** para varias tareas, sin candados adicionales.",
        tono="verde", size=16)
texto(sl, 7.0, 1.6, 5.7, 2.6, [
    "El candado no hace daño; la **afirmación es falsa**.",
    "Ninguna herramienta puede verlo: el programa funciona.",
    "Mi primera revisión **se lo creyó**.",
    "Se descubrió solo al **leer la documentación**.",
], size=17, bullets=True, espacio=10)
tarjeta(sl, 7.0, 4.15, 5.7, 1.75, "Lección",
        "Todo lo que la IA diga que «está en la documentación» se comprueba en la documentación.",
        tono="rojo", size=16)

# ---------------------------------------------------------------- 7
sl = diapositiva(7, "Ronda 2: seis errores metidos a propósito", """
7. RONDA 2 (llegar en 8:20 — durar 1,5 min)

• Explicar cómo se lee la tabla: CADA FILA ES UN ERROR que metí a propósito y CADA COLUMNA UN MÉTODO. «Sí» en verde = ese método lo encontró.
• Resultados, de arriba abajo:
  – I1 (función antigua de los sensores): el compilador da solo un aviso, y en la simulación el equipo se reinicia sin parar.
  – I6 (dato sin comprobar): lo encontró MISRA.
  – I2 a I5 son errores de TIEMPO REAL (de orden y de tiempos): ninguna herramienta los vio y también pasaron la simulación.
• Señalar las cifras de abajo: «cppcheck y clang-tidy: cero de seis. Solo la revisión manual los encontró todos.»
• Honestidad: mis predicciones acertaron en I1 e I6 y FALLARON en I3, I4 e I5: yo esperaba que la simulación los mostrara.
""")
SI, NO = "Sí", "No"
filas = [
    ["Error introducido", "Compilar", "cppcheck y clang-tidy", "MISRA", "Simular", "Manual"],
    ["I1  Función antigua (sensores)", "aviso", NO, NO, "Sí (reinicia)", SI],
    ["I2  Falta FromISR", NO, NO, NO, NO, SI],
    ["I3  Panel sin candado (mutex)", NO, NO, NO, NO, SI],
    ["I4  Espera que se atrasa", NO, NO, NO, NO, SI],
    ["I5  Poca memoria (panel)", NO, NO, NO, "No (52 B libres)", SI],
    ["I6  Dato sin comprobar", NO, NO, SI, "—", SI],
]
col = {}
for i in range(1, len(filas)):
    for j in range(1, 6):
        v = filas[i][j]
        col[(i, j)] = VERDE if v.startswith("Sí") else ROJO if v.startswith("No") else GRIS
t = tabla(sl, 0.6, 1.55, 12.1, filas, [3.9, 1.35, 2.35, 1.3, 2.0, 1.2], size=15, alto_fila=0.47, colores=col)
for i in range(1, len(filas)):
    for j in range(1, 6):
        if filas[i][j].startswith("Sí"):
            for r in t.cell(i, j).text_frame.paragraphs[0].runs:
                r.font.bold = True
cifras = [("0 de 6", "cppcheck y clang-tidy", ROJO, ROJO_CLARO), ("1 de 6", "compilar", AZUL, AZUL_CLARO),
          ("1 de 6", "reglas MISRA", AZUL, AZUL_CLARO), ("6 de 6", "revisión manual", VERDE, VERDE_CLARO)]
for k, (num, etq, color, claro) in enumerate(cifras):
    x = 0.6 + k * 3.1
    rect(sl, x, 5.2, 2.8, 1.2, claro)
    texto(sl, x, 5.22, 2.8, 0.7, [num], size=32, color=color, font=TITULO_F, align=PP_ALIGN.CENTER)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x, 5.92, 2.8, 0.4, [etq], size=14, color=TINTA, align=PP_ALIGN.CENTER)
texto(sl, 0.6, 6.55, 12.1, 0.45,
      ["Los cuatro errores de **tiempo real** (I2 a I5) pasaron también la **simulación**."], size=15, color=TINTA)

# ---------------------------------------------------------------- 8
sl = diapositiva(8, "¿Por qué la simulación no los vio?", """
8. ¿POR QUÉ LA SIMULACIÓN NO LOS VIO? (llegar en 9:50 — durar 1,5 min)

Un recuadro por error:
• I2, falta FromISR: desde una interrupción hay que usar la versión especial de la función, la que termina en FromISR. Aquí funciona POR CASUALIDAD, porque el caso es sencillo; con más carga puede fallar.
• I3, panel sin candado: el texto solo se mezcla si la alarma cae justo mientras se imprime el panel, y eso es MENOS DEL 2 % del tiempo. En 60 paneles no se mezcló ninguno.
• I4, espera que se atrasa: la tarea trabaja tan poco antes de volver a esperar que, con esta carga, el atraso NO SE NOTA.
• I5, poca memoria: se midió: de 1024 bytes le sobran 52 (5 %). Funciona… al límite: «un mensaje más y se desborda».
• Leer la frase de abajo: «Pasan una prueba sencilla y aun así están mal.»

Si preguntan: interrupción = aviso inmediato del hardware (por ejemplo, al presionar el pulsador) que corta lo que se esté haciendo.
""")
casos = [
    ("I2 · Falta FromISR", "Funciona **por casualidad** en este caso sencillo; la documentación lo prohíbe y puede fallar con más carga."),
    ("I3 · Panel sin candado", "El texto solo se mezcla si la alarma llega justo mientras se imprime el panel: **menos del 2 %** de las veces. 60 paneles, 0 mezclados."),
    ("I4 · Espera que se atrasa", "La tarea trabaja muy poco antes de volver a esperar: con esta carga **no se nota** el atraso."),
    ("I5 · Poca memoria", "Se midió: de 1024 bytes le sobran **52** (5 %). Funciona… al límite."),
]
for k, (tit, cuerpo) in enumerate(casos):
    x = 0.6 + (k % 2) * 6.15
    y = 1.6 + (k // 2) * 2.15
    tarjeta(sl, x, y, 5.95, 1.95, tit, cuerpo, tono="azul", size=17)
rect(sl, 0.6, 6.0, 12.1, 0.75, AZUL_OSC)
texto(sl, 0.6, 6.0, 12.1, 0.75, ["Pasan una prueba sencilla y aun así están mal."], size=22, color=BLANCO,
      font=TITULO_F, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True

# ---------------------------------------------------------------- 9
sl = diapositiva(9, "Demostración en vivo (Wokwi)", """
9. DEMOSTRACIÓN EN VIVO (llegar en 11:20 — 15 s aquí, luego 5 min en VS Code)

• Anunciar las tres partes (los tres recuadros) y pasar a VS Code. Al terminar la demo se vuelve a la diapositiva 10.
• Mencionar la nota: «Antes de cada prueba compruebo la huella del programa, porque el simulador no siempre carga la versión nueva. Me pasó, y por eso descarté dos capturas.»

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

Si algo falla: plan B, no arreglar nada en vivo. Al final (sin público): demo_variante.ps1 base.
""")
demos = [
    ("1", "Versión corregida", "Corriente alta → LED y aviso; pulsador → «Alarma reconocida» en microsegundos; 60 °C → relé encendido.", VERDE, VERDE_CLARO),
    ("2", "I1: función antigua", "Compila con un simple aviso… y al encender: ADC: CONFLICT! y el equipo **se reinicia sin parar**.", AZUL, AZUL_CLARO),
    ("3", "Revisión manual", "Buscar la palabra FromISR en I2: lo que ninguna herramienta vio, encontrado en una línea.", ROJO, ROJO_CLARO),
]
for k, (num, tit, cuerpo, color, claro) in enumerate(demos):
    x = 0.6 + k * 4.1
    rect(sl, x, 1.65, 3.85, 3.2, claro)
    circulo(sl, x + 0.25, 1.9, 0.6, num, relleno=color, size=20)
    texto(sl, x + 1.0, 1.9, 2.7, 0.6, [tit], size=18, color=color, font=TITULO_F, anchor=MSO_ANCHOR.MIDDLE)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x + 0.25, 2.75, 3.4, 2.55, [cuerpo], size=18)
rect(sl, 0.6, 5.2, 12.1, 0.85, GRIS_CLARO)
texto(sl, 0.85, 5.2, 11.6, 0.85, [
    "Antes de cada prueba se comprueba la **huella del programa** (ELF file SHA256): el simulador no siempre carga la versión nueva."],
    size=15, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 10
sl = diapositiva(10, "Limitaciones", """
10. LIMITACIONES (llegar en 11:35 — durar 1 min)

• Se agotó la cuota gratuita de las pruebas automáticas de Wokwi, así que las pruebas se hicieron A MANO: misma secuencia, pero tiempos no idénticos.
• El simulador NO SIEMPRE CARGABA EL PROGRAMA NUEVO: por eso la huella antes de cada prueba.
• Wokwi no ofrece TRAZAS DETALLADAS de ejecución: usé mis propias mediciones de tiempo y de memoria.
• Un simulador NO ES EL EQUIPO REAL: I2 e I3 podrían fallar en el equipo físico.
• MISRA se revisó SOLO EN PARTE: no es una certificación.
• La IA escribió el programa UNA SOLA VEZ, y los errores los elegí yo: por eso no doy porcentajes generales.
""")
lims = [
    ("Pruebas a mano", "Se agotó la cuota gratuita de las pruebas automáticas de Wokwi: misma secuencia, tiempos no idénticos."),
    ("Carga del programa", "El simulador no siempre cargaba el programa nuevo: huella antes de cada prueba; 2 capturas descartadas."),
    ("Sin trazas detalladas", "Wokwi no las ofrece: se usaron mediciones propias de tiempo y de memoria."),
    ("No es el equipo real", "Un simulador no es el hardware: I2 e I3 podrían fallar en el equipo."),
    ("MISRA solo en parte", "Se revisó un subconjunto de reglas: no es una certificación."),
    ("Una sola generación", "La IA escribió el programa una vez: no se generaliza en porcentajes."),
]
for k, (tit, cuerpo) in enumerate(lims):
    x = 0.6 + (k % 3) * 4.1
    y = 1.6 + (k // 3) * 2.6
    rect(sl, x, y, 3.85, 2.35, GRIS_CLARO)
    circulo(sl, x + 0.2, y + 0.2, 0.5, "!", relleno=AZUL, size=18)
    texto(sl, x + 0.85, y + 0.2, 2.85, 0.5, [tit], size=17, color=AZUL_OSC, font=TITULO_F, anchor=MSO_ANCHOR.MIDDLE)
    sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    texto(sl, x + 0.2, y + 0.85, 3.45, 1.45, [cuerpo], size=16)

# ---------------------------------------------------------------- 11
sl = diapositiva(11, "Conclusiones", """
11. CONCLUSIONES (llegar en 12:35 — durar 1 min)

• Leer las cuatro viñetas, con énfasis en la tercera: «los errores de tiempo real solo los encontró la revisión manual, guiada por una lista de errores típicos.»
• La simulación no descubre esos errores: sirve para CONFIRMAR O MEDIR lo que ya se sospecha.
• Cerrar con el recuadro de la derecha, que es la receta práctica:
  1) describir bien lo que se quiere;
  2) tener una versión de referencia;
  3) revisar con una lista de errores típicos;
  4) comprobar en la documentación lo que afirme la IA.
• «Gracias. Quedo atento a sus preguntas.» (≈ 13:35)

PREGUNTAS PROBABLES (respuesta corta):
• ¿Por qué no el equipo real? El enunciado pide Wokwi; I2 e I3 podrían aparecer en el equipo (está en limitaciones).
• ¿Por qué una sola generación? Es un estudio de un caso; la tabla error × método se puede repetir con otra IA usando los mismos scripts.
• ¿MISRA sirve? Sí: encontró I6 y obliga a revisar resultados; no ve errores de tiempo ni de orden.
• ¿Quién eligió los errores? Yo, a partir de errores típicos documentados de FreeRTOS y ESP32; es una limitación declarada.
• ¿La IA mintió en D5? No tiene intención: dio una explicación creíble con una cita sin comprobar. Lección: comprobar la fuente.
• ¿Qué hiciste tú y qué la IA? Opus 5.5 escribió el programa; Claude Code me ayudó con el método, los scripts y la redacción; yo hice las pruebas, revisé y respondo por el resultado (declarado en el informe y la bitácora).
• ¿Por qué la corregida responde más rápido? No se investigó; todas responden en microsegundos, muy por debajo de 50 ms: no cambia ninguna conclusión.
""", oscura=True)
texto(sl, 0.6, 1.6, 6.9, 5.0, [
    "El programa de la IA **compiló, pasó las herramientas y pasó la simulación**… y tenía un efecto no avisado (D4) y una explicación falsa (D5).",
    "Las herramientas automáticas ven lo **superficial**: funciones antiguas, resultados no comprobados, estilo.",
    "Los errores de **tiempo real** solo los encontró la **revisión manual** con una lista de errores típicos.",
    "La simulación sirve para **confirmar o medir** lo que ya se sospecha.",
], size=18, color=BLANCO, bullets=True, espacio=14)
rect(sl, 7.9, 1.6, 4.8, 5.0, BLANCO, nombre="Receta")
texto(sl, 8.2, 1.8, 4.3, 0.8, ["Para usar IA en programas de tiempo real"], size=19, color=ROJO, font=TITULO_F)
sl.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
pasos = ["Describir bien lo que se quiere", "Tener una versión de referencia",
         "Revisar con una lista de errores típicos", "Comprobar en la documentación lo que afirme la IA"]
for k, paso_ in enumerate(pasos):
    y = 2.75 + k * 0.92
    circulo(sl, 8.2, y, 0.5, str(k + 1), relleno=ROJO, size=16)
    texto(sl, 8.9, y - 0.12, 3.65, 0.75, [paso_], size=16, anchor=MSO_ANCHOR.MIDDLE)

prs.core_properties.title = "¿Cómo saber si el firmware escrito por una IA está bien?"
prs.core_properties.author = "Efraín Adolfo Alvarado Plasencia"
prs.core_properties.subject = "Proyecto final RTOS, Tema 6 — Verificación del firmware generado por IA"
prs.save(SALIDA)
print("Guardado:", SALIDA, "| diapositivas:", len(prs.slides))
