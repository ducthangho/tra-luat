param(
    [switch]$NoDaemon
)
$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Split-Path -Parent $ScriptDir
$RustDir = Join-Path $SkillDir 'rust'

if (-not (Get-Command 'cargo' -ErrorAction SilentlyContinue)) {
    throw 'cargo not found in PATH. Install Rust (rustup.rs) or use python scripts/dc-router.py.'
}

$TargetDir = Join-Path $env:TEMP 'dkmt-rust-target'
$env:CARGO_TARGET_DIR = $TargetDir

cargo build --release --locked --manifest-path (Join-Path $RustDir 'dkmt-router\Cargo.toml')
if ($LASTEXITCODE -ne 0) { throw "Failed building dkmt-router (exit $LASTEXITCODE)" }

cargo build --release --locked --manifest-path (Join-Path $RustDir 'dkmt-hostd\Cargo.toml')
if ($LASTEXITCODE -ne 0) { throw "Failed building dkmt-hostd (exit $LASTEXITCODE)" }

$RouterDst = Join-Path $ScriptDir 'dkmt-router.exe'
$HostdDst = Join-Path $ScriptDir 'dkmt-hostd.exe'

# A running .exe cannot be overwritten, and the daemon finishes its current calls before it exits.
function Copy-WithRetry([string]$From, [string]$To) {
    for ($i = 0; $i -lt 50; $i++) {
        try {
            Copy-Item -Force -LiteralPath $From -Destination $To -ErrorAction Stop
            return
        } catch {
            if ($i -eq 49) { throw "Cannot replace $To. Stop the process that is using it, then run again." }
            Start-Sleep -Milliseconds 200
        }
    }
}

if (Test-Path -LiteralPath $RouterDst) {
    & $RouterDst daemon stop 2>$null | Out-Null
}
Copy-WithRetry (Join-Path $TargetDir 'release\dkmt-router.exe') $RouterDst
Copy-WithRetry (Join-Path $TargetDir 'release\dkmt-hostd.exe') $HostdDst

if (-not $NoDaemon) {
    & $RouterDst daemon start 2>$null | Out-Null
}

Write-Output ([pscustomobject]@{
    ok     = $true
    router = $RouterDst
    hostd  = $HostdDst
} | ConvertTo-Json -Compress)
