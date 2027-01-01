from pathlib import Path
import yaml,hashlib,json,subprocess as sp,sys,datetime as dt,platform
D=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args,cwd=Path.cwd(),b=None):
    r=sp.run(['git',*args],cwd=cwd,capture_output=True,input=b)
    print('git',*args,'rc',r.returncode,'bytes',len(r.stdout),r.stderr.decode().strip())
    r.check_returncode()
    return r.stdout
def g(*a,**k):return git(*a,**k).decode().strip()
S=Path.cwd().parent/'sp2232'
r=Path.cwd().parent/'runs-rv/3826c1d6'
run=json.loads((r/'run.json').read_bytes())
ck=json.loads((r/'checkpoint.json').read_bytes())
lease=yaml.safe_load((D/'lease.yaml').read_text())
h='28ea453a0d97623a89c832efba3ff467c93ccd8a'
b='348a37d0b7e7f96db4254baa15b71e022d976170'
old='86267affe370a9469a57d8204a7d7e24e35cc6cb'
a='af10b8cc5de743a3cf2b470a6de3b00ddf4a711d'
p='4a92bff9b2d1d92f47cc5ffc04fc6130641f1c50'
sc='44302cdc3f86ad7d286f0924f3d05ab08b492c6d'
assert g('hash-object',str(D/'lease.yaml'))=='7182f0a468380746b7918d67ebc3ba7ba5cd1d1a'
assert run['run_id']==ck['checkpoint_id'] and sha((r/'prompt.snapshot').read_bytes())==run['prompt_sha256']==ck['prompt_sha256']
assert Path(run['workspace'])==Path.cwd() and g('remote','get-url','origin')=='https://github.com/ducthangho/tra-luat.git'
assert g('branch','--show-current')==run['ref']==lease['branch']=='agent/wp2250-r1-g1-google_antigravity'
assert run['provider']==lease['reviewer']=='openai_codex' and run['execution_surface']==lease['reviewer_execution_surface']=='codex_cli' and run['transport']=='machine' and lease['reviewer_transport'] in ['machine/local','machine']
now=dt.datetime.now(dt.timezone.utc)
assert dt.datetime.fromisoformat(lease['leased_at_utc']) <= now < dt.datetime.fromisoformat(lease['lease_until'])
print(now,platform.platform(),sys.version,run['run_id'],run['prompt_sha256'])
assert g('rev-parse','HEAD')==h==run['head']==ck['head']
assert g('show','-s','--format=%P',h)==b==lease['base_sha']==lease['start_from_sha']
assert g('rev-parse','HEAD^{tree}')=='7e94c672b374c175ebc79447da73be40eb799ff7'
assert g('config','--get','core.abbrev')=='7'
assert not git('status','--porcelain=v1','--untracked-files=all')
assert lease['packet_id']=='wp2250' and lease['revision']==3 and lease['generation']==1
assert g('rev-parse','refs/heads/ops/wp2250-spec-r1',cwd=S)==sc and lease['spec_ref']=='refs/heads/ops/wp2250-spec-r1@'+sc
spec=git('cat-file','blob',sc+':ops/specs/wp2250.md',cwd=S)
assert g('rev-parse',sc+':ops/specs/wp2250.md',cwd=S)=='f06898d4b64028cadcc104673910b0c65eeab665'
assert spec==(S/'ops/specs/wp2250.md').read_bytes()==Path('../rv5-ho-so/wp2250.md').read_bytes()
assert sha(spec)==lease['spec_hash']==lease['spec_sha256_required']
print('spec',sha(spec),'r3 g1')
ws=lease['effective_write_set']
assert ws==lease['write_set']==g('diff','--name-only',b,h).splitlines()
assert sha(('\n'.join(sorted(ws))+'\n').encode())==lease['write_set_hash']
assert g('diff','--numstat',b,h).splitlines()==['52\t16\t'+ws[0],'390\t9\t'+ws[1]]
sys.path[:0]=['ops','.claude/dev']
import lease_publish, packet_loop
lease_publish._kiem_lop_review(lease)
assert lease_publish._tinh_lop_tu_write_set(ws)==lease['review_class']==lease['effective_review_class']=='sensitive'
assert packet_loop._phan_loai_windows(Path.cwd(),b,h,spec)==lease['windows']=='required'
print('write set',ws,'sensitive M3 required')
git('merge-base','--is-ancestor',p,b)
assert not git('diff',p,b,'--',*ws,'.claude/dev/packet_loop_test_manh.py','.github/workflows/ci.yml')
assert not git('diff','--check',b,h)
for path in ['tt_manh.py','m1-r4.patch']:
    file=S/'ops/specs/wp2250'/path
    assert git('cat-file','blob',sc+':ops/specs/wp2250/'+path,cwd=S)==file.read_bytes()
    print(path,sha(file.read_bytes()))
for ref,folder in [(a,'oldbase'),(old,'r4'),(b,'base'),(h,'head')]:
    for path in [*ws,'.claude/dev/launcher.py','.claude/dev/launcher_test.py','.claude/dev/packet_loop_test_manh.py']:
        f=D/folder/path
        f.parent.mkdir(exist_ok=True,parents=True)
        f.write_bytes(git('cat-file','blob',ref+':'+path))
        if ref==h:assert f.read_bytes()==Path(path).read_bytes()
for left,right,tag,ex in [(a,old,'m4',[]),(b,h,'m5',[]),(a,b,'drift',['--','.claude/dev/']),(old,h,'combined',['--','.claude/dev/'])]:
    diff=git('diff',left,right,*ex)
    (D/(tag+'.patch')).write_bytes(diff)
    pid=g('patch-id','--stable',b=diff).split()[0]
    print(tag,sha(diff),pid)
    if tag=='m4':assert diff==(S/'ops/specs/wp2250/m1-r4.patch').read_bytes() and sha(diff)=='a9b8f98cfbbfbe37da243ff1aae23e3802cddc0a7bd1fe5fcb034b956d6e3c75'
    if tag.startswith('m'):assert pid=='dc15fbc800c054c9f567f5b445fc5419f1cf5f96'
    else:assert pid=='9d785a921eaae961522957a96b4e298801b1ddf9'
assert g('log','--first-parent','--format=%H',a+'..'+b,'--','.claude/dev/').splitlines()==[b,p]
for base,patch in [('base','m4'),('r4','drift')]:
    target=D/('replay-'+base)
    import shutil
    shutil.copytree(D/base,target,dirs_exist_ok=True)
    git('apply','--check',str(D/(patch+'.patch')),cwd=target)
    git('apply',str(D/(patch+'.patch')),cwd=target)
    for path in (D/'head').rglob('*.py'):
        assert path.read_bytes()==(target/path.relative_to(D/'head')).read_bytes()
    print('REPLAY',base,patch,'5/5 byte-identical to HEAD')
print('PREFLIGHT OK')
