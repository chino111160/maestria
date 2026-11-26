<#
Parte II de la guia "Lab LoRaWAN ChirpStack" (manual, cap. 11, pags. 153-156): ChirpStack v4 en 5 contenedores
con `docker run`, red iot_net, gateway en modo Packet Forwarder (Semtech UDP 1700). Mismos nombres y puertos que
la guia (Tabla 11.8): postgres, redis, mi_mqtt (1883), chirpstack-gateway-bridge (1700/udp), chirpstack (8080).

Uso (PowerShell, desde esta carpeta):
  .\desplegar.ps1                    # despliega con us915_0 (sub-banda 1, la de la guia)
  .\desplegar.ps1 -Region us915_1    # sub-banda 2 (la del gateway comun y del firmware de los nodos)
  .\desplegar.ps1 -Estado            # docker ps y ultimas lineas de los logs
  .\desplegar.ps1 -Parar             # para y borra los 5 contenedores (los volumenes con los datos se conservan)

Si el UDP 1700 lo ocupa la pila l10 del banco (pasarela_real/), se le quita el puerto antes de desplegar.
La region del ChirpStack, la del gateway (Channels ...) y la sub-banda de los nodos (comando `sb`) DEBEN coincidir.
#>
param([ValidateSet("us915_0", "us915_1")] [string]$Region = "us915_0", [switch]$Parar, [switch]$Estado)
# "Continue": Windows PowerShell 5.1 trata como error lo que docker escribe en stderr (avisos de progreso);
# el fallo real se detecta con $LASTEXITCODE.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$nombres = "chirpstack", "chirpstack-gateway-bridge", "mi_mqtt", "redis", "postgres"

function Invoke-Docker {
    param([string[]]$Argumentos)
    & docker @Argumentos 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch '^[0-9a-f]{64}$' }
    if ($LASTEXITCODE -ne 0) { throw "docker $($Argumentos[0..1] -join ' ') fallo (codigo $LASTEXITCODE)" }
}

if ($Parar) {
    foreach ($n in $nombres) { docker rm -f $n 2>$null | Out-Null; "parado: $n" }
    return
}
if ($Estado) {
    docker ps --filter network=iot_net --format "table {{.Names}}`t{{.Image}}`t{{.Ports}}`t{{.Status}}"
    foreach ($n in "chirpstack", "chirpstack-gateway-bridge") { "--- $n"; docker logs --tail 5 $n 2>&1 | ForEach-Object { "$_" } }
    return
}

# 0. Liberar el UDP 1700 si lo tiene la pila l10 (publicado con pasarela_real/docker-compose.puerto1700.yml)
$l10 = docker ps --filter name=l10-gateway-bridge --format "{{.Ports}}"
if ($l10 -match "1700") {
    "Quitando el puerto 1700 a la pila l10 del banco..."
    Invoke-Docker @("compose", "-p", "l10", "-f", "..\Practicas-Banco-Deet\tablero\run\pc\l10\docker-compose.yml", "up", "-d", "chirpstack-gateway-bridge")
}

# Clave de la API: aleatoria, una vez, fuera de git
if (-not (Test-Path .secreto_api)) {
    $b = New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
    [IO.File]::WriteAllText("$PSScriptRoot\.secreto_api", [Convert]::ToBase64String($b))
}
$secreto = (Get-Content .secreto_api -Raw).Trim()
$cfg = Join-Path $PSScriptRoot "configuration"

# 4. Red compartida
if (-not (docker network ls --format "{{.Name}}" | Select-String -SimpleMatch -Pattern "iot_net" -Quiet)) { Invoke-Docker @("network", "create", "iot_net") }

foreach ($n in $nombres) { docker rm -f $n 2>$null | Out-Null }

Invoke-Docker @("run", "-d", "--name", "postgres", "--network", "iot_net",
    "-e", "POSTGRES_USER=chirpstack", "-e", "POSTGRES_PASSWORD=chirpstack", "-e", "POSTGRES_DB=chirpstack",
    "-v", "$PSScriptRoot\init-db:/docker-entrypoint-initdb.d", "-v", "postgresqldata:/var/lib/postgresql/data",
    "--restart", "unless-stopped", "postgres:14-alpine")
# Esperar a PostgreSQL: si chirpstack arranca antes, falla una vez ("error connecting to server") y se reinicia
for ($i = 0; $i -lt 30; $i++) { docker exec postgres pg_isready -U chirpstack 2>&1 | Out-Null; if ($LASTEXITCODE -eq 0) { break }; Start-Sleep -Seconds 1 }

Invoke-Docker @("run", "-d", "--name", "redis", "--network", "iot_net", "-v", "redisdata:/data",
    "--restart", "unless-stopped", "redis:7-alpine", "redis-server", "--save", "300", "1", "--save", "60", "100", "--appendonly", "no")

Invoke-Docker @("run", "-d", "--name", "mi_mqtt", "--network", "iot_net", "-p", "1883:1883",
    "-v", "$cfg\mosquitto\config:/mosquitto/config", "-v", "$cfg\mosquitto\data:/mosquitto/data",
    "--restart", "unless-stopped", "eclipse-mosquitto:2")

$puente = @("run", "-d", "--name", "chirpstack-gateway-bridge", "--network", "iot_net", "-p", "1700:1700/udp",
    "-v", "$cfg\chirpstack-gateway-bridge:/etc/chirpstack-gateway-bridge", "--restart", "unless-stopped")
if ($Region -ne "us915_0") {
    $puente += "-e", "INTEGRATION__MQTT__EVENT_TOPIC_TEMPLATE=$Region/gateway/{{ .GatewayID }}/event/{{ .EventType }}"
    $puente += "-e", "INTEGRATION__MQTT__STATE_TOPIC_TEMPLATE=$Region/gateway/{{ .GatewayID }}/state/{{ .StateType }}"
    $puente += "-e", "INTEGRATION__MQTT__COMMAND_TOPIC_TEMPLATE=$Region/gateway/{{ .GatewayID }}/command/#"
}
$puente += "chirpstack/chirpstack-gateway-bridge:4", "-c", "/etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml"
Invoke-Docker $puente

Invoke-Docker @("run", "-d", "--name", "chirpstack", "--network", "iot_net", "-p", "8080:8080",
    "-e", "MQTT_BROKER_HOST=mi_mqtt", "-e", "REDIS_HOST=redis", "-e", "POSTGRESQL_HOST=postgres",
    "-e", "CHIRPSTACK_REGION=$Region", "-e", "API_SECRET=$secreto",
    "-v", "$cfg\chirpstack:/etc/chirpstack", "--restart", "unless-stopped", "chirpstack/chirpstack:4", "-c", "/etc/chirpstack")

"Desplegado con region $Region. Web: http://localhost:8080 (admin/admin). Comprobacion: .\desplegar.ps1 -Estado"
