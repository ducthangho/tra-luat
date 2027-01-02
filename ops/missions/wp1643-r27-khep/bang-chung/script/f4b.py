import sys,os,tempfile
from pathlib import Path
from unittest import mock
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]+'/ops'); import ban_giao as m, ban_giao_test as tt
T=tt.TransportTests(); T.setUp(); W=T.wire
for v in ('.\\C:r','./C:r','C:r','.\\X:r','{d}\\C:r'):
    d=Path(tempfile.mkdtemp(prefix='f4b')).resolve(); r=tt.Comments(); (d/'e').write_bytes(W.encode()); os.chdir(d); r.post(W)
    raw=m.canonical(m.Issue(r.repo,r.issue,[r.actor],r.api).fetch(1)[1]); g=v.format(d=d); Path(g).write_bytes(raw); n0=r.posts
    with mock.patch.object(sys,'argv',['x','post','--envelope',str(d/'e'),'--receipt',g,'--repo',r.repo,'--issue','42','--actor',r.actor]),mock.patch.object(m,'gh_api',T._hide_listings(r,2).api):
        try: m.main(); k='ok'
        except Exception as e: k=str(e)[:60]
    print(v,'->',m.receipt_path(Path(g)).name,'| doc duoc',Path(g).exists(),'| POST them',r.posts-n0,k); os.chdir(sys.argv[1])
