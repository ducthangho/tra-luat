param([string]$RuntimeNguon = '', [string]$AsarVa = '', [string]$WinSW = '')
Set-StrictMode -Version Latest; $ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -cne 'true' -or $env:RUNNER_ENVIRONMENT -cne 'github-hosted') { [Console]::Error.WriteLine('DUNG_B5: chi chay tren runner GitHub.'); exit 2 }
$tenDv = 'ProximaThu1593'; $gocDv = 'C:\Program Files\ProximaThu1593'
if ((Test-Path -LiteralPath $gocDv) -or (Get-Service -Name $tenDv -ErrorAction SilentlyContinue)) { [Console]::Error.WriteLine("DUNG_B5: da ton tai $tenDv hoac $gocDv."); exit 2 }
Add-Type -AssemblyName System.Net.Http; $utf8NoBom = [Text.UTF8Encoding]::new($false)
$bamGoc = '3573cc61e1676382c8ae7dee2913a58518b63b20157e903aa6188a4680827431'; $bamWinSW = '05b82d46ad331cc16bdc00de5c6332c1ef818df8ceefcd49c726553209b3a0da'
function Tinh-Sha256([string]$tep) { $a = [Security.Cryptography.SHA256]::Create(); $s = [IO.File]::OpenRead($tep); try { ([BitConverter]::ToString($a.ComputeHash($s))).Replace('-', '').ToLowerInvariant() } finally { $s.Dispose(); $a.Dispose() } }
function Dat-Quyen([string]$duong, [string]$sddl, [bool]$thuMuc) {
    $sec = if ($thuMuc) { [Security.AccessControl.DirectorySecurity]::new() } else { [Security.AccessControl.FileSecurity]::new() }; $sec.SetSecurityDescriptorSddlForm($sddl, [Security.AccessControl.AccessControlSections]::Access)
    if ($thuMuc) { [IO.FileSystemAclExtensions]::SetAccessControl([IO.DirectoryInfo]$duong, $sec) } else { [IO.FileSystemAclExtensions]::SetAccessControl([IO.FileInfo]$duong, $sec) }
}
function Lay-CongTrong([Collections.Generic.HashSet[int]]$daDung) { for ($i = 0; $i -lt 30; $i++) { $l = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0); $l.Start(); $p = [int]$l.LocalEndpoint.Port; $l.Stop(); if ($p -ne 19222 -and $daDung.Add($p)) { return $p } }; throw 'Khong co cong trong.' }
function Lay-DvCim { Get-CimInstance Win32_Service -Filter "Name='$tenDv'" -ErrorAction Stop }
function Lay-CayTienTrinh([int]$gocPid, [object[]]$tatCa = $null) {
    if ($null -eq $tatCa) { $tatCa = @(Get-CimInstance Win32_Process -ErrorAction Stop) }
    $tp = @{}; foreach ($x in $tatCa) { $tp[[int]$x.ProcessId] = $x }; if (-not $tp.ContainsKey($gocPid)) { return @() }
    $st = if (Test-Path Variable:\dlState) { $dlState } else { $null }; $q = [Collections.Queue]::new(); $q.Enqueue($tp[$gocPid])
    $thay = [Collections.Generic.HashSet[int]]::new([int[]]@($gocPid)); $kq = [Collections.Generic.List[object]]::new()
    while ($q.Count -gt 0) {
        $cha = $q.Dequeue(); $kq.Add($cha); $dl = [string]$cha.CommandLine
        if ($null -ne $st -and -not [string]::IsNullOrWhiteSpace($dl)) { if ($st.thay.Add("$($cha.ProcessId)|$($cha.CreationDate)|$dl")) { $st.lenh.Add($dl) } }
        elseif ($null -ne $st) {
            $song = $false
            try { $gp = Get-Process -Id ([int]$cha.ProcessId) -ErrorAction Stop; $song = ($null -ne $gp) }
            catch { if ($_.CategoryInfo.Category -ne 'ObjectNotFound') { throw } }
            if ($song) { $m = "$($cha.Name):PID=$($cha.ProcessId)"; if (-not $st.thieu.Contains($m)) { $st.thieu.Add($m) } }
        }
        foreach ($con in $tatCa) {
            $cid = [int]$con.ProcessId; $ok = [int]$con.ParentProcessId -eq [int]$cha.ProcessId -and -not $thay.Contains($cid)
            if ($ok -and $null -ne $cha.CreationDate -and $con.CreationDate -ge $cha.CreationDate) { $thay.Add($cid) | Out-Null; $q.Enqueue($con) }
        }
    }
    return @($kq)
}
function Lay-CongNghe { try { return @(Get-NetTCPConnection -State Listen -ErrorAction Stop) } catch { if ($_.CategoryInfo.Category -eq 'ObjectNotFound') { return @() }; throw } }
function Lay-CongCay([int[]]$pids) { if ($pids.Count -eq 0) { return @() }; return @(Lay-CongNghe | Where-Object { $pids -contains [int]$_.OwningProcess }) }
function Kiem-CongTrong([int]$cong) { if (@(Lay-CongNghe | Where-Object { [int]$_.LocalPort -eq $cong }).Count -gt 0) { throw "Cong $cong dang ban." } }
function LietKe-TepLog([string]$dir) { return @(Get-ChildItem -LiteralPath $dir -Filter '*.log' -File -Force -ErrorAction Stop) }
function Doc-LogMoi([string]$dir, [hashtable]$moc = $null) {
    $sb = [Text.StringBuilder]::new()
    foreach ($f in @(LietKe-TepLog $dir)) {
        $tu = if ($moc -and $moc.ContainsKey($f.FullName)) { [long]$moc[$f.FullName] } else { 0L }
        $fs = [IO.File]::Open($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
        try {
            if ($fs.Length -le $tu) { continue }; $fs.Seek($tu, [IO.SeekOrigin]::Begin) | Out-Null
            $sr = [IO.StreamReader]::new($fs, [Text.Encoding]::UTF8, $true); $sb.Append($sr.ReadToEnd()) | Out-Null; $sr.Dispose()
        } finally { $fs.Dispose() }
    }
    return $sb.ToString()
}
function Goi-Http([Net.Http.HttpClient]$cli, [string]$pt, [string]$url, [string]$auth, [hashtable]$hdrs, [object]$than = $null) {
    $req = [Net.Http.HttpRequestMessage]::new([Net.Http.HttpMethod]::new($pt), $url)
    try {
        if ($auth) { $req.Headers.Authorization = [Net.Http.Headers.AuthenticationHeaderValue]::new('Bearer', $auth) }
        if ($hdrs) { foreach ($k in $hdrs.Keys) { $req.Headers.TryAddWithoutValidation($k, $hdrs[$k]) | Out-Null } }
        if ($null -ne $than) { $req.Content = [Net.Http.StringContent]::new([string]$than, [Text.UTF8Encoding]::new($false), 'application/json') }
        $r = $cli.SendAsync($req).GetAwaiter().GetResult(); try { return [int]$r.StatusCode } finally { $r.Dispose() }
    } finally { $req.Dispose() }
}
function Gui-WsTho([int]$cong, [string]$auth) {
    $tcp = [Net.Sockets.TcpClient]::new('127.0.0.1', $cong)
    try {
        $tcp.ReceiveTimeout = 5000; $st = $tcp.GetStream(); $b = [Text.Encoding]::ASCII.GetBytes("GET /ws HTTP/1.1`r`nHost: 127.0.0.1:$cong`r`nAuthorization: Bearer $auth`r`nUpgrade: websocket`r`nConnection: Upgrade`r`nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==`r`nSec-WebSocket-Version: 13`r`n`r`n")
        $st.Write($b, 0, $b.Length); $st.Flush(); $rd = [IO.StreamReader]::new($st, [Text.Encoding]::ASCII, $false, 1024, $true); try { $d = $rd.ReadLine(); if ($d -match '^HTTP/\S+\s+(\d{3})') { return [int]$Matches[1] }; throw "Phan hoi /ws: $d" } finally { $rd.Dispose() }
    } finally { $tcp.Dispose() }
}
function An-Khoa([string]$s) {
    if ($khoa.Length -lt 64) { return $s }
    return $s.Replace($khoa, '<KHOA>', [StringComparison]::OrdinalIgnoreCase).Replace($khoa.Substring(0, 63), '<KHOA>', [StringComparison]::OrdinalIgnoreCase)
}
function In-NhatKyLoi([string[]]$dirs) {
    foreach ($dir in $dirs) {
        try { if (-not (Test-Path -LiteralPath $dir)) { continue }; $tepLogs = @(LietKe-TepLog $dir | Sort-Object Name) }
        catch { [Console]::Out.WriteLine("NHAT_KY ${dir}: khong doc duoc ($(An-Khoa $_.Exception.Message))"); continue }
        foreach ($f in $tepLogs) {
            try {
                $q = [Collections.Generic.Queue[string]]::new()
                $fs = [IO.File]::Open($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
                $sr = [IO.StreamReader]::new($fs, [Text.Encoding]::UTF8, $true)
                try {
                    while ($null -ne ($dong = $sr.ReadLine())) {
                        if ($q.Count -ge 40) { $null = $q.Dequeue() }
                        $q.Enqueue($dong)
                    }
                } finally { $sr.Dispose() }
                foreach ($dong in $q) { [Console]::Out.WriteLine("NHAT_KY $($f.Name): $(An-Khoa $dong)") }
            } catch { [Console]::Out.WriteLine("NHAT_KY $($f.Name): khong doc duoc ($(An-Khoa $_.Exception.Message))") }
        }
    }
}
function Ghi-Xml([string]$duongXml, [int]$cong, [string]$cheDo, [string]$tepKhoa) {
    [IO.File]::WriteAllText($duongXml, "<service><id>$tenDv</id><name>$tenDv</name><description>Proxima service test (wp1593)</description><executable>%BASE%\runtime\Proxima.exe</executable><arguments>--headless</arguments><workingdirectory>%BASE%\runtime</workingdirectory><env name=`"PROXIMA_DATA_DIR`" value=`"%BASE%\profile`"/><env name=`"PROXIMA_SERVICE_MODE`" value=`"$cheDo`"/><env name=`"PROXIMA_SERVICE_KEY_FILE`" value=`"$tepKhoa`"/><env name=`"PROXIMA_REST_PORT`" value=`"$cong`"/><startmode>Manual</startmode><logpath>%BASE%\logs</logpath><log mode=`"append`"/></service>`n", $utf8NoBom)
}
function Khoi-DongRest([string]$xmlPath, [string]$metaPath, [int]$cong, [string]$tepKhoa) {
    Kiem-CongTrong $cong; Remove-Item -LiteralPath $metaPath -Force -ErrorAction SilentlyContinue; Ghi-Xml $xmlPath $cong '1' $tepKhoa; Start-Service -Name $tenDv
    $loiDoc = $null
    for ($i = 0; $i -lt 45; $i++) {
        Start-Sleep -Seconds 1; if (-not (Test-Path -LiteralPath $metaPath)) { continue }
        try { [string]$raw = Get-Content -LiteralPath $metaPath -Raw -ErrorAction Stop; $loiDoc = $null }
        catch [IO.IOException] { $loiDoc = $_.Exception.Message; continue }
        $meta = if (-not [string]::IsNullOrWhiteSpace($raw)) { try { ConvertFrom-Json -InputObject $raw } catch { $null } } else { $null }
        if ($null -ne $meta -and $null -ne $meta.PSObject.Properties['port'] -and [int]$meta.port -ne $cong) { throw "Cong rest-port.json ($([int]$meta.port)) khac cong cau hinh ($cong)" }
        $svc = Lay-DvCim; if (-not ($meta -and $null -ne $meta.PSObject.Properties['pid'] -and $svc -and $svc.State -eq 'Running' -and [int]$svc.ProcessId -gt 0)) { continue }
        $cay = @(Lay-CayTienTrinh ([int]$svc.ProcessId)); $pids = @($cay | ForEach-Object { [int]$_.ProcessId })
        $nghe = @(Lay-CongCay @([int]$meta.pid) | Where-Object { [int]$_.LocalPort -eq $cong })
        if ($pids -contains [int]$meta.pid -and $nghe.Count -ge 1) { return @{ svc = $svc; meta = $meta; cay = $cay; cong = $cong } }
    }
    throw $(if ($loiDoc) { "Het cho rest-port.json ($cong): $loiDoc" } else { "Het cho rest-port.json ($cong)." })
}
function Do-LuotC6([hashtable]$c6St, [int]$cong, [datetime]$truoc, [Collections.Generic.HashSet[string]]$cuPids, [Collections.Generic.HashSet[string]]$nenCong) {
    $congSnap = @(Lay-CongNghe); $snap = @(Get-CimInstance Win32_Process -ErrorAction Stop); $sv = Lay-DvCim
    if ($sv -and [int]$sv.ProcessId -gt 0) { $c6St.svcPids.Add([int]$sv.ProcessId) | Out-Null }
    foreach ($wp in $snap) { if ($wp.ExecutablePath -ieq $exeWrapper -and $wp.CreationDate -ge $truoc.AddSeconds(-2)) { $c6St.svcPids.Add([int]$wp.ProcessId) | Out-Null } }
    foreach ($spid in @($c6St.svcPids)) {
        foreach ($tp in @(Lay-CayTienTrinh $spid $snap)) {
            $c6St.seen.Add([int]$tp.ProcessId) | Out-Null
            if ($tp.ExecutablePath -ieq "$runtimeDir\Proxima.exe" -and -not $cuPids.Contains("$($tp.ProcessId)|$($tp.CreationDate)")) { $c6St.thayMoi = $true }
        }
    }
    foreach ($ln in $congSnap) {
        $lpid = [int]$ln.OwningProcess; $ldc = [string]$ln.LocalAddress; $lcong = [int]$ln.LocalPort
        if ($c6St.seen.Contains($lpid) -or ((-not $nenCong.Contains("$lpid|$ldc|$lcong")) -and ($lcong -eq $cong -or $lcong -eq 19222))) {
            $chiTiet = "PID=$lpid dia_chi=$ldc cong=$lcong"
            if (-not $c6St.congLoi.Contains($chiTiet)) { $c6St.congLoi.Add($chiTiet) | Out-Null }
        }
    }
}
function Dung-Dv {
    $s = Get-Service -Name $tenDv -ErrorAction SilentlyContinue
    if ($s -and $s.Status -ne 'Stopped') {
        try {
            $sv = Lay-DvCim
            if ($sv -and [int]$sv.ProcessId -gt 0) { $null = Lay-CayTienTrinh ([int]$sv.ProcessId) }
        } catch {
            $st = if (Test-Path Variable:\dlState) { $dlState } else { $null }
            if ($null -ne $st) { $m = "Dung-Dv:$($_.Exception.Message)"; if (-not $st.thieu.Contains($m)) { $st.thieu.Add($m) | Out-Null } }
        }
        Stop-Service -Name $tenDv -ErrorAction Stop; $s.WaitForStatus('Stopped', [TimeSpan]::FromSeconds(25))
    }
    for ($i = 0; $i -lt 15; $i++) {
        $con = @(Get-CimInstance Win32_Process -ErrorAction Stop | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($gocDv, [StringComparison]::OrdinalIgnoreCase) })
        if ($con.Count -eq 0) { return }; Start-Sleep -Milliseconds 500
    }
    throw 'Con tien trinh sau khi dung.'
}
$runtimeDir = Join-Path $gocDv 'runtime'; $profileDir = Join-Path $gocDv 'profile'; $logsDir = Join-Path $gocDv 'logs'; $khoaDir = Join-Path $gocDv 'khoa'
$exeWrapper = Join-Path $gocDv "$tenDv.exe"; $xmlPath = Join-Path $gocDv "$tenDv.xml"; $asarDich = Join-Path $runtimeDir 'resources\app.asar'; $metaPath = Join-Path $profileDir 'rest-port.json'
$dat = 0; $tong = 0; $donHong = $false; $c2Dat = $false; $khoa = ''; $congDaDung = [Collections.Generic.HashSet[int]]::new()
$dlState = @{ lenh = [Collections.Generic.List[string]]::new(); thieu = [Collections.Generic.List[string]]::new(); thay = [Collections.Generic.HashSet[string]]::new() }
$handler = [Net.Http.HttpClientHandler]::new(); $handler.UseProxy = $false; $handler.AllowAutoRedirect = $false
$http = [Net.Http.HttpClient]::new($handler); $http.Timeout = [TimeSpan]::FromSeconds(10)
function Chay-Ca([string]$ten, [scriptblock]$khoi) { $script:tong++; try { & $khoi; $script:dat++; [Console]::Out.WriteLine("CA ${ten}: DAT") } catch { [Console]::Out.WriteLine("CA ${ten}: HONG $($_.Exception.Message)") } }
function Chay-SauC2([string]$tenCa, [scriptblock]$viec) { Chay-Ca $tenCa { if (-not $script:c2Dat) { throw 'C2 chua dat' }; & $viec } }
function Thu-Don([string]$nhan, [scriptblock]$buoc) { try { & $buoc } catch { $script:donHong = $true; [Console]::Error.WriteLine("${nhan}: $($_.Exception.Message)") } }
function Kiem-C4([int]$cong, [string]$dung, [string]$sai) { foreach ($t in @(@('/api/status','',401),@('/v1/models','',401),@('/api/status',$sai,401),@('/v1/models',$sai,401),@('/api/status',$dung,200),@('/v1/models',$dung,200))) { $ma = Goi-Http $http 'GET' "http://127.0.0.1:$cong$($t[0])" $t[1] $null $null; if ($ma -ne [int]$t[2]) { throw "$($t[0]) mong $($t[2]) nhan $ma" } } }

try {
    if (-not $RuntimeNguon -or -not $AsarVa -or -not $WinSW) { throw 'Thieu tham so.' }
    if ((Tinh-Sha256 (Join-Path $RuntimeNguon 'resources\app.asar')) -cne $bamGoc -or (Tinh-Sha256 $WinSW) -cne $bamWinSW) { throw 'Bam nguon khong khop.' }
    $bamAsarVa = Tinh-Sha256 $AsarVa; if ($bamAsarVa -ceq $bamGoc) { throw 'AsarVa trung bam goc.' }
    $sRo = 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;GRGX;;;LS)(A;OICI;GRGX;;;BU)'
    $sRw = 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1301bf;;;LS)'
    $sKey = 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;GR;;;LS)'
    foreach ($d in @(@($gocDv, $sRo), @($profileDir, $sRw), @($logsDir, $sRw), @($khoaDir, $sKey))) { [IO.Directory]::CreateDirectory($d[0]) | Out-Null; Dat-Quyen $d[0] $d[1] $true }
    Copy-Item -LiteralPath $RuntimeNguon -Destination $runtimeDir -Recurse; Dat-Quyen $runtimeDir $sRo $true
    [IO.File]::Copy($WinSW, $exeWrapper); Dat-Quyen $exeWrapper 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GRGX;;;LS)(A;;GRGX;;;BU)' $false
    $ncc = @{}; foreach ($id in 'chatgpt', 'claude', 'gemini', 'perplexity') { $ncc[$id] = @{ enabled = $false; loggedIn = $false } }
    [IO.File]::WriteAllText((Join-Path $profileDir 'settings.json'), (@{ restApiEnabled = $true; headlessMode = $true; providers = $ncc } | ConvertTo-Json -Depth 5), $utf8NoBom)
    $kb = [byte[]]::new(32); [Security.Cryptography.RandomNumberGenerator]::Fill($kb); $khoa = ([BitConverter]::ToString($kb)).Replace('-', '').ToLowerInvariant()
    $khoaSai = $(if ($khoa[0] -ceq '0') { '1' } else { '0' }) + $khoa.Substring(1); $khoaFile = Join-Path $khoaDir 'khoa-dich-vu.txt'; $khoa63File = Join-Path $khoaDir 'khoa-63.txt'
    [IO.File]::WriteAllText($khoaFile, $khoa, $utf8NoBom); [IO.File]::WriteAllText($khoa63File, $khoa.Substring(0, 63), $utf8NoBom)
    foreach ($kf in @($khoaFile, $khoa63File)) { Dat-Quyen $kf 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GR;;;LS)' $false }
    $cong = Lay-CongTrong $congDaDung; Ghi-Xml $xmlPath $cong '1' $khoaFile; & $exeWrapper install | Out-Null; if ($LASTEXITCODE) { throw "WinSW install thoat $LASTEXITCODE" }
    $doi = Invoke-CimMethod -InputObject (Lay-DvCim) -MethodName Change -Arguments @{ StartName = 'NT AUTHORITY\LocalService'; StartPassword = '' }
    if ($doi.ReturnValue -ne 0) { throw "SCM Change tra $($doi.ReturnValue)" }

    Chay-Ca 'C1' {
        if ((Tinh-Sha256 $asarDich) -cne $bamGoc) { throw 'app.asar khong phai ban goc' }
        $info = Khoi-DongRest $xmlPath $metaPath $cong $khoaFile; $pRest = $info.cay | Where-Object { [int]$_.ProcessId -eq [int]$info.meta.pid } | Select-Object -First 1
        if (-not $pRest -or $pRest.ExecutablePath -ine "$runtimeDir\Proxima.exe") { throw 'PID REST khong thuoc thu muc ca' }
        if ((Goi-Http $http 'GET' "http://127.0.0.1:$($info.cong)/v1/models" '' $null $null) -ne 200) { throw 'Goi goc /v1/models khong tra 200' }
    }
    Dung-Dv; [IO.File]::Copy($AsarVa, $asarDich, $true); Dat-Quyen $asarDich 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GRGX;;;LS)(A;;GRGX;;;BU)' $false
    if ((Tinh-Sha256 $asarDich) -cne $bamAsarVa) { throw 'app.asar sau thay khac bam va' }; $info2 = $null
    Chay-Ca 'C2' {
        $script:info2 = Khoi-DongRest $xmlPath $metaPath $cong $khoaFile
        if ($info2.svc.StartName -notmatch 'LocalService$' -or $info2.svc.StartMode -ne 'Manual') { throw 'Sai tai khoan/StartMode' }
        $gp = Get-Process -Id ([int]$info2.meta.pid); if ($gp.SessionId -ne 0 -or $gp.Path -ine "$runtimeDir\Proxima.exe") { throw "SessionId=$($gp.SessionId) hoac Path sai" }
        $nghe = @(Lay-CongCay @([int]$info2.meta.pid))
        if ($nghe.Count -lt 1 -or $nghe[0].LocalAddress -ne '127.0.0.1' -or [int]$nghe[0].LocalPort -ne $info2.cong) { throw 'Listener C2 khong khop' }; $script:c2Dat = $true
    }
    Chay-SauC2 'C3' {
        if ((Goi-Http $http 'GET' "http://127.0.0.1:$($info2.cong)/api/status" $khoa $null $null) -ne 200) { throw 'REST loi' }
        foreach ($luot in @(0, 16)) {
            if ($luot -gt 0) { Start-Sleep -Seconds $luot }
            $nghe = @(Lay-CongCay @(@(Lay-CayTienTrinh ([int]$info2.svc.ProcessId)) | ForEach-Object { [int]$_.ProcessId }))
            $ok = $nghe.Count -eq 1 -and $nghe[0].LocalAddress -eq '127.0.0.1' -and [int]$nghe[0].LocalPort -eq $info2.cong -and [int]$nghe[0].LocalPort -ne 19222
            if (-not $ok) { throw "Nghe (+${luot}s): $($nghe.Count)" }
        }
    }
    Chay-SauC2 'C4' { Kiem-C4 $info2.cong $khoa $khoaSai }
    Chay-SauC2 'C5' {
        $g = "http://127.0.0.1:$($info2.cong)"; $c5Loi = [Collections.Generic.List[string]]::new()
        $c5 = @(@('GET /api/key','GET',"$g/api/key",$null,$null,404), @('GET /v1/models+Origin','GET',"$g/v1/models",@{Origin='http://127.0.0.1'},$null,403),
                @('GET /v1/models+x-provider-key','GET',"$g/v1/models",@{'x-provider-key'='thu'},$null,403), @('GET /api/status?x=1','GET',"$g/api/status?x=1",$null,$null,400),
                @('POST /v1/chat/completions','POST',"$g/v1/chat/completions",$null,'{"model":"all","messages":[]}',400), @('GET /ws raw','WS','',$null,$null,404))
        foreach ($sp in $c5) {
            try {
                $ma = if ($sp[1] -eq 'WS') { Gui-WsTho $info2.cong $khoa } else { Goi-Http $http $sp[1] $sp[2] $khoa $sp[3] $sp[4] }
                [Console]::Out.WriteLine("C5_MA: $($sp[0]) -> $ma (mong $($sp[5]))"); if ([int]$ma -ne [int]$sp[5]) { $c5Loi.Add("$($sp[0])=$ma") }
            } catch { [Console]::Out.WriteLine("C5_MA: $($sp[0]) -> LOI ($($_.Exception.Message)) (mong $($sp[5]))"); $c5Loi.Add("$($sp[0])=$($_.Exception.Message)") }
        }
        if ($c5Loi.Count -gt 0) { throw ($c5Loi -join '; ') }
    }
    Dung-Dv
    $ca6List = @(@('C6a','1',(Join-Path $khoaDir 'khong-ton-tai.txt'),'Service key file is missing or invalid'),
                 @('C6b','1',$khoa63File,'Service key file is missing or invalid'), @('C6c','sai',$khoaFile,'Invalid Proxima service mode'))
    foreach ($ca6 in $ca6List) {
        Chay-SauC2 $ca6[0] {
            Dung-Dv; Kiem-CongTrong $cong; Remove-Item -LiteralPath $metaPath -Force -ErrorAction SilentlyContinue
            $moc = @{}; foreach ($f in @(LietKe-TepLog $logsDir)) { $moc[$f.FullName] = [long]$f.Length }
            $truoc = Get-Date; $cuPids = [Collections.Generic.HashSet[string]]::new()
            foreach ($p in @(Get-CimInstance Win32_Process -Filter "Name='Proxima.exe'" -ErrorAction Stop)) { $cuPids.Add("$($p.ProcessId)|$($p.CreationDate)") | Out-Null }
            Ghi-Xml $xmlPath $cong $ca6[1] $ca6[2]
            $nenCong = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
            foreach ($ln in @(Lay-CongNghe)) { $nenCong.Add("$([int]$ln.OwningProcess)|$($ln.LocalAddress)|$([int]$ln.LocalPort)") | Out-Null }
            $c6St = @{ thayMoi = $false; congLoi = [Collections.Generic.List[string]]::new(); svcPids = [Collections.Generic.HashSet[int]]::new(); seen = [Collections.Generic.HashSet[int]]::new() }
            Do-LuotC6 $c6St $cong $truoc $cuPids $nenCong
            $scProc = Start-Process sc.exe -ArgumentList start,$tenDv -PassThru -WindowStyle Hidden
            $sw = [Diagnostics.Stopwatch]::StartNew()
            # Gioi han lay mau C6: phep do la lay mau nen listener mo va dong tron giua hai mau co the lot.
            while ($sw.Elapsed.TotalSeconds -lt 30) { Do-LuotC6 $c6St $cong $truoc $cuPids $nenCong; Start-Sleep -Milliseconds $(if ($c6St.thayMoi) { 250 } else { 15 }) }
            if (-not $scProc.HasExited) { [void]$scProc.WaitForExit(5000) }
            if (-not $scProc.HasExited -or $scProc.ExitCode -ne 0) { throw "sc start thoat $(if ($scProc.HasExited) { $scProc.ExitCode } else { 'timeout' })" }
            Dung-Dv; $logMoi = Doc-LogMoi $logsDir $moc; if (-not $c6St.thayMoi) { throw 'Khong thay Proxima.exe moi trong cay SCM' }
            if (-not $logMoi.Contains($ca6[3])) { throw "Thieu cau loi '$($ca6[3])'" }
            if ($c6St.congLoi.Count -gt 0) { throw "Phat hien cong nghe: $($c6St.congLoi -join '; ')" }
        }
    }
    $infoHoi = $null
    Chay-SauC2 'C6_hoi_phuc' { Dung-Dv; $script:infoHoi = Khoi-DongRest $xmlPath $metaPath $cong $khoaFile; Kiem-C4 $infoHoi.cong $khoa $khoaSai }
    Chay-SauC2 'C7' {
        if (-not $infoHoi) { throw 'Chua co C6_hoi_phuc' }; $pidCu = [int]$infoHoi.meta.pid; $svcCu = [int]$infoHoi.svc.ProcessId
        Dung-Dv; $info7 = Khoi-DongRest $xmlPath $metaPath $cong $khoaFile
        if ([int]$info7.meta.pid -eq $pidCu -or [int]$info7.svc.ProcessId -eq $svcCu) { throw 'PID khong doi' }; Kiem-C4 $info7.cong $khoa $khoaSai
    }
    Chay-Ca 'C8' {
        Dung-Dv; if ($dlState.thieu.Count -gt 0) { throw "Thieu dong lenh cay dich vu: $($dlState.thieu -join ',')" }
        if (@($dlState.lenh | Where-Object { $_ -match 'Proxima' }).Count -eq 0) { throw 'Khong do duoc dong lenh Proxima' }
        foreach ($dl in $dlState.lenh) { if ($dl -match [regex]::Escape($khoa)) { throw 'Lo khoa trong dong lenh' } }
        $nd = (Doc-LogMoi $logsDir) + "`n" + (Doc-LogMoi $profileDir)
        if ([string]::IsNullOrWhiteSpace($nd)) { throw 'Log rong' }; if ($nd -match [regex]::Escape($khoa)) { throw 'Lo khoa trong log' }
    }
} catch { $script:tong++; [Console]::Out.WriteLine("LOI_THIET_LAP: $($_.Exception.Message)") }
finally {
    try { $http.Dispose() } catch { }
    if ($dat -lt $tong) { In-NhatKyLoi @($logsDir, $profileDir) }
    Thu-Don 'LOI_DON_DUNG' { Dung-Dv }
    Thu-Don 'LOI_DON_GO' {
        if ((Get-Service -Name $tenDv -ErrorAction SilentlyContinue) -or (Lay-DvCim)) {
            if (Test-Path -LiteralPath $exeWrapper) { & $exeWrapper uninstall | Out-Null }
            $sc = Lay-DvCim; if ($sc) { $del = Invoke-CimMethod -InputObject $sc -MethodName Delete; if ($del.ReturnValue) { throw "Delete $($del.ReturnValue)" } }
        }
    }
    Thu-Don 'LOI_DON_TM' { if (Test-Path -LiteralPath $gocDv) { Remove-Item -LiteralPath $gocDv -Recurse -Force -ErrorAction Stop } }
    Thu-Don 'LOI_DON_KIEM' {
        Start-Sleep -Seconds 1; $conDv = (Get-Service -Name $tenDv -ErrorAction SilentlyContinue) -or (Lay-DvCim)
        $conTt = @(Get-CimInstance Win32_Process -ErrorAction Stop | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($gocDv, [StringComparison]::OrdinalIgnoreCase) }).Count -gt 0
        if ($conDv -or $conTt -or (Test-Path -LiteralPath $gocDv)) { throw "Con sot: dv=$([bool]$conDv) tt=$conTt" }
    }
    if ($donHong) { $tong++ }; [Console]::Out.WriteLine("THU_DICH_VU: $dat/$tong")
}
if ($donHong -or $tong -ne 11 -or $dat -ne $tong) { exit 1 }; exit 0
