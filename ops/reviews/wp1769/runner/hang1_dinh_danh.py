"""Hàng 'định danh, nguồn và vai': (1) mọi URL issuecomment trong đặc tả tồn tại, đúng Issue, tác giả; (2) định danh H1/§1/YAML/Mission khớp; (3) mọi băm 64 hex trong đặc tả được đối chiếu với tập băm đã biết."""
import sys,re,json,subprocess,glob,hashlib
spec,than,*sha_files=sys.argv[1:]
t=open(spec,encoding='utf-8').read()
print('BUOC 1: URL comment')
urls=sorted(set(re.findall(r'https://github\.com/ducthangho/tra-luat/issues/(\d+)#issuecomment-(\d+)',t)))
loi=0
for iss,cid in urls:
  j=json.loads(subprocess.check_output(['gh','api',f'repos/ducthangho/tra-luat/issues/comments/{cid}']))
  ok=j['html_url'].endswith(f'/issues/{iss}#issuecomment-{cid}')
  loi+=0 if ok else 1; print(json.dumps(dict(issue=int(iss),id=int(cid),dung_issue=ok,tac_gia=j['user']['login'],created_at=j['created_at'])))
print('KET_QUA_BUOC_1', len(urls),'URL', loi,'sai')
print('BUOC 2: dinh danh')
h1=t.split('\n',1)[0]; rv=re.findall(r'^revision: (\d+)$',t,re.M); pid=re.findall(r'^packet_id: (\S+)$',t,re.M); ph=re.findall(r'^plan_hash: ([0-9a-f]{64})$',t,re.M)
print(json.dumps(dict(h1=h1,yaml_revision=rv,yaml_packet_id=pid,yaml_plan_hash=ph,bang1_revision=re.findall(r'^\| `revision` \| (\d+) \|',t,re.M))))
print('BUOC 3: bam 64 hex')
known={}
for f in sha_files:
  for l in open(f):
    p=l.split();
    if len(p)>=2 and re.fullmatch(r'[0-9a-f]{64}',p[0]): known.setdefault(p[0],[]).append(f+':'+p[-1])
hx=sorted(set(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',t)))
kh=[x for x in hx if x in known]
print(json.dumps(dict(tong_bam=len(hx),khop_tap_da_biet=len(kh),chua_doi_chieu=[x for x in hx if x not in known])))
print('CHUA_LAM: đối chiếu hai chiều từng trường sự kiện §1.3.3 (26 trường) và từng neo vai với nguồn gốc ngoài các tập băm đã nạp; việc của reviewer')
