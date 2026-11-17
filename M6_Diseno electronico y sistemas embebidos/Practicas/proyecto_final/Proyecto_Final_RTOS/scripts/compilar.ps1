# Compila el proyecto con ESP-IDF dentro de Docker (no hace falta instalar ESP-IDF en Windows).
# Uso:  .\scripts\compilar.ps1            (desde la carpeta Proyecto_Final_RTOS)
# Verifica antes que exista la etiqueta de la imagen en hub.docker.com/r/espressif/idf
param(
    [string]$Etiqueta = "v5.3",      # TODO: confirmar la versión 5.x que usa el curso
    [string]$Chip = "esp32"
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
docker run --rm -v "${raiz}:/project" -w /project "espressif/idf:$Etiqueta" `
    bash -c "idf.py set-target $Chip && idf.py build"
if ($LASTEXITCODE -ne 0) { throw "La compilación falló" }
Write-Host "OK: build/flasher_args.json y build/proyecto_final_rtos.elf generados"
