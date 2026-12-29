#!/usr/bin/env python3
"""T4 của DS1899-TINH-GIET-CHO-PHEP-2. cai_loi.py KHO i/N KIEU TEP: chèn một lệnh `raise` vào đầu từng hàm sản phẩm có tên trong TEP, chạy 12 ca ds1899,
in ca nào ra GIET. Dòng cuối `XAU 0 / n` là đạt. KIEU: EX IO VE AS SE KE UH AT YE."""
import sys,os,re,ast,tempfile
from pathlib import Path
kho=sys.argv[1]; a=sys.argv[2:]; sys.path.insert(0,kho+'/.claude/dev'); os.chdir(kho); sys.argv=['x']
import packet_loop_test as T
goc=T.CANONICAL.read_text(encoding='utf-8'); L=goc.splitlines(True)
fs={}
dau=lambda x: min([x.lineno]+[y.lineno for y in getattr(x,'decorator_list',[])])
for n in ast.parse(goc).body:
    if isinstance(n,ast.FunctionDef):
        b=n.body[0]
        if b.lineno>n.lineno and n.body: fs[n.name]=(dau(b) if not(isinstance(b,ast.Expr) and isinstance(getattr(b,'value',None),ast.Constant) and len(n.body)>1) else dau(n.body[1]))
ca={t for t,_ in T.CASES if t.startswith('ds1899_') and t!='ds1899_tu_kiem'}
def viet(md,chen):
    md.mkdir(); M=L[:]
    for ln,c in sorted(chen,reverse=True): M.insert(ln-1,'    '+c+'\n')
    (md/'packet_loop.py').write_text(''.join(M),encoding='utf-8',newline='\n'); (md/'launcher.py').write_bytes((T.HERE/'launcher.py').read_bytes()); return md/'packet_loop.py'
with tempfile.TemporaryDirectory(prefix='s2_') as d:
    d=Path(d)
    if a[0]=='cham':
        lg=d/'lg'; sc=viet(d/'c',[(ln,f'__import__("os").close((lambda f:(__import__("os").write(f,b"{n}\\n"),f)[1])(__import__("os").open({str(lg)!r},1025|64)))') for n,ln in fs.items()])
        r=T.chay_suite(sc,d/'c',chi_chay=ca); print({k:str(v)[:120] for k,v in r.items() if v is not None},file=sys.stderr)
        print('\n'.join(sorted(set(lg.read_text().split())))); sys.exit()
    i,n=map(int,a[0].split('/')); ds=[x for x in Path(a[2]).read_text().split()][i::n]; xau=0
    K={'EX':'raise Exception("cai")','IO':'raise __import__("decimal").InvalidOperation("cai")','VE':'raise ValueError("cai")','AS':'raise AssertionError("cai")','SE':'raise SystemExit(2)','UH':'raise TypeError("unhashable type: \'dict\'")','KE':'raise KeyError("cai")','AT':'raise AttributeError("cai")','YE':'raise __import__("subprocess").CalledProcessError(9,"cai")'}[a[1]]
    for j,h in enumerate(ds):
        try: r=T.chay_suite(viet(d/str(j),[(fs[h],K)]),d/str(j),chi_chay=ca)
        except SystemExit as ex: print(h,a[1],'CA BO TEST THOAT rc',ex.code,'- khong cap GIET'); continue   # san pham goi trong tien trinh
        pl={t:T._phan_loai_giet(v) for t,v in r.items()}
        g=[(t,str(r[t])[:230]) for t in pl if pl[t]=='GIET']; xau+=bool(g); print(h,a[1],'GIA',sum(v=='TIN_DUNG_GIA' for v in pl.values()),'SONG',sum(v=='SONG' for v in pl.values()),'GIET',g,flush=True)
    print('XAU',xau,'/',len(ds))
