import sys,os,subprocess
from pathlib import Path
kho=Path(sys.argv[1]); m=sys.argv[2]; os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.path.insert(0,str(kho/'.claude/dev')); import packet_loop_test as T
f=kho/'.claude/dev/packet_loop_test.py'; goc=f.read_bytes(); s=goc.decode()
tim,thay,dich=T.MUTANTS[m]
for a,b in T._cap_thay_the(tim,thay): print('khop',s.count(a)); s=s.replace(a,b,1)
import tempfile,shutil
d=Path(tempfile.mkdtemp(prefix='tm_')); 
subprocess.run(['git','clone','-q','--shared',str(kho),str(d/'k')],check=True,env={**os.environ,'GIT_CONFIG_GLOBAL':os.devnull}); d=d/'k'; (d/'.claude/dev/packet_loop_test.py').write_text(s,encoding='utf-8',newline='\n')
code="import sys,tempfile;from pathlib import Path;sys.path.insert(0,'.claude/dev');sys.argv=['x'];import packet_loop_test as T;r=T.chay_suite(T.CANONICAL,Path(tempfile.mkdtemp()),{'ds1899_tu_kiem_sap'});print({k:(T._phan_loai_giet(v),str(v)[:260]) for k,v in r.items()})"
p=subprocess.run([sys.executable,'-W','ignore','-c',code],cwd=d,capture_output=True,text=True); print(m,p.stdout[-600:],p.stderr[-400:])
