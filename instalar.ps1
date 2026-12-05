# Instala job-radar y programa la búsqueda diaria en Windows.
# Uso:  powershell -ExecutionPolicy Bypass -File instalar.ps1 [-Hora 09:00] [-SinTarea]
param(
    [string]$Hora = "09:00",
    [switch]$SinTarea
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "1/4  Entorno virtual de Python (.venv)"
if (-not (Test-Path ".venv")) { python -m venv .venv }
& ".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& ".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt

Write-Host "2/4  Configuración"
if (-not (Test-Path "config.json")) {
    Copy-Item "config.example.json" "config.json"
    Write-Host "     Se creó config.json: completalo con tus datos, stack y filtros."
}

Write-Host "3/4  Autocomprobación"
& ".venv\Scripts\python.exe" "scripts\diario.py" --test
& ".venv\Scripts\python.exe" "scripts\agente.py" --test

if ($SinTarea) { Write-Host "4/4  Tarea programada: omitida (-SinTarea)"; exit 0 }

Write-Host "4/4  Tarea programada 'JobRadarDiario' todos los días a las $Hora"
$accion = New-ScheduledTaskAction -Execute (Join-Path $PSScriptRoot "run-diario.bat") -WorkingDirectory $PSScriptRoot
$disparo = New-ScheduledTaskTrigger -Daily -At $Hora
# StartWhenAvailable: si la PC estaba apagada a esa hora, corre apenas se prende.
$ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "JobRadarDiario" -Action $accion -Trigger $disparo -Settings $ajustes -Force | Out-Null

Write-Host ""
Write-Host "Listo. Probalo ya mismo con:  .\run-diario.bat"
Write-Host "El reporte queda en postulaciones\diario-FECHA.md y el log en postulaciones\historial-diario.log"
