from pathlib import Path
import hashlib,json,subprocess,sys,os,tempfile
import yaml
sys.path[:0]=["w/.claude/dev","w/ops"]
import packet_loop_test as T
from kiem_dong_wp_gate import CONG,LAUNCHER
P=Path("scratch/bin/packet_loop.py").resolve()
G="ops/kiem_dong_wp_gate.py"
GATE=Path("w",G).read_bytes()
SPEC="ops/specs/s.md"
BODY=b"# spec\r\n"
HASH=hashlib.sha256(BODY).hexdigest()
BAD=json.loads(Path("scratch/1554.json").read_text())
def dump(v):
    return yaml.safe_dump(v,allow_unicode=True).encode()
def git(root,*cmd,data=None):
    return subprocess.check_output(["git","-C",root,*cmd],input=data).decode().strip()
class Repo:
    def __init__(self):
        self.dir=d=Path(tempfile.mkdtemp(dir="scratch/tmp",prefix="d4-")).resolve()
        self.root=r=d/"repo"
        r.mkdir()
        git(r,"init","-q","-b","master","--object-format=sha1")
        git(r,"remote","add","origin",".")
        (r/G).parent.mkdir()
        (r/G).write_bytes(GATE)
        self.pin,_=self.node({SPEC:BODY},[],"s")
        a,_=self.node({},[],"a")
        h,th=self.node({SPEC:b"other"},[a],"h")
        self.m,tm=self.node({SPEC:b"other"},[a,h],"merge")
        self.real={CONG:P.read_bytes(),LAUNCHER:P.with_name("launcher.py").read_bytes(), "ops/gate_output_doi_chieu.py":T._d2b_mod(), SPEC:b"other"}
        T._d2b_chep(d,self.m)
        prov=d/T._D2B_PROV
        o,_=self.node({f.relative_to(d).as_posix():f.read_bytes() for f in prov.rglob("*") if f.is_file()},[self.m],"o")
        self.refs("ops/x",o)
        self.bb=dict(packet="P",revision=1,generation=1,spec_hash=HASH,head_da_review=h,tree_h=th,review={},windows={},duyet_chu_kho="https://github.com/o/r/issues/1#issuecomment-1",merge_commit=self.m,tree_m=tm,
            ci_master=dict(run_id=T._D2B_RUN,run_attempt=1,conclusion="success"),nghiem_thu={"x":"passed"},lease_cuoi="l1",landed=True,moc_10_2_2=dict.fromkeys(("run","checkout","workflow_definition","gate_output"),"passed"),gate_output_nguon={"oid":o,"tep":T._D2B_TEP})
        self.ls=dict(lease_id="l1",packet_issue=1,packet_id="P",revision=1,generation=1,lease_until="2026-01-01T00:00:00Z",spec_hash=HASH,spec_path=SPEC,spec_ref="refs/heads/ops/spec@"+self.pin)
        self.cache={}
        self.master(GATE)
        self.hit=d/"events"
    def refs(self,name,o):
        for prefix in ["refs/heads/","refs/remotes/origin/"]:
            git(self.root,"update-ref",prefix+name,o)
    def node(self,files,parents,label):
        # Isolated, deterministic test objects. No worktree commit, network or push.
        def obj(t,b):
            return git(self.root,"hash-object","-t",t,"-w","--stdin",data=b)
        tr={}
        for k,b in files.items():
            ns=tr
            for piece in k.split("/")[:-1]:ns=ns.setdefault(piece,{})
            ns[k.split("/")[-1]]=obj("blob",b)
        def make(t):
            rows=["040000 tree "+make(v)+"\t"+k+"\n" if isinstance(v,dict) else "100644 blob "+v+"\t"+k+"\n" for k,v in t.items()]
            return git(self.root,"mktree",data="".join(rows).encode())
        tree=make(tr)
        who=" tester <tester@invalid> 1700000000 +0000\n"
        raw="tree "+tree+"\n"+"".join("parent "+p+"\n" for p in parents)+"author"+who+"committer"+who+"\n"+label+"\n"
        return obj("commit",raw.encode()),tree
    def master(self,code):
        if code not in self.cache:
            self.cache[code]=self.node(dict(self.real,**({G:code} if code is not None else {})),[self.m],"master")[0]
        self.head=self.cache[code]
        self.refs("master",self.head)
    def manual(self,script,ls,bb,cmt=None):
        d=self.dir
        (d/"bb").write_bytes(dump(bb))
        (d/"ls").write_bytes(dump(ls))
        cmd=[sys.executable,"-B",script,"kiem-dong-wp","--root",self.root,"--bien-ban",d/"bb","--lease",d/"ls"]
        if cmt:
            (d/"cmt").write_text(json.dumps(cmt))
            cmd+=["--chu-kho-comment",d/"cmt"]
        self.hit.write_text("")
        return subprocess.run(cmd,capture_output=True,env=dict(os.environ,EVENTS=str(self.hit)),timeout=12)
    def readback(self,ls,bb,cmt=None):
        d=self.dir
        o,_=self.node({"ops/leases/l.yaml":dump(ls)},[],"l")
        url="https://github.com/o/r/issues/1"
        entries=[dict(user=dict(login="ducthangho"),body="~~~yaml\n"+dump(bb).decode()+"~~~\n")]
        if cmt:entries.append(cmt)
        for i,c in enumerate(entries,1):
            c.update(id=i,created_at="2026-10-01T00:00:00Z",html_url=url+"#issuecomment-"+str(i))
        (d/"issue.json").write_text(json.dumps(dict(number=1,html_url=url)))
        (d/"comments_p001.json").write_text(json.dumps(entries))
        (d/"comments_p002.json").write_text("[]")
        return o+":ops/leases/l.yaml"
    def workflow(self,ls,bb,cmt=None):
        src=self.readback(ls,bb,cmt)
        cmd=[sys.executable,"-B","w/"+G,"--root",self.root,"--readback",self.dir,"--issue","1","--lease",src]
        r=subprocess.run(cmd,capture_output=True,timeout=15)
        return r.returncode,json.loads(r.stdout)
if __name__=="__main__":
    x=Repo()
    print("repo",x.dir.name,"HEAD",git(x.root,"rev-parse","HEAD"),"pin",x.pin,flush=True)
    r=x.manual(P,x.ls,x.bb)
    print(r.returncode,r.stdout.decode(),r.stderr.decode())
    print(x.workflow(x.ls,x.bb))
