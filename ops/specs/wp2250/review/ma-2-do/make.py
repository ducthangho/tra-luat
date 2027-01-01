from pathlib import Path
import datetime,hashlib,json,subprocess,re
D=Path(__file__).resolve().parent
O=Path('/tmp/wp2250-m1')
def git(*a):return subprocess.check_output(['git','--no-optional-locks',*a],text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sha2=git('rev-parse','HEAD')
runpath=Path('../runs-rv/81536158')
run=json.loads((runpath/'run.json').read_text())
assert run['head']==sha2=='a69a2bf2896da99c1a724376e5a7baca6b86f3b5'
assert git('rev-parse','HEAD^{tree}')=='ba142ba9e5300218857cc5c87a97c945a2363789'
assert run['prompt_sha256']==sha(runpath/'prompt.snapshot')
assert sha(O/'ma-1.json')=='5aff93a1ab902e1bfbcdef8b51c0314835c0c9a068e2be2f343074ebbeee587a'
prev=json.loads((O/'ma-1.json').read_text())
assert prev['doi_tuong']==git('rev-parse','HEAD^')
s=(D/'bao-cao.md').read_text()
fs=[dict(id=i,class_slug=c,muc=m) for i,m,c in re.findall(r'^### (F\d+) · (P[0-3]) · `([-a-z0-9]+)`',s,re.M)]
labels=re.findall(r'^\| (F\d+) \| ([^|]+?) \| ([^|]+?) \|$',s,re.M)
assert [f['id'] for f in fs]==['F04','F11','F12','F13','F14','F15','F16']
assert len(labels)==10 and [i for i,n,b in labels]==[f['id'] for f in prev['findings']]
dc=[dict(finding_id_truoc=i,class_slug=f['class_slug'],nhan=n,bang_chung=b) for (i,n,b),f in zip(labels,prev['findings'])]
bl=[]
for row in prev['bang_lop']:
    c=row['class_slug']
    found=[f for f in fs if f['class_slug']==c]
    bl.append(dict(class_slug=c,finding_ids=[f['id'] for f in found],trang_thai='mo' if found else 'dong',muc_cao_nhat_con_mo=min((f['muc'] for f in found),default=None)))
v=dict(schema='verdict_lop.v1',packet_id='wp2250',loai='ma',luot=2,doi_tuong=sha2,luc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),reviewer=dict(provider=run['provider'],model_family='openai'),nguon=run['run_id'],ket_luan='changes_requested',findings=fs,bang_lop=bl,doi_chieu=dc)
p=D/'ma-2.json'
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
print('sha256',sha(p),'classes',bl,'labels',len(dc))
