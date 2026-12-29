import sys,os; from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True; k=os.path.abspath(sys.argv[1]); os.chdir(k); sys.path.insert(0,k+'/ops'); import don_rac_test as T
def m(x): return x[0],T.chay_dot_bien(*x[:5])[0],(x[5] if len(x)>5 else 'GIET')
with ThreadPoolExecutor(6) as e: kq=list(e.map(m,[*T.DOT_BIEN,*T.TU_KIEM]))
n=len(T.DOT_BIEN); print('DOT BIEN',sum(a[1]=='GIET' for a in kq[:n]),'/',n,'TU KIEM',sum(a[1]==a[2] for a in kq[n:]),'/',len(kq)-n); print([a for a in kq if a[1]!=a[2]])
