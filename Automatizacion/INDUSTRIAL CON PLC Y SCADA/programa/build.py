"""Genera los documentos del programa (Modulo_N_*.md) a partir de _plantillas/.
{{run:ruta.py}} ejecuta el script y pega su código + su salida REAL;
{{fig:ruta.png}} inserta una figura.
Uso (desde programa/):  python build.py [numero_de_modulo ...]"""
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDAS = {1: "Modulo_1_Instrumentacion_y_senales.md", 2: "Modulo_2_Procesos_y_control_PID.md",
           3: "Modulo_3_PLC_y_Ladder.md", 4: "Modulo_4_Siemens_S7-1200_TIA_Portal.md",
           5: "Modulo_5_Rockwell_Logix_FactoryTalk.md", 6: "Modulo_6_SCADA_redes_e_Industria_4_0.md"}
env = {**os.environ, "PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"}
PAT = re.compile(r"\{\{(run|fig):([^}]+)\}\}")


def ejecutar(ruta):
    r = subprocess.run([sys.executable, "-W", "ignore", ruta], cwd=RAIZ, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=300)
    if r.returncode != 0:
        raise SystemExit(f"FALLO {ruta}\n{r.stderr}")
    return r.stdout.rstrip()


def construir(n):
    tpl = (RAIZ / "_plantillas" / f"modulo{n}.md").read_text(encoding="utf-8")
    salidas = {}

    def sustituir(m):
        tipo, ruta = m.group(1), m.group(2).strip()
        if tipo == "fig":
            return f"![{Path(ruta).stem}]({ruta})"
        if ruta not in salidas:
            salidas[ruta] = ejecutar(ruta)
        codigo = (RAIZ / ruta).read_text(encoding="utf-8").rstrip()
        return (f"<details><summary><b>Código</b> (<code>{ruta}</code>)</summary>\n\n```python\n{codigo}\n```\n\n</details>\n\n"
                f"**Salida real**\n\n```text\n{salidas[ruta]}\n```")
    texto = PAT.sub(sustituir, tpl)
    (RAIZ / SALIDAS[n]).write_text(texto, encoding="utf-8")
    print(f"[ok] {SALIDAS[n]} ({len(salidas)} ejemplos ejecutados)")


if __name__ == "__main__":
    for n in ([int(a) for a in sys.argv[1:]] or sorted(SALIDAS)):
        construir(n)
