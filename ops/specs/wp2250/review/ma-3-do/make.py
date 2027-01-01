from pathlib import Path
from collections import Counter
import datetime,hashlib,json,subprocess,re
D=Path(__file__).resolve().parent
prev=D.parent/'wp2250-m2'/'ma-2.json'
def git(*a):return subprocess.check_output(['git','--no-optional-locks',*a],text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
runfolder=Path('../runs-rv/cd44bee2')
run=json.loads((runfolder/'run.json').read_text())
assert run['head']==git('rev-parse','HEAD')=='4648541b219d23489a32a2cb1d2ee0adbf58b51a'
assert git('rev-parse','HEAD^{tree}')=='9c66e687f9d9e846869bfc5144692750e8271eb9'
assert sha(runfolder/'prompt.snapshot')==run['prompt_sha256']=='09ed2e32a289d2f266b907374c1e2071e81f90fb385f85f7768f20a5cb8f5ee0'
assert sha(prev)=='e2ff7cd2155208e8e5f52585bd2257ac93cd16c32ca9ba1c7fa0e09b73c2711d'
r2=json.loads(prev.read_text())
assert r2['doi_tuong']==git('rev-parse','HEAD^')
s=(D/'bao-cao.md').read_text()
fs=[dict(id=i,class_slug=c,muc=m) for i,m,c in re.findall(r'^### (F\d+) · (P[0-3]) · `([-a-z0-9]+)`',s,re.M)]
labels=re.findall(r'^\| (F\d+) \| ([^|\n]+?) \| ([^|\n]+?) \|$',s,re.M)
assert sorted(f['id'] for f in fs)==['F14','F17','F18','F19','F20','F21','F22','F23']
assert Counter(f['muc'] for f in fs)=={'P2':1,'P3':7}
assert len(labels)==7 and [i for i,n,b in labels]==[f['id'] for f in r2['findings']]
dc=[dict(finding_id_truoc=i,class_slug=f['class_slug'],nhan=n,bang_chung=b) for (i,n,b),f in zip(labels,r2['findings'])]
assert Counter(n for i,n,b in labels)=={'ĐÃ VÁ THẬT':6,'VÁ HỜ':1}
old={f['class_slug'] for f in r2['findings']}
new={f['class_slug'] for f in fs}
assert len(old)==len(new)==4 and len(old-new)==1
bl=[]
for c in sorted(old|new):
    found=[f for f in fs if f['class_slug']==c]
    bl.append(dict(class_slug=c,finding_ids=[f['id'] for f in found],trang_thai='mo' if found else 'dong',muc_cao_nhat_con_mo=min((f['muc'] for f in found),default=None)))
v=dict(schema='verdict_lop.v1',packet_id='wp2250',loai='ma',luot=3,doi_tuong=run['head'],luc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),reviewer=dict(provider=run['provider'],model_family='openai'),nguon=run['run_id'],ket_luan='changes_requested',findings=fs,bang_lop=bl,doi_chieu=dc)
p=D/'ma-3.json'
if p.exists():
    prior=json.loads(p.read_text())
    v['luc']=prior['luc']
    assert v==prior
else:p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print(sha(p), 'classes',len(bl),'open',len(new),'closed',sorted(old-new),'new',sorted(new-old),'labels',len(dc),'levels',Counter(f['muc'] for f in fs))
