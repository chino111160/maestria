# Capas 2 y 3 de docs/03-verificacion.md. Guarda los resultados en docs/evidencia/.
# Requiere cppcheck (y, opcionalmente, clang-tidy) en el PATH.
$ErrorActionPreference = "Continue"
$raiz = Split-Path -Parent $PSScriptRoot
$evid = Join-Path $raiz "docs\evidencia"
New-Item -ItemType Directory -Force $evid | Out-Null

if (Get-Command cppcheck -ErrorAction SilentlyContinue) {
    cppcheck --enable=all --std=c11 --inline-suppr `
        --suppress=missingIncludeSystem `
        --template='{file}:{line}: [{severity}] {id}: {message}' `
        "$raiz\main" 2> "$evid\cppcheck.txt"
    Write-Host "cppcheck: $(@(Get-Content "$evid\cppcheck.txt").Count) líneas en docs\evidencia\cppcheck.txt"
} else {
    Write-Warning "cppcheck no está instalado (cppcheck.sourceforge.io)"
}

# clang-tidy necesita build/compile_commands.json (lo genera idf.py build).
# Con el compilador cruzado Xtensa puede fallar: anota el resultado en 03-verificacion.md.
if ((Get-Command clang-tidy -ErrorAction SilentlyContinue) -and (Test-Path "$raiz\build\compile_commands.json")) {
    clang-tidy -p "$raiz\build" "$raiz\main\main.c" > "$evid\clang-tidy.txt" 2>&1
    Write-Host "clang-tidy: ver docs\evidencia\clang-tidy.txt"
} else {
    Write-Warning "clang-tidy omitido (no instalado o falta build/compile_commands.json)"
}
