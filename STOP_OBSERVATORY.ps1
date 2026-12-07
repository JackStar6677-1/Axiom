$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PidFile = Join-Path $Root "data\observatory_pids.json"
if (-not (Test-Path $PidFile)) {
    Write-Host "No active observatory PID file found." -ForegroundColor Yellow
    exit 0
}
$info = Get-Content $PidFile -Raw | ConvertFrom-Json
foreach ($k in @("observatory_pid", "astrocontrol_pid")) {
    $pidVal = $info.$k
    if ($pidVal) {
        $p = Get-Process -Id $pidVal -ErrorAction SilentlyContinue
        if ($p) {
            Stop-Process -Id $pidVal -Force -ErrorAction SilentlyContinue
            Write-Host "[STOPPED] $k ($pidVal)" -ForegroundColor Green
        }
    }
}
Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
Write-Host "JackStar Observatory stopped cleanly." -ForegroundColor Cyan
