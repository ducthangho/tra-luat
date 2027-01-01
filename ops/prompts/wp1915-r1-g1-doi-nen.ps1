# wp1915 r1/g1 — dời nền theo ops/specs/wp1915.md r1 mục 2 (spec_sha256 c99ac5b5…7bc7f8).
# Tệp lệnh thủ tục do Dispatcher viết; không thuộc write set, không phải mã sản phẩm.
# Chạy bằng pwsh 7.2 trở lên ở gốc clone sạch: pwsh -NoProfile -ExecutionPolicy Bypass -File <tệp này> -Buoc <0..12>
# Mỗi lượt chạy đúng một bước; bước N chỉ chạy khi bước N-1 đã xong (ghi ở $env:WP1915_OUT\buoc.txt).
# Phép kiểm nào sai cũng ném "STOP buoc N: …" (mã thoát khác 0); không có đường nào cho qua khi sai.
param([Parameter(Mandatory = $true)][ValidateRange(0, 12)][int]$Buoc)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE = 'never'
function Dung([string]$m) { throw "STOP buoc ${Buoc}: $m" }
if ([version]"$($PSVersionTable.PSVersion.Major).$($PSVersionTable.PSVersion.Minor)" -lt [version]'7.2') { Dung 'can pwsh 7.2 tro len' }

# Tên biến PowerShell không phân biệt hoa thường: mọi tên dưới đây khác nhau cả khi bỏ hoa thường.
$SPEC_SHA = 'c99ac5b5fd7b3c1b9d4bcec2b3fd71d4ea5a31153c17969a132f2a9c3fbbc7f8'
$OID_H = '1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4'
$OID_B = '276ce99c2cb3778e6008c390f592aed75018a147'
$NHOM_A = @('ops/environment/README.md', 'references/golden/tool_inventory_inventory_decision.json',
            'scripts/tl_core/command_registry.py', 'scripts/tl_core/env_setup.py', 'scripts/tl_core/env_setup_test.py')
$NHOM_B = @('references/golden/parser_surface.json', 'scripts/tl.py', 'scripts/tl_core/cli.py')
$TEP_C = 'references/golden/workflow_audit.json'
$CHIN_TEP = @($NHOM_A + $NHOM_B + $TEP_C)
$MAU_OID = '^[0-9a-f]{40}$'
$NHANH_MOI = 'wp1915-r1-g1-agy'
$REF_H = 'refs/heads/wp1595-g18-H'

$GitExe = (Get-Command git -CommandType Application -ErrorAction Stop)[0].Source
$script:MaGit = 0
function G([string[]]$doiSo) {
    # Chạy git với đúng mảng đối số (truyền nguyên mảng để không mất '--'); trả các dòng stdout+stderr.
    $ra = @(& $GitExe @doiSo 2>&1 | ForEach-Object { "$_" })
    $script:MaGit = $LASTEXITCODE
    Write-Host "> git $($doiSo -join ' ')  [rc $script:MaGit]"
    $ra | ForEach-Object { Write-Host $_ }
    return , $ra
}
function MotOid([string[]]$dong) { $x = @($dong | Where-Object { $_ -match $MAU_OID }); if ($x.Count -ne 1) { Dung "can dung mot OID, co [$($dong -join ' | ')]" }; return $x[0] }
function CungTap($a, $b) { ((@($a) | Sort-Object) -join '|') -ceq ((@($b) | Sort-Object) -join '|') }
function DongDoi($diffRa) {
    $tru = @($diffRa | Where-Object { $_ -match '^-' -and $_ -notmatch '^--- ' })
    $cong = @($diffRa | Where-Object { $_ -match '^\+' -and $_ -notmatch '^\+\+\+ ' })
    return ($tru.Count -eq 1 -and $cong.Count -eq 1 -and $tru[0] -match '"files_scanned"' -and $cong[0] -match '"files_scanned"')
}

$THU_MUC_RA = $env:WP1915_OUT
if (-not $THU_MUC_RA -or -not (Test-Path -LiteralPath $THU_MUC_RA -PathType Container)) { Dung 'WP1915_OUT thieu hay khong phai thu muc' }
$THU_MUC_RA = [IO.Path]::GetFullPath((Resolve-Path -LiteralPath $THU_MUC_RA).Path)
$goc = @(& $GitExe rev-parse --show-toplevel 2>$null)
if ($LASTEXITCODE -ne 0 -or $goc.Count -lt 1) { Dung 'khong o trong clone git' }
$goc = [IO.Path]::GetFullPath($goc[0]).TrimEnd('\', '/')
if ([IO.Path]::GetFullPath((Get-Location).Path).TrimEnd('\', '/') -ne $goc) { Dung "thu muc hien tai khong phai goc clone ($goc)" }
$sep = [IO.Path]::DirectorySeparatorChar
if (($THU_MUC_RA.TrimEnd('\', '/') + $sep).StartsWith($goc + $sep, [StringComparison]::OrdinalIgnoreCase)) { Dung 'WP1915_OUT nam trong clone' }

$tepBuoc = Join-Path $THU_MUC_RA 'buoc.txt'
$daXong = if (Test-Path -LiteralPath $tepBuoc) { [int]((Get-Content -LiteralPath $tepBuoc -Raw).Trim()) } else { -1 }
if ($Buoc -ne $daXong + 1) { Dung "sai thu tu: buoc da xong gan nhat la $daXong" }
function Xong { Set-Content -LiteralPath $tepBuoc -Value "$Buoc" -Encoding ascii; Write-Host "XONG buoc $Buoc" }
function DocOid([string]$ten) { $v = (Get-Content -LiteralPath (Join-Path $THU_MUC_RA $ten) -Raw).Trim(); if ($v -notmatch $MAU_OID) { Dung "$ten hong" }; return $v }
if ($Buoc -ge 1) { $OID_B2 = DocOid 'B2.txt' }
if ($Buoc -ge 5) { $OID_T = DocOid 'T.txt' }

switch ($Buoc) {
0 {
    if (@(Get-ChildItem -LiteralPath $THU_MUC_RA -Force).Count -ne 0) { Dung 'WP1915_OUT phai rong luc bat dau' }
    $bamSpec = (Get-FileHash -Algorithm SHA256 -LiteralPath $env:WP1915_SPEC).Hash.ToLower()
    Write-Host "spec sha256 $bamSpec"; if ($bamSpec -ne $SPEC_SHA) { Dung 'bam dac ta lech' }
    $pcf = G @('config', '--get', 'remote.origin.partialclonefilter')
    $pro = G @('config', '--bool', '--get', 'remote.origin.promisor')
    $ext = G @('config', '--get', 'extensions.partialclone')
    if (($pcf -join '') -or ($pro -join '') -eq 'true' -or ($ext -join '')) { Dung 'clone partial hay promisor' }
    $hp = G @('config', '--get', 'core.hooksPath'); Write-Host "core.hooksPath [$($hp -join '')]"
    if ($hp -join '') { Dung 'core.hooksPath dang dat: hook co the chan commit buoc 11' }
    $thuHook = (G @('rev-parse', '--git-path', 'hooks'))[0]; if ($script:MaGit -ne 0) { Dung 'khong doc duoc thu muc hook' }
    $hookThat = @(Get-ChildItem -LiteralPath $thuHook -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike '*.sample' })
    if ($hookThat.Count -ne 0) { Dung "co hook that trong $($thuHook): $($hookThat.Name -join ' ')" }
    $ky = G @('config', '--bool', '--get', 'commit.gpgSign'); if (($ky -join '') -eq 'true') { Dung 'commit.gpgSign bat: commit buoc 11 co the treo hay bi tu choi' }
    foreach ($v in 'GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT') { & $GitExe var $v *> $null; if ($LASTEXITCODE -ne 0) { Dung "git chua co ten va email nguoi commit ($v); buoc 11 se bi tu choi" } }
    Write-Host 'ten va email nguoi commit: co (khong in ra)'
    $kx = G @('config', '--get', 'merge.conflictStyle'); Write-Host "merge.conflictStyle [$($kx -join '')]"
    if (($kx -join '') -and ($kx -join '') -ne 'merge') { Dung 'merge.conflictStyle khac merge: T se khac T cua Dispatcher' }
    $refH = G @('rev-parse', '--verify', '--quiet', "$REF_H^{commit}"); if ((MotOid $refH) -ne $OID_H) { Dung "$REF_H khong tro H" }
    $null = G @('rev-parse', '--verify', '--quiet', "refs/heads/$NHANH_MOI"); if ($script:MaGit -eq 0) { Dung "nhanh $NHANH_MOI da co" }
    $null = G @('fetch', 'origin', 'master'); if ($script:MaGit -ne 0) { Dung 'fetch loi' }
    $fh = MotOid (G @('rev-parse', 'FETCH_HEAD')); $om = MotOid (G @('rev-parse', 'refs/remotes/origin/master'))
    if ($fh -ne $om) { Dung "FETCH_HEAD $fh khac origin/master $om" }
    $loai = G @('cat-file', '-t', $OID_H); if ($script:MaGit -ne 0 -or ($loai -join '') -ne 'commit') { Dung 'H khong co trong clone' }
    $null = G @('checkout', '--detach', $fh); if ($script:MaGit -ne 0) { Dung 'checkout B'' loi' }
    if ((MotOid (G @('rev-parse', 'HEAD'))) -ne $fh) { Dung 'HEAD khac B''' }
    Set-Content -LiteralPath (Join-Path $THU_MUC_RA 'B2.txt') -Value $fh -Encoding ascii
    Write-Host "B' = $fh"; Xong
}
1 {
    $doi = G (@('diff', '--no-color', '--no-ext-diff', '--name-only', $OID_B, $OID_B2, '--') + $CHIN_TEP)
    if ($script:MaGit -ne 0) { Dung 'diff loi' }
    if (-not (CungTap $doi (@($NHOM_B + $TEP_C)))) { Dung 'nhom tren B'' that khac dac ta' }
    Xong
}
2 {
    $mt = G @('merge-tree', '--write-tree', '--name-only', '--no-messages', $OID_B2, $OID_H); $maMt = $script:MaGit
    $sau = @($mt | Select-Object -Skip 1)
    $dat = ($maMt -eq 1 -and $sau.Count -eq 1 -and $sau[0] -ceq $TEP_C) -or ($maMt -eq 0 -and $sau.Count -eq 0)
    if (-not $dat -or $mt.Count -lt 1 -or $mt[0] -notmatch $MAU_OID) { Dung "merge-tree rc $maMt" }
    Set-Content -LiteralPath (Join-Path $THU_MUC_RA 'T.txt') -Value $mt[0] -Encoding ascii
    Write-Host "T = $($mt[0])"; Xong
}
3 {
    $tt = G @('status', '--porcelain'); if ($script:MaGit -ne 0 -or $tt.Count -ne 0) { Dung 'worktree khong sach' }
    Xong
}
4 { $null = G (@('checkout', $OID_H, '--') + $NHOM_A); if ($script:MaGit -ne 0) { Dung 'checkout nhom a loi' }; Xong }
5 { $null = G (@('checkout', $OID_T, '--') + $NHOM_B); if ($script:MaGit -ne 0) { Dung 'checkout nhom b loi' }; Xong }
6 {
    $null = G @('checkout', $OID_H, '--', $TEP_C); if ($script:MaGit -ne 0) { Dung 'checkout workflow_audit loi' }
    $py = $null
    if (Get-Command python3 -CommandType Application -ErrorAction SilentlyContinue) { & cmd /c 'python3 --version >nul 2>nul'; if ($LASTEXITCODE -eq 0) { $py = 'python3' } }
    if (-not $py -and (Get-Command py -CommandType Application -ErrorAction SilentlyContinue)) { & cmd /c 'py -3 --version >nul 2>nul'; if ($LASTEXITCODE -eq 0) { $py = 'py -3' } }
    if (-not $py) { Dung 'khong co python3 hay py -3 chay duoc' }
    Write-Host "trinh thong dich: $py"
    cmd /c "$py --version & $py -c ""import sys;print(sys.executable)"""
    $tepRa = Join-Path $THU_MUC_RA 'golden-test.stdout.json'; $tepLoi = Join-Path $THU_MUC_RA 'golden-test.stderr.txt'
    cmd /c "$py scripts/tl.py golden-test --write --json > ""$tepRa"" 2> ""$tepLoi"""
    $maGt = $LASTEXITCODE; Write-Host "golden-test rc $maGt (ma thoat nay tu no khong phai dieu kien dung)"
    foreach ($p in $tepRa, $tepLoi) { Write-Host "$(Split-Path -Leaf $p) sha256 $((Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower())"; Get-Content -LiteralPath $p -Tail 40 | ForEach-Object { Write-Host $_ } }
    Xong
}
7 { $null = G @('checkout', '--', 'references/golden/doc_claims_check_fixture.json'); if ($script:MaGit -ne 0) { Dung 'khoi phuc doc_claims loi' }; Xong }
8 {
    $tt = G @('status', '--porcelain'); if ($script:MaGit -ne 0) { Dung 'status loi' }
    $la = @($tt | Where-Object { $_.Length -lt 4 -or $CHIN_TEP -cnotcontains $_.Substring(3) })
    if ($la.Count -ne 0) { Dung "co duong dan ngoai 9 tep: $($la -join ' | ')" }
    Xong
}
9 { $null = G (@('add', '--') + $CHIN_TEP); if ($script:MaGit -ne 0) { Dung 'add loi' }; Xong }
10 {
    $loi = @()
    foreach ($f in $NHOM_A) { $i = (G @('ls-files', '-s', '--', $f))[0].Split(' ')[0..1] -join ' '; $r = (G @('ls-tree', $OID_H, '--', $f))[0].Split(' ', 3); $r = "$($r[0]) $($r[2].Split("`t")[0])"; if ($i -ne $r) { $loi += "a $f index[$i] H[$r]" } }
    foreach ($f in $NHOM_B) { $i = (G @('ls-files', '-s', '--', $f))[0].Split(' ')[0..1] -join ' '; $r = (G @('ls-tree', $OID_T, '--', $f))[0].Split(' ', 3); $r = "$($r[0]) $($r[2].Split("`t")[0])"; if ($i -ne $r) { $loi += "b $f index[$i] T[$r]" } }
    $modeC = (G @('ls-files', '-s', '--', $TEP_C))[0].Split(' ')[0]; if ($modeC -ne '100644') { $loi += "c mode $modeC" }
    $dd = G @('diff', '--no-color', '--no-ext-diff', "$($OID_H):$TEP_C", ":$TEP_C"); if ($script:MaGit -ne 0) { $loi += 'diff workflow_audit loi' }
    if (-not (DongDoi $dd)) { $loi += 'workflow_audit khac H ngoai dong files_scanned' }
    $st = G @('diff', '--no-color', '--cached', '--name-only', $OID_B2); if (-not (CungTap $st $CHIN_TEP)) { $loi += 'index khac dung 9 tep so voi B''' }
    if ($loi.Count -ne 0) { Dung "tu so truoc commit: $($loi -join ' | ')" }
    Write-Host 'tu so dat'; Xong
}
11 {
    $null = G @('commit', '-m', "wp1915 r1/g1: rebase wp1595 g18 candidate 1ab3da2a onto master $($OID_B2.Substring(0,8))")
    if ($script:MaGit -ne 0) { Dung 'commit bi tu choi (xem dau ra hook o tren)' }
    $oidH2 = MotOid (G @('rev-parse', 'HEAD')); $cay = MotOid (G @('show', '-s', '--format=%T', 'HEAD'))
    $cha = (G @('rev-list', '--parents', '-n', '1', 'HEAD'))[0].Trim(); if ($cha -cne "$oidH2 $OID_B2") { Dung "cha sai: $cha" }
    $null = G @('diff', '--no-color', '--numstat', $OID_B2, 'HEAD'); $null = G (@('ls-tree', 'HEAD', '--') + $CHIN_TEP)
    $loi = @()
    if ((G @('status', '--porcelain')).Count -ne 0) { $loi += 'worktree khong sach sau commit' }
    if (-not (CungTap (G @('diff', '--no-color', '--name-only', $OID_B2, 'HEAD')) $CHIN_TEP)) { $loi += 'B''..HEAD khac dung 9 tep' }
    function MoBlob($rev, $f) { $d = (G @('ls-tree', $rev, '--', $f))[0].Split(' ', 3); return "$($d[0]) $($d[2].Split("`t")[0])" }
    foreach ($f in $NHOM_A) { if ((MoBlob 'HEAD' $f) -cne (MoBlob $OID_H $f)) { $loi += "a $f" } }
    foreach ($f in $NHOM_B) { if ((MoBlob 'HEAD' $f) -cne (MoBlob $OID_T $f)) { $loi += "b $f" } }
    if (-not ((MoBlob 'HEAD' $TEP_C) -cmatch '^100644 ')) { $loi += 'c mode' }
    if (-not (DongDoi (G @('diff', '--no-color', '--no-ext-diff', "$($OID_H):$TEP_C", "HEAD:$TEP_C")))) { $loi += 'c sau commit' }
    if ($loi.Count -ne 0) { Dung "kiem sau commit: $($loi -join ' | ')" }
    Set-Content -LiteralPath (Join-Path $THU_MUC_RA 'H2.txt') -Value $oidH2 -Encoding ascii
    Write-Host "H' = $oidH2"; Write-Host "tree(H') = $cay"; Xong
}
12 {
    $oidH2 = DocOid 'H2.txt'; if ((MotOid (G @('rev-parse', 'HEAD'))) -ne $oidH2) { Dung 'HEAD khac H''' }
    $null = G @('branch', $NHANH_MOI, $oidH2); if ($script:MaGit -ne 0) { Dung 'tao nhanh loi' }
    $bc = Join-Path $THU_MUC_RA 'wp1915-r1-g1-candidate.bundle'; $br = Join-Path $THU_MUC_RA 'wp1915-r1-g1-review.bundle'
    $null = G @('bundle', 'create', $bc, "$OID_B2..refs/heads/$NHANH_MOI"); if ($script:MaGit -ne 0) { Dung 'bundle candidate loi' }
    $null = G @('bundle', 'create', $br, "refs/heads/$NHANH_MOI", $REF_H, "^$OID_B2", "^$OID_B"); if ($script:MaGit -ne 0) { Dung 'bundle review loi' }
    function CanCo($v) { $v = @($v); $i = [Array]::FindIndex([string[]]$v, [Predicate[string]] { param($x) $x -match 'requires' }); if ($i -lt 0) { return @() }; return @($v[($i + 1)..($v.Count - 1)] | ForEach-Object { if ($_ -match '\b([0-9a-f]{40})\b') { $Matches[1] } }) }
    $vc = G @('bundle', 'verify', $bc); if ($script:MaGit -ne 0) { Dung 'verify candidate loi' }
    $vr = G @('bundle', 'verify', $br); if ($script:MaGit -ne 0) { Dung 'verify review loi' }
    if (-not (CungTap (CanCo $vc) @($OID_B2))) { Dung 'candidate khong can dung B''' }
    if (-not (CungTap (CanCo $vr) @($OID_B2, $OID_B))) { Dung 'review khong can dung B'' va B' }
    if (-not (CungTap (G @('bundle', 'list-heads', $bc)) @("$oidH2 refs/heads/$NHANH_MOI"))) { Dung 'dau candidate sai' }
    if (-not (CungTap (G @('bundle', 'list-heads', $br)) @("$oidH2 refs/heads/$NHANH_MOI", "$OID_H $REF_H"))) { Dung 'dau review sai' }
    foreach ($p in $bc, $br) { Write-Host "$(Split-Path -Leaf $p) sha256 $((Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower())" }
    Xong
}
}
