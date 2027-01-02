"""Vet can r24: 2 lenh co loi tren cung thu muc receipt. Bat bien: (1) moi phong bi POST toi da mot lan; (2) chi phong bi da dua cho `post` moi co dau `sent`,
va phong bi nao da POST thi co dau; (3) lenh `post` dau tien cua mot phong bi khong bi chan vi dau; (4) receipt dung bang canonical(fact tren Issue); (5) `post` thanh cong thi fact tra ve va receipt la cua dung phong bi da dua."""
import sys,os,tempfile,json,itertools,shutil,collections
from pathlib import Path
U,part,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
if not 0<=part<n: sys.exit('phan phai trong 0..tong-1')
class Tiem(OSError): 'loi ghi dia duoc tiem; OSError khac la gian do hong'
sys.path.insert(0,U+'/ops'); sys.dont_write_bytecode=True; os.fsync=lambda *_:None
import ban_giao as b
from unittest import mock
R='o/r'; I=42; real=b.freeze
H=dict(repo=R,issue=I,event_id='E1',work_id='W1',to='executor')
W={'A':b.pack(H,'a'),'B':b.pack(H,'b'),'X':b.MARKER+'{hong -->\nx','I':b.pack(H,'i'),'D':b.MARKER+'['*20000+' -->\n','K':b.pack({**H,'repo':'o/khac'},'k'),'N':b.pack({**H,'issue':43},'n')}
def row(i,w): return dict(id=i,body=w,user={'login':'bot'},created_at='T',updated_at='T',issue_url=f'https://api.github.com/repos/{R}/issues/{I}',html_url=f'https://github.com/{R}/issues/{I}#issuecomment-{i}')
class Sim:
    def __init__(s,init): s.rows=[{**row(i+1,W[k]),**({'id':True} if k=='I' else {})} for i,k in enumerate(init)]; s.seen=set(); s.bad=[]; s.arm(None)
    def xa(s,v,f,k):
        if not(f and f[0]==k): return v
        o,t=f[1]; return {**v,'body':W[f[2]] if f[2] else v['body'],'issue_url':f'https://api.github.com/repos/{o}/issues/{t}','html_url':f'https://github.com/{o}/issues/{t}#issuecomment-{v["id"]}'}
    def arm(s,f): s.f=f; s.nl=s.na=s.nf=0
    def api(s,e,*,data=None,method=None):
        f=s.f; s.na+=1
        if f and f[0]=='api' and f[1]==s.na and data is None: raise b.HandoffError('loi GET')
        if data is not None:
            w=data['body']
            if w in s.seen: s.bad.append(w)
            s.seen.add(w)
            if f and f[0]=='chua_toi': raise b.HandoffError('mat mang')
            v=row(len(s.rows)+1,w); s.rows.append(v)
            if f and f[0]=='mat_ack': raise b.HandoffError('mat ack')
            if f and f[0]=='hong': raise getattr(b,'BadResponse',lambda m,r:b.HandoffError(m))('hong',b.Response('POST',e,None,b'\xff',0,'t'))
            if f and f[0]=='post_sai': v={**v,'id':False}
            if f and f[0]=='post_khac': v={**v,'body':W['B' if w==W['A'] else 'A']}
            v=s.xa(v,f,'post_xa')
            if f and f[0]=='post_rc': raise b.BadResponse('rc=1',b.Response('POST',e,None,json.dumps(v).encode(),1,'t'))
        elif '/comments/' in e: v=s.rows[int(e.rsplit('/',1)[1])-1]; v={**v,'user':{'login':'la'}} if f and f[0]=='get_la' else v; v=s.xa(v,f,'get_xa')
        else:
            s.nl+=1; v=list(s.rows)
            if f and f[0]=='an' and s.nl in f[1]: v=v[:f[2]]
            if f and f[0]=='luser' and s.nl in f[1]: v=[{k:x for k,x in {**q,'user':f[2]}.items() if x!='gone'} for q in v]
            v=[s.xa(q,f,'ds_xa') for q in v]
        if f and f[0]=='get_rc' and f[1]==s.na: raise b.BadResponse('rc=1',b.Response('GET',e,None,json.dumps(v).encode(),1,'t'))
        return b.Response('POST' if data is not None else 'GET',e,v,json.dumps(v).encode(),0,'t')
    def fz(s,p,d):
        s.nf+=1
        if s.f and s.f[0]=='ghi' and s.f[1]==s.nf: raise Tiem('dia')
        if s.f and s.f[0]=='ghi_roi_chet' and s.f[1]==s.nf: real(p,d); raise Tiem('chet sau ghi')
        if s.f and s.f[0]=='ghi_luu' and Path(p).parent.name.endswith('.delivery') and Path(p).name!='sent': raise Tiem('khong luu duoc')
        return real(p,d)
L=[None,('mat_ack',),('chua_toi',),('hong',),('post_sai',)]+[('api',k) for k in range(1,8)]+[('ghi',k) for k in range(1,13)]+[('ghi_roi_chet',k) for k in range(1,13)]
AN=[(1,),(2,),(3,),(4,),(1,2),(3,4),(1,2,3,4)]
L+=[('an',a,m) for a in AN for m in (0,1)]
CMD=[('post','A'),('post','B'),('rec',None)]
ds=[(i,c1,f1,c2,f2,rc) for i in ('','A','B','AB','AA','BA','XA','IA','BXA','DA') for c1 in CMD for f1 in L for c2 in CMD for f2 in L+[] if f2 is None or f2[0]=='an' for rc in ('r','s')]
L2=[('luser',a,u) for a in ((1,),(2,),(1,2),(3,),(4,),(3,4),(1,2,3,4)) for u in ('gone',None,{},{'login':'la'})]+[('get_la',)]+[('an',a,m) for a in ((1,2,3),(1,2,4),(1,3),(2,4)) for m in (0,1)]
L2+=[('get_rc',k) for k in range(1,8)]+[('post_rc',),('post_khac',),('ghi_luu',)]+[(k,x,w) for k in ('get_xa','ds_xa','post_xa') for x in ((R,43),('o/khac',I)) for w in (None,'A','B','K','N')]
ds+=[(i,c1,f1,c2,f2,rc) for i in ('','A','B','AB','AA','BA','XA','IA','BXA','DA') for c1 in CMD for f1 in L2 for c2 in CMD for f2 in L if f2 is None or f2[0]=='an' for rc in ('r','s')]
# buoc 1 thuong can 2 listing tre roi POST: them ca lenh 0 an-toan-bo
dem=collections.Counter(); vd=[]
base=Path(tempfile.mkdtemp(dir='/dev/shm' if os.path.isdir('/dev/shm') else None))
def chay(s,d,c,f,rc):
    s.arm(f); a=['x',c[0].replace('rec','reconcile'),'--repo',R,'--issue',str(I),'--actor','bot','--receipt',str(d/(rc+'.json'))]
    a+=['--envelope',str(base/c[1])] if c[0]=='post' else ['--event-id','E1','--out',str(d/('out'+rc)),'--inbox',str(d/'in')]
    with mock.patch.object(b,'gh_api',s.api),mock.patch.object(b,'freeze',s.fz),mock.patch.object(sys,'argv',a):
        try: s.ra=b.main(); return 'ok'
        except (Tiem,ValueError,KeyError,TypeError,RecursionError) as e: return str(e)[:50]
for k in W: (base/k).write_bytes(W[k].encode())
assert len(list(base.iterdir()))==len(W)
def ls(p): return sorted(os.listdir(p)) if p.exists() else []  # loi liet ke nem thang, khong nuot nhu Path.glob
def dau(d): return [d/x/'sent' for x in ls(d) if x.endswith('.delivery') and 'sent' in ls(d/x)]
# doi chung co dinh, chay o MOI phan: gui that, bi chan that, roi thanh cong khi danh sach hien du
d=base/'doi-chung'; s=Sim(''); AN4=('an',(1,2,3,4),0)
dc=[chay(s,d,CMD[0],None,'r'),chay(s,d,CMD[0],AN4,'s'),chay(s,d,CMD[0],None,'s'),chay(s,d,CMD[2],None,'s')]
assert dc[0]==dc[2]==dc[3]=='ok' and 'earlier delivery' in dc[1] and len(s.rows)==1 and len(dau(d))==1 and {'r.json','s.json'}<=set(ls(d)),dc
shutil.rmtree(d)
for j,(i,c1,f1,c2,f2,rc) in enumerate(ds):
    if j%n!=part: continue
    d=base/'thu-muc-ca'; s=Sim(i); r=[]; dua=set(); assert not d.exists()
    for c,f,x in ((c1,f1,'r'),(c2,f2,rc)):
        moi=c[0]=='post' and W[c[1]] not in dua; r.append(chay(s,d,c,f,x))
        if c[0]=='post': dua.add(W[c[1]])
        if r[-1]=='ok' and not (d/(x+'.json')).is_file(): dem['RECEIPT_THIEU']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
        if r[-1]=='ok' and ((c[0]=='post' and s.ra['sha256']!=b.digest(W[c[1]].encode())) or (d/(x+'.json')).read_bytes()!=b.canonical(s.ra)): dem['SAI_PHONG_BI']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
        if moi and 'earlier delivery' in r[-1]: dem['CHAN_NHAM']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
    dem['ca']+=1; dem['ok2']+=r[1]=='ok'; dem['da_POST']+=bool(s.seen); dem['bi_chan']+='earlier delivery' in r[1]
    if s.bad: dem['GUI_TRUNG']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
    co={p.read_bytes().decode() for p in dau(d)}
    if not s.seen<=co<=dua: dem['DAU_SAI']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
    for p in [d/x for x in ls(d) if x.endswith('.json')]:
        if p.read_bytes() not in {b.canonical({**b.receipt(x['body']),'id':x['id'],'actor':'bot','url':x['html_url']}) for x in s.rows if x['body'] not in (W['X'],W['D'])}: dem['RECEIPT_SAI']+=1; vd.append((i,c1,f1,c2,f2,rc,r))
    if d.exists(): shutil.rmtree(d)
assert dem['ca'],'phan rong: khong do gi'
xau=sum(dem[k] for k in ('GUI_TRUNG','CHAN_NHAM','DAU_SAI','RECEIPT_SAI','RECEIPT_THIEU','SAI_PHONG_BI'))
print(dict(dem))
[print(x) for x in vd[:4]]; shutil.rmtree(base)
print('DAT' if not xau else 'HONG'); sys.exit(bool(xau))
