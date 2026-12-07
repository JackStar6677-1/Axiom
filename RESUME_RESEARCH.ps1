$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
Write-Host "=== RESUMING PERSISTENT PROJECT AXIOM RESEARCH CHECKPOINTS ===" -ForegroundColor Cyan
if (Test-Path "data\discovery_checkpoints\job_queue.json") {
    $q = Get-Content "data\discovery_checkpoints\job_queue.json" -Raw | ConvertFrom-Json
    Write-Host "Tracked jobs in checkpoint:" ($q.jobs.PSObject.Properties | Measure-Object).Count
}
uv run python scripts\run_phase3_campaign.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run axiom audit
