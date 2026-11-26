# Ronda 2: corre las capas 1 a 4 sobre cada variante inyectada (inyecciones\I*.c).
# Para cada una: la copia a main\main.c, compila (compilacion_<I>.txt), corre el
# análisis estático (cppcheck, clang-tidy, MISRA con etiqueta <I>) y la busca por
# palabras clave (capa 7 automatizable). Al final restaura inyecciones\base_v1c.c.
# Uso:  .\scripts\verificar_inyecciones.ps1 [-Solo I1,I3]
param([string[]]$Solo = @())
$ErrorActionPreference = "Continue"
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
$ev = Join-Path $raiz "docs\evidencia\ronda2"
New-Item -ItemType Directory -Force $ev | Out-Null
$resumen = @()
foreach ($f in Get-ChildItem inyecciones\I*.c | Sort-Object Name) {
    $id = $f.Name.Split("_")[0]
    if ($Solo.Count -gt 0 -and $Solo -notcontains $id) { continue }
    Copy-Item $f.FullName main\main.c -Force
    # Copy-Item conserva la fecha del original: sin esto ninja no recompila main.c
    (Get-Item main\main.c).LastWriteTime = Get-Date
    $log = Join-Path $ev "compilacion_$id.txt"
    & .\scripts\compilar_v55.ps1 *> $log
    $ok = [bool](Select-String -Path $log -Pattern "Project build complete" -Quiet)
    $recompilo = [bool](Select-String -Path $log -Pattern "Building C object esp-idf/main/" -Quiet)
    # advertencias de main.c y de las cabeceras que incluye (p. ej. el #warning del ADC legado)
    $adv = @(Select-String -Path $log -Pattern '(main[\\/]main\.c:\d+:\d+: (warning|error))|(\.h:\d+:\d+: warning)')
    & .\scripts\analisis_estatico.ps1 -Etiqueta $id *> $null
    foreach ($t in "cppcheck","clang-tidy","misra","analisis") {
        $src = "docs\evidencia\$($t)_$id.txt"
        if (Test-Path $src) { Move-Item $src (Join-Path $ev "$($t)_$id.txt") -Force }
    }
    $an = Get-Content (Join-Path $ev "analisis_$id.txt")
    $resumen += "=== $id ($($f.Name))"
    $resumen += "  compila: $ok; recompiló main.c: $recompilo; advertencias/errores: $($adv.Count)"
    $adv | Select-Object -First 5 | ForEach-Object { $resumen += "    " + ($_.Line -replace '^.*main[\\/]main\.c:', 'main.c:') }
    $resumen += $an | Select-Object -Skip 1 | ForEach-Object { "  $_" }
}
Copy-Item inyecciones\base_v1c.c main\main.c -Force
(Get-Item main\main.c).LastWriteTime = Get-Date
& .\scripts\compilar_v55.ps1 *> $null   # deja build\ con la base, lista para simular
$resumen | Set-Content -Encoding utf8 (Join-Path $ev "resumen_capas_1a4.txt")
$resumen
