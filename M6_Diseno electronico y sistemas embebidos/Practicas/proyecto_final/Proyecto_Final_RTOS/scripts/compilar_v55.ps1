# Compila el proyecto con ESP-IDF v5.5.6 instalado en Windows (C:\esp\v5.5, herramientas en C:\Espressif\tools_v5.5).
# El enunciado exige ESP-IDF v5.x. Uso (desde PowerShell):  .\scripts\compilar_v55.ps1
# build\ es un enlace a C:\b\pf para no superar el límite de 260 caracteres de las rutas de Windows.
param([string]$Chip = "esp32", [switch]$Limpio)
$ErrorActionPreference = "Continue"   # export.ps1 escribe en stderr aunque todo vaya bien
$raiz = Split-Path -Parent $PSScriptRoot
$corto = "C:\b\pf"

# La extensión ESP-IDF de VS Code (configurada con v6.1) inyecta en sus terminales variables
# que apuntan a otra versión; se quitan para que export.ps1 cargue solo la v5.5.
# MSYSTEM llega si VS Code se abrió desde Git Bash: ESP-IDF lo ve y aborta con
# "MSys/Mingw is not supported".
foreach ($v in "MSYSTEM","IDF_PATH","IDF_PYTHON_ENV_PATH","ESP_IDF_VERSION","IDF_TARGET","OPENOCD_SCRIPTS","ESP_ROM_ELF_DIR","IDF_COMPONENT_MANAGER","IDF_CCACHE_ENABLE") {
    Remove-Item "Env:$v" -ErrorAction SilentlyContinue
}
# PATH limpio de Windows (máquina + usuario): sin lo que agregan Git Bash o la extensión v6.1,
# que en la terminal de VS Code impedía a ninja encontrar ccache.
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
$env:IDF_TOOLS_PATH = "C:\Espressif\tools_v5.5"
. "C:\esp\v5.5\esp-idf\export.ps1" | Out-Null

if ($Limpio -and (Test-Path $corto)) { Remove-Item -Recurse -Force $corto }
New-Item -ItemType Directory -Force $corto | Out-Null
if (-not (Test-Path "$raiz\build")) { New-Item -ItemType Junction -Path "$raiz\build" -Target $corto | Out-Null }

Set-Location $raiz
if (-not (Test-Path "$raiz\sdkconfig")) { idf.py set-target $Chip; if ($LASTEXITCODE -ne 0) { throw "set-target falló" } }
# Sin ccache: en la terminal de VS Code ninja no lo encontraba ("CreateProcess failed").
# Sin él, ninja llama al compilador por su ruta completa.
idf.py --no-ccache build
if ($LASTEXITCODE -ne 0) { throw "La compilación falló" }
Write-Host "OK: build\flasher_args.json y build\proyecto_final_rtos.elf (ESP-IDF $(idf.py --version))"
