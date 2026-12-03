import copy, importlib.util, json, sys
from pathlib import Path
BASE=Path(sys.argv[1])
sp=importlib.util.spec_from_file_location('fx', BASE/'ops/canh_tuoi_audit_test.py')
t=importlib.util.module_from_spec(sp); sp.loader.exec_module(t)
M=t.M
definition = next(s['gia_tri'] for c in json.loads(t.F_BYTE)['ca'] for s in c.get('sua') or []
  if s['duong']=='/dinh_danh_definition' and isinstance(s.get('gia_tri'),dict) and s['gia_tri'].get('trang_thai')=='not_measured')
def g4():
    g=t.gh('vang','vang')
    for rid,fr in ((10,t.F0),(20,t.F0),(30,t.P0),(40,t.P0)):
        t.them(g,rid,fr,'dat',att=2 if rid==20 else 1)
    g.luot[20]['bn']['dinh_danh_definition']=copy.deepcopy(definition)
    t.dat_goi(g,g.luot[20],[('bien_nhan_audit.json',t.bn_byte(g.luot[20]))])
    return g
kwb=lambda: dict(khung_dau=t.viet(t.P0-t.TD(days=14)), dong_tay={t.viet(t.P0-t.TD(days=7)):'dong thu cong'})
orig=M._phan_luot
def tiem(n):
    k=[0]
    def f(*a,**kw):
        k[0]+=1
        if k[0]==n: raise t.LoiTiem('tiem')
        return orig(*a,**kw)
    return f
for ten,kw in (('F4a',{}),('F4b',None)):
    for n in (0,3):
        g=g4(); kw2=kwb() if kw is None else {}
        M._phan_luot = tiem(n) if n else orig
        try:
            rc,bc,nk=t.luot_wd(g,**kw2)
        finally:
            M._phan_luot=orig
        print(ten,'tiem',n,'rc',rc,t.S(bc),bc['ma_chi_tiet'],'sha',bc['sha_audit'] and bc['sha_audit'][:4],bc['dong_den_truoc'],'->',bc['dong_den'],'ghi',bc['ghi'],'PATCH',t.dem(nk,'PATCH'),'POST',t.dem(nk,'POST'))
        if n==0 and ten=='F4a': print(' keys',sorted(bc)); print(' rec30',json.dumps(t.lu_bc(bc,30),ensure_ascii=False)); print(' rec20',json.dumps(t.lu_bc(bc,20),ensure_ascii=False)); print(' frame', {k:sorted(v) for k,v in bc['khung'].items()})
        if n==0 and ten=='F4b': print(' khung', json.dumps({k:{kk:(vv if kk!='luot' else [r['id'] for r in vv]) for kk,vv in v.items()} for k,v in bc['khung'].items()},ensure_ascii=False))
print('LoiTiem', t.LoiTiem.__module__, t.LoiTiem.__qualname__)
