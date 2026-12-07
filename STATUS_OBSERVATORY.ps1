$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PidFile = Join-Path $Root "data\observatory_pids.json"
Write-Host "=== JACKSTAR OBSERVATORY STATUS ===" -ForegroundColor Cyan
if (-not (Test-Path $PidFile)) {
    Write-Host "Services: STOPPED (run .\START_OBSERVATORY.ps1)" -ForegroundColor Yellow
} else {
    $info = Get-Content $PidFile -Raw | ConvertFrom-Json
    $obsRunning = [bool](Get-Process -Id $info.observatory_pid -ErrorAction SilentlyContinue)
    $astRunning = [bool](Get-Process -Id $info.astrocontrol_pid -ErrorAction SilentlyContinue)
    Write-Host "AXIOM Observatory (PID $($info.observatory_pid), port $($info.observatory_port)): Running=$obsRunning"
    Write-Host "AstroControlSim   (PID $($info.astrocontrol_pid), port $($info.astrocontrol_port)): Running=$astRunning"
    if ($obsRunning) {
        try {
            $hw = Invoke-RestMethod -Uri "http://127.0.0.1:$($info.observatory_port)/api/hardware" -TimeoutSec 3
            Write-Host "Health API OK | CPU=$($hw.cpu_percent)% | RAM Free=$($hw.ram_available_gb)/$($hw.ram_total_gb) GB | Disk Free=$($hw.disk_free_gb) GB" -ForegroundColor Green
        } catch {
            Write-Host "Health API UNREACHABLE" -ForegroundColor Red
        }
    }
}
Set-Location $Root
uv run axiom status
