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
function Lay-CayTienTrinh([int]$gocPid) {
    $tatCa = @(Get-CimInstance Win32_Process); $tp = @{}; foreach ($x in $tatCa) { $tp[[int]$x.ProcessId] = $x }; if (-not $tp.ContainsKey($gocPid)) { return @() }
    $q = [Collections.Queue]::new(); $q.Enqueue($tp[$gocPid]); $thay = [Collections.Generic.HashSet[int]]::new(); $thay.Add($gocPid) | Out-Null; $kq = [Collections.Generic.List[object]]::new()
    while ($q.Count -gt 0) { $cha = $q.Dequeue(); $kq.Add($cha); foreach ($con in $tatCa) { $cid = [int]$con.ProcessId; if ([int]$con.ParentProcessId -eq [int]$cha.ProcessId -and -not $thay.Contains($cid) -and $null -ne $cha.CreationDate -and $null -ne $con.CreationDate -and $con.CreationDate -ge $cha.CreationDate) { $thay.Add($cid) | Out-Null; $q.Enqueue($con) } } }
    return @($kq)
}
function Lay-CongCay([int[]]$pids) { if ($pids.Count -eq 0) { return @() }; @(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $pids -contains [int]$_.OwningProcess }) }
function Doc-LogMoi([string]$dir, [hashtable]$moc) {
    $sb = [Text.StringBuilder]::new()
    foreach ($f in @(Get-ChildItem -LiteralPath $dir -Filter '*.log' -File -Force -ErrorAction SilentlyContinue)) {
        $tu = if ($moc.ContainsKey($f.FullName)) { [long]$moc[$f.FullName] } else { 0L }
        if ($f.Length -gt $tu) { $fs = [IO.File]::Open($f.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); try { $fs.Seek($tu, [IO.SeekOrigin]::Begin) | Out-Null; $buf = [byte[]]::new([int]($f.Length - $tu)); $d = 0; while ($d -lt $buf.Length) { $n = $fs.Read($buf, $d, $buf.Length - $d); if ($n -le 0) { break }; $d += $n }; $sb.Append([Text.Encoding]::UTF8.GetString($buf, 0, $d)) | Out-Null } finally { $fs.Dispose() } }
    }
    return $sb.ToString()
}
function Goi-Http([Net.Http.HttpClient]$cli, [string]$pt, [string]$url, [string]$auth, [hashtable]$hdrs, [string]$than) {
    $req = [Net.Http.HttpRequestMessage]::new([Net.Http.HttpMethod]::new($pt), $url)
    try {
        if ($auth) { $req.Headers.Authorization = [Net.Http.Headers.AuthenticationHeaderValue]::new('Bearer', $auth) }
        if ($hdrs) { foreach ($k in $hdrs.Keys) { $req.Headers.TryAddWithoutValidation($k, $hdrs[$k]) | Out-Null } }
        if ($null -ne $than) { $req.Content = [Net.Http.StringContent]::new($than, $utf8NoBom, 'application/json') }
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
function Ghi-Xml([string]$duongXml, [int]$cong, [string]$cheDo, [string]$tepKhoa) {
    [IO.File]::WriteAllText($duongXml, "<service><id>$tenDv</id><name>$tenDv</name><executable>%BASE%\runtime\Proxima.exe</executable><arguments>--headless</arguments><workingdirectory>%BASE%\runtime</workingdirectory><env name=`"PROXIMA_DATA_DIR`" value=`"%BASE%\profile`"/><env name=`"PROXIMA_SERVICE_MODE`" value=`"$cheDo`"/><env name=`"PROXIMA_SERVICE_KEY_FILE`" value=`"$tepKhoa`"/><env name=`"PROXIMA_REST_PORT`" value=`"$cong`"/><startmode>Manual</startmode><logpath>%BASE%\logs</logpath><log mode=`"append`"/></service>`n", $utf8NoBom)
}
function Khoi-DongRest([string]$xmlPath, [string]$metaPath, [int]$cong, [string]$tepKhoa) {
    Remove-Item -LiteralPath $metaPath -Force -ErrorAction SilentlyContinue; Ghi-Xml $xmlPath $cong '1' $tepKhoa; Start-Service -Name $tenDv
    for ($i = 0; $i -lt 45; $i++) {
        if (Test-Path -LiteralPath $metaPath) {
            [string]$raw = Get-Content -LiteralPath $metaPath -Raw -ErrorAction SilentlyContinue
            if (-not [string]::IsNullOrWhiteSpace($raw)) {
                $meta = ConvertFrom-Json -InputObject $raw; $svc = Get-CimInstance Win32_Service -Filter "Name='$tenDv'"
                if ($svc -and $svc.State -eq 'Running' -and [int]$svc.ProcessId -gt 0) { $cay = @(Lay-CayTienTrinh ([int]$svc.ProcessId)); $pids = @($cay | ForEach-Object { [int]$_.ProcessId }); if ($pids -contains [int]$meta.pid -and @(Lay-CongCay @([int]$meta.pid) | Where-Object { [int]$_.LocalPort -eq [int]$meta.port }).Count -ge 1) { return @{ svc = $svc; meta = $meta; cay = $cay; cong = [int]$meta.port } } }
            }
        }
        Start-Sleep -Seconds 1
    }
    throw "Het cho rest-port.json ($cong)."
}
function Dung-Dv {
    $s = Get-Service -Name $tenDv -ErrorAction SilentlyContinue; if ($s -and $s.Status -ne 'Stopped') { Stop-Service -Name $tenDv -ErrorAction Stop; $s.WaitForStatus('Stopped', [TimeSpan]::FromSeconds(25)) }
    for ($i = 0; $i -lt 15; $i++) { if (@(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($gocDv, [StringComparison]::OrdinalIgnoreCase) }).Count -eq 0) { return }; Start-Sleep -Milliseconds 500 }; throw 'Con tien trinh sau khi dung.'
}

$daDangKy = $false; $dat = 0; $tong = 0; $donHong = $false; $cacDongLenh = [Collections.Generic.List[string]]::new(); $congDaDung = [Collections.Generic.HashSet[int]]::new()
$handler = [Net.Http.HttpClientHandler]::new(); $handler.UseProxy = $false; $handler.AllowAutoRedirect = $false; $http = [Net.Http.HttpClient]::new($handler); $http.Timeout = [TimeSpan]::FromSeconds(10)
function Chay-Ca([string]$ten, [scriptblock]$khoi) { $script:tong++; try { & $khoi; $script:dat++; [Console]::Out.WriteLine("CA ${ten}: DAT") } catch { [Console]::Out.WriteLine("CA ${ten}: HONG $($_.Exception.Message)") } }
function Kiem-C4([int]$cong, [string]$dung, [string]$sai) { foreach ($t in @(@('/api/status','',401),@('/v1/models','',401),@('/api/status',$sai,401),@('/v1/models',$sai,401),@('/api/status',$dung,200),@('/v1/models',$dung,200))) { $ma = Goi-Http $http 'GET' "http://127.0.0.1:$cong$($t[0])" $t[1] $null $null; if ($ma -ne [int]$t[2]) { throw "$($t[0]) mong $($t[2]) nhan $ma" } } }

try {
    if (-not $RuntimeNguon -or -not $AsarVa -or -not $WinSW) { throw 'Thieu tham so.' }
    $runtimeDir = Join-Path $gocDv 'runtime'; $profileDir = Join-Path $gocDv 'profile'; $logsDir = Join-Path $gocDv 'logs'; $khoaDir = Join-Path $gocDv 'khoa'
    $exeWrapper = Join-Path $gocDv "$tenDv.exe"; $xmlPath = Join-Path $gocDv "$tenDv.xml"; $asarDich = Join-Path $runtimeDir 'resources\app.asar'; $metaPath = Join-Path $profileDir 'rest-port.json'
    if ((Tinh-Sha256 (Join-Path $RuntimeNguon 'resources\app.asar')) -cne $bamGoc -or (Tinh-Sha256 $WinSW) -cne $bamWinSW) { throw 'Bam nguon khong khop.' }
    $bamAsarVa = Tinh-Sha256 $AsarVa; if ($bamAsarVa -ceq $bamGoc) { throw 'AsarVa trung bam goc.' }
    [IO.Directory]::CreateDirectory($gocDv) | Out-Null; Dat-Quyen $gocDv 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;GRGX;;;LS)(A;OICI;GRGX;;;BU)' $true
    Copy-Item -LiteralPath $RuntimeNguon -Destination $runtimeDir -Recurse; Dat-Quyen $runtimeDir 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;GRGX;;;LS)(A;OICI;GRGX;;;BU)' $true
    [IO.File]::Copy($WinSW, $exeWrapper); Dat-Quyen $exeWrapper 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GRGX;;;LS)(A;;GRGX;;;BU)' $false
    foreach ($d in @($profileDir, $logsDir)) { [IO.Directory]::CreateDirectory($d) | Out-Null; Dat-Quyen $d 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1301bf;;;LS)' $true }
    [IO.Directory]::CreateDirectory($khoaDir) | Out-Null; Dat-Quyen $khoaDir 'D:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;GR;;;LS)' $true
    $ncc = @{}; foreach ($id in 'chatgpt', 'claude', 'gemini', 'perplexity') { $ncc[$id] = @{ enabled = $false; loggedIn = $false } }
    [IO.File]::WriteAllText((Join-Path $profileDir 'settings.json'), (@{ restApiEnabled = $true; headlessMode = $true; providers = $ncc } | ConvertTo-Json -Depth 5), $utf8NoBom)
    $kb = [byte[]]::new(32); [Security.Cryptography.RandomNumberGenerator]::Fill($kb); $khoa = ([BitConverter]::ToString($kb)).Replace('-', '').ToLowerInvariant()
    $khoaSai = $(if ($khoa[0] -ceq '0') { '1' } else { '0' }) + $khoa.Substring(1); $khoaFile = Join-Path $khoaDir 'khoa-dich-vu.txt'; $khoa63File = Join-Path $khoaDir 'khoa-63.txt'
    [IO.File]::WriteAllText($khoaFile, $khoa, $utf8NoBom); [IO.File]::WriteAllText($khoa63File, $khoa.Substring(0, 63), $utf8NoBom)
    foreach ($kf in @($khoaFile, $khoa63File)) { Dat-Quyen $kf 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GR;;;LS)' $false }
    $cong1 = Lay-CongTrong $congDaDung; Ghi-Xml $xmlPath $cong1 '1' $khoaFile; & $exeWrapper install | Out-Null; if ($LASTEXITCODE) { throw "WinSW install thoat $LASTEXITCODE" }; $daDangKy = $true
    $doi = Invoke-CimMethod -InputObject (Get-CimInstance Win32_Service -Filter "Name='$tenDv'") -MethodName Change -Arguments @{ StartName = 'NT AUTHORITY\LocalService'; StartPassword = '' }; if ($doi.ReturnValue -ne 0) { throw "SCM Change tra $($doi.ReturnValue)" }

    Chay-Ca 'C1' { if ((Tinh-Sha256 $asarDich) -cne $bamGoc) { throw 'app.asar khong phai ban goc' }; $info = Khoi-DongRest $xmlPath $metaPath $cong1 $khoaFile; $pRest = $info.cay | Where-Object { [int]$_.ProcessId -eq [int]$info.meta.pid } | Select-Object -First 1; if (-not $pRest -or $pRest.ExecutablePath -ine "$runtimeDir\Proxima.exe") { throw 'PID REST khong thuoc thu muc ca' }; foreach ($x in $info.cay) { if ($x.CommandLine) { $cacDongLenh.Add([string]$x.CommandLine) } }; if ((Goi-Http $http 'GET' "http://127.0.0.1:$($info.cong)/v1/models" '' $null $null) -ne 200) { throw 'Goi goc /v1/models khong tra 200' } }
    Dung-Dv; [IO.File]::Copy($AsarVa, $asarDich, $true); Dat-Quyen $asarDich 'D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;GRGX;;;LS)(A;;GRGX;;;BU)' $false; if ((Tinh-Sha256 $asarDich) -cne $bamAsarVa) { throw 'app.asar sau thay khac bam va' }

    $info2 = $null
    Chay-Ca 'C2' {
        $script:info2 = Khoi-DongRest $xmlPath $metaPath (Lay-CongTrong $congDaDung) $khoaFile; if ($info2.svc.StartName -notmatch 'LocalService$' -or $info2.svc.StartMode -ne 'Manual') { throw 'Sai tai khoan/StartMode' }
        $gp = Get-Process -Id ([int]$info2.meta.pid); if ($gp.SessionId -ne 0 -or $gp.Path -ine "$runtimeDir\Proxima.exe") { throw "SessionId=$($gp.SessionId) hoac Path sai" }
        $nghe = @(Lay-CongCay @([int]$info2.meta.pid)); if ($nghe.Count -lt 1 -or $nghe[0].LocalAddress -ne '127.0.0.1' -or [int]$nghe[0].LocalPort -ne $info2.cong) { throw 'Listener C2 khong khop' }
        foreach ($x in $info2.cay) { if ($x.CommandLine) { $cacDongLenh.Add([string]$x.CommandLine) } }
    }
    Chay-Ca 'C3' {
        if (-not $info2 -or (Goi-Http $http 'GET' "http://127.0.0.1:$($info2.cong)/api/status" $khoa $null $null) -ne 200) { throw 'REST khong tra 200' }
        foreach ($luot in @(0, 16)) { if ($luot -gt 0) { Start-Sleep -Seconds $luot }; $nghe = @(Lay-CongCay @((Lay-CayTienTrinh ([int]$info2.svc.ProcessId)) | ForEach-Object { [int]$_.ProcessId })); if ($nghe.Count -ne 1 -or $nghe[0].LocalAddress -ne '127.0.0.1' -or [int]$nghe[0].LocalPort -ne $info2.cong -or [int]$nghe[0].LocalPort -eq 19222) { throw "Nghe bat thuong (+${luot}s): $($nghe.Count)" } }
    }
    Chay-Ca 'C4' { if (-not $info2) { throw 'Khong co C2' }; Kiem-C4 $info2.cong $khoa $khoaSai }
    Chay-Ca 'C5' {
        if (-not $info2) { throw 'Khong co C2' }; $g = "http://127.0.0.1:$($info2.cong)"
        foreach ($r in @(@('GET /api/key',(Goi-Http $http 'GET' "$g/api/key" $khoa $null $null),404), @('GET /v1/models+Origin',(Goi-Http $http 'GET' "$g/v1/models" $khoa @{Origin='http://127.0.0.1'} $null),403), @('GET /v1/models+x-provider-key',(Goi-Http $http 'GET' "$g/v1/models" $khoa @{'x-provider-key'='thu'} $null),403), @('GET /api/status?x=1',(Goi-Http $http 'GET' "$g/api/status?x=1" $khoa $null $null),400), @('POST /v1/chat/completions',(Goi-Http $http 'POST' "$g/v1/chat/completions" $khoa $null '{"model":"all","messages":[]}'),400), @('GET /ws raw',(Gui-WsTho $info2.cong $khoa),404))) {
            [Console]::Out.WriteLine("C5_MA: $($r[0]) -> $($r[1]) (mong $($r[2]))"); if ([int]$r[1] -ne [int]$r[2]) { throw "$($r[0]) tra $($r[1])" }
        }
    }
    Dung-Dv
    foreach ($ca6 in @(@('C6a','1',(Join-Path $khoaDir 'khong-ton-tai.txt'),'Service key file is missing or invalid'), @('C6b','1',$khoa63File,'Service key file is missing or invalid'), @('C6c','sai',$khoaFile,'Invalid Proxima service mode'))) {
        Chay-Ca $ca6[0] {
            Remove-Item -LiteralPath $metaPath -Force -ErrorAction SilentlyContinue; $moc = @{}; foreach ($f in @(Get-ChildItem -LiteralPath $logsDir -Filter '*.log' -File -Force -ErrorAction SilentlyContinue)) { $moc[$f.FullName] = [long]$f.Length }
            $truoc = Get-Date; $cuPids = [Collections.Generic.HashSet[string]]::new(); foreach ($p in @(Get-CimInstance Win32_Process -Filter "Name='Proxima.exe'")) { $cuPids.Add("$($p.ProcessId)|$($p.CreationDate)") | Out-Null }
            Ghi-Xml $xmlPath (Lay-CongTrong $congDaDung) $ca6[1] $ca6[2]; $st = Invoke-CimMethod -InputObject (Get-CimInstance Win32_Service -Filter "Name='$tenDv'") -MethodName StartService; if ($st.ReturnValue -ne 0) { throw "StartService tra $($st.ReturnValue)" }
            $thayMoi = $false; $coCong = $false; $seen = [Collections.Generic.HashSet[int]]::new(); $sw = [Diagnostics.Stopwatch]::StartNew()
            while ($sw.Elapsed.TotalSeconds -lt 30) {
                $sv = Get-CimInstance Win32_Service -Filter "Name='$tenDv'"; if ($sv -and [int]$sv.ProcessId -gt 0) { foreach ($tp in @(Lay-CayTienTrinh ([int]$sv.ProcessId))) { $seen.Add([int]$tp.ProcessId) | Out-Null } }
                foreach ($p in @(Get-CimInstance Win32_Process -Filter "Name='Proxima.exe'")) { if ($p.ExecutablePath -ieq "$runtimeDir\Proxima.exe" -and -not $cuPids.Contains("$($p.ProcessId)|$($p.CreationDate)") -and ($null -eq $p.CreationDate -or $p.CreationDate -ge $truoc.AddSeconds(-2))) { $thayMoi = $true; $seen.Add([int]$p.ProcessId) | Out-Null } }
                if ($seen.Count -gt 0 -and (Lay-CongCay @($seen)).Count -gt 0) { $coCong = $true }; Start-Sleep -Milliseconds $(if ($thayMoi) { 250 } else { 50 })
            }
            Dung-Dv; $logMoi = Doc-LogMoi $logsDir $moc; if (-not $thayMoi) { throw 'Khong thay Proxima.exe moi' }; if (-not $logMoi.Contains($ca6[3])) { throw "Thieu cau loi '$($ca6[3])'" }; if ($coCong) { throw 'Phat hien cong nghe' }
        }
    }
    $infoHoi = $null
    Chay-Ca 'C6_hoi_phuc' { $script:infoHoi = Khoi-DongRest $xmlPath $metaPath (Lay-CongTrong $congDaDung) $khoaFile; foreach ($x in $infoHoi.cay) { if ($x.CommandLine) { $cacDongLenh.Add([string]$x.CommandLine) } }; Kiem-C4 $infoHoi.cong $khoa $khoaSai }
    Chay-Ca 'C7' { if (-not $infoHoi) { throw 'Khong co C6_hoi_phuc' }; $pidCu = [int]$infoHoi.meta.pid; $svcCu = [int]$infoHoi.svc.ProcessId; Dung-Dv; $info7 = Khoi-DongRest $xmlPath $metaPath (Lay-CongTrong $congDaDung) $khoaFile; if ([int]$info7.meta.pid -eq $pidCu -or [int]$info7.svc.ProcessId -eq $svcCu) { throw 'PID khong doi' }; foreach ($x in $info7.cay) { if ($x.CommandLine) { $cacDongLenh.Add([string]$x.CommandLine) } }; Kiem-C4 $info7.cong $khoa $khoaSai }
    Chay-Ca 'C8' {
        if (-not ($cacDongLenh | Where-Object { $_ -match 'Proxima' })) { throw 'Khong do duoc dong lenh Proxima' }; foreach ($dl in $cacDongLenh) { if ($dl -match [regex]::Escape($khoa)) { throw 'Lo khoa trong dong lenh' } }
        $logs = @(Get-ChildItem -LiteralPath $logsDir -Filter '*.log' -File -Force) + @(Get-ChildItem -LiteralPath $profileDir -Filter '*.log' -File -Force -ErrorAction SilentlyContinue)
        $coNd = $false; foreach ($lf in $logs) { [string]$nd = [IO.File]::ReadAllText($lf.FullName); if ($nd.Trim().Length -gt 0) { $coNd = $true }; if ($nd -match [regex]::Escape($khoa)) { throw "Lo khoa trong $($lf.Name)" } }; if (-not $coNd) { throw 'Log rong' }
    }
} finally {
    $http.Dispose()
    try {
        if ($daDangKy) {
            $s = Get-Service -Name $tenDv -ErrorAction SilentlyContinue; if ($s -and $s.Status -ne 'Stopped') { Stop-Service -Name $tenDv -ErrorAction SilentlyContinue; $s.WaitForStatus('Stopped', [TimeSpan]::FromSeconds(25)) }
            & $exeWrapper uninstall | Out-Null; if ($LASTEXITCODE) { $sc = Get-CimInstance Win32_Service -Filter "Name='$tenDv'"; if ($sc) { Invoke-CimMethod -InputObject $sc -MethodName Delete | Out-Null } }
            Start-Sleep -Seconds 1; if ((Get-Service -Name $tenDv -ErrorAction SilentlyContinue) -or (Get-CimInstance Win32_Service -Filter "Name='$tenDv'") -or @(Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($gocDv, [StringComparison]::OrdinalIgnoreCase) }).Count -gt 0) { $donHong = $true }
        }
        if (Test-Path -LiteralPath $gocDv) { Remove-Item -LiteralPath $gocDv -Recurse -Force; if (Test-Path -LiteralPath $gocDv) { $donHong = $true } }
    } catch { $donHong = $true; [Console]::Error.WriteLine("LOI_DON: $($_.Exception.Message)") }
    [Console]::Out.WriteLine("THU_DICH_VU: $dat/$tong")
}
if ($donHong -or $tong -eq 0 -or $dat -ne $tong) { exit 1 }; exit 0
