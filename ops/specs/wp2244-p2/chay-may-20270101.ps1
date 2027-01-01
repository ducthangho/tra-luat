<# Lịch dọn máy tra-luat (ADR-0070 D6b, D8). Mặc định CHẠY KHÔ; làm thật khi có -Go. Cấu hình ở cau-hinh.json cạnh tệp này.
   ĐỪNG xoá thư mục này: Scheduled Task `tra-luat-don-rac-may` chạy từ đây. #>
param([switch]$Go)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$Goc = $PSScriptRoot
$Ch = [IO.File]::ReadAllText((Join-Path $Goc 'cau-hinh.json')) | ConvertFrom-Json
$NhatKy = Join-Path $Goc 'nhat-ky'
New-Item -ItemType Directory -Force -Path $NhatKy | Out-Null
$Luc = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ')
$Log = Join-Path $NhatKy "may-$Luc.log"
$Loai = if ($Go) { 'that' } else { 'kho' }
$Bn = Join-Path $NhatKy "may-$Luc-$Loai.json"
function Ghi([string]$S) { $d = "$([DateTime]::UtcNow.ToString('HH:mm:ssZ')) $S"; [IO.File]::AppendAllText($Log, $d + "`n"); Write-Output $d }
$Toi = 'lich-don-rac-may'
$Khoa = @()
function Khoa-Cua-Nguoi-Khac([string]$T) {
    if (-not (Test-Path -LiteralPath $T)) { return $false }
    $d = ([IO.File]::ReadAllText($T)).Trim([char]0xFEFF, ' ', "`r", "`n")
    if (-not $d) { return $false }
    $o = $d -split "`t"
    if ($o[0] -eq $Toi) { return $false }
    $han = [DateTimeOffset]::MinValue
    if ($o.Count -ge 3 -and [DateTimeOffset]::TryParse($o[2], [ref]$han)) { return $han -gt [DateTimeOffset]::UtcNow }
    return $true   # không đọc được hạn: coi là đang giữ
}
$Rc = 1
try {
    Ghi "BAT DAU $Loai"
    $env:GIT_TERMINAL_PROMPT = '0'; $env:PYTHONUTF8 = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'
    if (-not $env:HTTPS_PROXY) {
        $p = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'
        if ($p.ProxyEnable -eq 1 -and $p.ProxyServer) {
            $x = (([string]$p.ProxyServer -replace '^.*https=', '') -split ';')[0] -replace '^\w+://', ''
            if ($x -match '^[^=/\s]+:\d+$') {   # đổi mạng mà proxy còn khai trong registry thì lùi về nối thẳng
                $env:HTTPS_PROXY = "http://$x"
                & git ls-remote --heads $Ch.remote master *> $null
                if ($LASTEXITCODE) { Remove-Item Env:HTTPS_PROXY }
            }
        }
    }
    $Goc2 = @($Ch.goc | Where-Object { Test-Path -LiteralPath $_ -PathType Container })
    $TepKhoa = @($Goc2 | ForEach-Object { Join-Path $_ 'KHOA.txt' } | Where-Object { Test-Path -LiteralPath $_ })
    $HanCho = [DateTime]::UtcNow.AddHours(10)   # hỏi lại mỗi phút, khoá nhả là chạy
    while (@($TepKhoa | Where-Object { Khoa-Cua-Nguoi-Khac $_ }).Count) {
        if ([DateTime]::UtcNow -gt $HanCho) { Ghi 'BO QUA: may dang co phien giu khoa'; $Rc = 0; return }
        Start-Sleep 60
    }
    if ($Go) {
        $bd = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ'); $kt = [DateTime]::UtcNow.AddMinutes(75).ToString('yyyy-MM-ddTHH:mm:ssZ')
        foreach ($t in $TepKhoa) { [IO.File]::WriteAllText($t, "$Toi`t$bd`t$kt`tlich don rac may`t$bd"); $Khoa += $t }
    }
    $Cc = Join-Path $Goc 'cong-cu'
    if (-not (Test-Path -LiteralPath (Join-Path $Cc '.git'))) {
        & git clone -q --depth 1 --branch master $Ch.remote $Cc; if ($LASTEXITCODE) { throw "clone cong cu rc=$LASTEXITCODE" }
    } else {
        & git -C $Cc fetch -q --depth 1 origin master; if ($LASTEXITCODE) { throw "fetch cong cu rc=$LASTEXITCODE" }
        & git -C $Cc reset -q --hard FETCH_HEAD; if ($LASTEXITCODE) { throw "reset cong cu rc=$LASTEXITCODE" }
    }
    Ghi "cong cu $(& git -C $Cc rev-parse HEAD)"
    $GocClone = New-Object Collections.Generic.List[string]
    foreach ($g in $Goc2) {
        $GocClone.Add($g)
        foreach ($d in Get-ChildItem -LiteralPath $g -Directory -Force) {
            if ($d.LinkType -or (Test-Path -LiteralPath (Join-Path $d.FullName '.git'))) { continue }
            $con = @(Get-ChildItem -LiteralPath $d.FullName -Directory -Force -ErrorAction SilentlyContinue | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName '.git') })
            if ($con.Count) { $GocClone.Add($d.FullName) }
        }
    }
    $Kho = if ($Ch.kho) { $Ch.kho } else { $Cc }
    $Giu = Join-Path $Goc 'giu.txt'
    $Dong = @((Join-Path $Goc 'don_rac_may_boc.py'), (Join-Path $Cc 'ops/don_rac.py'), 'may', '--repo', $Ch.repo, '--remote', $Ch.remote,
        '--guong', (Join-Path $Goc 'guong'), '--kho', $Kho, '--sao-luu', (Join-Path $Goc 'sao-luu'), '--giu', $Giu, '--bien-nhan', $Bn)
    foreach ($g in $GocClone) { $Dong += @('--goc-clone', $g) }
    if ($Go) { $Dong += '--ap-dung' }
    $ErrorActionPreference = 'Continue'
    & python @Dong 2>&1 | ForEach-Object { Ghi "$_" }
    $Rc = $LASTEXITCODE
    if (-not (Test-Path -LiteralPath $Bn)) { Ghi 'KHONG CO BIEN NHAN'; if ($Rc -eq 0) { $Rc = 4 } }
} catch { Ghi "LOI: $($_.Exception.Message)"; $Rc = 1 }
finally {
    foreach ($t in $Khoa) { if (([IO.File]::ReadAllText($t)).StartsWith("$Toi`t")) { [IO.File]::WriteAllText($t, '') } }
    Get-ChildItem -LiteralPath $NhatKy -File | Where-Object { $_.LastWriteTimeUtc -lt [DateTime]::UtcNow.AddDays(-90) } | Remove-Item -Force
    Ghi "KET THUC rc=$Rc"
}
exit $Rc
