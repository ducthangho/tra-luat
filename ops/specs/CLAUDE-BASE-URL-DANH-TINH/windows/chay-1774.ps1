# #1774 CLAUDE-BASE-URL-DANH-TINH — lượt Windows cặp nền/ứng viên (ADR-0060 M3, M4; ADR-0057).
# Chạy trên máy Windows của chủ kho:
#   powershell -NoProfile -ExecutionPolicy Bypass -File chay-1774.ps1 [-Goc D:\tl-win]
# Làm gì: giữ khoá <Goc>\KHOA.txt; clone kho từ GitHub vào <Goc>\<SID>\src-1774 (không đụng kho làm việc của chủ kho);
# kiểm ứng viên H có cha đúng là nền B; chạy TRỌN .claude\dev\launcher_test.py trên B rồi trên H trong cùng một lần
# chạy script, mỗi lượt có nhật ký từng test ID (--nhat-ky); so tập ca đỏ; ghi một dòng/lượt vào do-luong.csv; nhả khoá.
# Kết quả: <Goc>\<SID>\out-1774\TOM-TAT.txt (gửi lại tệp này và ket-qua.tsv).
param([string]$Goc = 'D:\tl-win', [string]$SID = 'session_015GtxraFkPSaDHtQF83oYdM')
$ErrorActionPreference = 'Continue'
$B = '1d6cf71f577d93a03d966ab93b2e7e6edc1de80d'
$H = '4f550a8e6e729d9aa4e272d83154ab366d9757ad'
$NHANH = 'agent/claude-base-url-danh-tinh-r1-g1-claude'
$W = Join-Path $Goc $SID
$SRC = Join-Path $W 'src-1774'
$OUT = Join-Path $W 'out-1774'
$khoa = Join-Path $Goc 'KHOA.txt'
$fmt = 'yyyy-MM-ddTHH:mm:ssZ'
New-Item -ItemType Directory -Force $OUT | Out-Null
$TT = Join-Path $OUT 'TOM-TAT.txt'
# Khoá chỉ có BOM hay rỗng: Get-Content -Raw trả $null, nên khai biến có kiểu rồi mới Trim (bài học CLAUDE.md).
if (Test-Path -LiteralPath $khoa) {
  [string]$k = Get-Content -Raw -LiteralPath $khoa
  if ($null -eq $k) { $k = '' }
  if ($k.Trim() -ne '') { "KHOA BAN (khong chay): $k" | Out-File -Encoding utf8 $TT; Write-Output "KHOA BAN: $k"; exit 3 }
}
$bd = (Get-Date).ToUniversalTime()
function Ghi-Khoa {
  $n = (Get-Date).ToUniversalTime()
  ($SID, $bd.ToString($fmt), $n.AddHours(2).ToString($fmt), '#1774 launcher_test cap nen/ung vien', $n.ToString($fmt)) -join "`t" |
    Set-Content -Encoding utf8 -NoNewline -LiteralPath $khoa
}
Ghi-Khoa
$tom = @()
function Ghi-Tom([string]$s) { $script:tom += $s; Write-Output $s; $script:tom | Out-File -Encoding utf8 $TT }
try {
  $env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'; $env:PYTHONDONTWRITEBYTECODE = '1'
  $tmp = Join-Path $W 'tmp-1774'; New-Item -ItemType Directory -Force $tmp | Out-Null
  $env:TMP = $tmp; $env:TEMP = $tmp; $env:TMPDIR = $tmp
  # ADR-0057 §4: ghi tải sẵn có, KHÔNG dừng tiến trình của phiên khác. Không in giá trị biến môi trường.
  $py = @()
  if (Get-Command Get-CimInstance -ErrorAction SilentlyContinue) { $py = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'") }
  Ghi-Tom ("bat_dau=" + $bd.ToString($fmt) + " python_dang_chay_truoc=" + $py.Count + " os=" + [Environment]::OSVersion.VersionString)
  Ghi-Tom ("python=" + (python --version 2>&1) + " git=" + (git --version) + " ANTHROPIC_BASE_URL_co_mat=" + [bool](Test-Path Env:ANTHROPIC_BASE_URL))
  if (-not (Test-Path -LiteralPath (Join-Path $SRC '.git'))) {
    git clone -q --no-checkout https://github.com/ducthangho/tra-luat.git $SRC 2>&1 | Out-File -Append -Encoding utf8 (Join-Path $OUT 'clone.log')
  }
  git -C $SRC fetch -q origin master $NHANH 2>&1 | Out-File -Append -Encoding utf8 (Join-Path $OUT 'clone.log')
  git -C $SRC config core.abbrev 7
  git -C $SRC config core.longpaths true
  $coH = (git -C $SRC cat-file -t $H 2>&1)
  git -C $SRC merge-base --is-ancestor $B $H 2>&1 | Out-Null; $toTien = ($LASTEXITCODE -eq 0)
  $tep = @(git -C $SRC diff --name-only $B $H) | Sort-Object
  $ws = @('.claude/dev/launcher.py', '.claude/dev/launcher_test.py', 'docs/GOI_AGENT_DA_NEN.md')
  $ngoai = @($tep | Where-Object { $ws -notcontains $_ })
  Ghi-Tom ("H=$H loai=$coH B=$B B_la_to_tien=$toTien tep_doi=" + ($tep -join ',') + " ngoai_write_set=" + $ngoai.Count)
  # M4: kiểm commit, quan hệ với nền và tập tệp đổi trước khi test.
  if ($coH -ne 'commit' -or -not $toTien -or $tep.Count -eq 0 -or $ngoai.Count) { Ghi-Tom 'DUNG: ung vien sai (M4): khong phai commit, nen khong phai to tien, hay doi tep ngoai write set'; exit 4 }
  $tsv = Join-Path $OUT 'ket-qua.tsv'
  "ve`tid`tket_qua" | Out-File -Encoding utf8 $tsv
  $do = @{}
  foreach ($ve in @(@('BASE', $B), @('HEAD', $H))) {
    $nhan = $ve[0]; $sha = $ve[1]
    git -C $SRC -c advice.detachedHead=false checkout -q --detach $sha 2>&1 | Out-File -Append -Encoding utf8 (Join-Path $OUT 'clone.log')
    Ghi-Tom ("$nhan HEAD=" + (git -C $SRC rev-parse HEAD) + " tree=" + (git -C $SRC rev-parse 'HEAD^{tree}') +
             " sach_truoc=[" + ((git -C $SRC status --porcelain) -join ';') + "]")
    $nk = Join-Path $OUT "$nhan-nhat-ky.txt"
    $t0 = Get-Date
    $p = Start-Process -FilePath python -WorkingDirectory $SRC -NoNewWindow -PassThru `
      -ArgumentList @('-X', 'utf8', '-B', '-u', (Join-Path '.claude' (Join-Path 'dev' 'launcher_test.py')), '--nhat-ky', $nk) `
      -RedirectStandardOutput (Join-Path $OUT "$nhan-stdout.txt") -RedirectStandardError (Join-Path $OUT "$nhan-stderr.txt")
    while (-not $p.WaitForExit(300000)) { Ghi-Khoa; Write-Output ("  ... $nhan dang chay " + [math]::Round(((Get-Date) - $t0).TotalMinutes, 1) + " phut") }
    $rc = $p.ExitCode
    $dong = @(Get-Content -Encoding utf8 -LiteralPath $nk | Where-Object { $_ -like '<<< ra *' })
    $qua = 0; $bo = 0; $hong = @()
    foreach ($d in $dong) {
      $m = [regex]::Match($d, '^<<< ra\s+\d+\s+(\S+) -> (.*)$')
      if (-not $m.Success) { continue }
      $id = $m.Groups[1].Value; $kq = $m.Groups[2].Value
      "$nhan`t$id`t$kq" | Out-File -Append -Encoding utf8 $tsv
      if ($kq -eq 'qua') { $qua++ } elseif ($kq -like 'BO QUA*') { $bo++ } else { $hong += $id }
    }
    $tron = [bool](Select-String -LiteralPath $nk -SimpleMatch '# XONG TRON VEN' -Quiet)
    $do[$nhan] = $hong
    Ghi-Tom ("$nhan rc=$rc thoi_gian=" + [math]::Round(((Get-Date) - $t0).TotalSeconds, 1) + "s so_id=" + $dong.Count +
             " qua=$qua bo_qua=$bo hong=" + $hong.Count + " xong_tron_ven=$tron")
    Ghi-Tom ("$nhan dong_tong: " + ((Get-Content -Encoding utf8 -LiteralPath (Join-Path $OUT "$nhan-stdout.txt") | Select-Object -Last 1)))
    if ($hong.Count) { Ghi-Tom ("$nhan HONG: " + ($hong -join ', ')) }
    Ghi-Tom ("$nhan sach_sau=[" + ((git -C $SRC status --porcelain) -join ';') + "]")
    $hang = (Get-Date).ToUniversalTime().ToString($fmt), $SID, 'CLAUDE-BASE-URL-DANH-TINH', $sha, 'launcher_test', $qua, $dong.Count,
            ($hong -join ' '), [math]::Round(((Get-Date) - $t0).TotalSeconds, 1), 'chay-1774.ps1', '', '', "$nhan rc=$rc bo_qua=$bo"
    ($hang -join ',') | Out-File -Append -Encoding utf8 (Join-Path $Goc 'do-luong.csv')
  }
  # M3(b): ca đỏ trên ứng viên phải nằm trong tập đỏ trên nền. (c): mọi ca của launcher_test thuộc write set.
  $moi = @($do['HEAD'] | Where-Object { $do['BASE'] -notcontains $_ })
  Ghi-Tom ("M3b do_moi_tren_HEAD=" + $moi.Count + $(if ($moi.Count) { ' :: ' + ($moi -join ', ') } else { '' }))
  Ghi-Tom ("TONG " + [math]::Round(((Get-Date).ToUniversalTime() - $bd).TotalSeconds, 1) + "s")
  # Bằng chứng dương: chỉ in khi đủ hai lượt chạy trọn. Thiếu dòng này nghĩa là lượt KHÔNG đạt, dù rc thế nào.
  if ($do.ContainsKey('BASE') -and $do.ContainsKey('HEAD')) { Ghi-Tom 'KET LUAN: DA CHAY DU HAI LUOT (BASE, HEAD)' }
} catch {
  # Đo trên pwsh 7.4.6: thiếu khối này thì một lỗi trong try nhảy thẳng tới finally, nhả khoá, in XONG và thoát
  # rc=0 mà không chạy test nào. Lỗi phải hiện ra và rc khác 0.
  Ghi-Tom ("LOI (lượt KHÔNG đạt): " + $_.Exception.Message + " @dong " + $_.InvocationInfo.ScriptLineNumber)
  exit 5
} finally {
  Clear-Content -LiteralPath $khoa
  'XONG (khoa da nha)' | Out-File -Append -Encoding utf8 $TT
}
