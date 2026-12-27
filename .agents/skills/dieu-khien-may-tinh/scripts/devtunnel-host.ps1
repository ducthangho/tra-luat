param(
    [ValidateSet('start', 'status', 'stop', 'ensure-autostart', 'remove-autostart', 'export-client-entry', 'refresh-token', 'ensure-watchdog', 'remove-watchdog')]
    [string]$Action = 'status',
    [int]$Port = 18765,
    [string]$TunnelId = '',
    [string]$Alias = '',
    [string]$TokenExpiration = '30d',
    [string]$StatePath = '',
    [ValidateSet('', 'devtunnel', 'direct')]
    [string]$TransportMode = '',
    [string]$PublicUrl = '',
    [switch]$IncludeSecret,
    [switch]$ForceRefresh
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$DefaultStatePath = Join-Path $HOME '.gemini\config\dkmt-host-state.json'
$CustomStatePathProvided = -not [string]::IsNullOrWhiteSpace($StatePath)
if (-not $CustomStatePathProvided) {
    $StatePath = $DefaultStatePath
}

$ScriptFullPath = $MyInvocation.MyCommand.Path
$ScriptDir = Split-Path -Parent $ScriptFullPath
$McpServerPath = Join-Path $ScriptDir 'mcp-devtunnel-server.mjs'
$HostdPath = Join-Path $ScriptDir 'dkmt.cmd'
$ConfigDir = Split-Path -Parent $StatePath
$McpLogOut = Join-Path $ConfigDir 'dkmt-mcp-server.log'
$McpLogErr = Join-Path $ConfigDir 'dkmt-mcp-server.err.log'
$TunnelLogOut = Join-Path $ConfigDir 'dkmt-devtunnel-host.log'
$TunnelLogErr = Join-Path $ConfigDir 'dkmt-devtunnel-host.err.log'
$RunKeyPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$RunValueName = 'DKMTDevTunnelHost'
$WatchdogTaskName = 'DKMTDevTunnelWatchdog'

function Ensure-ConfigDir {
    param([string]$PathToDir)
    if (-not [string]::IsNullOrWhiteSpace($PathToDir) -and -not (Test-Path -LiteralPath $PathToDir)) {
        New-Item -ItemType Directory -Path $PathToDir -Force | Out-Null
    }
}

function Format-NativeArg {
    param([string]$Arg)
    if ($null -eq $Arg) {
        return '""'
    }
    if ($Arg.Length -eq 0) {
        return '""'
    }
    if ($Arg -notmatch '[\s"]') {
        return $Arg
    }
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append('"')
    $backslashes = 0
    for ($i = 0; $i -lt $Arg.Length; $i++) {
        $ch = $Arg[$i]
        if ($ch -eq '\') {
            $backslashes++
        } elseif ($ch -eq '"') {
            [void]$sb.Append('\', $backslashes * 2 + 1)
            [void]$sb.Append('"')
            $backslashes = 0
        } else {
            if ($backslashes -gt 0) {
                [void]$sb.Append('\', $backslashes)
                $backslashes = 0
            }
            [void]$sb.Append($ch)
        }
    }
    if ($backslashes -gt 0) {
        [void]$sb.Append('\', $backslashes * 2)
    }
    [void]$sb.Append('"')
    return $sb.ToString()
}

function Invoke-NativeCommand {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [string[]]$Arguments = @()
    )
    $formattedArgs = ($Arguments | ForEach-Object { Format-NativeArg -Arg $_ }) -join ' '
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    if ($FilePath -match '\.(cmd|bat)$') {
        $comspec = $env:ComSpec
        if ([string]::IsNullOrWhiteSpace($comspec)) {
            $comspec = 'cmd.exe'
        }
        $psi.FileName = $comspec
        $psi.Arguments = "/d /s /c `"`"$FilePath`" $formattedArgs`""
    } else {
        $psi.FileName = $FilePath
        $psi.Arguments = $formattedArgs
    }
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $psi.StandardErrorEncoding = [System.Text.Encoding]::UTF8

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    try {
        [void]$proc.Start()
        $stdoutTask = $proc.StandardOutput.ReadToEndAsync()
        $stderrTask = $proc.StandardError.ReadToEndAsync()
        $proc.WaitForExit()
        $stdoutText = $stdoutTask.GetAwaiter().GetResult()
        $stderrText = $stderrTask.GetAwaiter().GetResult()
        return [pscustomobject]@{
            ExitCode = [int]$proc.ExitCode
            Stdout   = [string]$stdoutText
            Stderr   = [string]$stderrText
        }
    } finally {
        $proc.Dispose()
    }
}

function New-RandomSecret {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($bytes)
    } finally {
        $rng.Dispose()
    }
    return ([System.BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()
}

function Set-PrivateFileAcl {
    param([Parameter(Mandatory = $true)][string]$FilePath)
    if (-not (Test-Path -LiteralPath $FilePath)) {
        throw "Cannot lock ACL: file does not exist: $FilePath"
    }
    $currentSid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    $userGrant = "*$($currentSid):F"
    $icaclsCmd = Get-Command 'icacls.exe' -ErrorAction SilentlyContinue
    if (-not $icaclsCmd) {
        $icaclsCmd = Get-Command 'icacls' -ErrorAction SilentlyContinue
    }
    if (-not $icaclsCmd) {
        throw 'icacls utility not found'
    }
    $res = Invoke-NativeCommand -FilePath $icaclsCmd.Source -Arguments @(
        $FilePath,
        '/inheritance:r',
        '/grant:r',
        $userGrant,
        '*S-1-5-18:F',
        '*S-1-5-32-544:F'
    )
    if ($res.ExitCode -ne 0) {
        throw "Failed to lock ACL on state file (icacls exit code $($res.ExitCode))"
    }
}

function Read-HostState {
    if (-not (Test-Path -LiteralPath $StatePath)) {
        return $null
    }
    try {
        $raw = [System.IO.File]::ReadAllText($StatePath, [System.Text.Encoding]::UTF8)
        if ($raw.Length -gt 0 -and $raw[0] -eq [char]0xFEFF) {
            $raw = $raw.Substring(1)
        }
        return ($raw | ConvertFrom-Json)
    } catch {
        return $null
    }
}

function Save-HostState {
    param([psobject]$State)
    Ensure-ConfigDir -PathToDir $ConfigDir
    $existed = Test-Path -LiteralPath $StatePath
    if (-not $existed) {
        [System.IO.File]::WriteAllBytes($StatePath, [byte[]]@())
    }
    try {
        Set-PrivateFileAcl -FilePath $StatePath
    } catch {
        if (-not $existed -and (Test-Path -LiteralPath $StatePath)) {
            Remove-Item -LiteralPath $StatePath -Force -ErrorAction SilentlyContinue
        }
        throw
    }
    $json = $State | ConvertTo-Json -Depth 6
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($StatePath, $json, $utf8NoBom)
}

function Find-DevTunnelExe {
    $localBin = Join-Path $HOME '.local\bin\devtunnel.exe'
    if (Test-Path -LiteralPath $localBin) {
        return $localBin
    }
    $cmd = Get-Command 'devtunnel.exe' -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source) {
        return $cmd.Source
    }
    $cmd2 = Get-Command 'devtunnel' -ErrorAction SilentlyContinue
    if ($cmd2 -and $cmd2.Source) {
        return $cmd2.Source
    }
    throw 'devtunnel.exe not found in $HOME\.local\bin or PATH.'
}

function Assert-MicrosoftDevTunnelSignature {
    param([string]$ExePath)
    if (-not (Test-Path -LiteralPath $ExePath)) {
        throw "devtunnel executable not found: $ExePath"
    }

    if (-not ('DkmtWinTrust' -as [type])) {
        Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class DkmtWinTrust
{
    private const uint WTD_UI_NONE = 2;
    private const uint WTD_REVOKE_NONE = 0;
    private const uint WTD_CHOICE_FILE = 1;
    private const uint WTD_STATEACTION_VERIFY = 1;
    private const uint WTD_STATEACTION_CLOSE = 2;
    private const uint WTD_CACHE_ONLY_URL_RETRIEVAL = 0x00001000;

    private static readonly Guid WINTRUST_ACTION_GENERIC_VERIFY_V2 =
        new Guid("00AAC56B-CD44-11d0-8CC2-00C04FC295EE");

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct WINTRUST_FILE_INFO
    {
        public uint cbStruct;
        [MarshalAs(UnmanagedType.LPWStr)]
        public string pcwszFilePath;
        public IntPtr hFile;
        public IntPtr pgKnownSubject;
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct WINTRUST_DATA
    {
        public uint cbStruct;
        public IntPtr pPolicyCallbackData;
        public IntPtr pSIPClientData;
        public uint dwUIChoice;
        public uint fdwRevocationChecks;
        public uint dwUnionChoice;
        public IntPtr pFile;
        public uint dwStateAction;
        public IntPtr hWVTStateData;
        public IntPtr pwszURLReference;
        public uint dwProvFlags;
        public uint dwUIContext;
        public IntPtr pSignatureSettings;
    }

    [DllImport("wintrust.dll", ExactSpelling = true, SetLastError = false, CharSet = CharSet.Unicode)]
    private static extern int WinVerifyTrust(
        IntPtr hwnd,
        ref Guid pgActionID,
        ref WINTRUST_DATA pWVTData
    );

    public static int VerifyFile(string filePath)
    {
        Guid action = WINTRUST_ACTION_GENERIC_VERIFY_V2;
        WINTRUST_FILE_INFO fileInfo = new WINTRUST_FILE_INFO
        {
            cbStruct = (uint)Marshal.SizeOf(typeof(WINTRUST_FILE_INFO)),
            pcwszFilePath = filePath,
            hFile = IntPtr.Zero,
            pgKnownSubject = IntPtr.Zero
        };

        IntPtr pFileInfo = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(WINTRUST_FILE_INFO)));
        WINTRUST_DATA trustData = new WINTRUST_DATA
        {
            cbStruct = (uint)Marshal.SizeOf(typeof(WINTRUST_DATA)),
            pPolicyCallbackData = IntPtr.Zero,
            pSIPClientData = IntPtr.Zero,
            dwUIChoice = WTD_UI_NONE,
            fdwRevocationChecks = WTD_REVOKE_NONE,
            dwUnionChoice = WTD_CHOICE_FILE,
            pFile = pFileInfo,
            dwStateAction = WTD_STATEACTION_VERIFY,
            hWVTStateData = IntPtr.Zero,
            pwszURLReference = IntPtr.Zero,
            dwProvFlags = WTD_CACHE_ONLY_URL_RETRIEVAL,
            dwUIContext = 0,
            pSignatureSettings = IntPtr.Zero
        };

        bool verified = false;
        try
        {
            Marshal.StructureToPtr(fileInfo, pFileInfo, false);
            int hr = WinVerifyTrust(IntPtr.Zero, ref action, ref trustData);
            verified = true;
            return hr;
        }
        finally
        {
            if (verified)
            {
                trustData.dwStateAction = WTD_STATEACTION_CLOSE;
                WinVerifyTrust(IntPtr.Zero, ref action, ref trustData);
            }
            Marshal.DestroyStructure(pFileInfo, typeof(WINTRUST_FILE_INFO));
            Marshal.FreeHGlobal(pFileInfo);
        }
    }
}
'@
    }

    $hr = [DkmtWinTrust]::VerifyFile($ExePath)
    if ($hr -ne 0) {
        $hex = ('0x{0:X8}' -f ([uint32]([BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$hr), 0))))
        throw "devtunnel.exe Authenticode signature verification failed (WinVerifyTrust=$hex): $ExePath"
    }

    $cert = $null
    $cert2 = $null
    try {
        try {
            $cert = [System.Security.Cryptography.X509Certificates.X509Certificate]::CreateFromSignedFile($ExePath)
            $cert2 = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new($cert)
        } catch {
            throw "devtunnel.exe has no readable Authenticode certificate: $ExePath"
        }

        $simpleName = [string]$cert2.GetNameInfo([System.Security.Cryptography.X509Certificates.X509NameType]::SimpleName, $false)
        if ($simpleName -ne 'Microsoft Corporation') {
            throw "devtunnel.exe signer is not Microsoft Corporation (signer: $simpleName)"
        }
    } finally {
        if ($cert2) { $cert2.Dispose() }
        if ($cert) { $cert.Dispose() }
    }
}

function Mask-TunnelHost {
    param([string]$Url)
    if ([string]::IsNullOrWhiteSpace($Url)) {
        return ''
    }
    try {
        $uri = [System.Uri]$Url
        $h = $uri.Host
        if ($h.Length -le 12) {
            return '***'
        }
        return ($h.Substring(0, 4) + '***' + $h.Substring($h.Length - 16))
    } catch {
        return '***'
    }
}

# The secret as stored: '' when there is none yet, otherwise a usable one, or an error that says so.
function Get-StoredSecret {
    param([psobject]$State)
    if (-not $State -or -not $State.PSObject.Properties['localSecret']) { return '' }
    $value = $State.localSecret
    if ($value -is [string] -and [string]::IsNullOrWhiteSpace($value)) { return '' }
    if ($value -isnot [string] -or $value -cnotmatch '^[!-~]{32,}\z') {
        throw 'The localSecret in the state file must have at least 32 characters, only visible ASCII ones.'
    }
    return $value
}

# True when the port proves, without being given the secret, that it knows it: `port_proof` in rust/common/netroute.rs.
function Test-PortKnowsSecret {
    param(
        [int]$CheckPort,
        [string]$LocalSecret
    )
    if ($LocalSecret -cnotmatch '^[!-~]{32,}\z') { return $false }
    $challenge = New-RandomSecret
    $resp = $null
    $hmac = $null
    try {
        $req = [System.Net.HttpWebRequest]::Create("http://127.0.0.1:$CheckPort/health")
        $req.Method = 'GET'
        $req.Proxy = $null
        $req.AllowAutoRedirect = $false
        $req.KeepAlive = $false
        $req.Timeout = 3000
        $req.Headers.Add('X-DKMT-Challenge', $challenge)
        try {
            $resp = $req.GetResponse()
        } catch [System.Net.WebException] {
            # The expected answer: 401, since no secret was sent.
            $resp = $_.Exception.Response
        }
        if (-not $resp) { return $false }
        $name = ([string]$resp.Headers['X-DKMT-Actual-Computer']).Trim().ToLowerInvariant()
        $text = "dkmt-port-proof-v1`n$CheckPort`n$challenge`n$name"
        $hmac = New-Object System.Security.Cryptography.HMACSHA256 (, [System.Text.Encoding]::UTF8.GetBytes($LocalSecret))
        $want = [System.BitConverter]::ToString($hmac.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($text))).Replace('-', '')
        $got = ([string]$resp.Headers['X-DKMT-Proof']).Trim().ToUpperInvariant()
        if ($name.Length -eq 0 -or $got.Length -ne $want.Length) { return $false }
        $diff = 0
        for ($i = 0; $i -lt $want.Length; $i++) { $diff = $diff -bor ([int]$want[$i] -bxor [int]$got[$i]) }
        return $diff -eq 0
    } catch {
        return $false
    } finally {
        if ($hmac) { $hmac.Dispose() }
        if ($resp) { $resp.Dispose() }
    }
}

function Test-McpHealth {
    param(
        [int]$CheckPort,
        [string]$LocalSecret
    )
    $resp = $null
    $stream = $null
    $reader = $null
    try {
        $req = [System.Net.HttpWebRequest]::Create("http://127.0.0.1:$CheckPort/health")
        $req.Method = 'GET'
        $req.Proxy = $null
        $req.AllowAutoRedirect = $false
        $req.Timeout = 3000
        $req.ReadWriteTimeout = 3000
        if ([string]::IsNullOrWhiteSpace($LocalSecret)) { return $null }
        if (-not (Test-PortKnowsSecret -CheckPort $CheckPort -LocalSecret $LocalSecret)) { return $null }
        $req.Headers.Add('X-DKMT-Secret', $LocalSecret)
        $resp = $req.GetResponse()
        $stream = $resp.GetResponseStream()
        $reader = New-Object System.IO.StreamReader($stream, [System.Text.Encoding]::UTF8)
        $body = $reader.ReadToEnd()
        if ([string]::IsNullOrWhiteSpace($body)) {
            return $null
        }
        $parsed = $body | ConvertFrom-Json
        if ($parsed -and ($parsed.ok -eq $true)) {
            return $parsed
        }
    } catch {
        return $null
    } finally {
        if ($reader) { $reader.Dispose() }
        if ($stream) { $stream.Dispose() }
        if ($resp) { $resp.Dispose() }
    }
    return $null
}

function Find-TunnelPortUrl {
    param(
        [string]$DevTunnelExe,
        [string]$Tid,
        [int]$TargetPort
    )
    $cmdRes = Invoke-NativeCommand -FilePath $DevTunnelExe -Arguments @('show', $Tid, '--json')
    if ($cmdRes.ExitCode -ne 0) {
        return ''
    }
    $raw = $cmdRes.Stdout.Trim()
    if ([string]::IsNullOrWhiteSpace($raw)) {
        return ''
    }
    try {
        $obj = $raw | ConvertFrom-Json
    } catch {
        return ''
    }
    $tunnel = $null
    if ($obj.PSObject.Properties['tunnel']) {
        $tunnel = $obj.tunnel
    } else {
        $tunnel = $obj
    }
    if ($tunnel -and $tunnel.PSObject.Properties['ports'] -and $tunnel.ports) {
        foreach ($p in $tunnel.ports) {
            if ([int]$p.portNumber -eq $TargetPort) {
                if ($p.PSObject.Properties['portUri'] -and $p.portUri) {
                    return [string]$p.portUri
                }
            }
        }
    }
    return ''
}

function Get-ProcessStartFileTimeUtc {
    param([int]$PidValue)
    if ($PidValue -le 0) {
        return [long]0
    }
    try {
        $proc = Get-Process -Id $PidValue -ErrorAction Stop
        return [long]$proc.StartTime.ToUniversalTime().ToFileTimeUtc()
    } catch {
        return [long]0
    }
}

function Test-ProcessAlive {
    param(
        [int]$PidValue,
        [string]$ExpectedNamePattern,
        [long]$ExpectedStartFileTimeUtc = 0
    )
    if ($PidValue -le 0) {
        return $false
    }
    try {
        $proc = Get-Process -Id $PidValue -ErrorAction Stop
        if ($proc.ProcessName -notmatch $ExpectedNamePattern) {
            return $false
        }
        if ($ExpectedStartFileTimeUtc -gt 0) {
            $actualStart = [long]$proc.StartTime.ToUniversalTime().ToFileTimeUtc()
            if ($actualStart -ne $ExpectedStartFileTimeUtc) {
                return $false
            }
        }
        return $true
    } catch {
        return $false
    }
}

function Stop-TrackedProcess {
    param(
        [int]$PidValue,
        [string]$ExpectedNamePattern,
        [long]$ExpectedStartFileTimeUtc = 0
    )
    if (Test-ProcessAlive -PidValue $PidValue -ExpectedNamePattern $ExpectedNamePattern -ExpectedStartFileTimeUtc $ExpectedStartFileTimeUtc) {
        Stop-Process -Id $PidValue -Force -ErrorAction SilentlyContinue
        return $true
    }
    return $false
}

function Extract-TokenFromOutput {
    param([string]$RawOutput)
    if ([string]::IsNullOrWhiteSpace($RawOutput)) {
        return ''
    }
    try {
        $obj = $RawOutput | ConvertFrom-Json
        if ($obj.PSObject.Properties['token'] -and $obj.token) {
            return [string]$obj.token
        }
        if ($obj.PSObject.Properties['accessToken'] -and $obj.accessToken) {
            return [string]$obj.accessToken
        }
    } catch {
        # fallback text line parsing
    }
    foreach ($line in ($RawOutput -split "`r?`n")) {
        $t = $line.Trim()
        if ($t -match '^Token:\s*(\S+)$') {
            return $matches[1]
        }
    }
    return ''
}

function Extract-TunnelIdFromOutput {
    param([string]$RawOutput)
    if ([string]::IsNullOrWhiteSpace($RawOutput)) {
        return ''
    }
    try {
        $obj = $RawOutput | ConvertFrom-Json
        if ($obj.PSObject.Properties['tunnel'] -and $obj.tunnel -and $obj.tunnel.PSObject.Properties['tunnelId']) {
            return [string]$obj.tunnel.tunnelId
        }
        if ($obj.PSObject.Properties['tunnelId'] -and $obj.tunnelId) {
            return [string]$obj.tunnelId
        }
    } catch {
        return ''
    }
    return ''
}

# Client configuration of this machine, the same directory that dkmt-hostd and the routers use.
function Get-ClientConfigDir {
    if (-not [string]::IsNullOrWhiteSpace($env:DKMT_CONFIG_DIR)) {
        return $env:DKMT_CONFIG_DIR
    }
    return (Join-Path $HOME '.dkmt')
}

# Best effort: publish a rotated token to the encrypted cloud bundle when this machine opted in with
# dkmt-cloud-creds.py push. A failure never affects the host.
function Invoke-CloudPush {
    try {
        $cloudDir = Get-ClientConfigDir
        $syncFile = Join-Path $cloudDir 'dkmt-cloud-sync.json'
        $pushScript = Join-Path $ScriptDir 'dkmt-cloud-creds.py'
        if (-not (Test-Path -LiteralPath $syncFile) -or -not (Test-Path -LiteralPath $pushScript)) {
            return
        }
        $sync = [System.IO.File]::ReadAllText($syncFile, [System.Text.Encoding]::UTF8) | ConvertFrom-Json
        if ($sync.enabled -ne $true) {
            return
        }
        $python = Get-Command 'python.exe', 'python3.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $python) {
            return
        }
        $pushArgs = @($pushScript, 'push', '--quiet', '--config-dir', $cloudDir, '--host-state', $StatePath)
        $proc = Start-Process -FilePath $python.Source -WindowStyle Hidden -PassThru `
            -ArgumentList (($pushArgs | ForEach-Object { Format-NativeArg -Arg $_ }) -join ' ')
        if (-not $proc.WaitForExit(45000)) {
            $proc.Kill()
        }
    } catch {
        # the host keeps running without the cloud copy
    }
}

function Invoke-StatusOutput {
    param([psobject]$State)
    $usePort = $Port
    $secret = ''
    $mcpPid = 0
    $tunnelPid = 0
    $mcpStart = [long]0
    $tunnelStart = [long]0
    $url = ''
    if ($State) {
        if ($State.PSObject.Properties['port'] -and $State.port) { $usePort = [int]$State.port }
        try { $secret = Get-StoredSecret -State $State } catch { $secret = '' }
        if ($State.PSObject.Properties['mcpPid'] -and $State.mcpPid) { $mcpPid = [int]$State.mcpPid }
        if ($State.PSObject.Properties['tunnelPid'] -and $State.tunnelPid) { $tunnelPid = [int]$State.tunnelPid }
        if ($State.PSObject.Properties['mcpStartFileTimeUtc'] -and $State.mcpStartFileTimeUtc) { $mcpStart = [long]$State.mcpStartFileTimeUtc }
        if ($State.PSObject.Properties['tunnelStartFileTimeUtc'] -and $State.tunnelStartFileTimeUtc) { $tunnelStart = [long]$State.tunnelStartFileTimeUtc }
        if ($State.PSObject.Properties['url'] -and $State.url) { $url = [string]$State.url }
    }
    $health = Test-McpHealth -CheckPort $usePort -LocalSecret $secret
    $mcpReady = [bool]($health -and ($health.ok -eq $true) -and ($health.mcpReady -eq $true))
    $tunnelAlive = Test-ProcessAlive -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart
    $result = [pscustomobject]@{
        PC               = $env:COMPUTERNAME
        TunnelReady      = [bool]$tunnelAlive
        McpReady         = $mcpReady
        Port             = $usePort
        TunnelHostMasked = (Mask-TunnelHost -Url $url)
        McpPid           = $mcpPid
        TunnelPid        = $tunnelPid
    }
    return ($result | ConvertTo-Json -Compress)
}

function Invoke-HostAction {
    param([string]$RunAction)

    if ((Test-Path -LiteralPath $HostdPath) -and ($env:DKMT_FORCE_PS_HOST -ne '1') -and ($RunAction -in @('start', 'status', 'stop', 'refresh-token', 'export-client-entry'))) {
        # Direct mode has no devtunnel.exe to verify; dkmt-hostd keeps the mode in its state file.
        $storedState = Read-HostState
        $isDirect = $TransportMode -eq 'direct'
        if (-not $TransportMode -and $storedState -and $storedState.PSObject.Properties['transportMode']) {
            $isDirect = [string]$storedState.transportMode -eq 'direct'
        }
        if (-not $isDirect) {
            Assert-MicrosoftDevTunnelSignature -ExePath (Find-DevTunnelExe)
        }
        $hArgs = @('host', $RunAction, '--port', "$Port", '--state-path', $StatePath)
        if ($TransportMode) { $hArgs += @('--transport-mode', $TransportMode) }
        if ($PublicUrl -and $RunAction -eq 'start') { $hArgs += @('--public-url', $PublicUrl) }
        if (-not [string]::IsNullOrWhiteSpace($Alias)) {
            $hArgs += @('--alias', $Alias)
        }
        if (-not [string]::IsNullOrWhiteSpace($TunnelId) -and $RunAction -eq 'start') {
            $hArgs += @('--tunnel-id', $TunnelId)
        }
        if ($IncludeSecret -and $RunAction -eq 'export-client-entry') {
            $hArgs += '--include-secret'
        }
        if ($ForceRefresh -and $RunAction -eq 'refresh-token') {
            $hArgs += '--force-refresh'
        }
        $hRes = Invoke-NativeCommand -FilePath $HostdPath -Arguments $hArgs
        if ($hRes.ExitCode -ne 0) {
            throw "dkmt host $RunAction failed (exit $($hRes.ExitCode)): $($hRes.Stderr.Trim())"
        }
        Write-Output ($hRes.Stdout.Trim())
        return
    }

    if ($TransportMode -eq 'direct') {
        throw 'Direct mode requires scripts\dkmt.cmd.'
    }

    switch ($RunAction) {
        'status' {
            $state = Read-HostState
            Write-Output (Invoke-StatusOutput -State $state)
        }

        'stop' {
            $state = Read-HostState
            if ($state) {
                $mcpPid = if ($state.PSObject.Properties['mcpPid'] -and $state.mcpPid) { [int]$state.mcpPid } else { 0 }
                $mcpStart = if ($state.PSObject.Properties['mcpStartFileTimeUtc'] -and $state.mcpStartFileTimeUtc) { [long]$state.mcpStartFileTimeUtc } else { [long]0 }
                $tunnelPid = if ($state.PSObject.Properties['tunnelPid'] -and $state.tunnelPid) { [int]$state.tunnelPid } else { 0 }
                $tunnelStart = if ($state.PSObject.Properties['tunnelStartFileTimeUtc'] -and $state.tunnelStartFileTimeUtc) { [long]$state.tunnelStartFileTimeUtc } else { [long]0 }

                [void](Stop-TrackedProcess -PidValue $mcpPid -ExpectedNamePattern 'node' -ExpectedStartFileTimeUtc $mcpStart)
                [void](Stop-TrackedProcess -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart)

                $state.mcpPid = 0
                $state.tunnelPid = 0
                if ($state.PSObject.Properties['mcpStartFileTimeUtc']) { $state.mcpStartFileTimeUtc = 0 }
                if ($state.PSObject.Properties['tunnelStartFileTimeUtc']) { $state.tunnelStartFileTimeUtc = 0 }
                Save-HostState -State $state
            }
            Write-Output (Invoke-StatusOutput -State $state)
        }

        'ensure-autostart' {
            $scriptFullPathResolved = (Resolve-Path -LiteralPath $ScriptFullPath).Path
            $parts = @(
                'powershell.exe',
                '-NoProfile',
                '-WindowStyle Hidden',
                '-ExecutionPolicy Bypass',
                "-File `"$scriptFullPathResolved`"",
                '-Action start',
                "-Port $Port",
                "-TokenExpiration `"$TokenExpiration`""
            )
            if (-not [string]::IsNullOrWhiteSpace($Alias)) {
                $parts += "-Alias `"$Alias`""
            }
            if ($CustomStatePathProvided) {
                $parts += "-StatePath `"$StatePath`""
            }
            $cmdLine = $parts -join ' '
            if (-not (Test-Path -LiteralPath $RunKeyPath)) {
                New-Item -Path $RunKeyPath -Force | Out-Null
            }
            Set-ItemProperty -Path $RunKeyPath -Name $RunValueName -Value $cmdLine
            Write-Output ([pscustomobject]@{
                PC              = $env:COMPUTERNAME
                Autostart       = $true
                Name            = $RunValueName
                Port            = $Port
                TokenExpiration = $TokenExpiration
                StatePath       = $StatePath
            } | ConvertTo-Json -Compress)
        }

        'remove-autostart' {
            if (Test-Path -LiteralPath $RunKeyPath) {
                Remove-ItemProperty -Path $RunKeyPath -Name $RunValueName -ErrorAction SilentlyContinue
            }
            Write-Output ([pscustomobject]@{
                PC        = $env:COMPUTERNAME
                Autostart = $false
                Name      = $RunValueName
            } | ConvertTo-Json -Compress)
        }

        'export-client-entry' {
            $state = Read-HostState
            if (-not $state) {
                throw "Host state not found at $StatePath. Run -Action start first."
            }
            $entryAlias = $Alias
            if ([string]::IsNullOrWhiteSpace($entryAlias) -and $state.PSObject.Properties['alias']) {
                $entryAlias = [string]$state.alias
            }
            if ([string]::IsNullOrWhiteSpace($entryAlias)) {
                $entryAlias = $env:COMPUTERNAME
            }
            $out = [ordered]@{
                alias = $entryAlias
                name  = $env:COMPUTERNAME
                url   = [string]$state.url
            }
            if ($IncludeSecret) {
                $out['token'] = [string]$state.connectToken
                if ($state.PSObject.Properties['localSecret'] -and -not [string]::IsNullOrWhiteSpace([string]$state.localSecret)) {
                    $out['localSecret'] = [string]$state.localSecret
                }
            }
            Write-Output (([pscustomobject]$out) | ConvertTo-Json -Depth 4)
        }

        'refresh-token' {
            $devtunnelExe = Find-DevTunnelExe
            Assert-MicrosoftDevTunnelSignature -ExePath $devtunnelExe
            $state = Read-HostState
            if (-not $state -or -not $state.PSObject.Properties['tunnelId'] -or [string]::IsNullOrWhiteSpace([string]$state.tunnelId)) {
                Invoke-HostAction -RunAction 'start'
                return
            }
            $tid = [string]$state.tunnelId
            $usePort = if ($state.PSObject.Properties['port'] -and $state.port) { [int]$state.port } else { $Port }
            $secret = Get-StoredSecret -State $state
            $mcpPid = if ($state.PSObject.Properties['mcpPid'] -and $state.mcpPid) { [int]$state.mcpPid } else { 0 }
            $mcpStart = if ($state.PSObject.Properties['mcpStartFileTimeUtc'] -and $state.mcpStartFileTimeUtc) { [long]$state.mcpStartFileTimeUtc } else { [long]0 }
            $tunnelPid = if ($state.PSObject.Properties['tunnelPid'] -and $state.tunnelPid) { [int]$state.tunnelPid } else { 0 }
            $tunnelStart = if ($state.PSObject.Properties['tunnelStartFileTimeUtc'] -and $state.tunnelStartFileTimeUtc) { [long]$state.tunnelStartFileTimeUtc } else { [long]0 }

            $health = Test-McpHealth -CheckPort $usePort -LocalSecret $secret
            $mcpOk = [bool]($health -and ($health.ok -eq $true) -and ($health.mcpReady -eq $true))
            $tunOk = Test-ProcessAlive -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart
            if (-not $mcpOk -or -not $tunOk) {
                $Port = $usePort
                Invoke-HostAction -RunAction 'start'
                $state = Read-HostState
            }

            $remainingSec = [int64]0
            $curTok = if ($state.PSObject.Properties['connectToken']) { [string]$state.connectToken } else { '' }
            if (-not [string]::IsNullOrWhiteSpace($curTok)) {
                try {
                    $jwtParts = $curTok.Split('.')
                    if ($jwtParts.Length -ge 2) {
                        $b64 = $jwtParts[1].Replace('-', '+').Replace('_', '/')
                        switch ($b64.Length % 4) {
                            2 { $b64 += '==' }
                            3 { $b64 += '=' }
                        }
                        $jwtJson = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($b64)) | ConvertFrom-Json
                        if ($jwtJson -and $jwtJson.PSObject.Properties['exp']) {
                            $remainingSec = [int64]$jwtJson.exp - [int64]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())
                        }
                    }
                } catch {
                    $remainingSec = 0
                }
            }

            $refreshed = $false
            if ($ForceRefresh -or $remainingSec -le 43200 -or [string]::IsNullOrWhiteSpace($curTok)) {
                $tokenRes = Invoke-NativeCommand -FilePath $devtunnelExe -Arguments @('token', $tid, '--scopes', 'connect', '--json')
                if ($tokenRes.ExitCode -ne 0) {
                    throw "devtunnel token refresh failed (exit $($tokenRes.ExitCode)): $($tokenRes.Stderr.Trim())"
                }
                $newTok = Extract-TokenFromOutput -RawOutput $tokenRes.Stdout
                if ([string]::IsNullOrWhiteSpace($newTok)) {
                    throw 'Could not parse refreshed connect token.'
                }
                $state.connectToken = $newTok
                $state.updatedAt = (Get-Date).ToUniversalTime().ToString('o')
                Save-HostState -State $state
                $curTok = $newTok
                $refreshed = $true
            }

            # Sync refreshed token into local ~/.dkmt/dkmt-devtunnels.json if present
            $clientPaths = @(
                (Join-Path (Get-ClientConfigDir) 'dkmt-devtunnels.json')
            )
            $syncedFiles = 0
            foreach ($cp in $clientPaths) {
                if (Test-Path -LiteralPath $cp) {
                    try {
                        $rawClient = [System.IO.File]::ReadAllText($cp, [System.Text.Encoding]::UTF8) | ConvertFrom-Json
                        if ($rawClient -and $rawClient.PSObject.Properties['devices'] -and $rawClient.devices) {
                            $changedClient = $false
                            foreach ($prop in $rawClient.devices.PSObject.Properties) {
                                $entry = $prop.Value
                                if ($entry -and (
                                    ($entry.PSObject.Properties['url'] -and [string]$entry.url -eq [string]$state.url) -or
                                    ($state.PSObject.Properties['alias'] -and -not [string]::IsNullOrWhiteSpace([string]$state.alias) -and $prop.Name.ToLowerInvariant() -eq ([string]$state.alias).ToLowerInvariant())
                                )) {
                                    if ([string]$entry.token -ne $curTok) {
                                        $entry.token = $curTok
                                        $changedClient = $true
                                    }
                                }
                            }
                            if ($changedClient) {
                                $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
                                [System.IO.File]::WriteAllText($cp, (($rawClient | ConvertTo-Json -Depth 6) + "`n"), $utf8NoBom)
                                $syncedFiles++
                            }
                        }
                    } catch {
                        # ignore malformed or locked client file
                    }
                }
            }
            if ($refreshed) {
                Invoke-CloudPush
            }

            Write-Output ([pscustomobject]@{
                PC               = $env:COMPUTERNAME
                Refreshed        = $refreshed
                SyncedClientFile = $syncedFiles
                Port             = $usePort
                TunnelHostMasked = (Mask-TunnelHost -Url ([string]$state.url))
            } | ConvertTo-Json -Compress)
        }

        'ensure-watchdog' {
            $scriptFullPathResolved = (Resolve-Path -LiteralPath $ScriptFullPath).Path
            $trArgs = @(
                'powershell.exe',
                '-NoProfile',
                '-WindowStyle Hidden',
                '-ExecutionPolicy Bypass',
                "-File `"$scriptFullPathResolved`"",
                '-Action refresh-token',
                "-Port $Port"
            )
            if (-not [string]::IsNullOrWhiteSpace($Alias)) {
                $trArgs += "-Alias `"$Alias`""
            }
            if ($CustomStatePathProvided) {
                $trArgs += "-StatePath `"$StatePath`""
            }
            $trCmd = $trArgs -join ' '
            # schtasks.exe silently cuts /TR at about 253 characters. A cut -StatePath made the task
            # start a second host with an empty state every time, so long commands go into a launcher.
            $maxTaskCommand = 240
            if ($trCmd.Length -gt $maxTaskCommand) {
                $quote = { param($Text) "'" + ([string]$Text).Replace("'", "''") + "'" }
                $call = "& $(& $quote $scriptFullPathResolved) -Action refresh-token -Port $Port"
                if (-not [string]::IsNullOrWhiteSpace($Alias)) { $call += " -Alias $(& $quote $Alias)" }
                if ($CustomStatePathProvided) { $call += " -StatePath $(& $quote $StatePath)" }
                Ensure-ConfigDir -PathToDir $ConfigDir
                $launcher = Join-Path $ConfigDir 'dkmt-watchdog.ps1'
                # The BOM lets Windows PowerShell 5.1 read non-ASCII paths.
                [System.IO.File]::WriteAllText($launcher, "$call`n", (New-Object System.Text.UTF8Encoding $true))
                $trCmd = "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$launcher`""
                if ($trCmd.Length -gt $maxTaskCommand) {
                    throw "State directory path is too long for a scheduled task: $ConfigDir"
                }
            }
            $schtasksCmd = (Get-Command 'schtasks.exe' -ErrorAction Stop).Source
            $res = Invoke-NativeCommand -FilePath $schtasksCmd -Arguments @(
                '/Create', '/F',
                '/SC', 'MINUTE', '/MO', '30',
                '/TN', $WatchdogTaskName,
                '/TR', $trCmd
            )
            if ($res.ExitCode -ne 0) {
                throw "Failed to create Scheduled Task ${WatchdogTaskName}: $($res.Stderr.Trim())"
            }
            if (Get-Command 'Set-ScheduledTask' -ErrorAction SilentlyContinue) {
                try {
                    $battSettings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
                    Set-ScheduledTask -TaskName $WatchdogTaskName -Settings $battSettings -ErrorAction Stop | Out-Null
                } catch {
                    # ignore when mock schtasks is used in offline unit tests
                }
            }
            Write-Output ([pscustomobject]@{
                PC        = $env:COMPUTERNAME
                Watchdog  = $true
                TaskName  = $WatchdogTaskName
                IntervalMin = 30
                StatePath = $StatePath
            } | ConvertTo-Json -Compress)
        }

        'remove-watchdog' {
            $schtasksCmd = (Get-Command 'schtasks.exe' -ErrorAction Stop).Source
            [void](Invoke-NativeCommand -FilePath $schtasksCmd -Arguments @('/Delete', '/F', '/TN', $WatchdogTaskName))
            Write-Output ([pscustomobject]@{
                PC       = $env:COMPUTERNAME
                Watchdog = $false
                TaskName = $WatchdogTaskName
            } | ConvertTo-Json -Compress)
        }

        'start' {
            $devtunnelExe = Find-DevTunnelExe
            Assert-MicrosoftDevTunnelSignature -ExePath $devtunnelExe

            Ensure-ConfigDir -PathToDir $ConfigDir
            $state = Read-HostState

            $tid = $TunnelId
            $localSecret = ''
            $savedAlias = $Alias
            $mcpPid = 0
            $mcpStart = [long]0
            $tunnelPid = 0
            $tunnelStart = [long]0
            $existingUrl = ''
            $prevPort = 0
            $prevTid = ''

            if ($state) {
                if ($state.PSObject.Properties['tunnelId'] -and $state.tunnelId) {
                    $prevTid = [string]$state.tunnelId
                }
                if ($state.PSObject.Properties['port'] -and $state.port) {
                    $prevPort = [int]$state.port
                }
                if ([string]::IsNullOrWhiteSpace($tid) -and $prevTid) {
                    $tid = $prevTid
                }
                $localSecret = Get-StoredSecret -State $state
                if ([string]::IsNullOrWhiteSpace($savedAlias) -and $state.PSObject.Properties['alias']) {
                    $savedAlias = [string]$state.alias
                }
                if ($state.PSObject.Properties['mcpPid'] -and $state.mcpPid) {
                    $mcpPid = [int]$state.mcpPid
                }
                if ($state.PSObject.Properties['mcpStartFileTimeUtc'] -and $state.mcpStartFileTimeUtc) {
                    $mcpStart = [long]$state.mcpStartFileTimeUtc
                }
                if ($state.PSObject.Properties['tunnelPid'] -and $state.tunnelPid) {
                    $tunnelPid = [int]$state.tunnelPid
                }
                if ($state.PSObject.Properties['tunnelStartFileTimeUtc'] -and $state.tunnelStartFileTimeUtc) {
                    $tunnelStart = [long]$state.tunnelStartFileTimeUtc
                }
                if ($state.PSObject.Properties['url'] -and $state.url) {
                    $existingUrl = [string]$state.url
                }
            }

            # Before anything is stopped or stored: a bridge that cannot be checked keeps its PID, port and tunnel.
            $runningPort = if ($prevPort -gt 0) { $prevPort } else { $Port }
            if ((Test-ProcessAlive -PidValue $mcpPid -ExpectedNamePattern 'node' -ExpectedStartFileTimeUtc $mcpStart) -and
                $null -eq (Test-McpHealth -CheckPort $runningPort -LocalSecret $localSecret)) {
                throw "The bridge (PID $mcpPid) runs but does not show that it knows the secret: it hangs or is an older version. Run -Action stop, then -Action start."
            }

            # If -Port or -TunnelId changed from running state, stop old tracked processes cleanly
            $portChanged = ($prevPort -gt 0 -and $prevPort -ne $Port)
            $tidChanged = (-not [string]::IsNullOrWhiteSpace($prevTid) -and -not [string]::IsNullOrWhiteSpace($TunnelId) -and $prevTid -ne $TunnelId)
            if ($portChanged) {
                [void](Stop-TrackedProcess -PidValue $mcpPid -ExpectedNamePattern 'node' -ExpectedStartFileTimeUtc $mcpStart)
                $mcpPid = 0
                $mcpStart = [long]0
                $existingUrl = ''
            }
            if ($portChanged -or $tidChanged) {
                [void](Stop-TrackedProcess -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart)
                $tunnelPid = 0
                $tunnelStart = [long]0
                $existingUrl = ''
            }

            if ([string]::IsNullOrWhiteSpace($localSecret)) {
                $localSecret = New-RandomSecret
            }

            if ([string]::IsNullOrWhiteSpace($tid)) {
                $createRes = Invoke-NativeCommand -FilePath $devtunnelExe -Arguments @('create', '--json')
                if ($createRes.ExitCode -ne 0) {
                    throw "devtunnel create failed (exit $($createRes.ExitCode)): $($createRes.Stderr.Trim())"
                }
                $tid = Extract-TunnelIdFromOutput -RawOutput $createRes.Stdout
                if ([string]::IsNullOrWhiteSpace($tid)) {
                    throw 'Could not parse tunnelId from devtunnel create JSON output.'
                }
                # Immediately persist tunnelId so a later step failure does not leave an orphan tunnel
                $partialState = [pscustomobject]@{
                    pc                     = $env:COMPUTERNAME
                    alias                  = $savedAlias
                    tunnelId               = $tid
                    port                   = $Port
                    url                    = ''
                    connectToken           = ''
                    localSecret            = $localSecret
                    mcpPid                 = $mcpPid
                    mcpStartFileTimeUtc    = $mcpStart
                    tunnelPid              = $tunnelPid
                    tunnelStartFileTimeUtc = $tunnelStart
                    updatedAt              = (Get-Date).ToUniversalTime().ToString('o')
                }
                Save-HostState -State $partialState
            }

            # Ensure HTTP port exists (never enable anonymous access)
            $portExists = $false
            $portShowRes = Invoke-NativeCommand -FilePath $devtunnelExe -Arguments @('port', 'show', $tid, '-p', "$Port", '--json')
            if ($portShowRes.ExitCode -eq 0 -and -not [string]::IsNullOrWhiteSpace($portShowRes.Stdout)) {
                $portExists = $true
            }
            if (-not $portExists) {
                $portCreateRes = Invoke-NativeCommand -FilePath $devtunnelExe -Arguments @('port', 'create', $tid, '-p', "$Port", '--protocol', 'http')
                $combinedPortMsg = ($portCreateRes.Stdout + ' ' + $portCreateRes.Stderr).Trim()
                if ($portCreateRes.ExitCode -ne 0 -and $combinedPortMsg -notmatch 'already exists') {
                    throw "devtunnel port create failed (exit $($portCreateRes.ExitCode)): $combinedPortMsg"
                }
            }

            # Reuse existing valid connect token (>12h remaining) so restarts do not invalidate client configs
            $connectToken = ''
            if ($state -and $state.PSObject.Properties['connectToken'] -and -not [string]::IsNullOrWhiteSpace([string]$state.connectToken)) {
                $candidateTok = [string]$state.connectToken
                try {
                    $jwtParts = $candidateTok.Split('.')
                    if ($jwtParts.Length -ge 2) {
                        $b64 = $jwtParts[1].Replace('-', '+').Replace('_', '/')
                        switch ($b64.Length % 4) {
                            2 { $b64 += '==' }
                            3 { $b64 += '=' }
                        }
                        $jwtJson = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($b64)) | ConvertFrom-Json
                        if ($jwtJson -and $jwtJson.PSObject.Properties['exp']) {
                            $nowEpoch = [int64]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())
                            if (([int64]$jwtJson.exp - $nowEpoch) -gt 43200) {
                                $connectToken = $candidateTok
                            }
                        }
                    }
                } catch {
                    $connectToken = ''
                }
            }
            if ([string]::IsNullOrWhiteSpace($connectToken)) {
                $tokenRes = Invoke-NativeCommand -FilePath $devtunnelExe -Arguments @('token', $tid, '--scopes', 'connect', '--json')
                if ($tokenRes.ExitCode -ne 0) {
                    throw "devtunnel token failed (exit $($tokenRes.ExitCode)): $($tokenRes.Stderr.Trim())"
                }
                $connectToken = Extract-TokenFromOutput -RawOutput $tokenRes.Stdout
                if ([string]::IsNullOrWhiteSpace($connectToken)) {
                    throw 'Could not parse connect token from devtunnel token output.'
                }
            }

            # Ensure local MCP bridge and devtunnel host are running, persisting state immediately
            # and cleaning up any process spawned by this start attempt if a later step fails.
            $startedMcpThisRun = $false
            $startedMcpPid = 0
            $startedMcpStart = [long]0
            $startedHostThisRun = $false
            $startedHostPid = 0
            $startedHostStart = [long]0

            $persistState = {
                param([string]$UrlVal)
                $sObj = [pscustomobject]@{
                    pc                     = $env:COMPUTERNAME
                    alias                  = $savedAlias
                    tunnelId               = $tid
                    port                   = $Port
                    url                    = $UrlVal
                    connectToken           = $connectToken
                    localSecret            = $localSecret
                    mcpPid                 = $mcpPid
                    mcpStartFileTimeUtc    = $mcpStart
                    tunnelPid              = $tunnelPid
                    tunnelStartFileTimeUtc = $tunnelStart
                    updatedAt              = (Get-Date).ToUniversalTime().ToString('o')
                }
                Save-HostState -State $sObj
                return $sObj
            }

            $newState = $null
            try {
                # Ensure local MCP bridge is listening and mcpReady on 127.0.0.1:$Port
                $health = Test-McpHealth -CheckPort $Port -LocalSecret $localSecret
                $mcpReadyNow = [bool]($health -and ($health.ok -eq $true) -and ($health.mcpReady -eq $true))
                if (-not $mcpReadyNow) {
                    if ($null -eq $health) {
                        if (-not (Test-Path -LiteralPath $McpServerPath)) {
                            throw "MCP bridge script not found: $McpServerPath"
                        }
                        $nodeCmd = Get-Command 'node.exe' -ErrorAction SilentlyContinue
                        if (-not $nodeCmd) {
                            $nodeCmd = Get-Command 'node' -ErrorAction SilentlyContinue
                        }
                        if (-not $nodeCmd) {
                            throw 'node executable not found in PATH.'
                        }
                        $prevSecret = $env:DKMT_LOCAL_SECRET
                        try {
                            $env:DKMT_LOCAL_SECRET = $localSecret
                            $mcpProc = Start-Process -FilePath $nodeCmd.Source `
                                -ArgumentList @("`"$McpServerPath`"", '--port', "$Port") `
                                -WindowStyle Hidden `
                                -RedirectStandardOutput $McpLogOut `
                                -RedirectStandardError $McpLogErr `
                                -PassThru
                            $mcpPid = $mcpProc.Id
                            $mcpStart = Get-ProcessStartFileTimeUtc -PidValue $mcpPid
                            $startedMcpThisRun = $true
                            $startedMcpPid = $mcpPid
                            $startedMcpStart = $mcpStart
                        } finally {
                            if ($null -eq $prevSecret) {
                                Remove-Item Env:DKMT_LOCAL_SECRET -ErrorAction SilentlyContinue
                            } else {
                                $env:DKMT_LOCAL_SECRET = $prevSecret
                            }
                        }
                        [void](& $persistState $existingUrl)
                    }

                    $deadline = (Get-Date).AddSeconds(65)
                    while ((Get-Date) -lt $deadline) {
                        Start-Sleep -Milliseconds 300
                        $health = Test-McpHealth -CheckPort $Port -LocalSecret $localSecret
                        if ($health -and ($health.ok -eq $true) -and ($health.mcpReady -eq $true)) {
                            $mcpReadyNow = $true
                            break
                        }
                    }
                    if (-not $mcpReadyNow) {
                        throw "MCP bridge failed to become ready (ok=true, mcpReady=true) on port $Port within 65s."
                    }
                }

                # Ensure devtunnel host is running (inherits user/system HTTP_PROXY/HTTPS_PROXY)
                $tunnelAlive = Test-ProcessAlive -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart
                if (-not $tunnelAlive) {
                    $hostProc = Start-Process -FilePath $devtunnelExe `
                        -ArgumentList @('host', $tid) `
                        -WindowStyle Hidden `
                        -RedirectStandardOutput $TunnelLogOut `
                        -RedirectStandardError $TunnelLogErr `
                        -PassThru
                    $tunnelPid = $hostProc.Id
                    $tunnelStart = Get-ProcessStartFileTimeUtc -PidValue $tunnelPid
                    $startedHostThisRun = $true
                    $startedHostPid = $tunnelPid
                    $startedHostStart = $tunnelStart
                    [void](& $persistState $existingUrl)

                    Start-Sleep -Seconds 2
                    $tunnelAlive = Test-ProcessAlive -PidValue $tunnelPid -ExpectedNamePattern 'devtunnel' -ExpectedStartFileTimeUtc $tunnelStart
                    if (-not $tunnelAlive) {
                        throw "devtunnel host process exited unexpectedly for tunnel $tid."
                    }
                }

                $portUrl = ''
                $urlDeadline = (Get-Date).AddSeconds(10)
                while ((Get-Date) -lt $urlDeadline) {
                    $portUrl = Find-TunnelPortUrl -DevTunnelExe $devtunnelExe -Tid $tid -TargetPort $Port
                    if (-not [string]::IsNullOrWhiteSpace($portUrl)) {
                        break
                    }
                    Start-Sleep -Seconds 1
                }
                if ([string]::IsNullOrWhiteSpace($portUrl)) {
                    $portUrl = $existingUrl
                }
                if ([string]::IsNullOrWhiteSpace($portUrl)) {
                    throw "Could not resolve devtunnel portUrl for tunnel $tid port $Port."
                }

                $newState = & $persistState $portUrl
            } catch {
                if ($startedHostThisRun -and $startedHostPid -gt 0) {
                    [void](Stop-TrackedProcess -PidValue $startedHostPid -ExpectedNamePattern '.*' -ExpectedStartFileTimeUtc $startedHostStart)
                    if ($tunnelPid -eq $startedHostPid) {
                        $tunnelPid = 0
                        $tunnelStart = [long]0
                    }
                }
                if ($startedMcpThisRun -and $startedMcpPid -gt 0) {
                    [void](Stop-TrackedProcess -PidValue $startedMcpPid -ExpectedNamePattern 'node' -ExpectedStartFileTimeUtc $startedMcpStart)
                    if ($mcpPid -eq $startedMcpPid) {
                        $mcpPid = 0
                        $mcpStart = [long]0
                    }
                }
                if ($startedHostThisRun -or $startedMcpThisRun) {
                    try {
                        [void](& $persistState $existingUrl)
                    } catch {
                        # preserve original start error
                    }
                }
                throw
            }

            Write-Output (Invoke-StatusOutput -State $newState)
        }
    }
}

if ($MyInvocation.InvocationName -ne '.') {
    Invoke-HostAction -RunAction $Action
}
