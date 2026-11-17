# Capa 5: simulación automática con Wokwi CLI. Requiere wokwi-cli y la variable WOKWI_CLI_TOKEN
# (token que creas tú en wokwi.com/dashboard/ci; no se escribe en ningún archivo del proyecto).
# Cuidado: el plan gratuito da 50 min de simulación por ventana móvil de 30 días.
param(
    [int]$TimeoutMs = 30000,
    [string]$Escenario = "tests/escenario.test.yaml"
)
$raiz = Split-Path -Parent $PSScriptRoot
if (-not $env:WOKWI_CLI_TOKEN) { throw "Falta la variable de entorno WOKWI_CLI_TOKEN" }
$evid = Join-Path $raiz "docs\evidencia"
New-Item -ItemType Directory -Force $evid | Out-Null
$marca = Get-Date -Format "yyyyMMdd-HHmmss"
wokwi-cli $raiz --scenario $Escenario --timeout $TimeoutMs `
    --serial-log-file "$evid\serial-$marca.log"
Write-Host "Código de salida: $LASTEXITCODE (42 = se agotó el tiempo sin completar el escenario)"
