$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
Write-Host "=== RUNNING FULL PROJECT AXIOM RESEARCH CAMPAIGN (PHASE I -> III) ===" -ForegroundColor Cyan
uv run axiom fetch-data
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run axiom run-experiments
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run axiom run-phase2
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run python scripts\run_phase3_campaign.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run axiom audit
