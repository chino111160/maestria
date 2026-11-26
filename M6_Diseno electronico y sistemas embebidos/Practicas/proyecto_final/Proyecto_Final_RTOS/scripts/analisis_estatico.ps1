# Capas 2, 3 y 4 de docs/03-verificacion.md: cppcheck, clang-tidy (esp-clang) y MISRA C 2012 (complemento de cppcheck).
# Uso (desde PowerShell, en la carpeta del proyecto):  .\scripts\analisis_estatico.ps1 [-Etiqueta v1_ia] [-Fuente main\main.c]
# Requisitos (instalados el 2026-11-26):
#   - ESP-IDF v5.5.6 en C:\esp\v5.5 con herramientas en C:\Espressif\tools_v5.5 (incluye esp-clang y pyclang)
#   - cppcheck 2.22.0 en C:\Program Files\Cppcheck
#   - complemento MISRA de cppcheck 2.22.0 en %USERPROFILE%\tools\cppcheck-2.22.0\addons (el instalador de Windows no lo trae)
# Antes hay que compilar con .\scripts\compilar_v55.ps1 (genera build\compile_commands.json).
# Resultados en docs\evidencia\: cppcheck_<etiqueta>.txt, misra_<etiqueta>.txt, clang-tidy_<etiqueta>.txt y un resumen.
param([string]$Etiqueta = (Get-Date -Format "yyyyMMdd-HHmm"), [string]$Fuente = "main\main.c")
$ErrorActionPreference = "Continue"
$raiz = Split-Path -Parent $PSScriptRoot
$evid = Join-Path $raiz "docs\evidencia"
New-Item -ItemType Directory -Force $evid | Out-Null
$cppcheck = "C:\Program Files\Cppcheck\cppcheck.exe"
$misra = Join-Path $env:USERPROFILE "tools\cppcheck-2.22.0\addons\misra.py"
$python = (Get-Command python).Source
$fuenteAbs = Join-Path $raiz $Fuente
$db = Join-Path $raiz "build\compile_commands.json"
if (-not (Test-Path $db)) { throw "Falta build\compile_commands.json: compila antes con .\scripts\compilar_v55.ps1" }
$plantilla = '{file}:{line}: [{severity}] {id}: {message}'

function Get-SoloFuente($lineas) {
    # Deja solo los hallazgos en archivos del proyecto (main\), no en cabeceras de ESP-IDF
    $lineas | Where-Object { $_ -match '[\\/]main[\\/][^:]+:\d+' }
}

# Capa 2: cppcheck (errores, avisos, estilo, rendimiento, portabilidad)
$c = & $cppcheck "--project=$db" "--file-filter=$fuenteAbs" --enable=warning,style,performance,portability `
    --std=c11 --inline-suppr --suppress=missingIncludeSystem "--template=$plantilla" 2>&1 | ForEach-Object { "$_" }
$c2 = Get-SoloFuente $c
$c2 | Out-File "$evid\cppcheck_$Etiqueta.txt" -Encoding utf8

# Capa 4: MISRA C 2012 (subconjunto que cubre el complemento libre; sin textos de reglas, que son de pago)
$m = & $cppcheck "--project=$db" "--file-filter=$fuenteAbs" "--addon=$misra" "--addon-python=$python" --enable=style `
    --std=c11 --suppress=missingIncludeSystem "--template=$plantilla" 2>&1 | ForEach-Object { "$_" }
$m2 = Get-SoloFuente $m | Where-Object { $_ -match 'misra-c2012' }
$m2 | Out-File "$evid\misra_$Etiqueta.txt" -Encoding utf8

# Capa 3: clang-tidy con esp-clang (el clang de Espressif, que sí conoce el procesador Xtensa).
# idf.py clang-check exige configurar con IDF_TOOLCHAIN=clang, así que se analiza una copia en C:\b\pf_clang
# para no tocar la compilación con GCC de build\.
$copia = "C:\b\pf_clang"
if (Test-Path $copia) { Remove-Item -Recurse -Force $copia }
New-Item -ItemType Directory $copia | Out-Null
Copy-Item "$raiz\CMakeLists.txt" $copia
if (Test-Path "$raiz\sdkconfig.defaults") { Copy-Item "$raiz\sdkconfig.defaults" $copia }
Copy-Item -Recurse "$raiz\main" "$copia\main"
@"
Checks: 'clang-analyzer-*,bugprone-*,cert-*,misc-*,readability-*,-readability-magic-numbers,-readability-identifier-length'
"@ | Out-File "$copia\.clang-tidy" -Encoding ascii
$env:IDF_TOOLS_PATH = "C:\Espressif\tools_v5.5"
. "C:\esp\v5.5\esp-idf\export.ps1" 2>$null | Out-Null
$env:IDF_TOOLCHAIN = "clang"
Push-Location $copia
idf.py set-target esp32 2>$null | Out-Null
idf.py clang-check 2>$null | Out-Null
$t = if (Test-Path "warnings.txt") { Get-Content "warnings.txt" } else { @("clang-check no generó warnings.txt") }
Pop-Location
Remove-Item Env:\IDF_TOOLCHAIN
$t2 = Get-SoloFuente $t | Where-Object { $_ -match '(warning|error):' }
$t2 | Out-File "$evid\clang-tidy_$Etiqueta.txt" -Encoding utf8
$erroresSistema = @($t | Where-Object { $_ -match ' error:' }).Count

# Resumen por regla
function Get-Resumen($lineas, $patron) {
    $lineas | ForEach-Object { if ($_ -match $patron) { $Matches[1] } } | Group-Object | Sort-Object Count -Descending |
        ForEach-Object { "  {0,4}  {1}" -f $_.Count, $_.Name }
}
$res = @(
    "Análisis estático de $Fuente  (etiqueta: $Etiqueta, $(Get-Date -Format 'yyyy-MM-dd HH:mm'))",
    "cppcheck 2.22.0: $(@($c2).Count) hallazgos", (Get-Resumen $c2 '\] (\w+):'),
    "MISRA C 2012 (complemento de cppcheck, subconjunto): $(@($m2).Count) hallazgos", (Get-Resumen $m2 '(misra-c2012-[\d\.]+)'),
    "clang-tidy (esp-clang): $(@($t2).Count) hallazgos en main\; errores de compilación en todo el análisis: $erroresSistema", (Get-Resumen $t2 '\[([\w\.-]+)\]$')
)
$res = $res | ForEach-Object { $_ }   # aplana los resúmenes por regla
$res | Out-File "$evid\analisis_$Etiqueta.txt" -Encoding utf8
$res | ForEach-Object { Write-Host $_ }
