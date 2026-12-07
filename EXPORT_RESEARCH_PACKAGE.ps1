$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root
Write-Host "=== EXPORTING DESKTOP AXIOM LIBRARY & CHATGPT REVIEW PACKAGE ===" -ForegroundColor Cyan
uv run python scripts\export_phase3_desktop_library.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Export completed cleanly." -ForegroundColor Green
