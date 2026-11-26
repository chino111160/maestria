# Compila el proyecto con ESP-IDF v5.5.6 instalado en Windows (C:\esp\v5.5, herramientas en C:\Espressif\tools_v5.5).
# El enunciado exige ESP-IDF v5.x. Uso (desde PowerShell):  .\scripts\compilar_v55.ps1
# build\ es un enlace a C:\b\pf para no superar el límite de 260 caracteres de las rutas de Windows.
param([string]$Chip = "esp32", [switch]$Limpio)
$ErrorActionPreference = "Continue"   # export.ps1 escribe en stderr aunque todo vaya bien
$raiz = Split-Path -Parent $PSScriptRoot
$corto = "C:\b\pf"

$env:IDF_TOOLS_PATH = "C:\Espressif\tools_v5.5"
. "C:\esp\v5.5\esp-idf\export.ps1" | Out-Null

if ($Limpio -and (Test-Path $corto)) { Remove-Item -Recurse -Force $corto }
New-Item -ItemType Directory -Force $corto | Out-Null
if (-not (Test-Path "$raiz\build")) { New-Item -ItemType Junction -Path "$raiz\build" -Target $corto | Out-Null }

Set-Location $raiz
if (-not (Test-Path "$raiz\sdkconfig")) { idf.py set-target $Chip; if ($LASTEXITCODE -ne 0) { throw "set-target falló" } }
idf.py build
if ($LASTEXITCODE -ne 0) { throw "La compilación falló" }
Write-Host "OK: build\flasher_args.json y build\proyecto_final_rtos.elf (ESP-IDF $(idf.py --version))"
