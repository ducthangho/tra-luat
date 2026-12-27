#requires -Version 7.0
# Bộ test cho ops/vm/cap-nhat-cong-cu.ps1 — nạp hàm qua -NapHam rồi đo HÀNH VI, không mạng, không cài gì.
# Python dùng cho ca đọc bản kê: $env:TL_TEST_PYTHON, mặc định `python` trên PATH. THIẾU python/PyYAML thì
# ca đó ĐỎ, không BỎ QUA — "ca có mặt" khác "ca có đo" (CLAUDE.md).
$ErrorActionPreference = 'Stop'
$Here = $PSScriptRoot
$Script = Join-Path $Here 'cap-nhat-cong-cu.ps1'
. $Script -NapHam

$Ca = [ordered]@{}
function Ca([string]$Ten, [scriptblock]$Than) {
    try { $r = & $Than; $Ca[$Ten] = ($r -eq $true) } catch { $Ca[$Ten] = $false; Write-Host "  [$Ten] ném: $($_.Exception.Message)" }
    if (-not $Ca[$Ten]) { Write-Host "  DO  $Ten" }
}
function Nem([scriptblock]$B) { try { & $B; return $false } catch { return $true } }

# ── phiên bản ──
Ca 'phien_ban_git_windows' { (ConvertTo-PhienBan 'v2.56.0.windows.4') -eq [version]'2.56.0.4' -and (ConvertTo-PhienBan '2.47.1.windows.2') -eq [version]'2.47.1.2' }
Ca 'phien_ban_khong_doc_duoc_la_null' { $null -eq (ConvertTo-PhienBan 'abc') -and $null -eq (ConvertTo-PhienBan '') -and $null -eq (ConvertTo-PhienBan $null) }
Ca 'phien_ban_hau_to_la_null' { $null -eq (ConvertTo-PhienBan '2.0.0-rc.7') -and $null -eq (ConvertTo-PhienBan 'v1.7.7+build.1') -and $null -eq (Compare-PhienBan '2.0.0-rc.7' '2.0.0') }
Ca 'cung_dinh_danh_la_cung_chuoi' {
    (Test-CungDinhDanh 'v2.0.0.windows.4' '2.0.0.windows.4') -and -not (Test-CungDinhDanh '2.0.0.4' 'v2.0.0.windows.4') -and
    -not (Test-CungDinhDanh '02.0.0' '2.0.0') -and -not (Test-CungDinhDanh '1.0.0-rc.a' '1.0.0-rc.A') -and -not (Test-CungDinhDanh '' '') -and -not (Test-CungDinhDanh $null '1.0.0')
}
Ca 'so_sanh_so_hoc_khong_chuoi' { (Compare-PhienBan '7.6.10' '7.6.9') -eq 1 -and (Compare-PhienBan '1.7.7' '1.7.7') -eq 0 -and (Compare-PhienBan '2.47.1.windows.2' 'v2.56.0.windows.4') -eq -1 }
Ca 'so_sanh_khong_biet_la_null' { $null -eq (Compare-PhienBan '' '1.2.3') -and $null -eq (Compare-PhienBan '1.2.3' 'x') }

# ── chọn asset: đúng MỘT ──
$rel = [pscustomobject]@{ tag_name = 'v1.0.0'; assets = @(
    [pscustomobject]@{ name = 'tool-1.0.0-x86_64-pc-windows-msvc.zip'; digest = 'sha256:' + ('a' * 64) },
    [pscustomobject]@{ name = 'tool-1.0.0-x86_64-pc-windows-msvc.zip.sha256'; digest = $null },
    [pscustomobject]@{ name = 'tool-1.0.0-aarch64-pc-windows-msvc.zip'; digest = $null }) }
Ca 'chon_dung_mot_asset' { (Select-TaiSan $rel 'x86_64-pc-windows-msvc\.zip$').name -eq 'tool-1.0.0-x86_64-pc-windows-msvc.zip' }
Ca 'khong_khop_thi_nem' { Nem { Select-TaiSan $rel 'linux' } }
Ca 'khop_nhieu_thi_nem' { Nem { Select-TaiSan $rel 'windows-msvc\.zip$' } }

# ── băm ──
$h1 = 'ab' * 32; $h2 = 'cd' * 32
$tepBam = "$h1  tool.zip`n$h2 *dist/tool.zip.sha256`r`n"
Ca 'tim_bam_dung_ten' { (Find-BamTrongTep $tepBam 'tool.zip') -eq $h1 }
Ca 'tim_bam_co_tien_to_duong_dan' { (Find-BamTrongTep $tepBam 'tool.zip.sha256') -eq $h2 }
Ca 'tim_bam_ten_vang_la_null' { $null -eq (Find-BamTrongTep $tepBam 'khac.zip') -and $null -eq (Find-BamTrongTep '' 'tool.zip') }
Ca 'van_ban_tu_mang_byte' { (ConvertTo-VanBan ([Text.Encoding]::UTF8.GetBytes("$h1  tool.zip"))) -eq "$h1  tool.zip" -and (Find-BamTrongTep (ConvertTo-VanBan ([Text.Encoding]::UTF8.GetBytes($tepBam))) 'tool.zip') -eq $h1 }
Ca 'van_ban_tu_chuoi_giu_nguyen' { (ConvertTo-VanBan 'abc') -eq 'abc' -and (ConvertTo-VanBan $null) -eq '' }
Ca 'bam_tu_digest_khong_can_mang' { (Get-BamTaiSan $rel $rel.assets[0]) -eq ('a' * 64) }
Ca 'khong_co_nguon_bam_la_null' {
    $r2 = [pscustomobject]@{ tag_name = 'v1'; assets = @([pscustomobject]@{ name = 'x.zip'; digest = $null }) }
    $null -eq (Get-BamTaiSan $r2 $r2.assets[0])
}

$tam = Join-Path ([IO.Path]::GetTempPath()) ("cncc-test-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $tam | Out-Null
try {
    $tep = Join-Path $tam 'f.bin'
    Set-Content -LiteralPath $tep -Value 'noi dung' -NoNewline
    $dung = (Get-FileHash -LiteralPath $tep -Algorithm SHA256).Hash.ToLowerInvariant()
    Ca 'bam_khop_giu_tep' { Assert-Bam $tep $dung; Test-Path -LiteralPath $tep }
    Ca 'bam_khop_khong_phan_biet_hoa' { Assert-Bam $tep $dung.ToUpperInvariant(); Test-Path -LiteralPath $tep }
    Ca 'thieu_bam_thi_tu_choi_va_giu_tep' { (Nem { Assert-Bam $tep '' }) -and (Nem { Assert-Bam $tep $null }) -and (Test-Path -LiteralPath $tep) }
    Ca 'bam_lech_thi_xoa_tep' { (Nem { Assert-Bam $tep ('0' * 64) }) -and -not (Test-Path -LiteralPath $tep) }
} finally { Remove-Item -LiteralPath $tam -Recurse -Force -ErrorAction SilentlyContinue }

# ── Node: chỉ nâng trong cùng major ──
$idx = @([pscustomobject]@{ version = 'v26.13.0'; lts = 'Krypton' }, [pscustomobject]@{ version = 'v25.9.0'; lts = $false },
         [pscustomobject]@{ version = 'v24.23.0'; lts = 'Jod' }, [pscustomobject]@{ version = 'v24.22.1'; lts = 'Jod' },
         [pscustomobject]@{ version = 'v22.30.0'; lts = 'Iron' })
Ca 'node_cung_major' { $r = Select-NodeLts $idx '24.22.1'; $r.cung_major -eq '24.23.0' -and $r.moi_nhat -eq '26.13.0' }
Ca 'node_bo_qua_ban_khong_lts' { (Select-NodeLts $idx '25.1.0').cung_major -eq $null }
Ca 'node_chua_cai_lay_moi_nhat' { (Select-NodeLts $idx '').cung_major -eq '26.13.0' }
Ca 'node_major_cu_van_co_lts' { (Select-NodeLts $idx '22.1.0').cung_major -eq '22.30.0' }

# ── PATH ──
Ca 'path_them_vao_dau' { (Add-DuongDanVaoChuoi 'C:\a;C:\b' 'C:\Tools\bin') -eq 'C:\Tools\bin;C:\a;C:\b' }
Ca 'path_khong_nhan_doi' { (Add-DuongDanVaoChuoi 'C:\a;c:\tools\BIN\;C:\b' 'C:\Tools\bin') -eq 'C:\a;c:\tools\BIN\;C:\b' }
Ca 'path_rong' { (Add-DuongDanVaoChuoi '' 'C:\x') -eq 'C:\x' -and (Add-DuongDanVaoChuoi $null 'C:\x') -eq 'C:\x' }

# ── SDDL ──
$ace = '(A;;GRGX;;;S-1-5-21-1-2-3-1001)'
Ca 'sddl_noi_cuoi_khi_khong_co_sacl' { (Add-AceVaoSddl 'O:BAD:(A;;FA;;;SY)' $ace) -eq "O:BAD:(A;;FA;;;SY)$ace" }
Ca 'sddl_chen_truoc_sacl' { (Add-AceVaoSddl 'D:(A;;FA;;;SY)S:(AU;FA;FA;;;WD)' $ace) -eq "D:(A;;FA;;;SY)${ace}S:(AU;FA;FA;;;WD)" }
Ca 'sddl_khong_nhan_doi' { (Add-AceVaoSddl "D:(A;;FA;;;SY)$ace" $ace) -eq "D:(A;;FA;;;SY)$ace" }
Ca 'sddl_khong_dacl_thi_nem' { Nem { Add-AceVaoSddl 'O:BA' $ace } }

# ── bản kê: đọc ghim từ CHÍNH ops/cong_cu.yaml, đối chiếu bằng regex độc lập ──
Ca 'doc_ghim_tu_ban_ke_that' {
    $py = if ($env:TL_TEST_PYTHON) { $env:TL_TEST_PYTHON } else { 'python' }
    $yaml = Join-Path $Here '..\cong_cu.yaml'
    $g = Read-BanGhim $yaml $py
    $nd = Get-Content -LiteralPath $yaml -Raw
    $al = [regex]::Match($nd, '(?ms)^  actionlint:.*?ban_ghim:\s*"([^"]+)"').Groups[1].Value
    $g.actionlint -eq $al -and $g.PyYAML -match '^\d+\.\d+\.\d+$' -and $g.jsonschema -match '^\d+\.\d+\.\d+$' -and
        $nd.Contains("PyYAML==$($g.PyYAML)") -and $nd.Contains("jsonschema==$($g.jsonschema)")
}
Ca 'ban_ke_thieu_ghim_thi_nem' {
    $py = if ($env:TL_TEST_PYTHON) { $env:TL_TEST_PYTHON } else { 'python' }
    $t = Join-Path ([IO.Path]::GetTempPath()) ("cncc-" + [guid]::NewGuid().ToString('N') + '.yaml')
    Set-Content -LiteralPath $t -Value "cong_cu:`n  PyYAML: {cai: {lenh: 'pip install PyYAML==6.0.3'}}`n"
    try { Nem { Read-BanGhim $t $py } } finally { Remove-Item -LiteralPath $t -Force }
}

# ── bootstrap PyYAML có ghim (wp1923): đọc bản kê KHÔNG cần PyYAML; mọi ca chạy trên cả hai nền ──
function Invoke-VoiTepTam($NoiDung, [scriptblock]$Than) {
    $t = Join-Path ([IO.Path]::GetTempPath()) ("cncc-bs-" + [guid]::NewGuid().ToString('N') + '.yaml')
    [IO.File]::WriteAllBytes($t, [byte[]]@(if ($NoiDung -is [string]) { [Text.UTF8Encoding]::new($false).GetBytes($NoiDung) } else { $NoiDung }))
    try { & $Than $t } finally { Remove-Item -LiteralPath $t -Force }
}
Ca 'bootstrap_pyyaml_khop_ban_ke_that' {
    $py = if ($env:TL_TEST_PYTHON) { $env:TL_TEST_PYTHON } else { 'python' }
    $yaml = Join-Path $Here '..\cong_cu.yaml'; $v = Read-GhimPyYamlBootstrap $yaml
    $v -is [string] -and $v -ceq (Read-BanGhim $yaml $py).PyYAML -and $v -match '^\d+\.\d+\.\d+$'
}
Ca 'bootstrap_pyyaml_ho_tro_nhieu_dong_mot_dong_va_chu_thich_cuoi_dong' {
    $sai = @(@("cong_cu:`n  PyYAML:`n    bat_buoc: true`n`n    cai:`n      lenh: pip install PyYAML==6.0.5`n  khac:`n    lenh: pip install PyYAML==6.0.9`n",
        "cong_cu:`r`n    PyYAML: {cai: {lenh: 'pip install PyYAML==6.0.5'}}`r`n",
        "cong_cu:`n  PyYAML:`n    lenh: 'pip install PyYAML==6.0.5' # PyYAML==6.0.9`n",
        "cong_cu:`n  PyYAML:`n    a: `"it's \`" # x`" # PyYAML==6.0.9`n    b: 'it''s # `"' # PyYAML==6.0.9`n    c: don't # PyYAML==6.0.9`n    lenh: `"\`" # PyYAML==6.0.5`"`n",
        "cong_cu:`n  PyYAML:`n    lenh: 'x'' # PyYAML==6.0.5'`n",
        "$([char]0xFEFF)cong_cu:`n  PyYAML: {lenh: 'pyyaml==6.0.5'}`n") | Where-Object { (Invoke-VoiTepTam $_ { param($t) Read-GhimPyYamlBootstrap $t }) -cne '6.0.5' })
    $sai.Count -eq 0
}
Ca 'bootstrap_pyyaml_fail_closed_du_ca_bien' {
    # Mỗi ca đòi ĐÚNG lý do ném; `Nem` trần sẽ nhận cả lỗi vô can làm bằng chứng.
    $do = { param($t) try { "KHONG-NEM:$(Read-GhimPyYamlBootstrap $t)" } catch { $e = $_.Exception.GetBaseException(); "$($e.GetType().Name) $($e.Message)" } }
    $dau = "cong_cu:`n  PyYAML:`n"
    $bang = @(
        @('b', "cong_cu:`n  khac: {lenh: 'PyYAML==6.0.3'}`n", 'có 0 mục PyYAML'), @('c', "$dau    # PyYAML==6.0.3`n    x: 1`n", 'có 0 phiên bản'),
        @('d', "$dau    lenh: pip install PyYAML`n", 'có 0 phiên bản'), @('e', "$dau    a: PyYAML==6.0.3`n    b: PyYAML==6.0.5`n", 'có 2 phiên bản'),
        @('f rong', [byte[]]@(), '0 byte'), @('f bom', [byte[]](0xEF, 0xBB, 0xBF), 'trống'),
        @('f bom hong', [byte[]](0xEF, 0xBB, 0xBF, 0xFF, 0x41), '^DecoderFallbackException'), @('f utf16', [byte[]](0xFF, 0xFE, 0x41), '^DecoderFallbackException'),
        @('g goc', "khac:`n  PyYAML: {lenh: 'PyYAML==6.0.3'}`n", 'có 0 khối gốc'), @('g tab', "cong_cu:`n`tPyYAML: {lenh: 'PyYAML==6.0.3'}`n", 'tab'),
        @('g chi chu thich', "# cong_cu:`n", 'có 0 khối gốc'), @('h', "$dau    x: 1`n  khac:`n    lenh: PyYAML==6.0.3`n", 'có 0 phiên bản'),
        @('i goc', "$dau    lenh: PyYAML==6.0.3`n$dau    lenh: PyYAML==6.0.3`n", 'có 2 khối gốc'),
        @('i con', "$dau    lenh: PyYAML==6.0.3`n  PyYAML:`n    lenh: PyYAML==6.0.3`n", 'có 2 mục PyYAML'),
        @('j', "$dau    bat_buoc: true # PyYAML==6.0.3`n", 'có 0 phiên bản'), @('k ten', "$dau    lenh: MyPyYAML==6.0.3`n", 'có 0 phiên bản'),
        @('k sao', "$dau    lenh: PyYAML==6.0.*`n", 'không hợp lệ'), @('k bad', "$dau    lenh: PyYAML==6.0.3_bad`n", 'không hợp lệ'))
    $sai = @($bang | Where-Object { $r = Invoke-VoiTepTam $_[1] $do; if ($r -notmatch $_[2]) { Write-Host "  ($($_[0])) $r"; $true } })
    $sai.Count -eq 0 -and (& $do (Join-Path $Here "khong-co-$([guid]::NewGuid()).yaml")) -match 'không có tệp' -and (& $do $Here) -match 'không có tệp'
}
Ca 'tinh_khong_con_pip_install_pyyaml_khong_ghim_exact' {
    # `$($ghim.PyYAML)` là GIÁ TRỊ ghim, không phải tên gói trần, nên thay nó trước khi khớp.
    $mau = 'pip\s+install\b[^\n]*\bPyYAML(?!==)'
    $dong = @(Get-Content -LiteralPath $Script | Where-Object { $_ -notmatch '^\s*#' } | ForEach-Object { $_.Replace('$($ghim.PyYAML)', '<ghim>') })
    @($dong -match $mau).Count -eq 0 -and @($dong -match 'pip\s+install\b.*\bPyYAML==').Count -eq 2 -and '-m pip install --quiet PyYAML 2>&1' -match $mau
}
function Invoke-BootstrapGia([string]$Yaml, [int]$Rc) {
    # Python giả ghi đối số rồi thoát $Rc: .cmd trên Windows, sh nơi khác (mẫu `phien_ban_lenh_rc_khac_0_la_null`).
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-bg-" + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $g | Out-Null
    try {
        $log = Join-Path $g 'log.txt'; $f = Join-Path $g $(if ($IsWindows) { 'py.cmd' } else { 'py' })
        if ($IsWindows) { [IO.File]::WriteAllText($f, "@>>`"$log`" echo %*`r`n@exit /b $Rc`r`n") }
        else { [IO.File]::WriteAllText($f, "#!/bin/sh`necho `"`$@`" >>'$log'`nexit $Rc`n"); & chmod +x $f }
        $ra = $null; $loi = $null
        try { $ra = Invoke-VoiTepTam $Yaml { param($t) Invoke-BootstrapPyYaml $f $t } } catch { $loi = $_.Exception.Message }
        [pscustomobject]@{ ra = $ra; loi = $loi; log = @(if (Test-Path -LiteralPath $log) { (Get-Content -LiteralPath $log).Trim() }) }
    } finally { Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
$yamlGhim = "cong_cu:`n  PyYAML: {cai: {lenh: 'pip install PyYAML==6.0.3'}}`n"
Ca 'bootstrap_pyyaml_hanh_vi_goi_pip_dung_ghim' {
    $k = Invoke-BootstrapGia $yamlGhim 0
    -not $k.loi -and $k.ra -ceq '6.0.3' -and $k.log.Count -eq 1 -and $k.log[0] -ceq '-m pip install --quiet --disable-pip-version-check PyYAML==6.0.3'
}
Ca 'bootstrap_pyyaml_hanh_vi_thieu_ghim_chan_truoc_pip' { $k = Invoke-BootstrapGia 'gia' 0; $k.loi -match 'cong_cu' -and $k.log.Count -eq 0 }
Ca 'bootstrap_pyyaml_hanh_vi_pip_rc5_nem_kem_rc' {
    $k = Invoke-BootstrapGia $yamlGhim 5; $k.loi -match 'rc=5' -and $k.loi.Contains('PyYAML==6.0.3') -and $k.log.Count -eq 1
}

# ── tĩnh: mọi lệnh *-ScheduledTask* làm thay đổi phải có -ErrorAction Stop (hàm CDXML không thừa hưởng preference) ──
Ca 'scheduledtask_co_erroraction_stop' {
    $dong = @(Get-Content -LiteralPath $Script | Where-Object { $_ -match '^\s*Register-ScheduledTask\b' })
    $dong.Count -ge 2 -and -not ($dong | Where-Object { $_ -notmatch '-ErrorAction Stop' })
}
Ca 'dang_ky_loi_co_ma_thoat_rieng' { (Get-Content -LiteralPath $Script -Raw) -match 'catch \{ Write-Loi "-DangKyLich hỏng: [^"]*"; exit 6 \}' }

# ── cross-review PR #1065 lượt 1: mỗi finding một ca đo HÀNH VI ──
Ca 'co_tep_khong_doc_phien_ban_thi_khong_cai' {
    (Test-CoTheCai $true '') -eq $false -and (Test-CoTheCai $true $null) -eq $false -and
    (Test-CoTheCai $false '') -eq $true -and (Test-CoTheCai $true '24.1.0') -eq $true -and
    (Test-CoTheCai $true '24.1.0-rc.7') -eq $false -and (Test-CoTheCai $true '24.1.0+build.1') -eq $false
}
Ca 'acl_chi_admin_ghi' {
    $ok = @([pscustomobject]@{ IdentityReference = 'NT AUTHORITY\SYSTEM'; FileSystemRights = 'FullControl'; AccessControlType = 'Allow' },
            [pscustomobject]@{ IdentityReference = 'BUILTIN\Administrators'; FileSystemRights = 'FullControl'; AccessControlType = 'Allow' },
            [pscustomobject]@{ IdentityReference = 'BUILTIN\Users'; FileSystemRights = 'ReadAndExecute, Synchronize'; AccessControlType = 'Allow' })
    $xau = $ok + @([pscustomobject]@{ IdentityReference = 'TRA-LUAT-WIN\tlcommander'; FileSystemRights = 'Modify, Synchronize'; AccessControlType = 'Allow' })
    @(Test-AclChiAdminGhi 'BUILTIN\Administrators' $ok).Count -eq 0 -and
    @(Test-AclChiAdminGhi 'BUILTIN\Administrators' $xau).Count -eq 1 -and
    @(Test-AclChiAdminGhi 'TRA-LUAT-WIN\tlcommander' $ok).Count -eq 1 -and
    @(Test-AclChiAdminGhi 'BUILTIN\Administrators' @([pscustomobject]@{ IdentityReference = 'BUILTIN\Users'; FileSystemRights = 'CreateFiles, Synchronize'; AccessControlType = 'Allow' })).Count -eq 1
}
Ca 'doi_so_tac_vu_mang_du_cau_hinh' {
    $MayDich = 'MAY-KHAC'; $ThuMucCongCu = 'D:\cong-cu'; $TacVuCommander = 'CMD-KHAC'
    $a = New-DoiSoTacVu 'C:\x\cap-nhat-cong-cu.ps1' 'HeThong'
    $a.Contains('-PhamVi "HeThong"') -and $a.Contains('-MayDich "MAY-KHAC"') -and $a.Contains('-ThuMucCongCu "D:\cong-cu"') -and
    $a.Contains('-TacVuCommander "CMD-KHAC"') -and $a.Contains('-NlmVenv "') -and $a.Contains('-VenvKho "') -and
    $a.Contains('-HomeCommander "') -and $a.Contains('-TaiKhoanNguoiDung "') -and (Nem { $MayDich = 'a"b'; New-DoiSoTacVu 'C:\x.ps1' 'HeThong' })
}
Ca 'reparse_trong_cay_bi_phat_hien' {
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-rp-" + [guid]::NewGuid().ToString('N')); $ngoai = "$g-ngoai"
    # KHÔNG đặt tên `con`: CON là tên thiết bị DOS bị cấm trên Windows (đo trên VM 31-10-2026: '\\.\con').
    New-Item -ItemType Directory -Path "$g\thu-muc", $ngoai | Out-Null
    try {
        $sach = @(Find-Reparse $g).Count -eq 0
        $kieu = if ($IsWindows) { 'Junction' } else { 'SymbolicLink' }
        New-Item -ItemType $kieu -Path "$g\thu-muc\lienket" -Target $ngoai | Out-Null
        New-Item -ItemType $kieu -Path "$g-goc-la-lienket" -Target $ngoai | Out-Null
        $sach -and @(Find-Reparse $g).Count -eq 1 -and @(Find-Reparse "$g-goc-la-lienket").Count -eq 1 -and @(Find-Reparse "$g-khong-co").Count -eq 0
    } finally {
        foreach ($x in "$g\thu-muc\lienket", "$g-goc-la-lienket") { if (Test-Path -LiteralPath $x) { (Get-Item -LiteralPath $x -Force).Delete() } }
        Remove-Item -LiteralPath $g, $ngoai -Recurse -Force -ErrorAction SilentlyContinue
    }
}
Ca 'assert_khong_reparse_nem_khi_co_lien_ket' {
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-ak-" + [guid]::NewGuid().ToString('N')); $ngoai = "$g-ngoai"
    New-Item -ItemType Directory -Path $g, $ngoai | Out-Null
    try {
        $sach = -not (Nem { Assert-KhongReparse $g })
        New-Item -ItemType $(if ($IsWindows) { 'Junction' } else { 'SymbolicLink' }) -Path "$g\lk" -Target $ngoai | Out-Null
        $sach -and (Nem { Assert-KhongReparse $g })
    } finally {
        if (Test-Path -LiteralPath "$g\lk") { (Get-Item -LiteralPath "$g\lk" -Force).Delete() }
        Remove-Item -LiteralPath $g, $ngoai -Recurse -Force -ErrorAction SilentlyContinue
    }
}
# ── cross-review lượt 2 ──
function Get-HamAst([string]$Ten) {
    $ast = [Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $ast.FindAll({ param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq $Ten }, $true)[0]
}
function Get-LenhTrongHam([string]$Ten) {
    @((Get-HamAst $Ten).FindAll({ param($n) $n -is [Management.Automation.Language.CommandAst] }, $true))
}
# Các ca HÀNH VI của Register-LichCapNhat nằm ở cuối tệp (chạy thật với đồ giả) — lượt 3 P2: ca AST để sáu đột biến sống.
Ca 'dang_ky_chan_reparse_thu_muc_cai_dat' {
    @(Get-LenhTrongHam 'Register-LichCapNhat' | Where-Object { $_.Extent.Text -eq 'Assert-KhongReparse $Script:ThuMucCaiDat' }).Count -eq 1
}
Ca 'icacls_rc_khac_0_thi_nem' {
    # Cửa icacls duy nhất của bước đăng ký phải ném khi rc≠0. Windows: icacls THẬT trên đường dẫn không có. Nơi khác: icacls
    # giả ở $env:SystemRoot\System32 trả rc 5 — đúng đường dẫn tuyệt đối mà hàm gọi.
    if ($IsWindows) { return (Nem { Invoke-Icacls @((Join-Path $env:TEMP "khong-co-$([guid]::NewGuid())"), '/setowner', '*S-1-5-32-544', '/L', '/Q') }) }
    $cu = $env:SystemRoot; $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-ic-" + [guid]::NewGuid().ToString('N'))
    try {
        New-Item -ItemType Directory -Path "$g/System32" | Out-Null
        [IO.File]::WriteAllText("$g/System32/icacls.exe", "#!/bin/sh`necho gia-hong`nexit 5`n"); & chmod +x "$g/System32/icacls.exe"
        $env:SystemRoot = $g
        $m = $null; try { Invoke-Icacls @('x', '/Q') } catch { $m = $_.Exception.Message }
        $m -match 'rc=5' -and $m -match 'gia-hong'
    } finally { $env:SystemRoot = $cu; Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
Ca 'phien_ban_lenh_rc_khac_0_la_null' {
    # Chạy được trên CẢ HAI nền: .cmd trên Windows, sh ngoài Windows. In chuỗi giống phiên bản rồi thoát 1 ⇒ null; thoát 0 ⇒ nhận.
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-pb-" + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $g | Out-Null
    try {
        $tao = { param($ten, $rc)
            if ($IsWindows) { $f = Join-Path $g "$ten.cmd"; [IO.File]::WriteAllText($f, "@echo Node.js v24.2.0`r`n@exit /b $rc`r`n") }
            else { $f = Join-Path $g $ten; [IO.File]::WriteAllText($f, "#!/bin/sh`necho Node.js v24.2.0 >&2`nexit $rc`n"); & chmod +x $f }
            $f }
        $hong = & $tao 'hong' 1; $tot = & $tao 'tot' 0
        $null -eq (Get-PhienBanLenh $hong @('--version') 'v(\d+\.\d+\.\d+)') -and (Get-PhienBanLenh $tot @('--version') 'v(\d+\.\d+\.\d+)') -eq '24.2.0'
    } finally { Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
Ca 'reparse_o_to_tien_bi_phat_hien' {
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-tt-" + [guid]::NewGuid().ToString('N')); $that = "$g-that"
    New-Item -ItemType Directory -Path $g, "$that\npm" | Out-Null
    try {
        New-Item -ItemType $(if ($IsWindows) { 'Junction' } else { 'SymbolicLink' }) -Path "$g\Tools" -Target $that | Out-Null
        # Bản thân npm là thư mục thật, chỉ CHA là liên kết.
        @(Find-Reparse (Join-Path $g 'Tools/npm')).Count -eq 1 -and (Nem { Assert-KhongReparse (Join-Path $g 'Tools/npm') })
    } finally {
        if (Test-Path -LiteralPath "$g\Tools") { (Get-Item -LiteralPath "$g\Tools" -Force).Delete() }
        Remove-Item -LiteralPath $g, $that -Recurse -Force -ErrorAction SilentlyContinue
    }
}
Ca 'acl_mat_na_so_va_khong_nhan_dien' {
    $r = { param($q) @([pscustomobject]@{ IdentityReference = 'VM\u'; FileSystemRights = $q; AccessControlType = 'Allow' }) }
    @(Test-AclChiAdminGhi 'BUILTIN\Administrators' (& $r ([Enum]::ToObject([Security.AccessControl.FileSystemRights], 0x40000002)))).Count -eq 1 -and
        @(Test-AclChiAdminGhi 'BUILTIN\Administrators' (& $r 268435456)).Count -eq 1 -and
        @(Test-AclChiAdminGhi 'BUILTIN\Administrators' (& $r 'khong-phai-quyen')).Count -eq 1 -and
        @(Test-AclChiAdminGhi 'BUILTIN\Administrators' (& $r 'ReadAndExecute, Synchronize')).Count -eq 0 -and
        @(Test-AclChiAdminGhi 'BUILTIN\Administrators' (& $r 1179817)).Count -eq 0
}
Ca 'doi_so_tac_vu_di_mot_vong_qua_tien_trinh_that' {
    # Gửi chuỗi đối số qua một tiến trình pwsh THẬT, đọc lại PSBoundParameters — đo đúng thứ Task Scheduler sẽ đưa.
    $tam = Join-Path ([IO.Path]::GetTempPath()) ("cncc-dv-" + [guid]::NewGuid().ToString('N') + '.ps1')
    Set-Content -LiteralPath $tam -Value 'param([string]$PhamVi,[string]$MayDich,[string]$ThuMucCongCu,[string]$NlmVenv,[string]$VenvKho,[string]$HomeCommander,[string]$TaiKhoanNguoiDung,[string]$TacVuCommander) $PSBoundParameters | ConvertTo-Json -Compress'
    try {
        $MayDich = 'MAY X'; $ThuMucCongCu = 'D:\cong cu\'; $NlmVenv = 'C:\a b\\'; $VenvKho = 'C:\v$x`y'
        $ds = (New-DoiSoTacVu 'X' 'HeThong') -replace '^-NoProfile -NonInteractive -File "X"', ''
        $psi = [Diagnostics.ProcessStartInfo]::new((Get-Process -Id $PID).Path, "-NoProfile -File `"$tam`" $ds")
        $psi.RedirectStandardOutput = $true; $psi.UseShellExecute = $false
        $pr = [Diagnostics.Process]::Start($psi); $o = $pr.StandardOutput.ReadToEnd(); $pr.WaitForExit()
        $j = $o | ConvertFrom-Json
        $j.PhamVi -eq 'HeThong' -and $j.MayDich -eq 'MAY X' -and $j.ThuMucCongCu -eq 'D:\cong cu\' -and $j.NlmVenv -eq 'C:\a b\\' -and
            $j.VenvKho -eq 'C:\v$x`y' -and $j.TacVuCommander -eq $TacVuCommander
    } finally { Remove-Item -LiteralPath $tam -Force -ErrorAction SilentlyContinue }
}
Ca 'dang_ky_kem_chikiem_hoac_nhatky_thoat_2' {
    & (Get-Process -Id $PID).Path -NoProfile -File $Script -DangKyLich -ChiKiem *> $null; $a = $LASTEXITCODE
    & (Get-Process -Id $PID).Path -NoProfile -File $Script -DangKyLich -NhatKy 'x.json' *> $null; $b = $LASTEXITCODE
    $a -eq 2 -and $b -eq 2
}
Ca 'thu_muc_tai_bo_thua_ke' {
    $ast = [Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $f = $ast.FindAll({ param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'New-ThuMucTai' }, $true)[0]
    $goi = $f.FindAll({ param($n) $n -is [Management.Automation.Language.CommandAst] -and $n.Extent.Text -match 'icacls\.exe' }, $true)[0]
    [bool](@($goi.CommandElements | ForEach-Object { $_.Extent.Text }) -contains '/inheritance:r')
}
Ca 'ma_thoat_2_pham_vi_sai' {
    & (Get-Process -Id $PID).Path -NoProfile -File $Script -PhamVi Sai *> $null
    $LASTEXITCODE -eq 2
}

# ── mã thoát của chính script (tiến trình con) ──
$pwsh = (Get-Process -Id $PID).Path
# Không có ProgramFiles (như Linux): nạp hàm vẫn được, và chạy thường vẫn tới được chốt (mã 4 ngoài Windows, mã 5 sai máy
# trên Windows) thay vì chết ở dòng khởi tạo — Codex review P2 trên PR #1065.
$boPF = "Remove-Item Env:ProgramFiles -ErrorAction SilentlyContinue; "
Ca 'napham_khong_can_programfiles' {
    & $pwsh -NoProfile -Command ($boPF + ". '$Script' -NapHam; if (Get-Command Select-TaiSan -ErrorAction SilentlyContinue) { exit 0 } else { exit 9 }") *> $null
    $LASTEXITCODE -eq 0
}
Ca 'khong_programfiles_van_toi_chot' {
    & $pwsh -NoProfile -Command ($boPF + "& '$Script' -ChiKiem -MayDich 'KHONG-PHAI-MAY-NAY'; exit `$LASTEXITCODE") *> $null
    $LASTEXITCODE -eq $(if ($IsWindows) { 5 } else { 4 })
}
if (-not $IsWindows) {
    Ca 'khong_phai_windows_thoat_4' { & $pwsh -NoProfile -File $Script -ChiKiem *> $null; $LASTEXITCODE -eq 4 }
} else {
    Ca 'sai_may_thoat_5_truoc_moi_thay_doi' {
        $gia = 'KHONG-PHAI-' + $env:COMPUTERNAME
        $o = & $pwsh -NoProfile -File $Script -DangKyLich -MayDich $gia 2>&1 | Out-String
        $LASTEXITCODE -eq 5 -and $o.Contains($gia)
    }
    $laAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $laAdmin) {
        Ca 'he_thong_khong_admin_thoat_3' { & $pwsh -NoProfile -File $Script -PhamVi HeThong -ChiKiem -MayDich $env:COMPUTERNAME *> $null; $LASTEXITCODE -eq 3 }
        Ca 'dang_ky_lich_khong_admin_thoat_3' { & $pwsh -NoProfile -File $Script -DangKyLich -MayDich $env:COMPUTERNAME *> $null; $LASTEXITCODE -eq 3 }
    } else {
        Ca 'admin_ca_ma_thoat_3_khong_do_duoc' { Write-Host '  chạy bằng admin: ca mã thoát 3 không đo được ở đây — chạy lại bằng tài khoản thường'; $false }
    }
}

# ── tầng NguoiDung với lệnh native giả (cross-review PR #1065 lượt 4, P1 `loi-native-tang-nguoi-dung`) ──
# Chạy Invoke-TangNguoiDung THẬT; các "exe" là script Python có shebang nên CHỈ chạy được ngoài Windows — trên Windows các
# ca này KHÔNG có mặt (không đếm), phần ấy đo bằng luồng thật trên VM. Đồ giả đặt TRONG hàm nên không rò ra ca sau.
# Phỏng theo probes/user-errors.ps1 của reviewer lượt 4.
function Invoke-NguoiDungGia([string]$CheDo, [switch]$Kiem) {
    $ChiKiem = [bool]$Kiem
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-nd-" + [guid]::NewGuid().ToString('N'))
    $cu = @{ pf = $env:ProgramFiles; tools = $ThuMucCongCu; nlm = $NlmVenv; venv = $VenvKho; home = $HomeCommander }
    try {
        $env:ProgramFiles = "$g/PF"; $Script:ThuMucCongCu = "$g/Tools"; $Script:NlmVenv = "$g/nlm"; $Script:VenvKho = "$g/venv"; $Script:HomeCommander = "$g/profile"
        New-Item -ItemType Directory -Path "$g/PF/nodejs", "$g/Tools/Python312", "$g/Tools/npm", "$g/nlm/Scripts", "$g/venv/Scripts", "$g/repo/ops" | Out-Null
        $banGia = if ($CheDo -eq 'bootstrap-lech-read-banghim') { '6.0.5' } else { '6.0.3' }
        $keGia = if ($CheDo -eq 'bootstrap-thieu-ghim') { 'gia' } else { "cong_cu:`n  PyYAML:`n    cai: {lenh: `"python -m pip install --quiet PyYAML==$banGia`"}`n" }
        [IO.File]::WriteAllText("$g/repo/ops/cong_cu.yaml", $keGia); [IO.File]::WriteAllText("$g/repo/requirements.txt", 'gia')
        $env:CNCC_CHE_DO = $CheDo
        $env:CNCC_VENV_LOG = "$g/venv-native.jsonl"; $env:CNCC_PY_LOG = "$g/py-pip.jsonl"
        if ($CheDo -like 'venv-cai-*') { [IO.File]::WriteAllText("$g/repo/requirements.txt", "PyYAML==6.0.3`njsonschema==4.25.1`n") }

        $shim = @'
#!/usr/bin/env python3
import os, sys, json
ten = os.path.basename(sys.argv[0]); a = sys.argv[1:]
# Round 9: pip success does not substitute for measuring its postcondition.
mode = os.environ.get('CNCC_CHE_DO', '')
if '/Tools/Python312/' in sys.argv[0] and ten == 'python.exe' and a[:3] == ['-m', 'pip', 'install']:
    with open(os.environ['CNCC_PY_LOG'], 'a') as f: f.write(json.dumps({'argv': a}) + '\n')
    if mode == 'bootstrap-pip-rc5' and '--upgrade' not in a:
        print('bootstrap-pip-err', file=sys.stderr); sys.exit(5)
if '/venv/Scripts/' in sys.argv[0] and mode.startswith('venv-cai-'):
    installed = os.path.exists(sys.argv[0] + '.installed')
    rc = 9 if a == ['--version'] and installed and mode == 'venv-cai-python-rc9' else 8 if a[:2] == ['-m', 'pip'] and mode == 'venv-cai-pip-rc8' else 0
    with open(os.environ['CNCC_VENV_LOG'], 'a') as f:
        f.write(json.dumps({'argv': a, 'rc': rc}) + '\n')
    if a[:2] == ['-m', 'pip']:
        if rc == 0: open(sys.argv[0] + '.installed', 'w').write('pip-completed')
        sys.exit(rc)
    if rc != 0:
        print('Python 3.12.7'); sys.exit(rc)
    if a and a[0] == '-c' and 'importlib.metadata' in a[1] and mode == 'venv-cai-goi-lech':
        print('0.0.1'); sys.exit(0)

if os.environ.get('CNCC_CHE_DO') == 'venv-python-hong' and '/venv/Scripts/' in sys.argv[0]:
    print('venv-runtime-error', file=sys.stderr); sys.exit(9)
# Round 12: valid full identifiers differ in the case of a prerelease component.
if mode == 'cli-khac-hoa-thuong' and ten in ('claude.cmd', 'codex.cmd') and a == ['--version']:
    print('1.0.0-rc.a'); sys.exit(0)
if mode == 'cli-khac-hoa-thuong' and ten == 'npm.cmd' and a[:1] == ['view']:
    print('1.0.0-rc.A'); sys.exit(0)
if mode == 'cli-hau-to' and ten in ('claude.cmd', 'codex.cmd') and a == ['--version']:
    print('1.0.0-rc.7'); sys.exit(0)
if mode == 'portable-hau-to' and ten in ('rg.exe', 'shellcheck.exe', 'actionlint.exe'):
    v = '1.7.7' if ten == 'actionlint.exe' else '1.0.0'
    print(('ripgrep ' if ten == 'rg.exe' else 'version: ' if ten == 'shellcheck.exe' else '') + v + '-rc.7'); sys.exit(0)
if a == ['--version']:
    if mode == 'nlm-cli-cu' and ten == 'nlm.exe':
        print('nlm version 0.4.0'); sys.exit(0)
    if os.environ.get('CNCC_CHE_DO') == 'cli-version-hong' and ten in ('claude.cmd', 'codex.cmd'):
        print("Error: Cannot find module 'offline-missing-module'\nNode.js v24.2.0", file=sys.stderr); sys.exit(1)
    if os.environ.get('CNCC_CHE_DO') == 'python-hong' and ten == 'python.exe':
        print('Python 3.12.7'); sys.exit(3)
    if os.environ.get('CNCC_CHE_DO') == 'nlm-version-hong' and ten == 'nlm.exe':
        print('nlm version 0.5.0'); sys.exit(9)
    print('Python 3.12.7' if ten == 'python.exe' else 'nlm version 0.5.0' if ten == 'nlm.exe' else '1.0.0')
elif ten == 'npm.cmd' and a[:1] == ['view']:
    print('1.0.0' if os.environ.get('CNCC_CHE_DO') != 'dich-moi-hon' else '9.9.9')
    if os.environ.get('CNCC_CHE_DO') == 'dich-rc-hong': sys.exit(4)
elif a[:4] == ['-m', 'pip', 'index', 'versions']:
    print(f"{a[4]} ({ {'pip': '25.0', 'notebooklm-mcp-cli': '0.5.0'}.get(a[4], '0') if os.environ.get('CNCC_CHE_DO') != 'dich-moi-hon' else '9.9.9'})")
    if os.environ.get('CNCC_CHE_DO') == 'dich-rc-hong': sys.exit(4)
elif a and a[0] == '-c':
    if 'importlib.metadata' in a[1]:
        print('25.0' if "'pip'" in a[1] else '6.0.3' if "'PyYAML'" in a[1] else '0.5.0' if "'notebooklm-mcp-cli'" in a[1] else '4.25.1')
        if os.environ.get('CNCC_CHE_DO') == 'metadata-hong':
            print('metadata-native-error', file=sys.stderr); sys.exit(6)
    else: print(json.dumps({'PyYAML': '6.0.3', 'jsonschema': '4.25.1', 'actionlint': '1.7.7'}))
elif a and a[0] == 'auth':
    print(json.dumps({'mode': 'file'}))
    if os.environ.get('CNCC_CHE_DO') == 'nlm-status-hong':
        print('loi-luu-tru-gia', file=sys.stderr); sys.exit(7)
'@
        foreach ($e in "$g/Tools/Python312/python.exe", "$g/Tools/npm/claude.cmd", "$g/Tools/npm/codex.cmd", "$g/PF/nodejs/npm.cmd", "$g/nlm/Scripts/python.exe", "$g/nlm/Scripts/nlm.exe", "$g/venv/Scripts/python.exe") {
            [IO.File]::WriteAllText($e, $shim); & chmod +x $e
        }
        # Phản chứng thật: fixture đã tạo venv đầy đủ, rồi làm mất prerequisite trước khi chạy hàm sản phẩm.
        if ($CheDo -eq 'nlm-thieu-python') { Remove-Item -LiteralPath "$g/nlm/Scripts/python.exe" -Force }
        if ($CheDo -eq 'nlm-thieu-venv') { Remove-Item -LiteralPath "$g/nlm" -Recurse -Force }
        if ($CheDo -eq 'venv-kho-thieu') { Remove-Item -LiteralPath "$g/venv" -Recurse -Force }
        if ($CheDo -eq 'venv-python-khong-chay') { & chmod -x "$g/venv/Scripts/python.exe" }
        $npmGia = "$g/PF/nodejs/npm.cmd"
        # npm CÓ lúc Test-Path rồi BIẾN MẤT trước lúc gọi ⇒ `& $npm` ném CommandNotFoundException, không đặt $LASTEXITCODE.
        function Test-Path { param($LiteralPath)
            $co = Microsoft.PowerShell.Management\Test-Path -LiteralPath $LiteralPath
            if ($CheDo -eq 'npm-bien-mat' -and "$LiteralPath" -eq $npmGia -and $co) { Microsoft.PowerShell.Management\Remove-Item -LiteralPath $LiteralPath -Force }
            $co }
        function Set-PathNguoiDung { param($ThuMuc) }
        if ($CheDo -eq 'portable-hau-to') {
            New-Item -ItemType Directory -Path "$g/Tools/bin" | Out-Null
            foreach ($n in 'rg.exe', 'shellcheck.exe', 'actionlint.exe') {
                [IO.File]::WriteAllText("$g/Tools/bin/$n", $shim); & chmod +x "$g/Tools/bin/$n"
            }
            # Gọi Update-CongCuZip và regex CALLER của sản phẩm thật; chỉ HTTP là đồ giả.
            function Get-Release { param($Repo, $Tag)
                $vRel = if ($Tag) { $Tag.TrimStart('v') } else { '1.0.0' }
                $f = switch ($Repo) {
                    'BurntSushi/ripgrep' { 'ripgrep-x86_64-pc-windows-msvc.zip' }
                    'koalaman/shellcheck' { "shellcheck-v$vRel.zip" }
                    'rhysd/actionlint' { "actionlint_${vRel}_windows_amd64.zip" }
                    default { throw "repo ngoài fixture: $Repo" }
                }
                [pscustomobject]@{tag_name="v$vRel";assets=@([pscustomobject]@{name=$f;browser_download_url='OFFLINE';digest=('sha256:' + ('a' * 64))})}
            }
            function Invoke-WebRequest { throw 'OFFLINE-KHONG-CAI' }
        } else {
            function Update-CongCuZip { param($Ten) Add-KetQua $Ten '1.0.0' '1.0.0' 'giu' 'zip-gia' }
        }
        $Script:KetQua.Clear(); $loi = $null
        try { Invoke-TangNguoiDung "$g/repo" *> $null } catch { $loi = $_.Exception.Message }
        # Keep product events before independent direct-after probes.
        $vCalls = @(); $vAfter = $null
        if ($CheDo -like 'venv-cai-*') {
            if (Test-Path -LiteralPath $env:CNCC_VENV_LOG) { $vCalls = @(Get-Content -LiteralPath $env:CNCC_VENV_LOG | ConvertFrom-Json) }
            $vexe = "$g/venv/Scripts/python.exe"
            $vAfter = [pscustomobject]@{
                python = Get-PhienBanLenh $vexe @('--version') 'Python\s+(\S+)'
                yaml = Get-PhienBanGoi $vexe 'PyYAML'
                schema = Get-PhienBanGoi $vexe 'jsonschema'
            }
        }
        $pCalls = @(if (Test-Path -LiteralPath $env:CNCC_PY_LOG) { Get-Content -LiteralPath $env:CNCC_PY_LOG | ConvertFrom-Json })
        [pscustomobject]@{ loi = $loi; kq = @($Script:KetQua); venv_calls = $vCalls; venv_after = $vAfter; py_pip_calls = $pCalls }
    } finally {
        $env:ProgramFiles = $cu.pf; $Script:ThuMucCongCu = $cu.tools; $Script:NlmVenv = $cu.nlm; $Script:VenvKho = $cu.venv; $Script:HomeCommander = $cu.home
        Remove-Item Env:CNCC_CHE_DO, Env:CNCC_VENV_LOG, Env:CNCC_PY_LOG -ErrorAction SilentlyContinue
        Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue
    }
}
if (-not $IsWindows) {
    $hang = { param($k, $ten) @($k.kq | Where-Object cong_cu -eq $ten) }
    Ca 'nd_doi_chung_thanh_cong' {
        $k = Invoke-NguoiDungGia 'sach'
        -not $k.loi -and $k.kq.Count -eq 11 -and @($k.kq | Where-Object hanh_dong -eq 'loi').Count -eq 0 -and (& $hang $k 'nlm')[0].chi_tiet -eq 'storage=file'
    }
    Ca 'nd_bootstrap_pyyaml_co_ghim' {
        $k = Invoke-NguoiDungGia 'sach'; $bs = @($k.py_pip_calls | Where-Object { '--upgrade' -notin $_.argv })
        -not $k.loi -and $k.kq.Count -eq 11 -and @($k.kq | Where-Object hanh_dong -eq 'loi').Count -eq 0 -and
            $bs.Count -eq 1 -and $bs[0].argv -ccontains 'PyYAML==6.0.3' -and @($k.py_pip_calls | Where-Object { $_.argv -contains 'PyYAML' }).Count -eq 0
    }
    # Ba ca hỏng cùng hình dạng: đúng một dòng `loi` của cong_cu.yaml, dừng ngay, số lời gọi pip đúng như khai.
    $bsHong = { param($CheDo, $Mau, $SoPip, $Goi)
        $k = Invoke-NguoiDungGia $CheDo; $h = (& $hang $k 'cong_cu.yaml')[0]
        -not $k.loi -and $k.kq.Count -eq 2 -and $h.hanh_dong -eq 'loi' -and $h.chi_tiet -match $Mau -and
            $k.py_pip_calls.Count -eq $SoPip -and ($SoPip -eq 0 -or $k.py_pip_calls[0].argv -ccontains $Goi) }
    Ca 'nd_bootstrap_thieu_ghim_fail_closed' { & $bsHong 'bootstrap-thieu-ghim' 'cong_cu|PyYAML' 0 }
    Ca 'nd_bootstrap_pip_rc5_fail_closed' { & $bsHong 'bootstrap-pip-rc5' 'rc=5' 1 'PyYAML==6.0.3' }
    Ca 'nd_bootstrap_lech_read_banghim_fail_closed' { & $bsHong 'bootstrap-lech-read-banghim' 'lệch Read-BanGhim' 1 'PyYAML==6.0.5' }
    Ca 'nd_npm_bien_mat_ghi_loi_va_chay_tiep' {
        $k = Invoke-NguoiDungGia 'npm-bien-mat'
        -not $k.loi -and (& $hang $k 'claude')[0].hanh_dong -eq 'loi' -and (& $hang $k 'codex')[0].hanh_dong -eq 'loi' -and
            @('rg', 'shellcheck', 'actionlint', 'nlm' | Where-Object { (& $hang $k $_).Count -ne 1 }).Count -eq 0
    }
    Ca 'nd_nlm_status_rc_khac_0_la_loi' {
        $k = Invoke-NguoiDungGia 'nlm-status-hong'
        $n = (& $hang $k 'nlm')[0]; $n.hanh_dong -eq 'loi' -and $n.chi_tiet -match 'rc=7'
    }
    Ca 'nd_python_version_hong_la_loi_khong_phai_giu' {
        $k = Invoke-NguoiDungGia 'python-hong'
        -not $k.loi -and $k.kq.Count -eq 1 -and $k.kq[0].cong_cu -eq 'python' -and $k.kq[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_cli_version_hong_phai_ghi_loi' {
        # --version thất bại, chỉ stderr có version NODE: không được nhận nó làm version CLI.
        $k = Invoke-NguoiDungGia 'cli-version-hong'
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'claude')[0].hanh_dong -eq 'loi' -and
            (& $hang $k 'codex')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_nlm_version_rc_khac_0_phai_ghi_loi' {
        # stdout có version hợp lệ vẫn không đủ khi chính --version exit9; pip và storage đều rc0.
        $k = Invoke-NguoiDungGia 'nlm-version-hong'
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_chikiem_nlm_thieu_python_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'nlm-thieu-python' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_chikiem_nlm_thieu_venv_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'nlm-thieu-venv' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_cai_that_nlm_thieu_venv_cung_la_loi' {
        # Khác HINT lượt 7 (giữ `bo_qua` khi cài thật): executor chọn chặt hơn — venv được cấu hình mà vắng thì lượt cài cũng ĐỎ.
        $k = Invoke-NguoiDungGia 'nlm-thieu-venv'
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_venv_kho_thieu_la_loi' {
        foreach ($kiem in $false, $true) {
            $k = Invoke-NguoiDungGia 'venv-kho-thieu' -Kiem:$kiem
            if (-not (-not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi')) { return $false }
        }
        $true
    }
    Ca 'nd_chikiem_venv_kho_runtime_hong_la_loi' {
        $k = Invoke-NguoiDungGia 'venv-python-hong' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_chikiem_venv_kho_khong_khoi_chay_la_loi' {
        $k = Invoke-NguoiDungGia 'venv-python-khong-chay' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_venv_cai_doi_chung_hau_dieu_khop' {
        $k = Invoke-NguoiDungGia 'venv-cai-control'
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'giu' -and
            $k.venv_after.python -eq '3.12.7' -and $k.venv_after.yaml -eq '6.0.3' -and $k.venv_after.schema -eq '4.25.1' -and
            @($k.kq | Where-Object hanh_dong -eq 'loi').Count -eq 0
    }
    Ca 'nd_venv_cai_pip_rc0_python_sau_rc9_phai_loi' {
        $k = Invoke-NguoiDungGia 'venv-cai-python-rc9'
        $pip = @($k.venv_calls | Where-Object { $_.argv[0] -eq '-m' })
        -not $k.loi -and $k.kq.Count -eq 11 -and $pip.Count -eq 1 -and $pip[0].rc -eq 0 -and
            -not $k.venv_after.python -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_venv_cai_pip_rc0_ghim_sau_lech_phai_loi' {
        $k = Invoke-NguoiDungGia 'venv-cai-goi-lech'
        $pip = @($k.venv_calls | Where-Object { $_.argv[0] -eq '-m' })
        -not $k.loi -and $k.kq.Count -eq 11 -and $pip.Count -eq 1 -and $pip[0].rc -eq 0 -and
            $k.venv_after.yaml -eq '0.0.1' -and $k.venv_after.schema -eq '0.0.1' -and (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_venv_cai_pip_rc8_phai_loi' {
        $k = Invoke-NguoiDungGia 'venv-cai-pip-rc8'
        $pip = @($k.venv_calls | Where-Object { $_.argv[0] -eq '-m' })
        -not $k.loi -and $k.kq.Count -eq 11 -and $pip.Count -eq 1 -and $pip[0].rc -eq 8 -and
            (& $hang $k 'venv-kho')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_cli_dinh_danh_khac_hoa_thuong_khong_duoc_dat' {
        $k = Invoke-NguoiDungGia 'cli-khac-hoa-thuong'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @('claude', 'codex' | Where-Object { (& $hang $k $_).Count -ne 1 -or (& $hang $k $_)[0].hanh_dong -ne 'loi' }).Count -eq 0
    }
    Ca 'nd_cli_hau_to_khong_duoc_coi_la_stable_dich' {
        $k = Invoke-NguoiDungGia 'cli-hau-to'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @('claude', 'codex' | Where-Object { (& $hang $k $_)[0].hanh_dong -ne 'loi' }).Count -eq 0
    }
    Ca 'nd_portable_hau_to_khong_duoc_coi_la_stable_dich' {
        $k = Invoke-NguoiDungGia 'portable-hau-to'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @('rg', 'shellcheck', 'actionlint' | Where-Object { (& $hang $k $_)[0].hanh_dong -ne 'loi' }).Count -eq 0
    }
    Ca 'nd_nlm_cli_sau_phai_bang_dich_khong_chi_metadata' {
        # Metadata + pip index đều 0.5.0, nhưng launcher cũ thực sự chạy 0.4.0.
        $k = Invoke-NguoiDungGia 'nlm-cli-cu'
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_cai_rc0_khong_len_ban_moi_nhat_la_loi' {
        # Trình quản lý gói báo bản mới nhất 9.9.9 mà sau lệnh cài rc=0 vẫn đo được bản cũ ⇒ lệnh cài không làm gì ⇒ `loi`.
        $k = Invoke-NguoiDungGia 'dich-moi-hon'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @('pip', 'claude', 'codex', 'nlm' | Where-Object { (& $hang $k $_)[0].hanh_dong -ne 'loi' }).Count -eq 0 -and
            @('PyYAML', 'jsonschema' | Where-Object { (& $hang $k $_)[0].hanh_dong -eq 'loi' }).Count -eq 0
    }
    Ca 'nd_tra_ban_moi_nhat_rc_khac_0_la_loi' {
        # npm view / pip index in đúng bản rồi thoát 4 ⇒ không có đích tin được ⇒ `loi`, kể cả khi bản sau cài trùng chuỗi in ra.
        $k = Invoke-NguoiDungGia 'dich-rc-hong'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @('pip', 'claude', 'codex', 'nlm' | Where-Object { (& $hang $k $_)[0].hanh_dong -ne 'loi' }).Count -eq 0
    }
    Ca 'nd_chikiem_doi_chung_khong_loi' {
        # Đối chứng: chốt ChiKiem mới không được biến lượt kiểm lành thành lỗi.
        $k = Invoke-NguoiDungGia 'sach' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and @($k.kq | Where-Object hanh_dong -eq 'loi').Count -eq 0 -and @($k.kq | Where-Object hanh_dong -eq 'kiem').Count -eq 7
    }
    Ca 'nd_chikiem_cli_version_hong_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'cli-version-hong' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'claude')[0].hanh_dong -eq 'loi' -and
            (& $hang $k 'codex')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_chikiem_nlm_version_hong_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'nlm-version-hong' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and (& $hang $k 'nlm')[0].hanh_dong -eq 'loi'
    }
    Ca 'nd_metadata_rc_khac_0_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'metadata-hong'
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @($k.kq | Where-Object { $_.cong_cu -in 'pip', 'PyYAML', 'jsonschema' -and $_.hanh_dong -eq 'loi' }).Count -eq 3
    }
    Ca 'nd_chikiem_metadata_rc_khac_0_phai_ghi_loi' {
        $k = Invoke-NguoiDungGia 'metadata-hong' -Kiem
        -not $k.loi -and $k.kq.Count -eq 11 -and
            @($k.kq | Where-Object { $_.cong_cu -in 'pip', 'PyYAML', 'jsonschema' -and $_.hanh_dong -eq 'loi' }).Count -eq 3
    }
}
# Cross-review lượt 8: gọi Update-CongCuZip thật, chỉ HTTP release là giả.
# Shebang native chỉ chạy ngoài Windows; thiếu nền không được đếm vào số ca Windows.
function Invoke-ZipKiemGia([string]$CheDo) {
    $ChiKiem = $true
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-zip-kiem-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $g | Out-Null
    try {
        $rc = if ($CheDo -eq 'rc9') { 9 } else { 0 }
        if ($CheDo -ne 'thieu') {
            [IO.File]::WriteAllText("$g/rg.exe", "#!/bin/sh`necho ripgrep 1.0.0`nexit $rc`n")
            & chmod +x "$g/rg.exe"
        }
        function Get-Release { param($Repo, $Tag)
            [pscustomobject]@{ tag_name = 'v2.0.0'; assets = @([pscustomobject]@{
                name = 'rg-windows.zip'; digest = ('sha256:' + ('a' * 64)); browser_download_url = 'OFFLINE'
            }) }
        }
        function Invoke-WebRequest { throw 'không được tải trong ChiKiem' }
        $Script:KetQua.Clear()
        Update-CongCuZip 'rg' 'OFFLINE/rg' '' '^rg-windows[.]zip$' 'rg.exe' @('--version') '(?m)^ripgrep +([0-9]+[.][0-9]+[.][0-9]+)' $g *> $null
        @($Script:KetQua)
    } finally { Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
if (-not $IsWindows) {
    Ca 'zip_chikiem_phien_ban_cu_do_duoc_van_bao_cap_nhat' {
        $k = @(Invoke-ZipKiemGia 'tot')
        $k.Count -eq 1 -and $k[0].truoc -eq '1.0.0' -and $k[0].hanh_dong -eq 'can_cap_nhat'
    }
    Ca 'zip_chikiem_thieu_exe_phai_ghi_loi' {
        $k = @(Invoke-ZipKiemGia 'thieu')
        $k.Count -eq 1 -and $k[0].hanh_dong -eq 'loi'
    }
    Ca 'zip_chikiem_native_rc_khac_0_phai_ghi_loi' {
        $k = @(Invoke-ZipKiemGia 'rc9')
        $k.Count -eq 1 -and $k[0].hanh_dong -eq 'loi'
    }
}

# HINT reviewer lượt 10: native version lớn hơn đích vẫn phải được phân loại đúng B.
function Invoke-DichBanGia([string]$Tang, [switch]$BanCao, [string]$HauTo = '', [switch]$MajorMoi, [switch]$ZeroDau) {
    $ChiKiem = $false
    $g = Join-Path ([IO.Path]::GetTempPath()) ('cncc-dich-' + [guid]::NewGuid().ToString('N'))
    $pfCuDich = $env:ProgramFiles
    $Script:TaiDichDaThu = [Collections.Generic.List[string]]::new()
    try {
        $env:ProgramFiles = "$g/PF"
        New-Item -ItemType Directory -Path "$g/PF/Git/cmd", "$g/PF/GitHub CLI", "$g/PF/nodejs", "$g/PF/PowerShell/7", "$g/bin" | Out-Null
        $v = if ($BanCao) { '3.0.0' } else { '2.0.0' }
        $nv = if ($BanCao) { '24.3.0' } else { '24.2.0' }
        $pv = if ($BanCao) { '7.7.0' } else { '7.6.10' }
        $exes = @{
            "$g/PF/Git/cmd/git.exe" = "git version $v"
            "$g/PF/GitHub CLI/gh.exe" = "gh version $v"
            "$g/PF/nodejs/node.exe" = "v$nv"
            "$g/PF/PowerShell/7/pwsh.exe" = $pv
            "$g/bin/rg.exe" = "ripgrep $v"
        }
        foreach ($e in $exes.Keys) {
            $raw = [string]$exes[$e]
            if ($ZeroDau) { $raw = [regex]::new('[0-9]+').Replace($raw, '0$0', 1) }
            [IO.File]::WriteAllText($e, "#!/bin/sh`necho $raw$HauTo`nexit 0`n"); & chmod +x $e
        }
        function Get-Release { param($Repo, $Tag)
            $f = if ($Repo -eq 'git-for-windows/git') { 'Git-2.0.0-64-bit.exe' } elseif ($Repo -eq 'cli/cli') { 'gh_2.0.0_windows_amd64.msi' } elseif ($Repo -eq 'PowerShell/PowerShell') { 'PowerShell-7.6.10-win-x64.msi' } else { 'rg.zip' }
            $vRel = if ($Repo -eq 'PowerShell/PowerShell') { '7.6.10' } else { '2.0.0' }
            [pscustomobject]@{tag_name="v$vRel";assets=@([pscustomobject]@{name=$f;browser_download_url='OFFLINE';digest=('sha256:' + ('a' * 64))})}
        }
        function Invoke-RestMethod { param($Uri, $TimeoutSec)
            if ($MajorMoi) { [pscustomobject]@{version='v26.2.0';lts='new-major'} }
            [pscustomobject]@{version='v24.2.0';lts='fixture'}
        }
        function Invoke-WebRequest { param($Uri, $TimeoutSec, $Headers, $OutFile)
            if ($OutFile) { throw 'OFFLINE-KHONG-CAI' }
            [pscustomobject]@{Content=(('a' * 64) + '  node-v24.2.0-x64.msi' + "`n" + ('a' * 64) + '  node-v26.2.0-x64.msi')}
        }
        function New-ThuMucTai { param([switch]$ChiAdmin) New-Item -ItemType Directory -Force -Path "$g/tai" | Out-Null; "$g/tai" }
        function Save-CoKiemBam { param($Url, $Bam, $ThuMuc, $Ten) $Script:TaiDichDaThu.Add($Ten); throw 'OFFLINE-KHONG-CAI' }
        function Start-Process { throw 'OFFLINE-KHONG-CAI' }
        $Script:KetQua.Clear()
        if ($Tang -eq 'HeThong') { Invoke-TangHeThong *> $null }
        else { Update-CongCuZip 'rg' 'OFFLINE/rg' '' '^rg[.]zip$' 'rg.exe' @('--version') 'ripgrep +([0-9]+[.][0-9]+[.][0-9]+)' "$g/bin" *> $null }
        @($Script:KetQua)
    } finally { $env:ProgramFiles = $pfCuDich; Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
if (-not $IsWindows) {
    Ca 'dich_he_thong_doi_chung_bang_dich' {
        $k = @(Invoke-DichBanGia 'HeThong')
        $k.Count -eq 4 -and @($k | Where-Object hanh_dong -ne 'giu').Count -eq 0
    }
    Ca 'dich_he_thong_zero_dau_khong_phai_dinh_danh_dich' {
        $k = @(Invoke-DichBanGia 'HeThong' -ZeroDau)
        $k.Count -eq 4 -and @($k | Where-Object hanh_dong -ne 'loi').Count -eq 0
    }
    Ca 'node_hau_to_khong_duoc_tu_chon_major_moi' {
        foreach ($ht in '-rc.7', '+build.1') {
            $k = @(Invoke-DichBanGia 'HeThong' -HauTo $ht -MajorMoi)
            $n = @($k | Where-Object cong_cu -eq 'node')
            # Fail closed: unknown current major must not reach the download/installer path.
            if ($n.Count -ne 1 -or $n[0].hanh_dong -ne 'loi' -or
                @($Script:TaiDichDaThu | Where-Object { $_ -like 'node-v*' }).Count -ne 0) { return $false }
        }
        $true
    }
    Ca 'dich_he_thong_hau_to_khong_duoc_coi_la_stable_dich' {
        $k = @(Invoke-DichBanGia 'HeThong' -HauTo '-rc.7')
        $k.Count -eq 4 -and @($k | Where-Object hanh_dong -ne 'loi').Count -eq 0
    }
    Ca 'dich_he_thong_ban_cao_hon_khong_duoc_giu_dat' {
        $k = @(Invoke-DichBanGia 'HeThong' -BanCao)
        $k.Count -eq 4 -and @($k | Where-Object hanh_dong -ne 'loi').Count -eq 0
    }
    Ca 'dich_zip_doi_chung_bang_dich' {
        $k = @(Invoke-DichBanGia 'Zip')
        $k.Count -eq 1 -and $k[0].hanh_dong -eq 'giu'
    }
    Ca 'dich_zip_ban_cao_hon_khong_duoc_giu_dat' {
        $k = @(Invoke-DichBanGia 'Zip' -BanCao)
        $k.Count -eq 1 -and $k[0].hanh_dong -eq 'loi'
    }
}

# Round 13: numerical equality is not full identity; native output/file copy/hash are real on Linux.
function Invoke-ZipDinhDanhGia([string]$Truoc, [string]$Sau, [string]$Tag = '') {
    $ChiKiem = $false
    $g = Join-Path ([IO.Path]::GetTempPath()) ('cncc-id-' + [guid]::NewGuid().ToString('N'))
    try {
        New-Item -ItemType Directory -Path "$g/bin", "$g/payload" | Out-Null
        [IO.File]::WriteAllText("$g/bin/rg.exe", "#!/bin/sh`necho ripgrep $Truoc`nexit 0`n")
        & chmod +x "$g/bin/rg.exe"
        [IO.File]::WriteAllText("$g/payload/rg.exe", "#!/bin/sh`necho ripgrep $Sau`nexit 0`n")
        Compress-Archive -LiteralPath "$g/payload/rg.exe" -DestinationPath "$g/tool.zip"
        $hash = (Get-FileHash -LiteralPath "$g/tool.zip" -Algorithm SHA256).Hash.ToLowerInvariant()
        function Get-Release { param($Repo, $Tag)
            [pscustomobject]@{tag_name='v2.0.0';assets=@([pscustomobject]@{
                name='tool.zip';browser_download_url='OFFLINE';digest=('sha256:' + $hash)
            })}
        }
        function Invoke-WebRequest { param($Uri, $OutFile, $Headers, $TimeoutSec)
            Microsoft.PowerShell.Management\Copy-Item -LiteralPath "$g/tool.zip" -Destination $OutFile
        }
        function Copy-Item { param($LiteralPath, $Destination, [switch]$Force)
            Microsoft.PowerShell.Management\Copy-Item -LiteralPath $LiteralPath -Destination $Destination -Force:$Force
            & chmod +x $Destination
        }
        $Script:KetQua.Clear()
        Update-CongCuZip 'rg' 'OFFLINE' $Tag '^tool[.]zip$' 'rg.exe' @('--version') '(?m)^ripgrep\s+(\d+\.\d+\.\d+\S*)' "$g/bin" *> $null
        @($Script:KetQua)
    } finally { Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
if (-not $IsWindows) {
    Ca 'zip_dinh_danh_doi_chung_dung_dich' {
        $k = @(Invoke-ZipDinhDanhGia '2.0.0' '2.0.0')
        $k.Count -eq 1 -and $k[0].hanh_dong -eq 'giu'
    }
    Ca 'zip_zero_dau_truoc_khong_duoc_giu_dat' {
        foreach ($tag in '', 'v2.0.0') {
            $k = @(Invoke-ZipDinhDanhGia '02.0.0' '02.0.0' $tag)
            if ($k.Count -ne 1 -or $k[0].hanh_dong -ne 'loi') { return $false }
        }
        $true
    }
    Ca 'zip_zero_dau_sau_khong_duoc_bao_nang_cap' {
        foreach ($tag in '', 'v2.0.0') {
            $k = @(Invoke-ZipDinhDanhGia '1.0.0' '02.0.0' $tag)
            if ($k.Count -ne 1 -or $k[0].hanh_dong -ne 'loi') { return $false }
        }
        $true
    }
}

# Test-only hint: native version output changes only when the modeled installer writes a marker.
function Invoke-HeThongHauCaiGia([string]$Kieu = 'dich') {
    $ChiKiem = $false
    $g = Join-Path ([IO.Path]::GetTempPath()) ('cncc-ht-id-' + [guid]::NewGuid().ToString('N'))
    $pfCuId = $env:ProgramFiles; $nodeCuId = $Script:DaCaiNode
    try {
        $env:ProgramFiles = "$g/PF"; $Script:DaCaiNode = $false
        $before = @('git version 1.0.0', 'gh version 1.0.0', 'v24.1.0', '7.6.9')
        $after = @('git version 2.0.0.windows.4', 'gh version 2.0.0', 'v24.2.0', '7.6.10')
        if ($Kieu -eq 'zero') { $after = @('git version 02.0.0.windows.4', 'gh version 02.0.0', 'v024.2.0', '07.6.10') }
        if ($Kieu -eq 'git-marker') { $after[0] = 'git version 2.0.0.4' }
        $paths = @("$g/PF/Git/cmd/git.exe", "$g/PF/GitHub CLI/gh.exe", "$g/PF/nodejs/node.exe", "$g/PF/PowerShell/7/pwsh.exe")
        for ($i = 0; $i -lt $paths.Count; $i++) {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $paths[$i]) | Out-Null
            $body = "#!/bin/sh`nif [ -f `"`$0.installed`" ]; then`n  echo '$($after[$i])'`nelse`n  echo '$($before[$i])'`nfi`nexit 0`n"
            [IO.File]::WriteAllText($paths[$i], $body); & chmod +x $paths[$i]
        }
        $payloadId = 'offline installer fixture'
        $hashId = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($payloadId))).ToLowerInvariant()
        $installsId = [Collections.Generic.List[string]]::new()
        function Get-Release { param($Repo, $Tag)
            $v = if ($Repo -eq 'git-for-windows/git') { '2.0.0.windows.4' } elseif ($Repo -eq 'PowerShell/PowerShell') { '7.6.10' } else { '2.0.0' }
            $name = if ($Repo -eq 'git-for-windows/git') { 'Git-2.0.0-64-bit.exe' } elseif ($Repo -eq 'cli/cli') { 'gh_2.0.0_windows_amd64.msi' } else { 'PowerShell-7.6.10-win-x64.msi' }
            [pscustomobject]@{tag_name="v$v"; assets=@([pscustomobject]@{name=$name; browser_download_url='OFFLINE'; digest="sha256:$hashId"})}
        }
        function Invoke-RestMethod { param($Uri, $TimeoutSec) [pscustomobject]@{version='v24.2.0'; lts='fixture'} }
        function Invoke-WebRequest { param($Uri, $OutFile, $Headers, $TimeoutSec)
            if ($OutFile) { [IO.File]::WriteAllText($OutFile, $payloadId) }
            else { [pscustomobject]@{Content="$hashId  node-v24.2.0-x64.msi"} }
        }
        function New-ThuMucTai { param([switch]$ChiAdmin)
            $d = Join-Path $g ([guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $d | Out-Null; $d
        }
        function Start-Process { param($FilePath, $ArgumentList, [switch]$Wait, [switch]$PassThru)
            $p = if ($FilePath -match 'msiexec[.]exe$') { $ArgumentList[1].Trim('"') } else { $FilePath }
            # Save-CoKiemBam, Assert-Bam and Install-Msi remain the real product functions.
            Assert-Bam $p $hashId
            $i = if ($p -match 'Git-') { 0 } elseif ($p -match 'gh_') { 1 } elseif ($p -match 'node-v') { 2 } elseif ($p -match 'PowerShell-') { 3 } else { throw "installer ngoài fixture: $p" }
            $installsId.Add((Split-Path -Leaf $p)); [IO.File]::WriteAllText($paths[$i] + '.installed', 'installed')
            [pscustomobject]@{ExitCode=0}
        }
        function Stop-ScheduledTask { param($TaskName, $ErrorAction) }
        function Start-ScheduledTask { param($TaskName, $ErrorAction) }
        function Start-Sleep { param($Seconds) }
        function Get-ScheduledTask { param($TaskName, $ErrorAction) [pscustomobject]@{State='Running'} }
        $Script:KetQua.Clear(); Invoke-TangHeThong *> $null
        $directId = @(foreach ($p in $paths) {
            $raw = & $p --version; $rcId = $LASTEXITCODE
            [pscustomobject]@{raw="$raw"; rc=$rcId; installed=(Test-Path -LiteralPath ($p + '.installed'))}
        })
        [pscustomobject]@{rows=@($Script:KetQua); installs=@($installsId); direct=$directId}
    } finally { $env:ProgramFiles = $pfCuId; $Script:DaCaiNode = $nodeCuId; Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
if (-not $IsWindows) {
    Ca 'he_thong_hau_cai_dinh_danh_dich_doi_chung' {
        $k = Invoke-HeThongHauCaiGia
        $tools = @($k.rows | Where-Object cong_cu -ne 'commander')
        $k.installs.Count -eq 4 -and $tools.Count -eq 4 -and @($tools | Where-Object hanh_dong -ne 'nang_cap').Count -eq 0 -and
            @($k.direct | Where-Object { $_.rc -ne 0 -or -not $_.installed }).Count -eq 0
    }
    Ca 'he_thong_hau_cai_zero_dau_phai_loi' {
        $k = Invoke-HeThongHauCaiGia 'zero'
        $tools = @($k.rows | Where-Object cong_cu -ne 'commander')
        $k.installs.Count -eq 4 -and $tools.Count -eq 4 -and @($tools | Where-Object hanh_dong -ne 'loi').Count -eq 0 -and
            @($k.direct | Where-Object { $_.rc -ne 0 -or -not $_.installed }).Count -eq 0 -and $k.direct[0].raw -ceq 'git version 02.0.0.windows.4'
    }
    Ca 'he_thong_hau_cai_git_windows_marker_phai_loi' {
        $k = Invoke-HeThongHauCaiGia 'git-marker'
        $git = @($k.rows | Where-Object cong_cu -eq 'git'); $rest = @($k.rows | Where-Object cong_cu -in 'gh','node','pwsh')
        $k.installs.Count -eq 4 -and $git.Count -eq 1 -and $git[0].hanh_dong -eq 'loi' -and $rest.Count -eq 3 -and
            @($rest | Where-Object hanh_dong -ne 'nang_cap').Count -eq 0 -and $k.direct[0].rc -eq 0 -and $k.direct[0].raw -ceq 'git version 2.0.0.4'
    }
}

# Native output, archive, hash, copy and version getter are real on Linux.
# Only HTTP is substituted; the requested pinned URL is observed independently.
function Invoke-ZipGhimGia([string]$CheDo = 'dung') {
    $ChiKiem = $false
    $g = Join-Path ([IO.Path]::GetTempPath()) ('cncc-pin-' + [guid]::NewGuid().ToString('N'))
    try {
        New-Item -ItemType Directory -Path "$g/bin", "$g/package" | Out-Null
        $pin = '2.0.0'
        $tagTraVe = if ($CheDo -eq 'dung') { '2.0.0' } else { '3.0.0' }
        $before = if ($CheDo -eq 'giu-lech') { '3.0.0' } else { '1.0.0' }
        [IO.File]::WriteAllText("$g/bin/actionlint.exe", "#!/bin/sh`necho $before`nexit 0`n")
        [IO.File]::WriteAllText("$g/package/actionlint.exe", "#!/bin/sh`necho $tagTraVe`nexit 0`n")
        & chmod +x "$g/bin/actionlint.exe"
        Compress-Archive -LiteralPath "$g/package/actionlint.exe" -DestinationPath "$g/payload.zip"
        $hashPin = (Get-FileHash -LiteralPath "$g/payload.zip" -Algorithm SHA256).Hash.ToLowerInvariant()
        $requestsPin = [Collections.Generic.List[string]]::new()
        $downloadsPin = [Collections.Generic.List[string]]::new()
        function Invoke-RestMethod { param($Headers, $Uri, $TimeoutSec)
            $requestsPin.Add([string]$Uri)
            [pscustomobject]@{tag_name="v$tagTraVe";assets=@([pscustomobject]@{
                name="actionlint_${pin}_windows_amd64.zip";browser_download_url='OFFLINE';digest="sha256:$hashPin"
            })}
        }
        function Invoke-WebRequest { param($Uri, $OutFile, $Headers, $TimeoutSec)
            $downloadsPin.Add([string]$OutFile)
            Microsoft.PowerShell.Management\Copy-Item -LiteralPath "$g/payload.zip" -Destination $OutFile
        }
        function Copy-Item { param($LiteralPath, $Destination, [switch]$Force)
            Microsoft.PowerShell.Management\Copy-Item -LiteralPath $LiteralPath -Destination $Destination -Force:$Force
            & chmod +x $Destination
        }
        $Script:KetQua.Clear()
        Update-CongCuZip 'actionlint' 'rhysd/actionlint' "v$pin" '^actionlint_2[.]0[.]0_windows_amd64[.]zip$' 'actionlint.exe' @('-version') '(?m)^(\d+\.\d+\.\d+\S*)' "$g/bin" *> $null
        $rawPin = & "$g/bin/actionlint.exe" -version; $rcPin = $LASTEXITCODE
        [pscustomobject]@{rows=@($Script:KetQua);requests=@($requestsPin);downloads=$downloadsPin.Count;raw="$rawPin";rc=$rcPin}
    } finally { Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue }
}
if (-not $IsWindows) {
    Ca 'zip_ghim_tag_dung_doi_chung' {
        $k = Invoke-ZipGhimGia
        $k.rows.Count -eq 1 -and $k.rows[0].hanh_dong -eq 'nang_cap' -and $k.rows[0].sau -ceq '2.0.0' -and
            $k.downloads -eq 1 -and $k.rc -eq 0 -and $k.raw -ceq '2.0.0' -and
            $k.requests.Count -eq 1 -and $k.requests[0] -ceq 'https://api.github.com/repos/rhysd/actionlint/releases/tags/v2.0.0'
    }
    Ca 'zip_ghim_response_tag_lech_khong_duoc_nang_cap_dat' {
        $k = Invoke-ZipGhimGia 'cai-lech'
        $k.rows.Count -eq 1 -and $k.rows[0].hanh_dong -eq 'loi' -and $k.rc -eq 0 -and
            $k.requests.Count -eq 1 -and $k.requests[0] -ceq 'https://api.github.com/repos/rhysd/actionlint/releases/tags/v2.0.0'
    }
    Ca 'zip_ghim_response_tag_lech_khong_duoc_giu_dat' {
        $k = Invoke-ZipGhimGia 'giu-lech'
        $k.rows.Count -eq 1 -and $k.rows[0].hanh_dong -eq 'loi' -and $k.rc -eq 0 -and $k.raw -ceq '3.0.0' -and
            $k.requests.Count -eq 1 -and $k.requests[0] -ceq 'https://api.github.com/repos/rhysd/actionlint/releases/tags/v2.0.0'
    }
}


Ca 'main_co_luoi_cuoi_ghi_nhat_ky' {
    # Lưới cuối của luồng chạy (không gọi được ngoài Windows vì chốt nền): lệnh gọi tầng nằm trong try, catch ghi `loi`.
    (Get-Content -LiteralPath $Script -Raw) -match "try \{ if \(\`$PhamVi -eq 'NguoiDung'\) \{ Invoke-TangNguoiDung \`$goc \} else \{ Invoke-TangHeThong \} \}\s*\r?\ncatch \{ Add-KetQua "
}

# ── luồng thật với đồ giả (CHẠY CUỐI: các hàm giả che hàm của script) — gợi ý của cross-review lượt 1 ──
$tamGia = Join-Path ([IO.Path]::GetTempPath()) ("cncc-gia-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $tamGia | Out-Null
$pfCu = $env:ProgramFiles
try {
    $Script:Payload = 'payload-offline'; $Script:VanBanMang = ''
    function Invoke-WebRequest { param($Uri, $Headers, $TimeoutSec, $OutFile)
        if ($OutFile) { [IO.File]::WriteAllText($OutFile, $Script:Payload); return }
        [pscustomobject]@{ Content = $Script:VanBanMang } }
    Ca 'save_that_su_kiem_bam_va_xoa_tep_lech' {
        (Nem { Save-CoKiemBam 'OFFLINE' ('0' * 64) $tamGia 'xau.msi' }) -and -not (Test-Path (Join-Path $tamGia 'xau.msi'))
    }
    $ts = [pscustomobject]@{ name = 'muon.msi'; digest = $null }
    $rl = [pscustomobject]@{ assets = @($ts, [pscustomobject]@{ name = 'muon.msi.sha256'; browser_download_url = 'OFFLINE' }) }
    Ca 'sidecar_ten_khac_bi_tu_choi' { $Script:VanBanMang = ('a' * 64) + '  khac.msi'; $null -eq (Get-BamTaiSan $rl $ts) }
    Ca 'sidecar_bam_tran_duoc_nhan' { $Script:VanBanMang = ('a' * 64) + "`n"; (Get-BamTaiSan $rl $ts) -eq ('a' * 64) }
    Ca 'sidecar_chon_dung_dong_ten' {
        $Script:VanBanMang = ('a' * 64) + "  khac.msi`n" + ('b' * 64) + "  muon.msi`n"; (Get-BamTaiSan $rl $ts) -eq ('b' * 64)
    }

    $env:ProgramFiles = Join-Path $tamGia 'PF'
    New-Item -ItemType Directory -Path (Join-Path $env:ProgramFiles 'nodejs') | Out-Null
    [IO.File]::WriteAllText((Join-Path $env:ProgramFiles 'nodejs/node.exe'), 'chi-co-mat')
    $Script:CheDo = ''; $Script:DaCai = $false; $Script:DaDungLai = $false; $Script:CoLucCai = $false
    function Get-PhienBanLenh($Exe, $DoiSo, $Mau) {
        if ($Exe -match 'git.exe$') { return '2.56.0.windows.4' }
        if ($Exe -match 'gh.exe$') { return '1.0.0' }
        if ($Exe -match 'pwsh.exe$') { return '7.6.9' }
        if ($Script:CheDo -eq 'khong-doc') { return $null }
        return '24.1.0' }
    function Get-Release($Repo) {
        $tag = '7.6.9'; $f = 'PowerShell-7.6.9-win-x64.msi'
        if ($Repo -eq 'git-for-windows/git') { $tag = '2.56.0.windows.4'; $f = 'Git-2.56.0-64-bit.exe' }
        if ($Repo -eq 'cli/cli') { $tag = '1.0.0'; $f = 'gh_1.0.0_windows_amd64.msi' }
        [pscustomobject]@{ tag_name = "v$tag"; assets = @([pscustomobject]@{ name = $f; browser_download_url = 'OFFLINE' }) } }
    function Invoke-RestMethod { param($Uri, $TimeoutSec) @([pscustomobject]@{ version = 'v26.2.0'; lts = 'moi' }, [pscustomobject]@{ version = 'v24.2.0'; lts = 'cu' }) }
    function Save-CoKiemBam($Url, $Bam, $ThuMuc, $Ten) { Join-Path $tamGia $Ten }
    function Install-Msi($Msi, $Ten) { $Script:DaCai = $true; $Script:CoLucCai = $Script:DaCaiNode; throw 'msi-hong-sau-khi-node-co-the-da-tat' }
    function Stop-ScheduledTask { param($TaskName, $ErrorAction) }
    function Start-ScheduledTask { param($TaskName, $ErrorAction) $Script:DaDungLai = $true }
    function Get-ScheduledTask { param($TaskName, $ErrorAction) [pscustomobject]@{ State = 'Running' } }
    function Start-Sleep { param($Seconds) }
    function New-ThuMucTai { param([switch]$ChiAdmin) $d = Join-Path $tamGia ([guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $d | Out-Null; $d }
    $Script:VanBanMang = ('a' * 64) + "  node-v26.2.0-x64.msi`n" + ('a' * 64) + "  node-v24.2.0-x64.msi`n"
    Ca 'node_co_tep_khong_doc_phien_ban_khong_cai' {
        $Script:CheDo = 'khong-doc'; $Script:DaCai = $false; $Script:DaCaiNode = $false; $Script:KetQua.Clear()
        Invoke-TangHeThong *> $null
        -not $Script:DaCai -and @($Script:KetQua | Where-Object { $_.cong_cu -eq 'node' -and $_.hanh_dong -eq 'loi' }).Count -eq 1
    }
    Ca 'node_cai_hong_van_dung_lai_commander' {
        $Script:CheDo = ''; $Script:DaCai = $false; $Script:DaDungLai = $false; $Script:CoLucCai = $false; $Script:DaCaiNode = $false; $Script:KetQua.Clear()
        Invoke-TangHeThong *> $null
        $Script:DaCai -and $Script:CoLucCai -and $Script:DaDungLai -and
            @($Script:KetQua | Where-Object { $_.cong_cu -eq 'node-major' -and $_.hanh_dong -eq 'can_quyet_dinh' }).Count -eq 1
    }
    Ca 'he_thong_chikiem_thieu_cong_cu_la_loi' {
        # Hợp đồng ChiKiem chung (lượt 8): node không đọc được phiên bản ⇒ `loi`, không `can_cap_nhat`, không cài.
        $Script:CheDo = 'khong-doc'; $Script:DaCai = $false; $Script:DaCaiNode = $false; $Script:KetQua.Clear()
        Remove-Item -LiteralPath (Join-Path $env:ProgramFiles 'nodejs/node.exe') -Force
        $cuKiem = $ChiKiem; $Script:ChiKiem = $true
        try { Invoke-TangHeThong *> $null } finally { $Script:ChiKiem = $cuKiem }
        $n = @($Script:KetQua | Where-Object cong_cu -eq 'node')
        -not $Script:DaCai -and $n.Count -eq 1 -and $n[0].hanh_dong -eq 'loi' -and
            @($Script:KetQua | Where-Object hanh_dong -eq 'can_cap_nhat' | Where-Object { -not $_.truoc }).Count -eq 0
    }
} finally {
    $env:ProgramFiles = $pfCu
    Remove-Item -LiteralPath $tamGia -Recurse -Force -ErrorAction SilentlyContinue
}

# ── Register-LichCapNhat chạy THẬT với đồ giả (cross-review PR #1065 lượt 3, P2 `test-thieu-duong-tich-hop`) ──
# Đường dẫn và tệp chép là THẬT (thư mục tạm); chỉ icacls, Get-Acl, Get-FileHash (khi cần), các lệnh *-ScheduledTask* là giả.
# Get-Credential ném dấu dừng ⇒ dừng trước mật khẩu/COM. ACL gốc của Windows KHÔNG được đo ở đây — đo trên VM khi đăng ký.
# Mô hình ACL giả GIỮ TRẠNG THÁI (CLAUDE.md "đồ giả phải mô phỏng TRẠNG THÁI"): chủ của tệp vừa chép là admin đang chạy cho tới
# lần /setowner kế tiếp; thư mục còn thừa kế (Users ghi được) cho tới lần /inheritance:r.
$DungLai = 'OFFLINE-DUNG-TRUOC-MAT-KHAU'
$cuCauHinh = @{ ThuMucCongCu = $ThuMucCongCu; NlmVenv = $NlmVenv; VenvKho = $VenvKho; HomeCommander = $HomeCommander; TacVuCommander = $TacVuCommander; MayDich = $MayDich }
$cuMay = $env:COMPUTERNAME
function Invoke-DangKyGia([string]$CheDo) {
    $g = Join-Path ([IO.Path]::GetTempPath()) ("cncc-dk-" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $g, "$g/PF/tra-luat-ops", "$g/nan-nhan/npm", "$g/nan-nhan/Python312", "$g/nan-nhan/bin" | Out-Null
    $lk = $(if ($IsWindows) { 'Junction' } else { 'SymbolicLink' })
    $Script:ThuMucCongCu = Join-Path $g 'Tools'
    # Tổ tiên của cây công cụ là LIÊN KẾT tới thư mục nạn nhân — mọi ca đều chạy trên cây độc này.
    New-Item -ItemType $lk -Path $Script:ThuMucCongCu -Target "$g/nan-nhan" | Out-Null
    $env:ProgramFiles = Join-Path $g 'PF'
    if ($CheDo -eq 'pf-lien-ket') {
        Remove-Item -LiteralPath $env:ProgramFiles -Recurse -Force
        New-Item -ItemType Directory -Path "$g/pf-that/tra-luat-ops" | Out-Null
        New-Item -ItemType $lk -Path $env:ProgramFiles -Target "$g/pf-that" | Out-Null
    }
    if ($CheDo -eq 'cai-dat-lien-ket') {
        Remove-Item -LiteralPath "$g/PF/tra-luat-ops" -Recurse -Force
        New-Item -ItemType $lk -Path "$g/PF/tra-luat-ops" -Target "$g/nan-nhan" | Out-Null
    }
    $Script:AclGia = @{}
    $Script:AclGia[(Join-Path $env:ProgramFiles 'tra-luat-ops')] = [pscustomobject]@{ Owner = "$env:COMPUTERNAME\tladmin"; Access = @(New-QuyenGia 'BUILTIN\Users' 'Modify') }
    if ($CheDo -in 'ban-cu', 'dacl-rong', 'cay-long') {
        # Bản cài cũ có sẵn ba tệp, ACL thừa kế từ Program Files (đúng trạng thái VM trước lần đăng ký lại).
        foreach ($t in 'cap-nhat-cong-cu.ps1', 'cong_cu.yaml', 'requirements.txt') {
            $f = Join-Path (Join-Path $env:ProgramFiles 'tra-luat-ops') $t; [IO.File]::WriteAllText($f, 'cu')
            $Script:AclGia[$f] = [pscustomobject]@{ Owner = 'BUILTIN\Administrators'; Access = @((New-QuyenGia 'NT AUTHORITY\SYSTEM' 'FullControl'), (New-QuyenGia 'BUILTIN\Administrators' 'FullControl'), (New-QuyenGia 'BUILTIN\Users' 'ReadAndExecute, Synchronize')) }
        }
    }

    if ($CheDo -eq 'dacl-rong') {
        foreach ($p in @($Script:AclGia.Keys)) {
            if ($p -ne (Join-Path $env:ProgramFiles 'tra-luat-ops')) { $Script:AclGia[$p].Access = @() }
        }
    }
    if ($CheDo -eq 'cay-long') {
        $root = Join-Path $env:ProgramFiles 'tra-luat-ops'
        foreach ($relative in 'long', 'long/sau') {
            New-Item -ItemType Directory -Path (Join-Path $root $relative) | Out-Null
        }
        foreach ($relative in '.tep-an', 'long/sau/.tep-an', 'long/sau/khong-duoi') {
            [IO.File]::WriteAllText((Join-Path $root $relative), 'cu')
        }
        foreach ($relative in 'long', 'long/sau', '.tep-an', 'long/sau/.tep-an', 'long/sau/khong-duoi') {
            $Script:AclGia[(Join-Path $root $relative)] = [pscustomobject]@{
                Owner = 'BUILTIN\Administrators'; Access = @(New-QuyenGia 'BUILTIN\Users' 'Modify')
            }
        }
    }
    $Script:GiaCheDo = $CheDo; $Script:SuKien = [Collections.Generic.List[object]]::new()
    $Script:HanhDong = [Collections.Generic.List[object]]::new(); $Script:TacVu = [Collections.Generic.List[object]]::new()
    $Script:NlmVenv = 'D:\nlm venv\'; $Script:VenvKho = 'D:\repo venv\\'; $Script:HomeCommander = 'D:\profile rieng'
    $Script:TacVuCommander = 'CMD-RIENG'; $Script:MayDich = 'MAY-GIA'; $env:COMPUTERNAME = 'MAY-GIA'
    $loi = $null
    try { Register-LichCapNhat (Resolve-Path (Join-Path $Here '../..')).Path *> $null } catch { $loi = $_.Exception.Message }
    $kq = [pscustomobject]@{
        acl = $Script:AclGia; loi = $loi; su_kien = @($Script:SuKien); hanh_dong = @($Script:HanhDong); tac_vu = @($Script:TacVu); cai_dat = $Script:ThuMucCaiDat
        tep = @(Get-ChildItem -LiteralPath (Join-Path $g 'PF/tra-luat-ops') -File -ErrorAction SilentlyContinue | ForEach-Object Name)
    }
    foreach ($l in "$g/PF", "$g/PF/tra-luat-ops", "$g/Tools") {
        $it = Get-Item -LiteralPath $l -Force -ErrorAction SilentlyContinue
        if ($it -and ($it.Attributes -band [IO.FileAttributes]::ReparsePoint)) { $it.Delete() }
    }
    Remove-Item -LiteralPath $g -Recurse -Force -ErrorAction SilentlyContinue
    $kq
}
try {
    # Mô hình chỉ hỗ trợ tập lệnh đăng ký này; đọc target, /T, SID owner và từng grant.
    # Không mô phỏng NTFS/effective access; tệp mới chép kế thừa các grant OI/CI của thư mục.
    function New-QuyenGia($Id, $Rights) { [pscustomobject]@{ IdentityReference = $Id; FileSystemRights = $Rights; AccessControlType = 'Allow' } }
    function Get-DanhTinhGia([string]$Id) {
        switch ($Id.TrimStart('*')) {
            'S-1-5-18' { 'NT AUTHORITY\SYSTEM' }
            'S-1-5-32-544' { 'BUILTIN\Administrators' }
            'S-1-5-32-545' { 'BUILTIN\Users' }
            default { $Id }
        }
    }
    function Invoke-Icacls([string[]]$DoiSo) {
        $Script:SuKien.Add([pscustomobject]@{ loai = 'icacls'; doi_so = $DoiSo })
        # Mô hình theo HÀNH VI THẬT đo trên VM 31-10-2026 (không theo tài liệu): đích `<thư mục>/*` = chỉ các nút con; trên TỆP,
        # ACE mang cờ (OI)/(CI) KHÔNG được áp (nên `/inheritance:r /grant:r (OI)(CI) /T` để tệp với DACL rỗng); `/reset` = tệp thừa
        # kế lại ACE của thư mục cha.
        $dich = $DoiSo[0]; $chiCon = $dich -match '[\\/]\*$'
        $goc = if ($chiCon) { $dich -replace '[\\/]\*$', '' } else { $dich }
        $prefix = $goc.TrimEnd('\', '/') + [IO.Path]::DirectorySeparatorChar
        foreach ($key in @($Script:AclGia.Keys | Sort-Object Length)) {
            $laCon = $key.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
            $khop = if ($chiCon) { $laCon -and (($DoiSo -contains '/T') -or (Split-Path -Parent $key) -eq $goc) } else { $key -eq $goc -or (($DoiSo -contains '/T') -and $laCon) }
            if (-not $khop) { continue }
            $node = $Script:AclGia[$key]
            if ($DoiSo -contains '/reset') { $node.Access = @($Script:AclGia[(Split-Path -Parent $key)].Access); continue }
            if ($DoiSo -contains '/setowner') {
                $i = [array]::IndexOf($DoiSo, '/setowner'); $node.Owner = Get-DanhTinhGia $DoiSo[$i + 1]
            }
            if ($DoiSo -contains '/inheritance:r') { $node.Access = @() }
            if ($DoiSo -contains '/grant:r') {
                $i = [array]::IndexOf($DoiSo, '/grant:r') + 1
                while ($i -lt $DoiSo.Count -and $DoiSo[$i] -notmatch '^/') {
                    if ($DoiSo[$i] -notmatch '^([^:]+):(?:(?:\(OI\)|\(CI\))*)(F|RX|M)$') { throw "grant ngoài mô hình: $($DoiSo[$i])" }
                    $id = Get-DanhTinhGia $Matches[1]
                    $rights = switch ($Matches[2]) { 'F' { 'FullControl' } 'RX' { 'ReadAndExecute, Synchronize' } 'M' { 'Modify' } }
                    if (-not ((Test-Path -LiteralPath $key -PathType Leaf) -and $DoiSo[$i] -match '\((OI|CI)\)')) {
                        $node.Access = @($node.Access | Where-Object IdentityReference -ne $id) + @(New-QuyenGia $id $rights)
                    }
                    $i++
                }
            }
        }
    }
    function Copy-Item { param($LiteralPath, $Destination, [switch]$Force)
        $Script:SuKien.Add([pscustomobject]@{ loai = 'chep'; dich = "$Destination" })
        # Ghi đè tệp có sẵn cần Administrators có quyền ghi trên CHÍNH tệp ấy (DACL rỗng ⇒ bị từ chối, như trên VM).
        $cu = $Script:AclGia["$Destination"]
        if ($cu -and -not @($cu.Access | Where-Object { $_.IdentityReference -eq 'BUILTIN\Administrators' -and $_.FileSystemRights -eq 'FullControl' }).Count) {
            throw [UnauthorizedAccessException]::new("Access to the path '$Destination' is denied.")
        }
        Microsoft.PowerShell.Management\Copy-Item -LiteralPath $LiteralPath -Destination $Destination -Force:$Force
        $parent = Split-Path -Parent $Destination
        $Script:AclGia["$Destination"] = [pscustomobject]@{ Owner = "$env:COMPUTERNAME\tladmin"; Access = @($Script:AclGia[$parent].Access) } }
    function Get-Acl { param($LiteralPath)
        $p = "$LiteralPath"; $caiDat = $p.StartsWith($Script:ThuMucCaiDat)
        if ($caiDat) { $Script:SuKien.Add([pscustomobject]@{ loai = 'do_acl'; dich = $p }) }
        if ($caiDat) {
            $node = $Script:AclGia[$p]
            if (-not $node) { throw "thiếu trạng thái ACL giả: $p" }
            $access = @($node.Access)
            if ($Script:GiaCheDo -eq 'acl-sai') { $access += New-QuyenGia 'BUILTIN\Users' 'Modify' }
            return [pscustomobject]@{ Owner = $node.Owner; Access = $access }
        }
        [pscustomobject]@{ Owner = "$env:COMPUTERNAME\tlcommander"; Access = @(New-QuyenGia 'BUILTIN\Users' 'ReadAndExecute, Synchronize') } }
    function Get-FileHash { param($LiteralPath)
        if ($Script:GiaCheDo -eq 'bam-lech' -and "$LiteralPath".StartsWith($Script:ThuMucCaiDat)) { return [pscustomobject]@{ Hash = 'LECH' } }
        Microsoft.PowerShell.Utility\Get-FileHash -LiteralPath $LiteralPath }
    function New-ScheduledTaskSettingsSet { param([switch]$StartWhenAvailable, $ExecutionTimeLimit, $MultipleInstances) [pscustomobject]@{ swa = [bool]$StartWhenAvailable } }
    function New-ScheduledTaskTrigger { param([switch]$Weekly, $WeeksInterval, $DaysOfWeek, $At) [pscustomobject]@{ At = $At; WeeksInterval = $WeeksInterval } }
    function New-ScheduledTaskAction { param($Execute, $Argument) $a = [pscustomobject]@{ Execute = $Execute; Argument = $Argument }; $Script:HanhDong.Add($a); $a }
    function New-ScheduledTaskPrincipal { param($UserId, $LogonType, $RunLevel) [pscustomobject]@{ UserId = $UserId; LogonType = $LogonType; RunLevel = $RunLevel } }
    function Register-ScheduledTask { param($TaskName, $Action, $Trigger, $Principal, $Settings, [switch]$Force, $ErrorAction, $User, $Password, $RunLevel)
        $Script:TacVu.Add([pscustomobject]@{ ten = $TaskName; hanh_dong = $Action; chu = $Principal; cai_dat = $Settings; ea = "$ErrorAction" }) }
    function Get-Credential { param($UserName, $Message) throw $DungLai }

    $dungLaiDung = { param($k) $k.loi -eq $DungLai -and $k.tac_vu.Count -eq 1 }
    $kSach = Invoke-DangKyGia 'sach'
    Ca 'dk_chay_icacls_chi_cham_thu_muc_cai_dat' {
        $ic = @($kSach.su_kien | Where-Object loai -eq 'icacls')
        (& $dungLaiDung $kSach) -and $ic.Count -eq 3 -and -not ($ic | Where-Object { $_.doi_so[0] -ne $kSach.cai_dat -or $_.doi_so -notcontains '/L' })
    }
    Ca 'dk_chay_icacls_dung_owner_va_grant' {
        $ic = @($kSach.su_kien | Where-Object loai -eq 'icacls')
        $owners = @($ic | Where-Object { $_.doi_so -contains '/setowner' })
        $grants = @($ic | Where-Object { $_.doi_so -contains '/grant:r' })
        $owners.Count -eq 2 -and @($owners | Where-Object {
            $i = [array]::IndexOf($_.doi_so, '/setowner')
            $_.doi_so[$i + 1] -ne '*S-1-5-32-544' -or $_.doi_so -notcontains '/T'
        }).Count -eq 0 -and $grants.Count -eq 1 -and $grants[0].doi_so -notcontains '/T' -and
            @('*S-1-5-18:(OI)(CI)F', '*S-1-5-32-544:(OI)(CI)F', '*S-1-5-32-545:(OI)(CI)RX', '/inheritance:r' | Where-Object { $grants[0].doi_so -notcontains $_ }).Count -eq 0
    }
    Ca 'dk_chay_dang_ky_lai_tren_ban_cai_cu' {
        # Đúng ca đã chết trên VM 31-10-2026 (rc=6 'Access to the path …requirements.txt is denied'): đăng ký lại khi đã có bản cài.
        $k = Invoke-DangKyGia 'ban-cu'
        $reset = @($k.su_kien | Where-Object { $_.loai -eq 'icacls' -and $_.doi_so -contains '/reset' })
        (& $dungLaiDung $k) -and $reset.Count -eq 1 -and $reset[0].doi_so[0] -match '[\\/]\*$' -and $reset[0].doi_so -contains '/L'
    }

    Ca 'dk_chay_sua_tep_dacl_rong_truoc_khi_chep' {
        $k = Invoke-DangKyGia 'dacl-rong'
        (& $dungLaiDung $k)
    }
    Ca 'dk_chay_reset_ca_cay_long_va_tep_an' {
        $k = Invoke-DangKyGia 'cay-long'
        $bad = @($k.acl.Values | ForEach-Object { Test-AclChiAdminGhi $_.Owner $_.Access })
        (& $dungLaiDung $k) -and $k.acl.Count -eq 9 -and $bad.Count -eq 0
    }
    Ca 'dk_chay_chep_du_ba_tep' { @($kSach.tep | Sort-Object) -join ',' -eq 'cap-nhat-cong-cu.ps1,cong_cu.yaml,requirements.txt' }
    Ca 'dk_chay_do_acl_moi_tep_sau_khi_chep' {
        # 1 thư mục + 3 tệp, và lần đo đầu tiên ĐỨNG SAU lần chép cuối cùng. (Bọc @(...).Count: `-not 0` là $true —
        # chỉ số 0 lọt ra từ Where-Object từng làm ca đối số tác vụ xanh dưới đột biến, đo 31-10-2026.)
        $ev = $kSach.su_kien; $do = @(0..($ev.Count - 1) | Where-Object { $ev[$_].loai -eq 'do_acl' })
        $chep = @(0..($ev.Count - 1) | Where-Object { $ev[$_].loai -eq 'chep' })
        $do.Count -eq 4 -and $chep.Count -eq 3 -and ($do | Measure-Object -Minimum).Minimum -gt ($chep | Measure-Object -Maximum).Maximum
    }
    Ca 'dk_chay_doi_so_tac_vu_day_du' {
        $h = $kSach.hanh_dong
        $h.Count -eq 2 -and -not ($h | Where-Object { $_.Execute -ne (Join-Path (Split-Path $kSach.cai_dat) 'PowerShell\7\pwsh.exe') }) -and
            @(0, 1 | Where-Object {
                $a = $h[$_].Argument; $pv = @('HeThong', 'NguoiDung')[$_]
                @("-PhamVi `"$pv`"", '-MayDich "MAY-GIA"', '-NlmVenv "D:\nlm venv\\"', '-VenvKho "D:\repo venv\\\\"', '-HomeCommander "D:\profile rieng"',
                  '-TaiKhoanNguoiDung "tlcommander"', '-TacVuCommander "CMD-RIENG"', '-ThuMucCongCu "', '-File "') | Where-Object { -not $a.Contains($_) }
            }).Count -eq 0 -and $kSach.tac_vu[0].ea -eq 'Stop' -and $kSach.tac_vu[0].chu.UserId -eq 'NT AUTHORITY\SYSTEM' -and $kSach.tac_vu[0].cai_dat.swa
    }
    Ca 'dk_chay_tu_choi_to_tien_cai_dat_la_lien_ket' {
        $k = Invoke-DangKyGia 'pf-lien-ket'
        $k.loi -match 'reparse point' -and $k.tac_vu.Count -eq 0 -and @($k.su_kien | Where-Object loai -in 'icacls', 'chep').Count -eq 0
    }
    Ca 'dk_chay_tu_choi_cai_dat_la_lien_ket' {
        $k = Invoke-DangKyGia 'cai-dat-lien-ket'
        $k.loi -match 'reparse point' -and $k.tac_vu.Count -eq 0 -and @($k.su_kien | Where-Object loai -in 'icacls', 'chep').Count -eq 0
    }
    Ca 'dk_chay_tu_choi_acl_sai' { $k = Invoke-DangKyGia 'acl-sai'; $k.loi -like 'ACL *' -and $k.tac_vu.Count -eq 0 }
    Ca 'dk_chay_tu_choi_bam_lech' { $k = Invoke-DangKyGia 'bam-lech'; $k.loi -match 'lệch băm nguồn' -and $k.tac_vu.Count -eq 0 }
} finally {
    foreach ($kv in $cuCauHinh.GetEnumerator()) { Set-Variable -Name $kv.Key -Value $kv.Value -Scope Script }
    $env:ProgramFiles = $pfCu; $env:COMPUTERNAME = $cuMay
}

$dat = @($Ca.Values | Where-Object { $_ }).Count
Write-Host "cap-nhat-cong-cu tests: $dat/$($Ca.Count) ca QUA"
exit $(if ($dat -eq $Ca.Count) { 0 } else { 1 })
