# dc5.py: chay o ban sao cay T. Bo tung ve cua bo loc; moi cau hinh dung MOT KHO NGOAI MOI, lap 3 lan.
# In: cau hinh | giu bo loc | bo ve cua nhom no : (kho ngoai doi?, ma thoat ca con)
import re,subprocess,sys,os,tempfile,runpy,concurrent.futures as c
from pathlib import Path
T='ops/don_rac_test.py'; goc=open(T).read(); m=runpy.run_path(T); g=m['g']
ve={'GIT_':('("GIT_", "DON_RAC_TEST_")','("DON_RAC_TEST_",)'),'MP':('("GIT_", "DON_RAC_TEST_")','("GIT_",)')}
for k,(a,b) in ve.items():
    assert goc.count(a)==1; open(f'ops/dc_{k}.py','w').write(goc.replace(a,b))
CH=[('GIT_','n01_so_tap_ten_va_sha',{'GIT_INDEX_FILE':'{n}/.git/index'}),('GIT_','n01_so_tap_ten_va_sha',{'GIT_DIR':'{n}/.git'}),
 ('GIT_','n01_so_tap_ten_va_sha',{'GIT_DIR':'{n}/.git','GIT_WORK_TREE':'{n}'}),('GIT_','n01_so_tap_ten_va_sha',{'GIT_OBJECT_DIRECTORY':'{n}/.git/objects'}),
 ('GIT_','n01_so_tap_ten_va_sha',{'GIT_TRACE':'{n}/vet'}),('MP','n07b_tag_tao_roi_xoa_lich',{'DON_RAC_TEST_CAS':'ops/y|{n}'}),
 ('MP','n07b_tag_tao_roi_xoa_lich',{'DON_RAC_TEST_PUSH_LOI':'1'}),('MP','n01_so_tap_ten_va_sha',{'DON_RAC_TEST_LS_DOI':'1'}),
 ('MP','n01_so_tap_ten_va_sha',{'DON_RAC_TEST_LS_THEM':'2'*40+'|refs/heads/ma'})]
def mot(v):
    nhom,ca,env,tep=v
    with tempfile.TemporaryDirectory(prefix='dc5_') as t:
        n=Path(t).resolve()/'ngoai'; g(t,'init','-q','-b','master',n); (n/'a').write_bytes(b'a\n'); g(n,'add','-A'); g(n,'commit','-qm','goc')
        anh=lambda:{p.relative_to(n).as_posix():p.read_bytes() for p in n.rglob('*') if p.is_file()}
        tr=anh(); r=subprocess.run([sys.executable,'-B',tep,'--mot-ca',ca],capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1',**{k:x.replace('{n}',str(n)) for k,x in env.items()}})
        sa=anh(); d=sorted(x for x in {*tr,*sa} if tr.get(x)!=sa.get(x)); return ('DOI' if d else 'giu')+f' rc={r.returncode}',d[:2],len(d)
viec=[(a,b,e,t) for a,b,e in CH for t in ([T]*3+[f'ops/dc_{a}.py']*3)]
with c.ThreadPoolExecutor(4) as ex: kq=list(ex.map(mot,viec))
print('| cau hinh | giu bo loc (3 lan) | bo ve cua nhom (3 lan) | tep doi |')
for i,(a,b,e) in enumerate(CH):
    x=kq[i*6:i*6+6]; print('|',' + '.join(e),'|',', '.join(y[0] for y in x[:3]),'|',', '.join(y[0] for y in x[3:]),'|',x[3][1],x[3][2],'|')
