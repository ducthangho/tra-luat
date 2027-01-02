"""Mỗi phép thử thay một chỗ của ops/don_rac_chay_may.ps1 rồi chạy r2244k; ca phải đỏ. Dùng: PATH có pwsh, python3 ma-tran-r2.py <checkout T>; in `XONG 30`, không dòng `***`."""
import os,sys,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
P=os.path.abspath(sys.argv[1]); TAM=tempfile.mkdtemp(); b=open(P+'/ops/don_rac_chay_may.ps1',encoding='utf-8').read(); CA='r2244k_lich_chay_ban_trong_kho'
G="    & python @Dong 2>&1"; F="    Ghi \"cong cu $(& git -C $Cc rev-parse HEAD)\"\n"
DS=[
 ('nha_khoa_khong',"[IO.File]::WriteAllText($t, '') } }","$null = 1 } }"),
 ('khong_lay_khoa',"[IO.File]::WriteAllText($t, \"$Toi`t$bd`t$kt`tlich don rac may`t$bd\"); ",""),
 ('kho_cung_ap_dung',"if ($Go) { $Dong += '--ap-dung' }","$Dong += '--ap-dung'"),
 ('that_khong_ap_dung',"if ($Go) { $Dong += '--ap-dung' }",""),
 ('kho_cung_lay_khoa',"    if ($Go) {\n        $bd","    if ($true) {\n        $bd"),
 ('loi_git_thanh_ngoai_le','$PSNativeCommandUseErrorActionPreference = $false','$null = $false'),
 ('moc_cuoi_luot',"-lt $MocCu }","-lt [DateTime]::UtcNow.AddDays(-90) }"),
 ('khong_don_nhat_ky',"-lt $MocCu }","-lt $MocCu -and $false }"),
 ('vang_lich_thi_hong',"$Lech = -not (Test-Path -LiteralPath $Moi -PathType Leaf)","$Lech = $false"),
 ('bo_goc_phan_sot',"if ($d.LinkType -or ","if ($d.LinkType -or $d.Name.StartsWith('.dang-xoa-') -or "),
 ('bo_ma_clone',"$Ch.remote $Cc; $RcTai = $LASTEXITCODE }","$Ch.remote $Cc; $RcTai = 0 }"),
 ('bo_ma_reset',"FETCH_HEAD; $RcTai = $LASTEXITCODE }","FETCH_HEAD }"),
 ('thu_bon_lan',"if ($lan -ge 3)","if ($lan -ge 4)"),
 ('thu_lai_im_lang',"        Ghi \"$loi, thu lai sau $Nghi giay\"\n",""),
 ('tai_hong_van_chay',"if ($lan -ge 3) { throw $loi }","if ($lan -ge 3) { break }"),
 ('cong_cu_tren_may',"(Join-Path $Cc 'ops/don_rac.py'), 'may'","(Join-Path $Goc 'don_rac.py'), 'may'"),
 ('lech_thi_dung',"    if ($Lech) { Ghi","    if ($Lech) { throw 'lech' }\n    if ($Lech) { Ghi"),
 ('lech_khong_ghi',"    if ($Lech) { Ghi 'CANH BAO: chay-may.ps1 tren may khac ops/don_rac_chay_may.ps1 trong kho, can chep lai' }\n",""),
 ('lech_de_ma_loi',"if ($Lech -and $Rc -eq 0) { $Rc = 5 }","if ($Lech) { $Rc = 5 }"),
 ('bao_lech_luon',"$Lech = -not (Test-Path -LiteralPath $Moi -PathType Leaf)","$Lech = $true"),
 ('bom_la_lech',"[IO.File]::ReadAllText($_).Replace","[Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes($_)).Replace"),
 ('bo_goc_thuong',"if ($con.Count) { $GocClone.Add($d.FullName) }",""),
 ('bo_goc_goc',"        $GocClone.Add($g)\n",""),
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
