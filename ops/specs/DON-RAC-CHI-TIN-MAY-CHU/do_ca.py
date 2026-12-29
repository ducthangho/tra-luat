import sys,os,subprocess; from concurrent.futures import ThreadPoolExecutor
k=os.path.abspath(sys.argv[1]); sys.dont_write_bytecode=True; sys.path.insert(0,k+'/ops'); import don_rac_test as T
r=lambda c:(c,subprocess.run([sys.executable,'-B','ops/don_rac_test.py','--mot-ca',c],cwd=k,capture_output=True,text=True))
with ThreadPoolExecutor(3) as e: q=list(e.map(r,T.CA))
print('CA',sum(p.returncode==0 for _,p in q),'/',len(q)); [print(c,p.returncode,p.stdout[-300:]) for c,p in q if p.returncode]
