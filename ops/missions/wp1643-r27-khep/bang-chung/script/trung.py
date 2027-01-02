import sys,tempfile,ast,re
from pathlib import Path
sys.dont_write_bytecode=True; R='/tmp/claude-0/s/029559652709/scratchpad/r27w'; sys.path.insert(0,R+'/ops')
import ban_giao as m, ban_giao_test as tt
T=tt.TransportTests(); T.setUp(); W=T.wire
def chay(n, doi=False):
    r=tt.Comments(); d=Path(tempfile.mkdtemp())
    for _ in range(n): r.post(W)
    q=m.Issue(r.repo,r.issue,[r.actor],r.api,store=d/'in'); h=m.unpack(W)[0]
    a=q.inbox(h['to']); b=q.inbox(h['to']); k=q.reconcile(h['event_id'])
    return dict(comment=r.posts,viec_nhan=len(a),goi_lai_giong=a==b,id=[x['id'] for x in a],tep_inbox=len([p for p in (d/'in').rglob('*') if p.is_file()]),reconcile_ok=bool(k))
for n in(1,2,5): print(n,chay(n))
r=tt.Comments(); d=Path(tempfile.mkdtemp()); r.post(W); h,b=m.unpack(W); W2=m.pack(h,b+'x') ; r.post(W2)
try: print('hai noi dung khac nhau cung event:',m.Issue(r.repo,r.issue,[r.actor],r.api,store=d).inbox(h['to']))
except Exception as e: print('hai noi dung khac nhau cung event: TU CHOI',type(e).__name__)
# kich thuoc
src=open(R+'/ops/ban_giao.py').read(); t=ast.parse(src); bo={'delivery_dir','receipt_path','read_receipt','mark_sent','_audit','save_attempt','_post','post','Response','BadResponse','_utc_now'}
s=0
for n in ast.walk(t):
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in bo: s+=n.end_lineno-n.lineno+1
print('ban_giao.py',len(src.splitlines()),'dong; cac ham bo han:',s)
ts=open(R+'/ops/ban_giao_test.py').read(); tt2=ast.parse(ts)
for c in tt2.body:
    if isinstance(c,ast.ClassDef):
        for f in c.body:
            if isinstance(f,ast.FunctionDef): 
                x=ast.get_source_segment(ts,f); print(c.name,f.name,f.end_lineno-f.lineno+1,'receipt/post:',len(re.findall(r"--receipt|receipt_path|mark_sent|\.delivery|save_attempt|'post'",x)))
