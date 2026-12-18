"""K1 v4: như K1 v3 (F49), thêm đối số thứ tư packet_id (mặc định wp1757) thay cho hằng gán cứng."""
import sys,os,hashlib,subprocess as sp,datetime,tempfile,json
SRC,DEV,PATH=sys.argv[1],sys.argv[2],sys.argv[3];PID=sys.argv[4] if len(sys.argv)>4 else 'wp1757'
sys.path.insert(0,DEV)
import packet_loop as pl
B='72800e38f73d28998c02a860fc24a91a56ec9ddd';branch=g_branch=sp.check_output(['git','branch','--show-current'],cwd=SRC).decode().strip()
def g(*a,inp=None,env=None):return sp.check_output(['git',*a],cwd=SRC,input=inp,env=env).decode().strip()
H=g('rev-parse','HEAD');assert not g('status','--porcelain')
raw=sp.check_output(['git','show',H+':'+PATH],cwd=SRC);sha=lambda v:hashlib.sha256(v).hexdigest()
rev=int(raw.split(b'\n',1)[0].split()[2][1:])
lease=dict(spec_ref='refs/heads/'+branch+'@'+H,spec_path=PATH,spec_hash=sha(raw),spec_sha256_required=sha(raw),packet_id=PID,revision=rev)
out=[]
def kind(o):return g('cat-file','-t',o)
def check(label,head,oid,digest,expected,extra=None):
 assert kind(oid)=='commit' and kind(head)=='commit',(label,'object khong phai commit')
 data=dict(lease,spec_ref='refs/heads/'+branch+'@'+oid,spec_hash=digest,spec_sha256_required=digest)
 try:pl._spec_merge(SRC,head,PATH,data)==raw;got='ok'
 except ValueError as e:got=str(e)
 r=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),ca=label,head=head,spec_oid=oid,loai_spec=kind(oid),digest=digest,ket_qua=got,mong_doi=expected,**(extra or {}))
 out.append(r);print(json.dumps(r,ensure_ascii=False),flush=True);assert got==expected,(label,got)
env=dict(os.environ,GIT_AUTHOR_NAME='k1',GIT_AUTHOR_EMAIL='k1@local',GIT_COMMITTER_NAME='k1',GIT_COMMITTER_EMAIL='k1@local',GIT_AUTHOR_DATE='2026-01-01T00:00:00Z',GIT_COMMITTER_DATE='2026-01-01T00:00:00Z')
with tempfile.TemporaryDirectory() as tmp:
 env.update(GIT_OBJECT_DIRECTORY=tmp,GIT_ALTERNATE_OBJECT_DIRECTORIES=SRC+'/.git/objects')
 def commit_voi(t):
  blob=g('hash-object','-w','--stdin',inp=t,env=env)
  idx=os.path.join(tmp,'idx');e=dict(env,GIT_INDEX_FILE=idx)
  g('read-tree',H,env=e);g('update-index','--cacheinfo','100644,'+blob+','+PATH,env=e)
  tree=g('write-tree',env=e);return g('commit-tree',tree,'-p',H,'-m','k1 ca am',env=e)
 os.environ.update(GIT_OBJECT_DIRECTORY=tmp,GIT_ALTERNATE_OBJECT_DIRECTORIES=SRC+'/.git/objects')
 check('committed',B,H,sha(raw),'ok')
 check('same_source',H,H,sha(raw),'ok')
 check('wrong_sha',B,H,'0'*64,'spec blob/hash không khớp lease')
 W=('WP'+PID[2:]).encode();tag=b'# '+W+(' r%d '%rev).encode()
 for label,thay,why in [('uppercase',b'# '+W+b' R%d '%rev,'spec identity H1 sai grammar'),('revision',b'# '+W+b' r%d '%(rev+1),'spec revision không khớp lease')]:
  t=raw.replace(tag,thay,1);assert t!=raw;c=commit_voi(t);check(label,B,c,sha(t),why)
 # thiếu định danh bắt buộc: bỏ hẳn H1 — công cụ hiện hành báo packet_id (nguyên nhân chấp nhận theo thông điệp công cụ)
 t=raw.split(b'\n',1)[1];c=commit_voi(t);check('missing_identity',B,c,sha(t),'spec packet_id không khớp lease')
 # xung đột tại H: H' mang blob khác bytes; _spec_merge kiểm băm trước nên ra thông điệp băm -> chẩn đoán bằng so byte độc lập
 t=raw+b'\nDong khac byte.\n';c=commit_voi(t)
 hb=sp.check_output(['git','show',c+':'+PATH],cwd=SRC);sb=sp.check_output(['git','show',H+':'+PATH],cwd=SRC)
 check('conflict_at_H',c,H,sha(raw),'spec blob/hash không khớp lease',dict(so_byte_doc_lap='khac' if hb!=sb else 'bang',sha_tai_H=sha(hb),sha_spec=sha(sb)))
 assert out[-1]['so_byte_doc_lap']=='khac'
 # nợ công cụ (ngoài write set): ghim TREE vẫn được _spec_merge nhận; ghi lại, không tính là ca âm
 tree=g('rev-parse',H+'^{tree}')
 try:pl._spec_merge(SRC,B,PATH,dict(lease,spec_ref='refs/heads/'+branch+'@'+tree));no='ok'
 except ValueError as e:no=str(e)
 print(json.dumps(dict(no_cong_cu='spec_ref_tree_duoc_nhan',oid=tree,loai=kind(tree),ket_qua=no),ensure_ascii=False))
d=sum(r['mong_doi']=='ok' for r in out);print('K1v3 HEAD',H,'sha256',sha(raw),'duong',d,'am',len(out)-d)
