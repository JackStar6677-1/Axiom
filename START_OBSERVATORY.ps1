param(
    [int]$ObservatoryPort = 8765,
    [int]$AstroPort = 9000,
    [switch]$OpenBrowser
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=== JACKSTAR OBSERVATORY — EVENT HORIZON LAUNCHER ===" -ForegroundColor Cyan
$uv = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uv) { throw "uv not found in PATH." }

# Stop existing managed instances if running
$PidFile = Join-Path $Root "data\observatory_pids.json"
if (Test-Path $PidFile) {
    & (Join-Path $Root "STOP_OBSERVATORY.ps1")
}

$LogDir = Join-Path $Root "data\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

# 1. Start AstroControlSim 50-Antenna Virtual TCP Server (86-byte Protocol.h)
$astroOut = Join-Path $LogDir "astrocontrol_server.out.log"
$astroErr = Join-Path $LogDir "astrocontrol_server.err.log"
$astroProc = Start-Process -FilePath "uv" -ArgumentList @("run", "python", "-m", "axiom.ecosystem.astrocontrol_server", "--port", "$AstroPort") `
    -WorkingDirectory $Root -RedirectStandardOutput $astroOut -RedirectStandardError $astroErr -PassThru -WindowStyle Hidden

# 2. Start AXIOM Observatory Unified Web UI & API
$obsOut = Join-Path $LogDir "observatory.out.log"
$obsErr = Join-Path $LogDir "observatory.err.log"
$obsProc = Start-Process -FilePath "uv" -ArgumentList @("run", "axiom", "observatory", "--port", "$ObservatoryPort") `
    -WorkingDirectory $Root -RedirectStandardOutput $obsOut -RedirectStandardError $obsErr -PassThru -WindowStyle Hidden

$pids = @{
    started_utc = (Get-Date).ToUniversalTime().ToString("o")
    astrocontrol_pid = $astroProc.Id
    astrocontrol_port = $AstroPort
    observatory_pid = $obsProc.Id
    observatory_port = $ObservatoryPort
}
$pids | ConvertTo-Json | Set-Content -Path $PidFile -Encoding UTF8

# Wait for HTTP health check
$healthy = $false
for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    try {
        $resp = Invoke-RestMethod -Uri "http://127.0.0.1:$ObservatoryPort/api/hardware" -TimeoutSec 2
        if ($resp.cpu_logical_cores -ge 1) { $healthy = $true; break }
    } catch {}
}

if (-not $healthy) {
    Write-Warning "Observatory health check did not respond within 10s. Inspect $obsErr"
    exit 1
}

Write-Host "[OK] AstroControlSim Virtual 50-Antenna TCP Server -> tcp://127.0.0.1:$AstroPort (PID $($astroProc.Id))" -ForegroundColor Green
Write-Host "[OK] AXIOM Observatory Web Control Center          -> http://127.0.0.1:$ObservatoryPort (PID $($obsProc.Id))" -ForegroundColor Green
Write-Host "Stop cleanly anytime with: .\STOP_OBSERVATORY.ps1" -ForegroundColor Yellow

if ($OpenBrowser) {
    Start-Process "http://127.0.0.1:$ObservatoryPort"
}
