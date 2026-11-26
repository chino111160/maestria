"""Adapta build/compile_commands.json (generado por idf.py con GCC de Xtensa) para clang-tidy.

clang no reconoce varias opciones propias de GCC/Xtensa (-mlongcalls, -fstrict-volatile-bitfields...)
y aborta el análisis. Este script las quita y escribe build_clang/compile_commands.json.
Uso: python scripts/compile_commands_clang.py <carpeta_build> <carpeta_salida>
"""
import json
import os
import re
import sys

QUITAR_EXACTAS = {
    "-mlongcalls", "-fno-malloc-dce", "-fno-shrink-wrap", "-fno-tree-switch-conversion",
    "-fstrict-volatile-bitfields", "-fzero-init-padding-bits=all", "-Wno-old-style-declaration",
    "-mdisable-hardware-atomics", "-fno-jump-tables", "-freorder-blocks",
}
QUITAR_PREFIJOS = ("-mtext-section-literals", "-mfix-esp32", "-specs=", "-fmacro-prefix-map", "-ffile-prefix-map")


def trocear(texto):
    """Parte una línea de comandos de Windows respetando comillas, también en medio de un argumento (-I"C:/a b")."""
    return [t.replace('"', "") for t in re.findall(r'(?:[^\s"]|"[^"]*")+', texto)]


def partir(comando):
    """Parte la línea y expande los archivos de respuesta @archivo que genera ESP-IDF."""
    args = []
    for a in trocear(comando):
        if a.startswith("@") and os.path.isfile(a[1:]):
            with open(a[1:], encoding="utf-8") as f:
                args.extend(trocear(f.read()))
        else:
            args.append(a)
    return args


def limpiar(args):
    salida = []
    for a in args:
        if a in QUITAR_EXACTAS or a.startswith(QUITAR_PREFIJOS):
            continue
        salida.append(a)
    # Cabeceras de newlib que GCC encuentra solo (están junto al compilador de Xtensa).
    raiz_gcc = os.path.dirname(os.path.dirname(salida[0]))
    newlib = os.path.join(raiz_gcc, "xtensa-esp-elf", "include")
    extra = ["--target=i386-unknown-none", "-Wno-unknown-warning-option",
             # clang no trae el objetivo Xtensa: se simulan sus macros para que ESP-IDF elija las cabeceras del ESP32
             "-D__XTENSA__=1", "-D__xtensa__=1", "-D__XTENSA_EL__=1", "-D__XTENSA_WINDOWED_ABI__=1"]
    if os.path.isdir(newlib):
        extra += ["-idirafter", newlib]
    return salida[:1] + extra + salida[1:]


def main():
    build, destino = sys.argv[1], sys.argv[2]
    with open(os.path.join(build, "compile_commands.json"), encoding="utf-8") as f:
        entradas = json.load(f)
    for e in entradas:
        if "arguments" in e:
            e["arguments"] = limpiar(e["arguments"])
        else:
            e["arguments"] = limpiar(partir(e["command"]))
            del e["command"]
    os.makedirs(destino, exist_ok=True)
    with open(os.path.join(destino, "compile_commands.json"), "w", encoding="utf-8") as f:
        json.dump(entradas, f, indent=1)
    print(len(entradas), "entradas ->", os.path.join(destino, "compile_commands.json"))


if __name__ == "__main__":
    main()
