# Compila (ESP-IDF v6.1 nativo, compilar.ps1) y mide 24 s en Wokwi CLI (tests/medicion.test.yaml) cada variante.
# Uso (desde 03_clase3): .\tests\correr_variantes_v61.ps1 nombre "flags -D" [nombre "flags" ...]
# En "flags", la palabra BASE se sustituye por los stacks de partida (3072 x4 y 4096 para T_monitor).
# Deja evidencia_idf61/serial_<n>.log, compilar_<n>.txt y resumen_<n>.txt.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$D = "evidencia_idf61"
New-Item -ItemType Directory -Force $D | Out-Null
$BASE = "-DSTACK_T_ALARMA=3072 -DSTACK_T_CORRIENTE=3072 -DSTACK_T_TEMPERATURA=3072 -DSTACK_T_PANEL=3072 -DSTACK_T_MONITOR=4096"
for ($i = 0; $i -lt $args.Count; $i += 2) {
    $n = $args[$i]; $f = ([string]$args[$i + 1]).Replace("BASE", $BASE).Trim()
    "== ${n}: $f"
    & "$PSScriptRoot\..\compilar.ps1" $f 2>&1 | Out-String | Set-Content -Encoding utf8 "$D\compilar_$n.txt"
    Select-String -Path "$D\compilar_$n.txt" -Pattern 'warning:|error:' | ForEach-Object { $_.Line; "(hay advertencias)" }
    wokwi-cli . --scenario tests/medicion.test.yaml --timeout 40000 --serial-log-file "$D\serial_$n.log" 2>&1 | Select-Object -Last 1
    $r = @()
    $r += Select-String -Path "$D\compilar_$n.txt" -Pattern 'binary size|Total image size' | Where-Object { $_.Line -notmatch 'Bootloader' } | ForEach-Object { $_.Line -replace '^python.exe : ', '' }
    $r += python -I tests/resumen_metricas.py "$D\serial_$n.log"
    $r += python -I tests/verificar_log.py "$D\serial_$n.log" --acks 6 | Select-Object -Last 4
    $r | Set-Content -Encoding utf8 "$D\resumen_$n.txt"
    $r
}
