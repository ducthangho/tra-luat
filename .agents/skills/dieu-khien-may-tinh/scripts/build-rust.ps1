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

# Not in TEMP: for some accounts that is a folder everybody writes to.
$LocalBase = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { Join-Path $HOME 'AppData\Local' }
$TargetDir = Join-Path $LocalBase 'dkmt-rust-target'

# What the compiler writes on its way goes there too. This may be the user's own session, so put session variables back.
$oldCargoTarget, $oldBuildId, $oldTemp, $oldTmp = $env:CARGO_TARGET_DIR, $env:DKMT_BUILD_ID, $env:TEMP, $env:TMP
try {
    $env:CARGO_TARGET_DIR = $TargetDir
    $env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir 'tmp')).FullName
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $srcFiles = Get-ChildItem -LiteralPath $RustDir -Recurse -File |
            Where-Object { $_.FullName -notmatch '[\\/]target[\\/]' -and $_.Name -match '\.(rs|toml|lock|html)$' } |
            Sort-Object { $_.FullName.Substring($RustDir.Length).Replace('\', '/') }
        foreach ($f in $srcFiles) {
            $rel = [System.Text.Encoding]::UTF8.GetBytes($f.FullName.Substring($RustDir.Length).Replace('\', '/') + "`n")
            [void]$sha.TransformBlock($rel, 0, $rel.Length, $null, 0)
            $raw = [System.IO.File]::ReadAllBytes($f.FullName)
            $txt = [System.Text.Encoding]::UTF8.GetString($raw).Replace("`r`n", "`n")
            $lf = [System.Text.Encoding]::UTF8.GetBytes($txt)
            [void]$sha.TransformBlock($lf, 0, $lf.Length, $null, 0)
        }
        [void]$sha.TransformFinalBlock([byte[]]@(), 0, 0)
        $hashHex = ([System.BitConverter]::ToString($sha.Hash)).Replace('-', '').ToLowerInvariant().Substring(0, 12)
        $env:DKMT_BUILD_ID = "src-$hashHex"
    } finally {
        $sha.Dispose()
    }

    foreach ($crate in 'dkmt-router', 'dkmt-hostd') {
        cargo build --release --locked --manifest-path (Join-Path $RustDir "$crate\Cargo.toml")
        if ($LASTEXITCODE -ne 0) { throw "Failed building $crate (exit $LASTEXITCODE)" }
    }
} finally {
    $env:CARGO_TARGET_DIR, $env:DKMT_BUILD_ID, $env:TEMP, $env:TMP = $oldCargoTarget, $oldBuildId, $oldTemp, $oldTmp
}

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
