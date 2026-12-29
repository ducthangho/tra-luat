import sys,types,time; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); import don_rac as D
# T3: do_neo.py THU_MUC_OPS THU_MUC_LAM; THU_MUC_LAM có g (kho gương bare, đủ refs/heads và refs/tags, có tệp don-rac-guong.json) và c (clone đầy đủ)
R=Path(sys.argv[2]); n=[0]; goc=D.chay
def dem(*a,**k): n[0]+=1; return goc(*a,**k)
D.chay=dem; t=time.time(); print(sys.argv[1],D.neo_may_chu(types.SimpleNamespace(g=R/'g'),R/'c',False,None),'git x',n[0],round(time.time()-t,1),'giay')
