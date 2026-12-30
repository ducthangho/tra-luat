import sys,os,subprocess,json,time; from concurrent.futures import ThreadPoolExecutor
k,ra,n=os.path.abspath(sys.argv[1]),sys.argv[2],int(sys.argv[3]); sys.dont_write_bytecode=True; os.chdir(k); sys.path.insert(0,os.path.join(k,'ops')); import don_rac_test as T
for x in (sys.stdout,sys.stderr): x.reconfigure(encoding='utf-8',errors='replace')
t=time.time()
def c(x):
    p=subprocess.run([sys.executable,'-B','ops/don_rac_test.py','--mot-ca',x],cwd=k,capture_output=True); return x,p.returncode,(p.stdout+p.stderr).decode('utf-8','replace')[-600:]
def m(x):
    try: h,ct=T.chay_dot_bien(*x[:5])
    except Exception as e: h,ct='LOI',repr(e)
    return x[0],h,(x[5] if len(x)>5 else 'GIET'),ct[-300:]
with ThreadPoolExecutor(n) as e:
    ca=list(e.map(c,T.CA)); print('CA',sum(r==0 for _,r,_ in ca),'/',len(ca),int(time.time()-t),flush=True)
    for x in ca:
        if x[1]: print(' DO',x[0],x[1],x[2][-250:].replace('\n',' | '),flush=True)
    B=[x for x in T.DOT_BIEN if sys.argv[4]=='du' or sys.argv[4]=='tt' and x[0].startswith('r2162')]; K=[x for x in T.TU_KIEM if sys.argv[4]=='du' or sys.argv[4]=='tt' and x[0].startswith('r2162')]
    kq=list(e.map(m,[*B,*K]))
d=len(B); print('DOT BIEN',sum(a[1]=='GIET' for a in kq[:d]),'/',d,'TU KIEM',sum(a[1]==a[2] for a in kq[d:]),'/',len(kq)-d,int(time.time()-t))
for a in kq:
    if a[1]!=a[2]: print(' LECH',a[0],a[1],a[2],a[3][-160:].replace('\n',' | '))
json.dump({'ca':ca,'db':kq},open(ra,'w',encoding='utf-8'),ensure_ascii=False)
