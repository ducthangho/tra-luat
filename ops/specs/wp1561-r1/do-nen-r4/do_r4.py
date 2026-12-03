import copy, importlib.util, json, sys, hashlib
from pathlib import Path
BASE=Path(sys.argv[1])
sp=importlib.util.spec_from_file_location('fx', BASE/'ops/canh_tuoi_audit_test.py')
t=importlib.util.module_from_spec(sp); sp.loader.exec_module(t); M=t.M
definition = next(s['gia_tri'] for c in json.loads(t.F_BYTE)['ca'] for s in c.get('sua') or []
  if s['duong']=='/dinh_danh_definition' and isinstance(s.get('gia_tri'),dict) and s['gia_tri'].get('trang_thai')=='not_measured')
def g4(kieu10='dat'):
    g=t.gh('vang','vang')
    for rid,fr,k in ((10,t.F0,kieu10),(20,t.F0,'dat'),(30,t.P0,'dat'),(40,t.P0,'dat')):
        t.them(g,rid,fr,k,att=2 if rid==20 else 1)
    g.luot[20]['bn']['dinh_danh_definition']=copy.deepcopy(definition)
    t.dat_goi(g,g.luot[20],[('bien_nhan_audit.json',t.bn_byte(g.luot[20]))])
    return g
H=lambda o: hashlib.sha256(json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
rc,bc,nk=t.luot_wd(g4('do'))
print('F4a-do', rc, t.S(bc), bc['sha_audit'], bc['dong_den_truoc'],'->',bc['dong_den'], bc['nghia_vu'], 'ghi', bc['ghi'])
print(' khung', json.dumps({k:{'gop':v['gop'],'ids':[r['id'] for r in v['luot']]} for k,v in bc['khung'].items()}))
print(' rec10', json.dumps(t.lu_bc(bc,10)))
print(' sha bc', H(bc), 'sha khung', H(bc['khung'])[:16])
# base behaviour at injection points
def run_inject(name, fn_name, pred, gfun=g4, kw={}):
    orig=getattr(M,fn_name); k=[0]; state={'after_d1':False}
    def f(*a,**kw2):
        k[0]+=1
        if pred(k[0],a): raise t.LoiTiem('tiem')
        return orig(*a,**kw2)
    setattr(M,fn_name,f)
    try:
        rc,bc,nk=t.luot_wd(gfun(),**kw)
    except t.LoiTiem:
        print(name,'LAN RA'); return
    finally: setattr(M,fn_name,orig)
    print(name,'rc',rc,t.S(bc),bc['ma_chi_tiet'],'khung',json.dumps(bc['khung'])[:80],'PATCH',t.dem(nk,'PATCH'),'POST',t.dem(nk,'POST'))
# khung_cron calls trace
orig=M.khung_cron; calls=[]
def kc(x):
    calls.append(str(x)); return orig(x)
M.khung_cron=kc; t.luot_wd(g4()); M.khung_cron=orig
print('khung_cron calls', calls[:8], len(calls))
orig_l=M._liet_ke; seq=[]
def lk(c,url,*a):
    seq.append(('liet_ke',url.split('/repos/')[-1][:50],len(calls2))); return orig_l(c,url,*a)
calls2=[]
def kc2(x):
    calls2.append(str(x)); return orig(x)
M._liet_ke=lk; M.khung_cron=kc2; t.luot_wd(g4()); M._liet_ke=orig_l; M.khung_cron=orig
print('liet_ke seq', seq)
run_inject('O1a', '_phan_luot', lambda n,a: n==3)
run_inject('O11c_khung_cron_sau_d1', 'khung_cron', lambda n,a: n==seq[0][2]+1)
run_inject('O5do_t7_luot10', '_t7', lambda n,a: n==1, gfun=lambda: g4('do'))
run_inject('O2b_viet_d16', 'viet', lambda n,a: False)
