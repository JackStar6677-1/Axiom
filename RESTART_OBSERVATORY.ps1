$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $Root "STOP_OBSERVATORY.ps1")
Start-Sleep -Seconds 1
& (Join-Path $Root "START_OBSERVATORY.ps1")
