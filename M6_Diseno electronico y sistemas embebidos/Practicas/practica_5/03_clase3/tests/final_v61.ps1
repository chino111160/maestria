# Verificación final de la Parte 3 con ESP-IDF v6.1 nativo (equivale a correr_final.sh de la versión con Docker):
# estrés de 2 minutos con los stacks ajustados y el camino de error del ADC, y pruebas funcionales de la Parte 2
# con el build final por defecto. Las variantes de 24 s se piden aparte con correr_variantes_v61.ps1.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$D = "evidencia_idf61"
"== estres 2 min, stacks ajustados, opciones en 0, camino de error incluido"
& .\compilar.ps1 "-DSIMULAR_ERROR_ADC=1" 2>&1 | Out-String | Set-Content -Encoding utf8 "$D\compilar_estres.txt"
wokwi-cli . --scenario tests/estres.test.yaml --timeout 140000 --serial-log-file "$D\serial_estres.log" 2>&1 | Select-Object -Last 1
$r = @(python -I tests/resumen_metricas.py "$D\serial_estres.log"; python -I tests/verificar_log.py "$D\serial_estres.log" --acks 33)
$r | Set-Content -Encoding utf8 "$D\resumen_estres.txt"
$r
"== build final por defecto (opciones en 0, SIMULAR_ERROR_ADC=0) y pruebas de la Parte 2"
& .\compilar.ps1 "" 2>&1 | Out-String | Set-Content -Encoding utf8 "$D\compilar_final.txt"
Select-String -Path "$D\compilar_final.txt" -Pattern 'warning:|error:|binary size|Total image' | Where-Object { $_.Line -notmatch 'Bootloader' } | ForEach-Object { $_.Line }
wokwi-cli . --scenario tests/escenario.test.yaml --timeout 25000 --serial-log-file "$D\serial_escenario.log" 2>&1 | Select-Object -Last 1
python -I tests/verificar_log.py "$D\serial_escenario.log" --acks 2
wokwi-cli . --diagram-file tests/diagram_caliente.json --scenario tests/calentamiento.test.yaml --timeout 10000 2>&1 | Select-Object -Last 1
"FIN"
