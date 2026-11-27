# Genera «Fundamentos y términos técnicos explicados» (Word), complemento de la guía de estudio del proyecto final RTOS.
# Uso: python figuras.py && python figuras_fundamentos.py && python generar_fundamentos.py
# El contenido está repartido en módulos; importarlos en orden escribe cada parte en el mismo documento.
import fund_base as B
import fund_p12  # noqa: F401  Partes 1 y 2
import fund_p34  # noqa: F401  Partes 3 y 4
import fund_p5  # noqa: F401   Parte 5
import fund_p678  # noqa: F401 Partes 6, 7 y 8 y anexos

B.resolver_referencias()

for s in B.doc.sections:
    s.different_first_page_header_footer = True
    q = s.footer.paragraphs[0]
    q.alignment = B.WD_ALIGN_PARAGRAPH.CENTER
    B.rico(q, "Fundamentos y términos explicados — Proyecto final RTOS, Tema 6 · página ", size=8.5, color=B.GRIS)
    B.campo(q, "PAGE")

B.doc.save(B.SALIDA)
print("Guardado:", B.SALIDA, "| términos:", len(B.CLAVES), "| figuras:", B.cont["fig"], "| tablas:", B.cont["tab"],
      "| preguntas:", len(B.PREGUNTAS))
