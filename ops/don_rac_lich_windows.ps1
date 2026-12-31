<#
DON-RAC-C (#1793, đặc tả ops/specs/wp1793-r2.md H6): đăng ký Scheduled Task dọn máy theo ADR-0070 D6b/D8.

Task `tra-luat-don-rac-may` chạy `python ops/don_rac.py may --ap-dung ...` mỗi ngày (12:07 giờ máy) và lúc đăng nhập,
StartWhenAvailable (lượt lỡ chạy bù). Mặc định CHỈ IN task sẽ đăng ký; đăng ký thật khi có -Go. Đăng ký lại cùng tên thì thay.
Ba bẫy PowerShell (CLAUDE.md): không đặt tham số trùng biến tự động Args; Get-Content -Raw có thể ra $null; Get-ChildItem cần -Force với tệp ẩn.
#>
param(
    [Parameter(Mandatory = $true)][string]$Kho,
    [Parameter(Mandatory = $true)][string[]]$GocClone,
    [Parameter(Mandatory = $true)][string]$SaoLuu,
    [Parameter(Mandatory = $true)][string]$Guong,
    [string]$Repo = 'ducthangho/tra-luat',
    [string]$Remote = 'https://github.com/ducthangho/tra-luat.git',
    [string]$Gio = '12:07',
    [string]$TenTask = 'tra-luat-don-rac-may',
    [switch]$Go
)
$ErrorActionPreference = 'Stop'

function Tim-Python {
    foreach ($ten in @('python', 'py', 'python3')) {
        $c = Get-Command $ten -ErrorAction SilentlyContinue
        if ($null -ne $c) { return $c.Source }
    }
    throw 'Không tìm thấy python, py hay python3 trên PATH.'
}

$KhoDay = (Resolve-Path -LiteralPath $Kho).Path
$Script = Join-Path $KhoDay 'ops/don_rac.py'
if (-not (Test-Path -LiteralPath $Script -PathType Leaf)) { throw "Không thấy $Script" }
[string]$NoiDung = Get-Content -Raw -LiteralPath $Script
if ($null -eq $NoiDung -or -not $NoiDung.Contains('def lenh_may')) { throw "$Script không phải công cụ dọn rác (thiếu lệnh may)." }

$Py = Tim-Python
$DoiSo = @($Script, 'may', '--ap-dung', '--repo', $Repo, '--remote', $Remote, '--guong', $Guong,
           '--kho', $KhoDay, '--sao-luu', $SaoLuu, '--bien-nhan', (Join-Path $SaoLuu 'bien-nhan-may.json'))
foreach ($g in $GocClone) { $DoiSo += @('--goc-clone', $g) }
$ChuoiDoiSo = ($DoiSo | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' '

Write-Output "TASK: $TenTask"
Write-Output "LENH: $Py $ChuoiDoiSo"
Write-Output "LICH: moi ngay $Gio va luc dang nhap; StartWhenAvailable"

if (-not $Go) {
    Write-Output 'CHE_DO: chi in (them -Go de dang ky that)'
    exit 0
}
if (-not $IsWindows -and $PSVersionTable.PSEdition -eq 'Core') { throw 'Đăng ký task chỉ chạy trên Windows.' }

$HanhDong = New-ScheduledTaskAction -Execute $Py -Argument $ChuoiDoiSo -WorkingDirectory $KhoDay
$KichHoat = @((New-ScheduledTaskTrigger -Daily -At $Gio), (New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME))
$CaiDat = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName $TenTask -Action $HanhDong -Trigger $KichHoat -Settings $CaiDat -Force | Out-Null
$Doc = Get-ScheduledTask -TaskName $TenTask
Write-Output "DA_DANG_KY: $($Doc.TaskName) trang_thai=$($Doc.State)"
