"""Une los 6 documentos Modulo_N_*.md en un solo Word (Programa_PLC_SCADA.docx),
con el mismo método que el programa de Gemelos Digitales: pandoc (vía pypandoc),
título, índice de 2 niveles, ecuaciones como objetos de Word y figuras incrustadas.
Uso (desde programa/, después de build.py):  python exportar_docx.py"""
import re
from pathlib import Path
import pypandoc

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "Programa_PLC_SCADA.docx"
MODULOS = sorted(RAIZ.glob("Modulo_[1-6]_*.md"))


def adaptar(md):
    # <details><summary>Código (ruta)</summary> ... </details>  ->  párrafo «Código (ruta)» + bloque
    md = re.sub(r"<details><summary><b>Código</b> \(<code>([^<]+)</code>\)</summary>\s*",
                r"**Código** (`\1`)\n\n", md)
    md = md.replace("</details>\n", "")
    # [[pagina-del-wiki]] (enlaces de Obsidian) -> texto en cursiva
    md = re.sub(r"\[\[([^\]]+)\]\]", r"*\1* (wiki)", md)
    # rutas de figuras relativas a programa/
    return md


partes = [adaptar(p.read_text(encoding="utf-8")) for p in MODULOS]
presentacion = """# Presentación

Programa de estudio construido a partir del contenido técnico del folleto *Especialización internacional en Automatización, Instrumentación y Control Industrial con PLC y SCADA: Siemens & Rockwell* (GEM EDUCA; inicio lunes 7 de diciembre; clases lunes y miércoles de 20:00 a 22:00, hora de Ecuador; 1 mes y medio; 120 horas académicas).

Las 12 unidades del folleto se agrupan en 6 módulos. Cada uno tiene teoría por tema, **ejemplos en Python ejecutados con su salida real** (biblioteca `plc.py`), conexión con la maestría, ejercicios propuestos y lista de comprobación. Los listados en SCL y Ladder de Siemens y Rockwell son esquemas para escribir en TIA Portal o Studio 5000: no se han probado contra una CPU ni un simulador.

**Planta guía:** tanque de agua con bomba y variador, válvula de salida, calentador, transmisores de nivel, temperatura y caudal e interruptores de nivel.

| Sesión | Fecha | Módulo | Unidad del folleto |
|---|---|---|---|
| 1 | lun 7-dic | 1 | U1 Fundamentos |
| 2 | mié 9-dic | 1 | U2 Señales y sensores |
| 3 | lun 14-dic | 2 | U3 Mando eléctrico y P&ID |
| 4 | mié 16-dic | 2 | U4 Control y PID |
| 5 | lun 21-dic | 3 | U5 PLC y Ladder |
| 6 | mié 23-dic | 4 | U6 Siemens: programación |
| 7 | lun 28-dic | 4 | U7 Siemens: PID y WinCC |
| 8 | mié 30-dic | 5 | U8 Rockwell: programación |
| 9 | lun 4-ene | 5 | U9 Rockwell: PIDE y FactoryTalk |
| 10 | mié 6-ene | 6 | U10 SCADA |
| 11 | lun 11-ene | 6 | U11 Redes industriales |
| 12 | mié 13-ene | 6 | U12 Industria 4.0 |
| 13 | lun 18-ene | 6 | Proyecto integrador |

Calendario tentativo: el folleto no dice si hay clases en Navidad y Año Nuevo; si no las hay, se corre una semana.
"""
texto = presentacion + "\n\n" + "\n\n".join(partes)

pypandoc.convert_text(
    texto, "docx", format="markdown+tex_math_dollars+pipe_tables-implicit_figures",
    outputfile=str(SALIDA),
    extra_args=["--toc", "--toc-depth=2", f"--resource-path={RAIZ}",
                "--metadata=title:Programa de estudio — Automatización, instrumentación y control industrial con PLC y SCADA (Siemens & Rockwell)",
                "--metadata=toc-title:Índice", "--metadata=lang:es-EC"],
)
print(f"[ok] {SALIDA.name} ({SALIDA.stat().st_size / 1024:.0f} KB, {len(MODULOS)} módulos)")
