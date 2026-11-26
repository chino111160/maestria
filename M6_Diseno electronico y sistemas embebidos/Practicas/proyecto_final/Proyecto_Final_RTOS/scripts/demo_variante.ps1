# Demo en vivo: deja en main\main.c una variante, la compila y muestra la huella del ELF.
# Uso:  powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 base   (version corregida v1c)
#       powershell -ExecutionPolicy Bypass -File .\scripts\demo_variante.ps1 I1     (o I2..I6)
# (Windows bloquea los scripts por defecto; -ExecutionPolicy Bypass lo permite solo para este comando.)
# Despues: en VS Code, boton de parar del simulador y F1 > Wokwi: Start Simulator.
# Comprobar que la linea "ELF file SHA256:" de la consola empieza igual que la huella impresa aqui.
param([Parameter(Mandatory = $true)][string]$Variante)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
if ($Variante -eq "base") { $src = Get-Item "inyecciones\base_v1c.c" }
else { $src = Get-ChildItem "inyecciones\$($Variante)_*.c" | Select-Object -First 1 }
if (-not $src) { throw "No existe la variante $Variante (use base, I1..I6)" }
Copy-Item $src.FullName "main\main.c" -Force
# Copy-Item conserva la fecha del original: sin esto ninja no recompila main.c
(Get-Item "main\main.c").LastWriteTime = Get-Date
Write-Host "Variante: $($src.Name). Compilando..."
$ErrorActionPreference = "Continue"
$registro = Join-Path $raiz "build\demo_compilacion.txt"   # build\ no se versiona
try { & .\scripts\compilar_v55.ps1 *> $registro }
catch { Add-Content -Path $registro -Value ("ERROR: " + $_.Exception.Message) }
Set-Location $raiz
$salida = Get-Content $registro -Raw
$adv = $salida -split "`r?`n" | Select-String -Pattern '(main[\\/]main\.c:\d+:\d+: (warning|error))|(\.h:\d+:\d+: warning)'
if ($adv) { Write-Host "Advertencias del compilador:" -ForegroundColor Yellow; $adv | ForEach-Object { Write-Host "  $($_.Line.Trim())" -ForegroundColor Yellow } }
else { Write-Host "Advertencias del compilador: ninguna" }
if ($salida -notmatch "Project build complete") {
    Get-Content $registro | Select-Object -Last 25 | ForEach-Object { Write-Host $_ }
    throw "La compilacion fallo (salida completa en build\demo_compilacion.txt)"
}
$huella = (Get-FileHash "build\proyecto_final_rtos.elf" -Algorithm SHA256).Hash.ToLower().Substring(0, 9)
Write-Host "Compilado. Huella esperada en la consola de Wokwi: ELF file SHA256: $huella" -ForegroundColor Green
