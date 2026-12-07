<#
.SYNOPSIS
    Builds standalone Windows executables for PROJECT AXIOM:
      1. dist/axiom-cli-windows-x86_64.exe      (native pure-Rust computational engine)
      2. dist/AXIOM-Observatory.exe             (standalone Observatory + AstroControl + embedded Rust engine)
      3. dist/SHA256SUMS.txt                    (verifiable SHA-256 hashes)
#>
param(
    [switch]$SkipRustBuild,
    [switch]$SkipSmokeTest
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== PROJECT AXIOM — WINDOWS EXE BUILDER (v0.3.0) ===" -ForegroundColor Cyan

if (-not $SkipRustBuild) {
    Write-Host "[1/4] Building native Rust engine (axiom-cli.exe)..." -ForegroundColor Yellow
    $env:CARGO_BUILD_JOBS = "4"
    Push-Location (Join-Path $Root "rust")
    cargo build --release
    if ($LASTEXITCODE -ne 0) { Pop-Location ; exit $LASTEXITCODE }
    Pop-Location
}

$RustExe = Join-Path $Root "rust\target\release\axiom-cli.exe"
if (-not (Test-Path $RustExe)) {
    throw "Missing compiled Rust binary at $RustExe"
}

$DistDir = Join-Path $Root "dist"
New-Item -ItemType Directory -Force -Path $DistDir | Out-Null

$StandaloneRust = Join-Path $DistDir "axiom-cli-windows-x86_64.exe"
Copy-Item -Force $RustExe $StandaloneRust
Write-Host "[2/4] Exported native Rust binary -> $StandaloneRust" -ForegroundColor Green

Write-Host "[3/4] Packaging AXIOM-Observatory.exe via PyInstaller (lean scientific bundle)..." -ForegroundColor Yellow
$PyInstallerArgs = @(
    "run", "--with", "pyinstaller", "pyinstaller",
    "--noconfirm",
    "--clean",
    "--onefile",
    "--name", "AXIOM-Observatory",
    "--paths", "python",
    "--add-binary", "$RustExe;bin",
    "--add-data", "observatory;observatory",
    "--add-data", "results;results",
    "--add-data", "registry;registry",
    "--add-data", "data\manifest.json;data",
    "--exclude-module", "matplotlib",
    "--exclude-module", "scipy",
    "--exclude-module", "sklearn",
    "--exclude-module", "astropy",
    "--exclude-module", "h5py",
    "--exclude-module", "hdf5plugin",
    "--exclude-module", "pyarrow",
    "--exclude-module", "zarr",
    "--exclude-module", "docx",
    "--exclude-module", "pywt",
    "--exclude-module", "PIL",
    "--exclude-module", "tkinter",
    "python\axiom\desktop_entry.py"
)

& uv @PyInstallerArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$ObsExe = Join-Path $DistDir "AXIOM-Observatory.exe"
if (-not (Test-Path $ObsExe)) {
    throw "PyInstaller completed without producing $ObsExe"
}

Write-Host "[4/4] Generating SHA256SUMS.txt & running live EXE smoke tests..." -ForegroundColor Yellow
$HashLines = @()
foreach ($bin in @($StandaloneRust, $ObsExe)) {
    $h = (Get-FileHash -Algorithm SHA256 -Path $bin).Hash.ToLowerInvariant()
    $name = Split-Path -Leaf $bin
    $mb = [math]::Round((Get-Item $bin).Length / 1MB, 2)
    $HashLines += "$h  $name"
    Write-Host "  - $name ($mb MB) sha256=$($h.Substring(0,16))..." -ForegroundColor Cyan
}
$HashLines | Set-Content -Encoding ascii (Join-Path $DistDir "SHA256SUMS.txt")

if (-not $SkipSmokeTest) {
    & $StandaloneRust --help | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Smoke test failed for $StandaloneRust" }

    $verOut = & $ObsExe --version
    if ($LASTEXITCODE -ne 0) { throw "Smoke test --version failed for $ObsExe" }
    Write-Host "  EXE Version Check: $verOut" -ForegroundColor Green

    & $ObsExe audit | Select-Object -Last 3
    if ($LASTEXITCODE -ne 0) { throw "Smoke test audit failed for $ObsExe" }
}

Write-Host "BUILD COMPLETE: Artifacts ready in $DistDir" -ForegroundColor Green
