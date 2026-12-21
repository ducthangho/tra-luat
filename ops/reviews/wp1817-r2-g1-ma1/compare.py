"""Run from the chosen checkout, using an isolated harness instance and synthetic inputs."""
import contextlib,io,json,sys,subprocess,os
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path('.claude/dev').resolve()))
import launcher_test as m
def report(key,fn):
 log=io.StringIO()
 try:
  with contextlib.redirect_stderr(log): result=fn()
 except Exception as exc:result=[type(exc).__name__,str(exc)]
 print(json.dumps([key,result,log.getvalue()],ensure_ascii=True))
def fake(i):
 def run(cmd,**kw):
  path,nonce=kw['input'].splitlines()
  r=dict(nonce=nonce,ten=cmd[-1],loai='qua')
  if i=='os':raise OSError('fixture')
  if i=='timeout':raise subprocess.TimeoutExpired(['test'],5,stderr=b'MemoryError')
  if i=='sp':raise subprocess.SubprocessError('fixture')
  if i=='val':raise ValueError('fixture')
  if i=='root':r=[]
  if i=='nonce':r['nonce']='bogus'
  if i=='name':r['ten']='bogus'
  if i=='kind':r['loai']='bogus'
  if i in ['qua','giet','loi','bo_qua']:r['loai']=i
  if i!='missing':Path(path).write_bytes({'json':b'[','utf':b'\xff'}.get(i,json.dumps(r).encode()))
  return subprocess.CompletedProcess(cmd,1,'fake','MemoryError')
 return run
for i in 'os timeout sp val root nonce name kind json utf missing qua giet loi bo_qua'.split():
 with patch.object(m.subprocess,'run',side_effect=fake(i)):report(i,lambda:m.cham_lap_ca(Path('.'),'fixture'))
for exists in (False,True):
 for a in (0,1,OSError('fixture'),subprocess.TimeoutExpired('cmd',1),ValueError('fixture'),subprocess.SubprocessError('fixture')):
  for b in (0,1,OSError('fixture'),subprocess.TimeoutExpired('cmd',1),ValueError('fixture'),subprocess.SubprocessError('fixture')):
   def step(x):return subprocess.CompletedProcess([],x,b'',b'') if type(x) is int else x
   with patch.object(Path,'exists',return_value=exists),patch.object(m.subprocess,'run',side_effect=[step(a),step(b)]) as mock:
    report([exists,str(a),str(b)],lambda:[str(m._r345_venv(Path('fixture'))),mock.call_count])
