"""Genera los documentos del programa (Modulo_N_*.md) a partir de _plantillas/.
Cada marcador {{run:ruta.py}} ejecuta el script y pega su codigo + su salida REAL;
{{fig:ruta.png}} inserta una figura; {{code:ruta.py}} pega un archivo sin ejecutarlo.
Uso (desde programa/):  PYTHONPATH=. python build.py [numero_de_modulo ...]"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDAS = {1: "Modulo_1_Procesos_y_datos.md", 2: "Modulo_2_Python_y_SimPy.md", 3: "Modulo_3_Gemelo_de_una_linea.md",
           4: "Modulo_4_Analisis_operativo.md", 5: "Modulo_5_Validacion_y_escenarios.md", 6: "Modulo_6_Demanda_costos_optimizacion.md"}
env = {**os.environ, "PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"}
PAT = re.compile(r"\{\{(run|fig|code):([^}]+)\}\}")


def ejecutar(ruta):
    r = subprocess.run([sys.executable, "-W", "ignore", ruta], cwd=RAIZ, env=env, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"FALLO {ruta}\n{r.stderr}")
    return r.stdout.rstrip()


def construir(n):
    tpl = (RAIZ / "_plantillas" / f"modulo{n}.md").read_text(encoding="utf-8")
    runs = sorted({m.group(2) for m in PAT.finditer(tpl) if m.group(1) == "run"})
    with ThreadPoolExecutor(4) as ex:
        salidas = dict(zip(runs, ex.map(ejecutar, runs)))

    def sustituir(m):
        tipo, ruta = m.group(1), m.group(2).strip()
        if tipo == "fig":
            return f"![{Path(ruta).stem}]({ruta})"
        codigo = (RAIZ / ruta).read_text(encoding="utf-8").rstrip()
        if tipo == "code":
            return f"```python\n# {ruta}\n{codigo}\n```"
        return f"**Código** (`{ruta}`)\n\n```python\n{codigo}\n```\n\n**Salida real**\n\n```text\n{salidas[ruta]}\n```"
    (RAIZ / SALIDAS[n]).write_text(PAT.sub(sustituir, tpl), encoding="utf-8")
    print(f"[ok] {SALIDAS[n]} ({len(runs)} ejemplos ejecutados)")


if __name__ == "__main__":
    for n in ([int(a) for a in sys.argv[1:]] or sorted(SALIDAS)):
        construir(n)
