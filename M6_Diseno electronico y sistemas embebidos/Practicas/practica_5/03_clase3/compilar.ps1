# Compila 03_clase3 con ESP-IDF v6.1 NATIVO (sin Docker) con las opciones dadas.
# Uso: powershell -File compilar.ps1 ["-DOPT_TEMP_TIMER=1 ..."]   (sin argumento: valores por defecto de main.c)
# Muestra advertencias/errores y el tamano del firmware (idf.py size).
# Requiere que 'build' sea una junction a una ruta corta (C:\b\b3): la ruta del vault supera MAX_PATH.
param([string]$Opt = "")
. "C:\Espressif\tools\Microsoft.v6.1.PowerShell_profile.ps1" | Out-Null
Set-Location $PSScriptRoot
$salida = idf.py "-DOPT_FLAGS=$Opt" build 2>&1 | Out-String
$salida -split "`r?`n" | Where-Object { $_ -match 'warning:|error:|binary size' }
$tam = idf.py size 2>&1 | Out-String
$tam -split "`r?`n" | Where-Object { $_ -match 'Total image size|Total sizes|Flash Code|Flash Data|DIRAM' }
