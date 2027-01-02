"""Mỗi phép thử thay một chỗ của ops/don_rac_chay_may.ps1 rồi chạy r2244k; ca phải đỏ. Dùng: PATH có pwsh, python3 ma-tran-r3.py <checkout T>; in `XONG 39`, không dòng `***`."""
import os,sys,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
P=os.path.abspath(sys.argv[1]); TAM=tempfile.mkdtemp(); b=open(P+'/ops/don_rac_chay_may.ps1',encoding='utf-8').read(); CA='r2244k_lich_chay_ban_trong_kho'
G="    & python @Dong 2>&1"; F="    Ghi \"cong cu $Ma\"\n"
DS=[
 ('nha_khoa_khong',"[IO.File]::WriteAllText($t, '') } }","$null = 1 } }"),
 ('khong_lay_khoa',"[IO.File]::WriteAllText($t, \"$Toi`t$bd`t$kt`tlich don rac may`t$bd\"); ",""),
 ('kho_cung_ap_dung',"if ($Go) { $Dong += '--ap-dung' }","$Dong += '--ap-dung'"),
 ('that_khong_ap_dung',"if ($Go) { $Dong += '--ap-dung' }",""),
 ('kho_cung_lay_khoa',"    if ($Go) {\n        $bd","    if ($true) {\n        $bd"),
 ('bo_goc_phan_sot',"if ($d.LinkType -or ","if ($d.LinkType -or $d.Name.StartsWith('.dang-xoa-') -or "),
 ('hoi_kho_theo_van_hoa',"-not [string]::Equals(\"$Kg\", '.git', [StringComparison]::Ordinal)","\"$Kg\" -cne '.git'"),
 ('hoi_kho_bo_qua_dong_thua',"[string]::Equals(\"$Kg\",","[string]::Equals(@($Kg)[0],"),
 ('kho_con_la_tep',"$Muc -match '^100'","$Muc"),
 ('kho_con_la_lich',"$Lech = -not $Co.Contains('ops/don_rac_chay_may.ps1')","$Lech = -not ($Muc -like '*ops/don_rac_chay_may.ps1')"),
 ('khong_hoi_kho',"-not [string]::Equals(\"$Kg\", '.git', [StringComparison]::Ordinal)","$false"),
 ('hoi_kho_sau_khi_tai',"            if (-not $RcTai -and -not [string]::Equals(\"$Kg\", '.git', [StringComparison]::Ordinal)) { $RcTai = 128; Ghi \"cong-cu/.git khong dung duoc, git chon $Kg\" }   # không ghi vào kho khác\n            if (-not $RcTai) { & git -C $Cc fetch -q --depth 1 origin master; $RcTai = $LASTEXITCODE }\n","            if (-not $RcTai) { & git -C $Cc fetch -q --depth 1 origin master; $RcTai = $LASTEXITCODE }\n            if (-not $RcTai -and -not [string]::Equals(\"$Kg\", '.git', [StringComparison]::Ordinal)) { $RcTai = 128 }\n"),
 ('bo_ma_clone',"$Ch.remote $Cc; $RcTai = $LASTEXITCODE }","$Ch.remote $Cc; $RcTai = 0 }"),
 ('bo_ma_reset',"FETCH_HEAD; $RcTai = $LASTEXITCODE }","FETCH_HEAD }"),
 ('tien_to_la_tep',"if (-not $Co.Contains($x))","if (-not ($Co -like \"$x*\"))"),
 ('chi_kiem_boc',"'ops/don_rac_may_boc.py', 'ops/don_rac.py') {","'ops/don_rac_may_boc.py') {"),
 ('chi_kiem_cong_cu',"'ops/don_rac_may_boc.py', 'ops/don_rac.py') {","'ops/don_rac.py') {"),
 ('lich_tien_to',"$Lech = -not $Co.Contains('ops/don_rac_chay_may.ps1')","$Lech = -not ($Co -like 'ops/don_rac_chay_may.ps1*')"),
 ('thu_bon_lan',"if ($lan -ge 3)","if ($lan -ge 4)"),
 ('thu_lai_im_lang',"        Ghi \"$loi, thu lai sau $Nghi giay\"\n",""),
 ('tai_hong_van_chay',"if ($lan -ge 3) { throw $loi }","if ($lan -ge 3) { break }"),
 ('cong_cu_tren_may',"(Join-Path $Cc 'ops/don_rac.py'), 'may'","(Join-Path $Goc 'don_rac.py'), 'may'"),
 ('lech_thi_dung',"    if ($Lech) { Ghi","    if ($Lech) { throw 'lech' }\n    if ($Lech) { Ghi"),
 ('lech_khong_ghi',"    if ($Lech) { Ghi 'CANH BAO: chay-may.ps1 tren may khac ops/don_rac_chay_may.ps1 trong kho, can chep lai' }\n",""),
 ('lech_de_ma_loi',"if ($Lech -and $Rc -eq 0) { $Rc = 5 }","if ($Lech) { $Rc = 5 }"),
 ('bao_lech_luon',"$Lech = -not $Co.Contains('ops/don_rac_chay_may.ps1')","$Lech = $true"),
 ('bom_la_lech',"[IO.File]::ReadAllText($_).Replace","[Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes($_)).Replace"),
 ('bo_goc_thuong',"if ($con.Count) { $GocClone.Add($d.FullName) }",""),
 ('bo_goc_goc',"        $GocClone.Add($g)\n",""),
 ('ghi_kho_cha',F,F+"    $null = & git -C $Goc update-ref refs/heads/la $(& git -C $Goc hash-object -t tree -w /dev/null) 2>&1\n"),
 ('hong_git_ghi_cha',"        if ($lan -ge 3) { throw $loi }","        [IO.File]::WriteAllText((Join-Path $Goc '.git/FETCH_HEAD'), 'x')\n        if ($lan -ge 3) { throw $loi }"),
 ('ghi_kho_ngoai',"        if ($lan -ge 3) { throw $loi }","        if (Test-Path (Join-Path $Cc '.git') -PathType Leaf) { & git -C $Cc update-ref -d HEAD }\n        if ($lan -ge 3) { throw $loi }"),
 ('bien_nhan_vang_ma_0',"if ($Rc -eq 0) { $Rc = 4 }",""),
 ('nuot_ma_python',"    $Rc = $LASTEXITCODE\n    if (-not","    $Rc = 0\n    if (-not"),
 ('khoa_hong_coi_la_ranh',"    return $true   # không đọc","    return $false   # không đọc"),
 ('khoa_het_han_van_doi',"{ return $han -gt [DateTimeOffset]::UtcNow }","{ return $true }"),
 ('khong_ghi_sha',F,''),
 ('bo_khoa_nguoi_khac',"while (@($TepKhoa | Where-Object { Khoa-Cua-Nguoi-Khac $_ }).Count)","while ($false)"),
 ('go_khoa_nguoi_khac','.StartsWith("$Toi`t")) {','.Length) {'),
]
v=[]
for n,a,c in DS:
    assert b.count(a)==1,(n,b.count(a)); f=f'{TAM}/lich_{n}.ps1'; open(f,'w',encoding='utf-8').write(b.replace(a,c)); v.append((n,f))
def ch(x):
    try: r=subprocess.run([sys.executable,'-B','ops/don_rac_test.py','--mot-ca',CA],cwd=P,env=dict(os.environ,DON_RAC_CHAY=x[1]),capture_output=True,text=True,timeout=150)
    except subprocess.TimeoutExpired: return x[0],'QUA_GIO',''
    return x[0],r.returncode,(r.stdout+r.stderr).strip()[:170].replace('\n',' ')
if len(sys.argv)>3: v=v[int(sys.argv[3])::int(sys.argv[2])]     # chia phần: <checkout T> <số phần> <phần thứ>
with ThreadPoolExecutor(5) as e:
    for n,rc,o in e.map(ch,v): print('OK ' if rc==3 else '***',n,rc,o,flush=True)
print('XONG',len(v))
