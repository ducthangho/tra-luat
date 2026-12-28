# ProximaControl.psm1 - wp2099 r3 (2.3.0). Explicit-target control surface over ONE S1-validated Proxima config:
# px (client) and Invoke-ProximaOperation (endpoint). No discovery, defaults, CWD/environment target lookup, Get-PSSession
# adoption, autoconnect or fallback. Status sends Bearer PROXIMA_API_KEY when present (Invoke-PxcHttp with $Auth=$true).
# - Dependency: sibling ProximaConfig.psm1 (S1), SHA256 pinned below and verified BEFORE it is imported; it is invoked only
#   through the pinned module object. Internal coupling (declared): S1 PRIVATE helpers Test-PxPathSyntax, Open-PxChain,
#   Assert-PxOutside, Get-PxNode, Test-PxChild and the strict JSON reader run inside that pinned module scope. S1 is not modified.
# - Every business action re-reads the config and requires Ordinal targetId equality. Target fingerprint = SHA256 of a
#   fixed-order, length-prefixed UTF-8 encoding of all validated fields (missing != empty); it keys sessions and model
#   selection (Ordinal). Only its first 12 hex digits are displayed; it is routing correlation, not a credential.
# - ShouldProcess precedes EVERY effect: queries (status/models included), selection change, session, credential use,
#   journal, process, service and network. WhatIf (explicit or ambient) wins over -Confirm:$false and -Force; -Force only
#   overrides the pending-request guard of stop/restart. Approved inner calls suppress duplicate confirmation only after it.
# - State is session-only, in THIS module instance: sessions and selections are lost in a new process and when the module is
#   removed or re-imported (OnRemove releases owned sessions only). Nothing is written to config/settings/profile.
# - Remote requests are DATA (fixed key/type set) run by one constant endpoint scriptblock. Hashes bind compatibility; they
#   are not server attestation or hostile-endpoint security. Hash-then-import is a declared race.
# - Backend primitives (session, remote invoke, HTTP, CIM process/TCP listener, service, id) live in a private table that only an
#   isolated test harness replaces through module scope. There is no public callback/executor.
# - r4 (F03): before ANY gateway HTTP the metadata port must be LISTENed on by the already validated Proxima PID (read-only CIM
#   MSFT_NetTCPConnection snapshot; rules at Get-PxcGateway). Query failure/denial is fail-closed, never a fallback.
# - Model ids (r3 #1446): an id belongs to provider P only if it IS P, or starts with 'P:' or legacy 'P/' (Ordinal, Test-PxcModelOf),
#   and it must be advertised verbatim. Providers contain neither '/' nor ':'.
# Not proven: runtime provenance/version/quota, real WinRM auth, model identity (answers are untrusted data), installed
# service wrapper layouts other than the strictly checked WinSW XML contract (NSSM and the like fail closed), admin ABA
# races (including XML-check-then-service-control), outward junctions elsewhere in a repository, and
# atomic listener ownership: the port check is a snapshot, so a process/port swap between it and the HTTP send is a declared race.
# Remote ProtectedRoot protects only the deployed control tree. Completed journal records are kept (no housekeeping).
Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Stop'
$script:Protocol = 1
$script:ConfigSha = '59abfa860e59af7c596a9e3f60829f8dc1af4a853c5d4ac197c00cc033d76e7d'
$script:IdFields = @('schemaVersion', 'targetId', 'mode', 'basePath', 'connectionUri', 'configurationName')
$script:PxActions = [Collections.Generic.HashSet[string]]::new([string[]]@('help', 'config', 'status', 'models', 'use', 'ask', 'start', 'stop', 'restart', 'connect', 'disconnect'), [StringComparer]::Ordinal)
$script:OpActions = [Collections.Generic.HashSet[string]]::new([string[]]@('status', 'models', 'ask', 'start', 'stop', 'restart', 'handshake'), [StringComparer]::Ordinal)
$script:Sessions = [Collections.Generic.Dictionary[string, object]]::new([StringComparer]::Ordinal)
$script:Selection = [Collections.Generic.Dictionary[string, object]]::new([StringComparer]::Ordinal)
$script:Orphans = [Collections.Generic.List[object]]::new()
$script:Utf8 = [Text.UTF8Encoding]::new($false, $true)
$script:BadAttr = 0x441400
$script:ReGuid = '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\z'
$script:ReRecord = '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.json\z'
$script:WinSwTags = [Collections.Generic.HashSet[string]]::new([string[]]@('id', 'name', 'description', 'executable', 'arguments', 'workingdirectory', 'env', 'startmode', 'logpath', 'log'), [StringComparer]::Ordinal)
$script:WinSwEnv = [Collections.Generic.HashSet[string]]::new([string[]]@('PROXIMA_DATA_DIR', 'PROXIMA_REST_PORT', 'PROXIMA_SERVICE_MODE', 'PROXIMA_SERVICE_KEY_FILE'), [StringComparer]::OrdinalIgnoreCase)
$script:ReWinSwArgs = [regex]::new('\A--headless(?: --proxy-server=[^\s"''%\p{Cc}]+)?\z', [Text.RegularExpressions.RegexOptions]::CultureInvariant)
$script:Help = @('px help', 'px config|status|start|stop|restart|connect|disconnect -ConfigPath <file> -RepositoryRoot <dir> -TargetId <id> [-Credential <PSCredential>] [-Force]',
    'px models [<provider>] -ConfigPath ... -RepositoryRoot ... -TargetId ...', 'px use <provider> <model id: provider | provider:variant | provider/model> -ConfigPath ... -RepositoryRoot ... -TargetId ...',
    'px ask <provider> <prompt> [-Model <model id>] -ConfigPath ... -RepositoryRoot ... -TargetId ...',
    'ask data: answer has complete <ElicitationsGroup> blocks removed; answerMarkup none|removed|unterminated; answerMarkupRemoved = blocks removed',
    'Every action supports -WhatIf and -Confirm.')

function Get-PxcSha256([byte[]]$Bytes) {
    $h = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($h.ComputeHash($Bytes)) -replace '-', '').ToLowerInvariant() } finally { $h.Dispose() }
}
# Codes are constant identifiers; messages never carry values, paths, bodies or inner errors.
function New-PxcError([string]$Code) {
    if ($Code -cnotmatch '^[A-Za-z]{1,40}\z') { $Code = 'Internal' }
    return [Management.Automation.ErrorRecord]::new([InvalidOperationException]::new("ProximaControl: operation rejected: $Code."), "ProximaControl.$Code", 'InvalidOperation', $null)
}
function Stop-Pxc([string]$Code) { $ex = [Exception]::new("ProximaControl.$Code"); $ex.Data['PxcCode'] = $Code; throw $ex }
# Runs one step; any failure that is not already a ProximaControl code becomes $PxcStepCode (inner text discarded).
function Invoke-PxcStep([string]$PxcStepCode, [scriptblock]$PxcStepBody) {
    try { & $PxcStepBody } catch { if ($_.Exception.Data.Contains('PxcCode')) { throw }; Stop-Pxc $PxcStepCode }
}
function Resolve-PxcError($Err) {
    if ($Err.Exception.Data.Contains('PxcCode')) { return (New-PxcError ([string]$Err.Exception.Data['PxcCode'])) }
    if ([string]$Err.FullyQualifiedErrorId -clike 'ProximaConfig.*' -and $Err.Exception.Message -clike 'ProximaConfig: *') { return $Err }
    return (New-PxcError 'Internal')
}

# ---- dependency: S1 verified by hash BEFORE import, then used only through the pinned module object ----
$cfgOk = $false
try {
    $script:SelfSha = Get-PxcSha256 ([IO.File]::ReadAllBytes($PSCommandPath))
    $script:CfgPath = [IO.Path]::Combine($PSScriptRoot, 'ProximaConfig.psm1')
    $cfgOk = (Get-PxcSha256 ([IO.File]::ReadAllBytes($script:CfgPath))) -ceq $script:ConfigSha
} catch { $cfgOk = $false }
if (-not $cfgOk) { throw (New-PxcError 'DependencyMismatch') }
try { $script:CfgMod = Import-Module -Name $script:CfgPath -PassThru -DisableNameChecking -ErrorAction Stop } catch { throw (New-PxcError 'DependencyMismatch') }
$script:ReadConfig = $script:CfgMod.ExportedCommands['Read-ProximaConfig']
if ($null -eq $script:ReadConfig) { throw (New-PxcError 'DependencyMismatch') }

function Test-PxcPath([string]$P) { return [bool](& $script:CfgMod { param($x) Test-PxPathSyntax $x } $P) }
function Join-PxcPath([string]$Base, [string]$Rel) { if ($Base.Length -eq 3) { return $Base + $Rel }; return $Base + '\' + $Rel }
function Test-PxcProvider([string]$P) { return $P.Length -gt 0 -and $P.IndexOf([char]'/') -lt 0 -and $P.IndexOf([char]':') -lt 0 }
# r3 #1446 (VM gateway GET /v1/models, measured r2: ids 'chatgpt', 'gemini:auto', 'chatgpt:thinking', 'auto' - none with '/'): a model id
# belongs to provider P when it IS P, or starts with 'P:' or 'P/' (legacy). Ordinal. One predicate for use/ask/endpoint ask/models filter.
function Test-PxcModelOf([string]$Id, [string]$Provider) {
    return [string]::Equals($Id, $Provider, [StringComparison]::Ordinal) -or $Id.StartsWith($Provider + ':', [StringComparison]::Ordinal) -or $Id.StartsWith($Provider + '/', [StringComparison]::Ordinal)
}
function Test-PxcEncodable([string]$S) { try { $null = $script:Utf8.GetBytes($S); return $true } catch { return $false } }
function New-PxcCtx {
    return @{ Held = [Collections.Generic.List[IDisposable]]::new(); Recheck = [Collections.Generic.List[object]]::new()
        Seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase) }
}
function Close-PxcCtx($Ctx) { for ($i = $Ctx.Held.Count - 1; $i -ge 0; $i--) { try { $Ctx.Held[$i].Dispose() } catch { $null = $_ } } }
function Get-PxcS1Code($Err) { if ($Err.Exception.Data.Contains('PxCode')) { return [string]$Err.Exception.Data['PxCode'] }; return '' }

# ---- identity ----
function Write-PxcField($Ms, $Value) {
    if ($null -eq $Value) { $Ms.WriteByte(0); return }
    $b = $script:Utf8.GetBytes([string]$Value); $n = $b.Length; $Ms.WriteByte(1)
    foreach ($s in 24, 16, 8, 0) { $Ms.WriteByte([byte](($n -shr $s) -band 0xFF)) }
    $Ms.Write($b, 0, $n)
}
function Get-PxcFingerprint($Cfg) {
    $ms = [IO.MemoryStream]::new(); Write-PxcField $ms 'px.target.v1'
    foreach ($f in $script:IdFields) {
        $p = $Cfg.PSObject.Properties[$f]
        Write-PxcField $ms $(if ($null -eq $p) { $null } else { [Convert]::ToString($p.Value, [Globalization.CultureInfo]::InvariantCulture) })
    }
    return (Get-PxcSha256 $ms.ToArray())
}
# Selection key: the full target fingerprint, never the targetId alone.
function Get-PxcSelectionKey($Cfg, [string]$Fp) { return $Fp }
function New-PxcResult([string]$Action, $Fp, $Mode, [bool]$DryRun, [bool]$Dispatched, [string]$Outcome, $Data) {
    return [pscustomobject][ordered]@{ schema = 'px.result.v1'; action = $Action; targetFingerprint = $Fp; mode = $Mode; dryRun = $DryRun
        dispatched = $Dispatched; outcome = $Outcome; data = $Data }
}

# ---- strict small-file / JSON helpers (S1 reader through the pinned scope) ----
function Read-PxcSmallFile([string]$Path, [int]$Max) {
    $fs = [IO.FileStream]::new($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
    try {
        if ($fs.Length -gt $Max) { throw [IO.IOException]::new('size') }
        $b = [byte[]]::new([int]$fs.Length); $n = 0
        while ($n -lt $b.Length) { $k = $fs.Read($b, $n, $b.Length - $n); if ($k -le 0) { throw [IO.IOException]::new('short') }; $n += $k }
        return , $b
    } finally { $fs.Dispose() }
}
function Read-PxcJsonObject([byte[]]$Bytes) {
    $o = & $script:CfgMod { param([byte[]]$b) $t = ConvertFrom-PxUtf8 $b; $s = @{ T = $t; P = 0 }; $v = Read-PxValue $s 0; Skip-PxWs $s
        if ($s.P -ne $t.Length -or $v.K -cne 'object') { Stop-Px MalformedJson }; return , $v.V } $Bytes
    return , $o
}
function ConvertTo-PxcJsonString([string]$S) {
    $sb = [Text.StringBuilder]::new($S.Length + 2); $null = $sb.Append([char]0x22)
    foreach ($c in $S.ToCharArray()) {
        $i = [int]$c
        if ($i -eq 0x22 -or $i -eq 0x5C) { $null = $sb.Append([char]0x5C).Append($c) }
        elseif ($i -lt 0x20) { $null = $sb.Append([char]0x5C).Append('u').Append($i.ToString('x4', [Globalization.CultureInfo]::InvariantCulture)) }
        else { $null = $sb.Append($c) }
    }
    $null = $sb.Append([char]0x22); return $sb.ToString()
}
function ConvertTo-PxcRecordJson($Rec) { return '{' + (@(foreach ($k in $Rec.Keys) { (ConvertTo-PxcJsonString $k) + ':' + (ConvertTo-PxcJsonString ([string]$Rec[$k])) }) -join ',') + '}' }
# Property or dictionary entry (deserialized results carry Hashtables). Arrays come back as ONE object: wrap with @($x)
# on a VARIABLE, never @(Get-PxcProp ...), which would nest the array.
function Get-PxcProp($Obj, [string]$Name) {
    if ($null -eq $Obj) { return $null }
    if ($Obj -is [Collections.IDictionary]) { if ($Obj.Contains($Name)) { return , $Obj[$Name] }; return $null }
    $p = $Obj.PSObject.Properties[$Name]; if ($null -eq $p) { return $null }
    return , $p.Value
}

# ---- gateway: metadata, fail-closed runtime identity, single loopback HTTP send ----
function Get-PxcGateway([string]$Base) {
    $meta = Invoke-PxcStep 'GatewayMetadataInvalid' {
        $o = Read-PxcJsonObject (Read-PxcSmallFile (Join-PxcPath $Base 'profile\rest-port.json') 4096)
        $r = @{}
        foreach ($k in 'pid', 'port') {
            if (-not $o.ContainsKey($k) -or $o[$k].K -cne 'number' -or $o[$k].V -cnotmatch '^[1-9][0-9]{0,9}\z') { throw 'metadata' }
            $r[$k] = [long]::Parse($o[$k].V, [Globalization.CultureInfo]::InvariantCulture)
        }
        if ($r['pid'] -gt 4294967295 -or $r['port'] -gt 65535) { throw 'metadata' }
        return $r
    }
    $expected = Join-PxcPath $Base 'runtime\Proxima.exe'
    Invoke-PxcStep 'RuntimeUnverified' {
        $procs = @(& $script:Prim.GetProcess $meta['pid'])
        if ($procs.Count -ne 1 -or $null -eq $procs[0]) { throw 'process' }
        $sid = Get-PxcProp $procs[0] 'SessionId'; $exePath = [string](Get-PxcProp $procs[0] 'ExecutablePath')
        if ($null -eq $sid -or [long]$sid -ne 0) { throw 'session' }
        if ([string]::IsNullOrEmpty($exePath)) { throw 'unreadable' }
        if (-not (Test-PxcPath $exePath) -or -not [string]::Equals([IO.Path]::GetFullPath($exePath), [IO.Path]::GetFullPath($expected), [StringComparison]::OrdinalIgnoreCase)) { throw 'path' }
    }
    # r4 (F03) listener ownership, AFTER the process checks and BEFORE any HTTP. Every returned record must be well formed: native
    # integer LocalPort equal to the metadata port, integer State and OwningProcess, LocalAddress an IP string. Applicable = State 2
    # (Listen) on an address that can take 127.0.0.1: 127.0.0.1 or 0.0.0.0, or '::' / IPv4-mapped forms (dual-stack). EVERY applicable
    # owner must be the validated PID and at least one native IPv4 applicable record must exist. Ignored (not applicable): other
    # states (TimeWait owner 0 ...), ::1, 127.0.0.2 and other addresses. Fails closed (ListenerUnverified): empty, denied/failed
    # query, null/malformed record, port mismatch, wrong or conflicting owner, IPv6-only. Unsupported: listeners visible only on '::'.
    Invoke-PxcStep 'ListenerUnverified' {
        $v4 = 0
        foreach ($rec in @(& $script:Prim.GetTcpListener $meta['port'])) {
            $lp = Get-PxcInt (Get-PxcProp $rec 'LocalPort'); $st = Get-PxcInt (Get-PxcProp $rec 'State'); $own = Get-PxcInt (Get-PxcProp $rec 'OwningProcess')
            $la = Get-PxcProp $rec 'LocalAddress'; $ip = $null
            if ($lp -ne $meta['port'] -or $la -isnot [string] -or -not [Net.IPAddress]::TryParse($la, [ref]$ip)) { throw 'listener' }
            if ($st -ne 2) { continue }
            $fam4 = $ip.AddressFamily -eq [Net.Sockets.AddressFamily]::InterNetwork
            if ($ip.IsIPv4MappedToIPv6) { $ip = $ip.MapToIPv4() }
            $hit = $ip.Equals([Net.IPAddress]::Loopback) -or $ip.Equals([Net.IPAddress]::Any)
            if (-not $hit -and -not $ip.Equals([Net.IPAddress]::IPv6Any)) { continue }
            if ($own -ne $meta['pid']) { throw 'owner' }
            if ($hit -and $fam4) { $v4++ }
        }
        if ($v4 -lt 1) { throw 'listener' }
    }
    return 'http://127.0.0.1:' + $meta['port'].ToString([Globalization.CultureInfo]::InvariantCulture)
}
# Native fixed-width integer only (CIM uint8/uint16/uint32 ...); bool, string, float, decimal, enum and null are malformed.
function Get-PxcInt($V) {
    if ($V -is [byte] -or $V -is [sbyte] -or $V -is [int16] -or $V -is [uint16] -or $V -is [int] -or $V -is [uint32] -or $V -is [long] -or $V -is [uint64]) { return [decimal]$V }
    throw 'integer'
}
# Exactly one primitive send; the API key is read from THIS endpoint's environment and only when $Auth.
function Invoke-PxcHttp([string]$Url, [string]$Method, [string]$Path, $Body, [int]$Timeout, [bool]$Auth) {
    $h = [ordered]@{}; $sent = $false
    if ($Auth) { $k = [Environment]::GetEnvironmentVariable('PROXIMA_API_KEY'); if ($k) { $h['Authorization'] = 'Bearer ' + $k; $sent = $true } }
    $resp = & $script:Prim.Http ([ordered]@{ Method = $Method; Uri = $Url + $Path; Headers = $h; Body = $Body; TimeoutSec = $Timeout })
    return @{ Status = [int]$resp['Status']; Body = [string]$resp['Body']; KeySent = $sent }
}
function Get-PxcAdvertised([string]$Url) {
    $r = Invoke-PxcStep 'ModelsUnavailable' { Invoke-PxcHttp $Url 'GET' '/v1/models' $null 30 $true }
    if ($r.Status -ne 200) { Stop-Pxc 'ModelsUnavailable' }
    $ids = Invoke-PxcStep 'ModelsUnavailable' {
        $list = [Collections.Generic.List[string]]::new()
        $j = Microsoft.PowerShell.Utility\ConvertFrom-Json -InputObject $r.Body
        $data = Get-PxcProp $j 'data'; if ($null -eq $data) { throw 'shape' }
        foreach ($e in @($data)) { $id = Get-PxcProp $e 'id'; if ($id -is [string]) { $list.Add($id) } }
        , $list
    }
    return , $ids
}
function Test-PxcModel($Ids, [string]$Provider, [string]$Model) {
    if (-not (Test-PxcModelOf $Model $Provider)) { return $false }
    foreach ($i in $Ids) { if ([string]::Equals($i, $Model, [StringComparison]::Ordinal)) { return $true } }
    return $false
}

# ---- journal: physical chain outside ProtectedRoot (S1 helpers, held handles), CreateNew record ----
function Open-PxcDir([string]$Path, $Ctx) { return (& $script:CfgMod { param($p, $c) Open-PxChain $p $false 'PxcMissing' $c 0 } $Path $Ctx) }
# Containment is proven for the base and for each level BEFORE anything below it is created; every level is reopened
# (held, no reparse, exactly one segment below its parent) after creation.
function Assert-PxcOutside($Node, $Prot, $Ctx) {
    if ([string]::Equals($Node.Final.TrimEnd('\'), $Prot.Final.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase)) { throw 'inside' }
    & $script:CfgMod { param($f, $r, $c) Assert-PxOutside $f ($r.TrimEnd('\') + '\') $c 0 } $Node.Final $Prot.Final $Ctx
}
function Open-PxcJournal([string]$Base, [string]$Protected, [bool]$Create, $Ctx) {
    $prot = Open-PxcDir $Protected $Ctx
    $node = Open-PxcDir $Base $Ctx; Assert-PxcOutside $node $prot $Ctx
    foreach ($rel in 'results', 'results\px-active') {
        $p = Join-PxcPath $Base $rel
        try { $node = Open-PxcDir $p $Ctx }
        catch {
            if ((Get-PxcS1Code $_) -cne 'PxcMissing') { throw }
            if (-not $Create) { return $null }
            $null = [IO.Directory]::CreateDirectory($p)
            $node = Open-PxcDir $p $Ctx
        }
        Assert-PxcOutside $node $prot $Ctx
    }
    return $node
}
function New-PxcRecordStream([string]$Base, $Dir, $Ctx) {
    $id = [string](& $script:Prim.NewId)
    if ($id -cnotmatch $script:ReGuid) { throw 'id' }
    $fs = [IO.FileStream]::new((Join-PxcPath $Base "results\px-active\$id.json"), [IO.FileMode]::CreateNew, [IO.FileAccess]::ReadWrite, [IO.FileShare]::Read)
    $Ctx.Held.Add($fs)
    $n = & $script:CfgMod { param($h) Get-PxNode $h } $fs.SafeFileHandle
    $child = & $script:CfgMod { param($a, $b) Test-PxChild $a $b } $Dir.Final $n.Final
    if (-not $child -or $n.Links -ne 1 -or ($n.Attr -band $script:BadAttr) -ne 0) { throw 'record' }
    return @{ Id = $id; Stream = $fs }
}
function Write-PxcRecord($Fs, $Rec) {
    $b = $script:Utf8.GetBytes((ConvertTo-PxcRecordJson $Rec)); $Fs.SetLength(0); $Fs.Position = 0; $Fs.Write($b, 0, $b.Length); $Fs.Flush($true)
}
# A record is settled only if it is a regular GUID-named file holding {"state":"completed",...}. Anything else blocks.
function Test-PxcRecordDone([string]$P) {
    try {
        if ([IO.Path]::GetFileName($P) -cnotmatch $script:ReRecord) { return $false }
        if (([int][IO.File]::GetAttributes($P) -band ($script:BadAttr -bor 0x10)) -ne 0) { return $false }
        $o = Read-PxcJsonObject (Read-PxcSmallFile $P 65536)
        return ($o.ContainsKey('state') -and $o['state'].K -ceq 'string' -and $o['state'].V -ceq 'completed')
    } catch { return $false } # malformed/unreadable record: never settled
}
function Get-PxcPending([string]$Base, [string]$Protected) {
    $ctx = New-PxcCtx
    try {
        return (Invoke-PxcStep 'PendingGuardUnverified' {
                $dir = Open-PxcJournal $Base $Protected $false $ctx
                if ($null -eq $dir) { return 0 }
                $n = 0
                foreach ($e in [IO.Directory]::GetFileSystemEntries((Join-PxcPath $Base 'results\px-active'))) { if (-not (Test-PxcRecordDone $e)) { $n++ } }
                return $n
            })
    } finally { Close-PxcCtx $ctx }
}

# ---- operations (endpoint side; also the in-process Local path after px's gate) ----
# px-loc-markup r1 #1529 (#1457 r2 reported one gateway answer carrying such a block): drop each COMPLETE
# <ElicitationsGroup ...>...</ElicitationsGroup> block (tag name compared Ordinal; the name must end at whitespace, '>', '/' or end of
# text). The open tag must end with '>' outside double quotes, with no '<' before it and not self-closing; it pairs with the first
# close after that '>' only when no second open comes first. Anything else leaves the whole text untouched as 'unterminated'.
# Trailing whitespace is trimmed only when nothing but whitespace follows the last removed block. The removed text is never returned.
function Find-PxcOpenTag([string]$Text, [int]$From) {
    while ($From -le $Text.Length) {
        $i = $Text.IndexOf('<ElicitationsGroup', $From, [StringComparison]::Ordinal)
        if ($i -lt 0) { return -1 }
        $e = $i + 18
        if ($e -ge $Text.Length -or [char]::IsWhiteSpace($Text[$e]) -or $Text[$e] -eq [char]'>' -or $Text[$e] -eq [char]'/') { return $i }
        $From = $i + 1
    }
    return -1
}
function Find-PxcOpenEnd([string]$Text, [int]$From) {
    $inQuote = $false
    for ($p = $From; $p -lt $Text.Length; $p++) {
        $ch = $Text[$p]
        if ($ch -eq [char]34) { $inQuote = -not $inQuote; continue }
        if ($inQuote) { continue }
        if ($ch -eq [char]'<') { return -1 }
        if ($ch -eq [char]'>') { if ($Text[$p - 1] -eq [char]'/') { return -1 }; return $p }
    }
    return -1
}
function Remove-PxcElicitation([string]$Text) {
    $close = '</ElicitationsGroup>'; $keep = @{ Text = $Text; State = 'unterminated'; Removed = 0 }
    $sb = [Text.StringBuilder]::new(); $pos = 0; $n = 0
    while ($true) {
        $i = Find-PxcOpenTag $Text $pos
        if ($i -lt 0) { break }
        $e = Find-PxcOpenEnd $Text ($i + 18)
        if ($e -lt 0) { return $keep }
        $j = $Text.IndexOf($close, $e + 1, [StringComparison]::Ordinal); $k = Find-PxcOpenTag $Text ($e + 1)
        if ($j -lt 0 -or ($k -ge 0 -and $k -lt $j)) { return $keep }
        $null = $sb.Append($Text, $pos, $i - $pos); $pos = $j + $close.Length; $n++
    }
    if ($n -eq 0) { return @{ Text = $Text; State = 'none'; Removed = 0 } }
    $tail = $Text.Substring($pos)
    if ($tail.Trim().Length -eq 0) { $out = $sb.ToString().TrimEnd() } else { $out = $sb.ToString() + $tail }
    return @{ Text = $out; State = 'removed'; Removed = $n }
}
# px-loc-markup r3 #1529: the gateway-reported model is echoed only when it equals (Ordinal) an id that the SAME ask call received from
# GET /v1/models; any other value (markup, free text, a dropped label) becomes $null.
function Test-PxcAdvertisedId($Ids, $S) {
    if ($S -isnot [string]) { return $false }
    foreach ($i in $Ids) { if ([string]::Equals($i, $S, [StringComparison]::Ordinal)) { return $true } }
    return $false
}
function Invoke-PxcAsk([string]$Base, [string]$Fp, [string]$Protected, [string]$Provider, [string]$Model, [string]$Prompt) {
    $url = Get-PxcGateway $Base
    $adv = Get-PxcAdvertised $url
    if (-not (Test-PxcModel $adv $Provider $Model)) { Stop-Pxc 'ModelNotAdvertised' }
    $ctx = New-PxcCtx
    try {
        $dir = Invoke-PxcStep 'JournalUnsafe' { Open-PxcJournal $Base $Protected $true $ctx }
        $rs = Invoke-PxcStep 'JournalFailed' { New-PxcRecordStream $Base $dir $ctx }
        $rec = [ordered]@{ schema = 'px.active.v1'; action = 'ask'; targetFingerprint = $Fp; requestedModel = $Model; state = 'pending' }
        Invoke-PxcStep 'JournalFailed' { Write-PxcRecord $rs.Stream $rec }
        $body = '{"model":' + (ConvertTo-PxcJsonString $Model) + ',"messages":[{"role":"user","content":' + (ConvertTo-PxcJsonString $Prompt) + '}]}'
        $resp = $null
        try { $resp = Invoke-PxcHttp $url 'POST' '/v1/chat/completions' $body 300 $true } catch { $resp = $null }
        $state = 'unknown'; $status = $null; $answer = $null; $reported = $null; $parsed = $false
        if ($null -ne $resp) {
            $status = $resp.Status
            if ($status -eq 200) {
                $state = 'completed'
                try {
                    $j = Microsoft.PowerShell.Utility\ConvertFrom-Json -InputObject $resp.Body
                    $choices = Get-PxcProp $j 'choices'; $first = @($choices)[0]
                    $answer = Get-PxcProp (Get-PxcProp $first 'message') 'content'; $reported = Get-PxcProp $j 'model'
                    $parsed = $answer -is [string]
                } catch { $parsed = $false }
            }
        }
        $mk = @{ Text = $null; State = 'none'; Removed = 0 }
        if ($parsed) { $mk = Remove-PxcElicitation $answer }
        $rm = $null
        if ($mk.State -cne 'removed' -and (Test-PxcAdvertisedId $adv $reported)) { $rm = $reported }
        $rec['state'] = $state; $final = $true
        try { Write-PxcRecord $rs.Stream $rec } catch { $final = $false }
        $outcome = $(if (-not $final) { 'finalize_failed' } elseif ($state -cne 'completed') { 'unknown' } elseif ($parsed) { 'ok' } else { 'response_unparsed' })
        return (New-PxcResult 'ask' $Fp 'Endpoint' $false $true $outcome ([ordered]@{ requestedModel = $Model; reportedModel = $rm
                    answer = $(if ($parsed) { $mk.Text }); answerMarkup = $mk.State; answerMarkupRemoved = [int]$mk.Removed; answerTrust = 'untrusted_data'; httpStatus = $status; recordId = $rs.Id
                    recordState = $(if ($final) { $state } else { 'pending_finalize_failed' }) }))
    } finally { Close-PxcCtx $ctx }
}
function Assert-PxcNoLoginUi {
    $ui = Invoke-PxcStep 'LoginUiUnknown' { $n = 0; foreach ($i in @(& $script:Prim.UiSessions)) { if ($null -eq $i -or [long]$i -ne 0) { $n++ } }; $n }
    if ($ui -ne 0) { Stop-Pxc 'LoginUiPresent' }
}
# Recognized bindings: direct "<base>\runtime\Proxima.exe", or WinSW "<base>\ProximaGateway.exe" with strict "<base>\ProximaGateway.xml".
function Read-PxcSmallChainFile([string]$Path, [int]$Max) {
    $ctx = New-PxcCtx
    try {
        $file = & $script:CfgMod { param($p, $c) Open-PxChain $p $true 'PxcMissing' $c 0 } $Path $ctx
        if ($file.Links -ne 1 -or $file.Size -lt 0 -or $file.Size -gt $Max -or ($file.Attr -band $script:BadAttr) -ne 0) { throw 'file' }
        $fs = [IO.FileStream]::new($file.Handle, [IO.FileAccess]::Read); $ctx.Held.Add($fs)
        $b = [byte[]]::new([int]$file.Size); $n = 0
        while ($n -lt $b.Length) { $k = $fs.Read($b, $n, $b.Length - $n); if ($k -le 0) { throw 'short' }; $n += $k }
        if ($fs.ReadByte() -ne -1) { throw 'changed' }
        & $script:CfgMod { param($rc) foreach ($c in $rc) { $now = $(if ($c[0] -ceq 'dos') { Get-PxDosTarget $c[1] } else { Get-PxVolumePaths $c[1] }); if (-not [string]::Equals($now, $c[2], [StringComparison]::Ordinal)) { throw 'changed' } } } $ctx.Recheck
        return , $b
    } finally { Close-PxcCtx $ctx }
}
function Test-PxcWinSwPath([string]$Actual, [string]$Base, [string]$Rel) {
    return [string]::Equals($Actual, '%BASE%\' + $Rel, [StringComparison]::OrdinalIgnoreCase) -or
        [string]::Equals($Actual, (Join-PxcPath $Base $Rel), [StringComparison]::OrdinalIgnoreCase)
}
function Test-PxcWinSwXml([string]$Base) {
    if ($Base.IndexOf([char]'%') -ge 0) { return $false }
    $bytes = Read-PxcSmallChainFile (Join-PxcPath $Base 'ProximaGateway.xml') 65536
    $settings = [Xml.XmlReaderSettings]::new(); $settings.DtdProcessing = [Xml.DtdProcessing]::Prohibit; $settings.XmlResolver = $null
    $settings.IgnoreProcessingInstructions = $false; $settings.IgnoreComments = $false; $settings.IgnoreWhitespace = $false
    $doc = [Xml.XmlDocument]::new(); $doc.XmlResolver = $null; $doc.PreserveWhitespace = $true
    $ms = [IO.MemoryStream]::new($bytes, $false)
    try { $xr = [Xml.XmlReader]::Create($ms, $settings); try { $doc.Load($xr) } finally { $xr.Dispose() } } finally { $ms.Dispose() }
    foreach ($dn in $doc.psbase.ChildNodes) {
        $nt = $dn.psbase.NodeType
        if ($nt -ne [Xml.XmlNodeType]::XmlDeclaration -and $nt -ne [Xml.XmlNodeType]::Comment -and
            $nt -ne [Xml.XmlNodeType]::Whitespace -and $nt -ne [Xml.XmlNodeType]::Element) { return $false }
    }
    $root = $doc.psbase.DocumentElement
    if ($null -eq $root -or
        -not [string]::Equals($root.psbase.LocalName, 'service', [StringComparison]::Ordinal) -or
        -not [string]::IsNullOrEmpty($root.psbase.NamespaceURI) -or
        -not [string]::IsNullOrEmpty($root.psbase.Prefix) -or
        $root.psbase.Attributes.Count -ne 0) { return $false }
    $vals = [Collections.Generic.Dictionary[string, string]]::new([StringComparer]::Ordinal)
    $envs = [Collections.Generic.Dictionary[string, string]]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($cn in $root.psbase.ChildNodes) {
        $cnt = $cn.psbase.NodeType
        if ($cnt -eq [Xml.XmlNodeType]::Comment -or $cnt -eq [Xml.XmlNodeType]::Whitespace) { continue }
        if ($cnt -ne [Xml.XmlNodeType]::Element) { return $false }
        $tag = $cn.psbase.LocalName
        if (-not [string]::IsNullOrEmpty($cn.psbase.NamespaceURI) -or -not [string]::IsNullOrEmpty($cn.psbase.Prefix)) { return $false }
        if (-not $script:WinSwTags.Contains($tag)) { return $false }
        $attrs = $cn.psbase.Attributes
        if ([string]::Equals($tag, 'env', [StringComparison]::Ordinal)) {
            if ($cn.psbase.HasChildNodes -or $attrs.Count -ne 2 -or -not $cn.HasAttribute('name') -or -not $cn.HasAttribute('value')) { return $false }
            foreach ($a in $attrs) {
                if (-not [string]::IsNullOrEmpty($a.psbase.NamespaceURI) -or -not [string]::IsNullOrEmpty($a.psbase.Prefix)) { return $false }
                $an = $a.psbase.LocalName
                if (-not [string]::Equals($an, 'name', [StringComparison]::Ordinal) -and
                    -not [string]::Equals($an, 'value', [StringComparison]::Ordinal)) { return $false }
            }
            $ename = $cn.GetAttribute('name'); $evalue = $cn.GetAttribute('value')
            if (-not $script:WinSwEnv.Contains($ename) -or $envs.ContainsKey($ename)) { return $false }
            $envs[$ename] = $evalue; continue
        }
        if ([string]::Equals($tag, 'log', [StringComparison]::Ordinal)) {
            if ($attrs.Count -gt 1) { return $false }
            if ($attrs.Count -eq 1) {
                $a = $attrs[0]
                if (-not [string]::IsNullOrEmpty($a.psbase.NamespaceURI) -or -not [string]::IsNullOrEmpty($a.psbase.Prefix) -or
                    -not [string]::Equals($a.psbase.LocalName, 'mode', [StringComparison]::Ordinal) -or
                    -not $cn.HasAttribute('mode')) { return $false }
            }
        } elseif ($attrs.Count -ne 0) { return $false }
        if ($vals.ContainsKey($tag)) { return $false }
        $sb = [Text.StringBuilder]::new()
        foreach ($sn in $cn.psbase.ChildNodes) {
            $snt = $sn.psbase.NodeType; if ($snt -eq [Xml.XmlNodeType]::Comment) { continue }
            if ($snt -ne [Xml.XmlNodeType]::Text -and $snt -ne [Xml.XmlNodeType]::Whitespace -and $snt -ne [Xml.XmlNodeType]::SignificantWhitespace) { return $false }
            $null = $sb.Append([string]$sn.psbase.Value)
        }
        $vals[$tag] = $sb.ToString()
    }
    $id = $null; if (-not $vals.TryGetValue('id', [ref]$id) -or -not [string]::Equals($id, 'ProximaGateway', [StringComparison]::Ordinal)) { return $false }
    $exe = $null; if (-not $vals.TryGetValue('executable', [ref]$exe) -or -not (Test-PxcWinSwPath $exe $Base 'runtime\Proxima.exe')) { return $false }
    $wd = $null; if ($vals.TryGetValue('workingdirectory', [ref]$wd) -and -not (Test-PxcWinSwPath $wd $Base 'runtime')) { return $false }
    $arg = $null; if (-not $vals.TryGetValue('arguments', [ref]$arg) -or -not $script:ReWinSwArgs.IsMatch($arg)) { return $false }
    $dd = $null; if (-not $envs.TryGetValue('PROXIMA_DATA_DIR', [ref]$dd) -or -not (Test-PxcWinSwPath $dd $Base 'profile')) { return $false }
    return $true
}
function Test-PxcServicePath([string]$PathName, [string]$ExePath) {
    if ([string]::Equals($PathName, '"' + $ExePath + '"', [StringComparison]::OrdinalIgnoreCase)) { return $true }
    return ($ExePath.IndexOf([char]' ') -lt 0 -and [string]::Equals($PathName, $ExePath, [StringComparison]::OrdinalIgnoreCase))
}
function Assert-PxcService([string]$Base) {
    $exe = Join-PxcPath $Base 'runtime\Proxima.exe'
    $winSwExe = Join-PxcPath $Base 'ProximaGateway.exe'
    $layout = Invoke-PxcStep 'ServiceIdentityUnverified' {
        $svc = @(& $script:Prim.GetService)
        if ($svc.Count -ne 1 -or $null -eq $svc[0]) { return $null }
        if (-not [string]::Equals([string](Get-PxcProp $svc[0] 'Name'), 'ProximaGateway', [StringComparison]::Ordinal)) { return $null }
        $pn = [string](Get-PxcProp $svc[0] 'PathName')
        if (Test-PxcServicePath $pn $exe) { return 'direct' }
        if ((Test-PxcServicePath $pn $winSwExe) -and (Test-PxcWinSwXml $Base)) { return 'winsw' }
        return $null
    }
    $ok = ($layout -ceq 'direct' -or $layout -ceq 'winsw')
    if ($ok -ne $true) { Stop-Pxc 'ServiceIdentityUnverified' }
    return $layout
}
function Invoke-PxcService([string]$Action, [string]$Base, [string]$Fp, [string]$Protected, [bool]$Force) {
    $data = [ordered]@{ pendingOverridden = 0; serviceCommand = $null; serviceLayout = $null; readiness = 'not_checked' }
    if ($Action -cne 'start') {
        $pending = Get-PxcPending $Base $Protected
        if ($pending -gt 0) { if (-not $Force) { Stop-Pxc 'PendingRequests' }; $data['pendingOverridden'] = $pending }
    }
    if ($Action -cne 'stop') { Assert-PxcNoLoginUi }
    $layout = Assert-PxcService $Base
    $verb = $(switch -CaseSensitive ($Action) { 'start' { 'Start' } 'stop' { 'Stop' } default { 'Restart' } })
    Invoke-PxcStep 'ServiceCommandFailed' { $null = & $script:Prim.ServiceControl $verb }
    $data['serviceCommand'] = $verb
    $data['serviceLayout'] = $layout
    return (New-PxcResult $Action $Fp 'Endpoint' $false $true 'service_command_completed' $data)
}
function Invoke-PxcCore([string]$Action, [string]$Base, [string]$Fp, [string]$Protected, [string]$Provider, [string]$Model, [string]$Prompt, [bool]$Force) {
    switch -CaseSensitive ($Action) {
        'handshake' { return (New-PxcResult $Action $Fp 'Endpoint' $false $false 'ok' ([ordered]@{ protocolVersion = $script:Protocol; moduleSha256 = $script:SelfSha; configModuleSha256 = $script:ConfigSha })) }
        'status' {
            $url = Get-PxcGateway $Base
            $r = Invoke-PxcStep 'StatusUnavailable' { Invoke-PxcHttp $url 'GET' '/api/status' $null 10 $true }
            $out = $(if ($r.Status -eq 200) { 'ok' } elseif ($r.Status -eq 401) { 'unauthorized' } else { 'unhealthy' })
            $auth = $(if ($r.Status -eq 401) { 'rejected' } else { 'not_verified_by_status' })
            return (New-PxcResult $Action $Fp 'Endpoint' $false $true $out ([ordered]@{ httpStatus = $r.Status; authentication = $auth; keySent = [bool]$r.KeySent }))
        }
        'models' {
            $ids = Get-PxcAdvertised (Get-PxcGateway $Base)
            $sel = @(foreach ($i in $ids) { if (-not $Provider -or (Test-PxcModelOf $i $Provider)) { $i } })
            return (New-PxcResult $Action $Fp 'Endpoint' $false $true 'ok' ([ordered]@{ models = $sel; modelState = 'advertised_not_execution_tested' }))
        }
        'ask' { return (Invoke-PxcAsk $Base $Fp $Protected $Provider $Model $Prompt) }
        default { return (Invoke-PxcService $Action $Base $Fp $Protected $Force) }
    }
}

# ---- remote: constant endpoint body, request is DATA only ----
$script:EndpointBody = {
    param($Request)
    Set-StrictMode -Version 3.0
    $ErrorActionPreference = 'Stop'
    $fail = { param([string]$c) throw [Management.Automation.ErrorRecord]::new([InvalidOperationException]::new("ProximaControl: operation rejected: $c."), "ProximaControl.$c", 'InvalidOperation', $null) }
    $names = 'Action', 'BasePath', 'Provider', 'Model', 'Prompt', 'Force', 'TargetFingerprint', 'WhatIf', 'ModuleSha256', 'ConfigModuleSha256', 'ProtocolVersion'
    $allowed = [Collections.Generic.HashSet[string]]::new([string[]]$names, [StringComparer]::Ordinal)
    $acts = [Collections.Generic.HashSet[string]]::new([string[]]@('status', 'models', 'ask', 'start', 'stop', 'restart', 'handshake'), [StringComparer]::Ordinal)
    $v = [Collections.Generic.Dictionary[string, object]]::new([StringComparer]::Ordinal)
    if ($Request -isnot [Collections.IDictionary]) { & $fail 'RequestInvalid' }
    foreach ($e in $Request.GetEnumerator()) {
        if ($e.Key -isnot [string] -or -not $allowed.Contains($e.Key) -or $v.ContainsKey($e.Key)) { & $fail 'RequestInvalid' }
        $v[$e.Key] = $e.Value
    }
    if ($v.Count -ne $names.Count -or $v['Force'] -isnot [bool] -or $v['WhatIf'] -isnot [bool]) { & $fail 'RequestInvalid' }
    if ($v['ProtocolVersion'] -isnot [int] -or $v['ProtocolVersion'] -ne 1) { & $fail 'ProtocolMismatch' }
    foreach ($k in 'TargetFingerprint', 'ModuleSha256', 'ConfigModuleSha256') { if ($v[$k] -isnot [string] -or $v[$k] -cnotmatch '^[0-9a-f]{64}\z') { & $fail 'RequestInvalid' } }
    foreach ($k in 'Action', 'BasePath', 'Provider', 'Model', 'Prompt') { if ($null -ne $v[$k] -and $v[$k] -isnot [string]) { & $fail 'RequestInvalid' } }
    if ($null -eq $v['Action'] -or -not $acts.Contains($v['Action'])) { & $fail 'RequestInvalid' }
    # Effective WhatIf = ambient OR envelope; true returns before any filesystem access, import or dispatch.
    if ([bool]$WhatIfPreference -or $v['WhatIf']) {
        return [pscustomobject][ordered]@{ schema = 'px.result.v1'; action = $v['Action']; targetFingerprint = $v['TargetFingerprint']; mode = 'Remote'
            dryRun = $true; dispatched = $false; outcome = 'whatif'; data = $null }
    }
    $b = $v['BasePath']
    # Superscripts 1-3 from code points (as S1 does): the pattern must not depend on how this BOM-less file is decoded (PS5.1: ANSI).
    $dev = [regex]::new('^(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9' + [char]0xB9 + [char]0xB2 + [char]0xB3 + '])(?:\..*)?\z', [Text.RegularExpressions.RegexOptions]'IgnoreCase, CultureInvariant')
    $okPath = $null -ne $b -and $b.Length -le 32000 -and $b -cmatch '^[A-Za-z]:\\'
    if ($okPath -and $b.Length -gt 3) { foreach ($seg in $b.Substring(3).Split([char]'\')) { if ($seg.Length -eq 0 -or $seg -cmatch '[\x00-\x1f<>:"/|?*]|[. ]\z' -or $dev.IsMatch($seg)) { $okPath = $false } } }
    if (-not $okPath) { & $fail 'RequestInvalid' }
    $ctl = $(if ($b.Length -eq 3) { $b + 'control' } else { $b + '\control' })
    $files = @("$ctl\ProximaControl.psm1", "$ctl\ProximaConfig.psm1"); $want = @($v['ModuleSha256'], $v['ConfigModuleSha256'])
    for ($i = 0; $i -lt 2; $i++) {
        $got = $null
        try { $h = [Security.Cryptography.SHA256]::Create(); $got = ([BitConverter]::ToString($h.ComputeHash([IO.File]::ReadAllBytes($files[$i]))) -replace '-', '').ToLowerInvariant() } catch { $got = $null }
        if ($got -cne $want[$i]) { & $fail 'EndpointCodeMismatch' }
    }
    $m = Import-Module -Name $files[0] -PassThru -DisableNameChecking -ErrorAction Stop
    $op = $m.ExportedCommands['Invoke-ProximaOperation']
    if ($null -eq $op) { & $fail 'EndpointCodeMismatch' }
    $p = @{ Action = $v['Action']; BasePath = $b; TargetFingerprint = $v['TargetFingerprint']; ProtectedRoot = $ctl; Force = [bool]$v['Force']; WhatIf = $false; Confirm = $false }
    foreach ($k in 'Provider', 'Model', 'Prompt') { if ($null -ne $v[$k]) { $p[$k] = $v[$k] } }
    & $op @p
}
function Invoke-PxcRemoteCall($Session, [string]$Base, [string]$Fp, [string]$Action, [string]$Provider, [string]$Model, [string]$Prompt, [bool]$Force) {
    $envelope = @{ Action = $Action; BasePath = $Base; Provider = $Provider; Model = $Model; Prompt = $Prompt; Force = $Force; TargetFingerprint = $Fp
        WhatIf = [bool]$WhatIfPreference; ModuleSha256 = $script:SelfSha; ConfigModuleSha256 = $script:ConfigSha; ProtocolVersion = $script:Protocol }
    $out = $null
    try { $out = @(& $script:Prim.InvokeRemote $Session $script:EndpointBody $envelope) }
    catch {
        if ([string]$_.FullyQualifiedErrorId -cmatch '^ProximaControl\.([A-Za-z]{1,40})(,|\z)') { Stop-Pxc $Matches[1] }
        Stop-Pxc 'RemoteFailed'
    }
    return (Invoke-PxcStep 'RemoteFailed' {
            if ($out.Count -ne 1) { throw 'shape' }
            $r = $out[0]
            if ([string](Get-PxcProp $r 'schema') -cne 'px.result.v1' -or [string](Get-PxcProp $r 'targetFingerprint') -cne $Fp -or [string](Get-PxcProp $r 'action') -cne $Action) { throw 'shape' }
            $r
        })
}
function Invoke-PxcDispatch($Cfg, [string]$Fp, [string]$Action, [string]$Protected, [string]$Provider, [string]$Model, [string]$Prompt, [bool]$Force) {
    if ([string]$Cfg.mode -ceq 'Local') {
        $r = Invoke-PxcCore $Action ([string]$Cfg.basePath) $Fp $Protected $Provider $Model $Prompt $Force
        $r.mode = 'Local'; return $r
    }
    $s = $null
    if (-not $script:Sessions.TryGetValue($Fp, [ref]$s)) { Stop-Pxc 'NotConnected' }
    $r = Invoke-PxcRemoteCall $s ([string]$Cfg.basePath) $Fp $Action $Provider $Model $Prompt $Force
    return (New-PxcResult $Action $Fp 'Remote' $false ([bool](Get-PxcProp $r 'dispatched')) ([string](Get-PxcProp $r 'outcome')) (Get-PxcProp $r 'data'))
}
function Connect-PxcTarget($Cfg, [string]$Fp, $Credential) {
    if ($null -eq $Credential) { Stop-Pxc 'CredentialRequired' }
    $req = [ordered]@{ ConnectionUri = [string]$Cfg.connectionUri; ConfigurationName = [string]$Cfg.configurationName; Credential = $Credential
        Authentication = 'Negotiate'; SkipCACheck = $false; SkipCNCheck = $false; SkipRevocationCheck = $false }
    $new = Invoke-PxcStep 'SessionFailed' { & $script:Prim.NewSession $req }
    if ($null -eq $new) { Stop-Pxc 'SessionFailed' }
    $ok = $false
    try {
        $d = Get-PxcProp (Invoke-PxcRemoteCall $new ([string]$Cfg.basePath) $Fp 'handshake' '' '' '' $false) 'data'
        $pv = Get-PxcProp $d 'protocolVersion'
        $ok = $pv -is [int] -and $pv -eq $script:Protocol -and [string](Get-PxcProp $d 'moduleSha256') -ceq $script:SelfSha -and [string](Get-PxcProp $d 'configModuleSha256') -ceq $script:ConfigSha
    } catch { $ok = $false }
    if (-not $ok) {
        try { $null = & $script:Prim.RemoveSession $new } catch { $script:Orphans.Add(@{ fp = $Fp; session = $new }); Stop-Pxc 'ConnectCleanupFailed' }
        Stop-Pxc 'HandshakeFailed'
    }
    $old = $null; $had = $script:Sessions.TryGetValue($Fp, [ref]$old)
    $script:Sessions[$Fp] = $new; $cleanup = 'none'
    if ($had) { try { $null = & $script:Prim.RemoveSession $old; $cleanup = 'removed' } catch { $script:Orphans.Add(@{ fp = $Fp; session = $old }); $cleanup = 'failed_retained' } }
    return (New-PxcResult 'connect' $Fp 'Remote' $false $true $(if ($cleanup -ceq 'failed_retained') { 'connected_old_cleanup_failed' } else { 'connected' }) ([ordered]@{ replaced = $had; oldSessionCleanup = $cleanup }))
}
function Disconnect-PxcTarget([string]$Fp) {
    $s = $null; $had = $script:Sessions.TryGetValue($Fp, [ref]$s)
    $orph = @($script:Orphans | Where-Object { [string]::Equals($_.fp, $Fp, [StringComparison]::Ordinal) })
    if (-not $had -and $orph.Count -eq 0) { Stop-Pxc 'NotConnected' }
    $failed = 0
    if ($had) { try { $null = & $script:Prim.RemoveSession $s; $null = $script:Sessions.Remove($Fp) } catch { $failed++ } }
    foreach ($o in $orph) { try { $null = & $script:Prim.RemoveSession $o.session; $null = $script:Orphans.Remove($o) } catch { $failed++ } }
    if ($failed) { Stop-Pxc 'DisconnectFailed' }
    return (New-PxcResult 'disconnect' $Fp 'Remote' $false $true 'disconnected' ([ordered]@{ orphansReleased = $orph.Count }))
}

# ---- public API ----
function px {
    [CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium', PositionalBinding = $false)]
    param([Parameter(Position = 0)][string]$Action = 'help', [Parameter(Position = 1)][string]$Provider, [Parameter(Position = 2)][string]$Value,
        [string]$ConfigPath, [string]$RepositoryRoot, [string]$TargetId, [string]$Model, [pscredential]$Credential, [switch]$Force)
    try {
        if (-not $script:PxActions.Contains($Action)) { Stop-Pxc 'UnknownAction' }
        if ($Action -ceq 'help') { return (New-PxcResult 'help' $null $null $false $false 'ok' $script:Help) }
        foreach ($n in 'ConfigPath', 'RepositoryRoot', 'TargetId') { if (-not $PSBoundParameters.ContainsKey($n)) { Stop-Pxc 'ArgumentMissing' } }
        $cfg = & $script:ReadConfig -ConfigPath $ConfigPath -RepositoryRoot $RepositoryRoot
        if (-not [string]::Equals([string]$cfg.targetId, $TargetId, [StringComparison]::Ordinal)) { Stop-Pxc 'TargetMismatch' }
        $fp = Get-PxcFingerprint $cfg; $mode = [string]$cfg.mode; $display = 'px target ' + $fp.Substring(0, 12)
        if ($Action -ceq 'config') { return (New-PxcResult 'config' $fp $mode $false $false 'ok' $cfg) }
        $useModel = $(if ($PSBoundParameters.ContainsKey('Value')) { $Value } else { $Model })
        switch -CaseSensitive ($Action) {
            'use' { if (-not (Test-PxcProvider $Provider) -or -not $useModel) { Stop-Pxc 'ArgumentInvalid' } }
            'ask' { if (-not (Test-PxcProvider $Provider) -or -not $PSBoundParameters.ContainsKey('Value') -or -not (Test-PxcEncodable $Value)) { Stop-Pxc 'ArgumentInvalid' } }
            'models' { if ($Provider -and -not (Test-PxcProvider $Provider)) { Stop-Pxc 'ArgumentInvalid' } }
            { $_ -ceq 'connect' -or $_ -ceq 'disconnect' } { if ($mode -cne 'Remote') { Stop-Pxc 'NotRemote' } }
        }
        if (-not $PSCmdlet.ShouldProcess($display, $Action)) { return (New-PxcResult $Action $fp $mode $true $false 'whatif' $null) }
        $key = Get-PxcSelectionKey $cfg $fp
        switch -CaseSensitive ($Action) {
            'connect' { return (Connect-PxcTarget $cfg $fp $(if ($PSBoundParameters.ContainsKey('Credential')) { $Credential })) }
            'disconnect' { return (Disconnect-PxcTarget $fp) }
            'use' {
                $r = Invoke-PxcDispatch $cfg $fp 'models' $RepositoryRoot $Provider '' '' $false
                $advertised = Get-PxcProp (Get-PxcProp $r 'data') 'models'
                if (-not (Test-PxcModel @($advertised) $Provider $useModel)) { Stop-Pxc 'ModelNotAdvertised' }
                $inner = $null
                if (-not $script:Selection.TryGetValue($key, [ref]$inner)) { $inner = [Collections.Generic.Dictionary[string, string]]::new([StringComparer]::Ordinal); $script:Selection[$key] = $inner }
                $inner[$Provider] = $useModel
                return (New-PxcResult 'use' $fp $mode $false $true 'selected' ([ordered]@{ provider = $Provider; model = $useModel; modelState = 'advertised_not_execution_tested' }))
            }
            'ask' {
                $m = $null
                if ($PSBoundParameters.ContainsKey('Model')) { $m = $Model }
                else { $inner = $null; if ($script:Selection.TryGetValue($key, [ref]$inner)) { $null = $inner.TryGetValue($Provider, [ref]$m) } }
                if (-not $m) { Stop-Pxc 'NoModelSelected' }
                return (Invoke-PxcDispatch $cfg $fp 'ask' $RepositoryRoot $Provider $m $Value $false)
            }
            default { return (Invoke-PxcDispatch $cfg $fp $Action $RepositoryRoot $Provider '' '' ([bool]$Force -and ($Action -ceq 'stop' -or $Action -ceq 'restart'))) }
        }
    } catch { $PSCmdlet.ThrowTerminatingError((Resolve-PxcError $_)) }
}
function Invoke-ProximaOperation {
    [CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium', PositionalBinding = $false)]
    param([Parameter(Mandatory = $true)][string]$Action, [Parameter(Mandatory = $true)][string]$BasePath, [Parameter(Mandatory = $true)][string]$TargetFingerprint,
        [Parameter(Mandatory = $true)][string]$ProtectedRoot, [string]$Provider, [string]$Model, [string]$Prompt, [switch]$Force)
    try {
        if (-not $script:OpActions.Contains($Action) -or $TargetFingerprint -cnotmatch '^[0-9a-f]{64}\z' -or -not (Test-PxcPath $BasePath) -or -not (Test-PxcPath $ProtectedRoot)) { Stop-Pxc 'ArgumentInvalid' }
        if (($Provider -and -not (Test-PxcProvider $Provider)) -or ($Action -ceq 'ask' -and (-not (Test-PxcProvider $Provider) -or -not $Model -or -not (Test-PxcEncodable $Prompt)))) { Stop-Pxc 'ArgumentInvalid' }
        $opTarget = 'px target ' + $TargetFingerprint.Substring(0, 12)
        if (-not $PSCmdlet.ShouldProcess($opTarget, $Action)) { return (New-PxcResult $Action $TargetFingerprint 'Endpoint' $true $false 'whatif' $null) }
        return (Invoke-PxcCore $Action $BasePath $TargetFingerprint $ProtectedRoot $Provider $Model $Prompt ([bool]$Force -and ($Action -ceq 'stop' -or $Action -ceq 'restart')))
    } catch { $PSCmdlet.ThrowTerminatingError((Resolve-PxcError $_)) }
}

# ---- concrete backend (qualified commands); replaceable ONLY through module scope by the isolated test harness ----
function Invoke-PxcHttpDefault($Req) {
    if ($PSVersionTable.PSEdition -cne 'Core') { Add-Type -AssemblyName System.Net.Http }
    $handler = [Net.Http.HttpClientHandler]::new(); $handler.UseProxy = $false; $handler.AllowAutoRedirect = $false; $handler.UseCookies = $false
    $client = [Net.Http.HttpClient]::new($handler); $client.Timeout = [TimeSpan]::FromSeconds($Req['TimeoutSec']); $client.MaxResponseContentBufferSize = 8MB
    try {
        $msg = [Net.Http.HttpRequestMessage]::new([Net.Http.HttpMethod]::new($Req['Method']), [Uri]::new($Req['Uri']))
        $msg.Headers.ExpectContinue = $false
        foreach ($k in $Req['Headers'].Keys) { $null = $msg.Headers.TryAddWithoutValidation($k, [string]$Req['Headers'][$k]) }
        if ($null -ne $Req['Body']) { $msg.Content = [Net.Http.StringContent]::new([string]$Req['Body'], [Text.UTF8Encoding]::new($false), 'application/json') }
        $resp = $client.SendAsync($msg).GetAwaiter().GetResult()
        $bytes = $resp.Content.ReadAsByteArrayAsync().GetAwaiter().GetResult()
        return @{ Status = [int]$resp.StatusCode; Body = [Text.UTF8Encoding]::new($false).GetString($bytes) }
    } finally { $client.Dispose() }
}
$script:Prim = @{
    NewSession     = { param($Req)
        $o = Microsoft.PowerShell.Core\New-PSSessionOption -SkipCACheck:$Req['SkipCACheck'] -SkipCNCheck:$Req['SkipCNCheck'] -SkipRevocationCheck:$Req['SkipRevocationCheck']
        Microsoft.PowerShell.Core\New-PSSession -ConnectionUri $Req['ConnectionUri'] -ConfigurationName $Req['ConfigurationName'] -Credential $Req['Credential'] -Authentication $Req['Authentication'] -SessionOption $o -ErrorAction Stop }
    RemoveSession  = { param($Session) Microsoft.PowerShell.Core\Remove-PSSession -Session $Session -WhatIf:$false -Confirm:$false -ErrorAction Stop }
    InvokeRemote   = { param($Session, $Body, $Envelope) Microsoft.PowerShell.Core\Invoke-Command -Session $Session -ScriptBlock $Body -ArgumentList (, $Envelope) -ErrorAction Stop }
    Http           = { param($Req) Invoke-PxcHttpDefault $Req }
    GetProcess     = { param($ProcessId) CimCmdlets\Get-CimInstance -ClassName Win32_Process -Filter ('ProcessId=' + ([long]$ProcessId).ToString([Globalization.CultureInfo]::InvariantCulture)) -ErrorAction Stop }
    GetTcpListener = { param($Port) CimCmdlets\Get-CimInstance -Namespace 'ROOT/StandardCimv2' -ClassName MSFT_NetTCPConnection -Filter ('LocalPort=' + ([long]$Port).ToString([Globalization.CultureInfo]::InvariantCulture)) -ErrorAction Stop }
    UiSessions     = { @(CimCmdlets\Get-CimInstance -ClassName Win32_Process -Filter "Name='Proxima.exe'" -ErrorAction Stop | ForEach-Object { $_.SessionId }) }
    GetService     = { CimCmdlets\Get-CimInstance -ClassName Win32_Service -Filter "Name='ProximaGateway'" -ErrorAction Stop }
    ServiceControl = { param($Verb)
        switch -CaseSensitive ($Verb) {
            'Start' { Microsoft.PowerShell.Management\Start-Service -Name 'ProximaGateway' -WhatIf:$false -Confirm:$false -ErrorAction Stop }
            'Stop' { Microsoft.PowerShell.Management\Stop-Service -Name 'ProximaGateway' -WhatIf:$false -Confirm:$false -ErrorAction Stop }
            'Restart' { Microsoft.PowerShell.Management\Restart-Service -Name 'ProximaGateway' -WhatIf:$false -Confirm:$false -ErrorAction Stop }
            default { throw 'verb' }
        } }
    NewId          = { [guid]::NewGuid().ToString('D') }
}
$ExecutionContext.SessionState.Module.OnRemove = {
    foreach ($s in @(@($script:Sessions.Values) + @($script:Orphans | ForEach-Object { $_.session }))) { try { $null = & $script:Prim.RemoveSession $s } catch { $null = $_ } }
}
Export-ModuleMember -Function 'px', 'Invoke-ProximaOperation'
