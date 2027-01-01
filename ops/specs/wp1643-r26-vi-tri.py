"""Dot bien theo vi tri cho ops/ban_giao.py, wp1643 r26.
U: xoa moi dau da ghi ngay truoc tung cau lenh. M: ghi dau som cho `wire` dang cam. A: sua tung truong cua tung phan hoi.
Dung tren Linux: python3 -B vi-tri.py <kho co ops/> <thu muc tam> <phan> <so phan>. In DAT, rc 0 khi doi chung xanh va khong dot bien nao song ngoai danh sach BO."""
import ast,sys,subprocess,shutil,copy,os
from pathlib import Path
U,W,i,n=Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); src=(U/'ops/ban_giao.py').read_text(); base=ast.parse(src)
if not 0<=i<n<=100: sys.exit('phan sai: khong do gi')
# Cau lenh ma `post` khong di qua sau khi da ghi dau: xoa dau o day khong xoa gi. Khoa: ham, hoac (ham, doan dau cau lenh).
BO={'persist':'post khong co inbox','record_path':'chi persist va inbox goi','inbox':'lenh inbox khong ghi dau','_store':'chi inbox va thu vien goi',
 'reconcile':'loi goi thu vien, khong co receipt','fetch':'loi goi thu vien, khong co receipt','post':'loi goi thu vien, khong co receipt',
 ('main','header = {k:'):'lenh prepare',('main','wire = pack('):'lenh prepare',('main','freeze(a.out'):'lenh prepare, reconcile',('main','return receipt('):'lenh prepare',
 ('main','wire = Path(a.envelope)'):'lenh receive',('main','return {**persist'):'lenh receive',('main','return target.inbox'):'lenh inbox',
 ('main',"require(found, 'delivery"):'lenh reconcile',('main','wire, fact, get_resp'):'lenh reconcile',('main','responses = [get_resp]'):'lenh reconcile',
 ('scan',"matched = row['user']"):'chi khi inbox quet moi su kien',
 ('_reconcile','for obs in observations'):'post khong co inbox',('_reconcile','try:\n    persist(store'):'post khong co inbox',('_reconcile','persist(store'):'post khong co inbox',('_reconcile','pass'):'post khong co inbox'}
HELP='''
_G = {'r': None, 'd': []}
def _U():
    for d in {*_G['d']}:
        try: os.unlink(d)
        except OSError: pass
def _M(w):
    if _G['r'] is not None and isinstance(w, str):
        try: mark_sent(_G['r'], w)
        except (ValueError, OSError): pass
'''
def chen(t):
    b=t.body; k=next(z for z,x in enumerate(b) if isinstance(x,ast.FunctionDef)); b[k:k]=ast.parse(HELP).body; co=0
    for x in ast.walk(t):
        if isinstance(x,ast.FunctionDef) and x.name=='receipt_path':
            z=x.body.pop(); x.body+=[ast.Assign([ast.Subscript(ast.Name('_G',ast.Load()),ast.Constant('r'),ast.Store())],z.value),*ast.parse("return _G['r']").body]; co+=1
        if isinstance(x,ast.FunctionDef) and x.name=='mark_sent': x.body[-1:]=ast.parse("p = delivery_dir(receipt_path, digest(data)) / 'sent'\n_G['d'].append(p)\nreturn freeze(p, data)").body; co+=1
    if co!=2: sys.exit('HONG: khong thay receipt_path hay mark_sent')
def vt(t):
    out=[]
    for f in ast.walk(t):
        if isinstance(f,ast.FunctionDef) and f.name not in ('mark_sent','delivery_dir','freeze','_fsync_path','digest','canonical','receipt_path','require','identifier','positive'):
            for p in ast.walk(f):
                for a in ('body','orelse','finalbody'):
                    L=getattr(p,a,None)
                    if isinstance(L,list) and L and isinstance(L[0],ast.stmt): out+=[(f,L,k) for k in range(len(L))]
    return out
def bo(f,s):
    u=ast.unparse(s)
    return BO.get(f.name) or next((v for k,v in BO.items() if isinstance(k,tuple) and k[0]==f.name and u.startswith(k[1])),None)
V=vt(base); CA=[]; BQ=[]
GHI,=[x.end_lineno for x in ast.walk(base) if isinstance(x,ast.Expr) and ast.unparse(x).startswith('require(mark_sent(')]
for k,(f,L,z) in enumerate(V):
    ly=bo(f,L[z]); (BQ.append((f.name,L[z].lineno,ast.unparse(L[z])[:60],ly)) if ly else CA.append(('U',k)))
    dau=[0]*('wire' in {a.arg for a in f.args.args}) or [y.lineno for y in ast.walk(f) if isinstance(y,ast.Name) and y.id=='wire' and isinstance(y.ctx,ast.Store) and (f.name!='main' or 'get_resp' in src.split(chr(10))[y.lineno-1])]
    if not dau or L[z].lineno<=min(dau): continue  # `wire` chua co gia tri, hoac lenh khong co receipt
    lm=f.name=='_post' and L[z].lineno>GHI and 'dau da duoc ghi truoc do, ghi lai khong doi gi' or (f.name in ('post','scan') and ly)
    BQ.append((f.name,L[z].lineno,'[M] '+ast.unparse(L[z])[:60],lm)) if lm else CA.append(('M',k))
FI={'method':"'X'",'endpoint':"'x'",'raw':"b'{}'",'rc':'7','at':"'2099-01-01T00:00:00Z'"}
DC=[("return got._replace(value=strict(got.raw.decode()))","got._replace(value=strict(got.raw.decode()))"),("got.rc}', got)","got"),("empty gh api response', got)","got"),("{exc}', got)","got"),
 ("save_attempt(where, [exc.response])","exc.response"),("save_attempt(where, [posted])","posted"),("found[1], [found[2]]","found[2]"),("found[1], [posted, found[2]]","posted"),("found[1], [posted, found[2]]","found[2]"),("responses = [get_resp]","get_resp")]
for d,x in DC:
    if src.count(d)!=1: sys.exit(f'HONG: khong thay dung mot cho {d!r}')
CA+=[('A',(a,f)) for a in range(len(DC)) for f in FI]
def lam(o,k):
    if o=='A':
        (d,x),f=DC[k[0]],k[1]; p=d.rindex(x); return src.replace(d,d[:p]+x+f'._replace({f}={FI[f]})'+d[p+len(x):]),f'{d!r} {f}'
    t=copy.deepcopy(base); f,L,z=vt(t)[k]; mo=f'{f.name}:{L[z].lineno} {ast.unparse(L[z])[:90]!r}'
    L.insert(z,ast.parse('_U()' if o=='U' else "_M(locals().get('wire'))").body[0]); chen(t); return ast.unparse(ast.fix_missing_locations(t)),mo
D=W/f'z{i}'; shutil.copytree(U,D,symlinks=True,ignore=shutil.ignore_patterns('__pycache__')); xau=[]; dem=0
def chay(s):
    (D/'ops/ban_giao.py').write_text(s); return subprocess.run([sys.executable,'-B','ops/ban_giao_test.py','-f'],cwd=D,capture_output=True,text=True,timeout=120,env={**os.environ,'TMPDIR':'/dev/shm'})
try:
    t=copy.deepcopy(base); chen(t); c=chay(ast.unparse(ast.fix_missing_locations(t)))
    if c.returncode: xau.append('DOI_CHUNG')
    for q,(o,k) in enumerate(CA):
        if q%n!=i: continue
        s,mo=lam(o,k); r=chay(s); dem+=1
        if r.returncode==0: print('SONG',o,mo,flush=True); xau.append(mo)
        elif 'FAILED (' not in r.stderr: print('KHONG_RO',o,mo,r.stderr[-160:],flush=True); xau.append(mo)
finally: shutil.rmtree(D)
if i==0: print('BO QUA',len(BQ),*(f'  {a}:{b} {c!r}: {d}' for a,b,c,d in BQ),sep='\n')
print('so dot bien',dem,'tong',len(CA)); print('DAT' if dem and not xau else f'HONG {xau[:5]}'); sys.exit(not dem or bool(xau))
