import hashlib, json, subprocess, sys
from pathlib import Path
D=Path(__file__).resolve().parent
def git(*a): return subprocess.check_output(["git",*a])
def g(*a): return git(*a).decode().strip()
def sha(b): return hashlib.sha256(b).hexdigest()
run=Path('../runs-rv/41ed6f16')
r,c=[json.loads((run/(n+'.json')).read_bytes()) for n in ('run','checkpoint')]
h='86267affe370a9469a57d8204a7d7e24e35cc6cb'
p='4648541b219d23489a32a2cb1d2ee0adbf58b51a'
b='af10b8cc5de743a3cf2b470a6de3b00ddf4a711d'
assert r["run_id"]==c["checkpoint_id"] and h==c["head"]==r["head"]==g('rev-parse','HEAD')
assert r['workspace']==str(Path.cwd()) and g('branch','--show-current')==r['ref']=='m1-k2-base-b'
assert g('remote','get-url','origin')=='https://github.com/ducthangho/tra-luat.git'
assert r['provider']=='openai_codex' and r['execution_surface']=='codex_cli' and r['transport']=='machine'
assert g('show','-s','--format=%P',h)==p and g('rev-parse','HEAD~4')==b
assert g('config','--get','core.abbrev')=='7'
assert not g('status','--porcelain=v1','--untracked-files=all')
assert not g('diff','--cached','--binary') and not g('diff','--binary')
assert sha((run/'prompt.snapshot').read_bytes())==c['prompt_sha256']==r['prompt_sha256']==Path('../rvm1-4.sha').read_text().strip()==sha(Path('../rvm1-4-prompt.md').read_bytes())
print(Path.cwd(),r['ref'],r['run_id'],r['prompt_sha256'])
print(r["provider"],r["execution_surface"],r["transport"])
print('HEAD tree parent base',h,g('rev-parse','HEAD^{tree}'),p,b)
for s in [h,p,b]:
    git('cat-file','-e',s+'^{commit}')
    git('merge-base','--is-ancestor',s,h)
ws=['.claude/dev/packet_loop.py','.claude/dev/packet_loop_test.py']
for rev,tag in [(b,'diff'),(p,'diff4')]:
    assert g('diff','--name-only',rev,h).splitlines()==ws
    patch=git('diff',rev,h)
    (D/(tag+'.patch')).write_bytes(patch)
    count=git('diff','--numstat',rev,h)
    (D/(tag+'.numstat')).write_bytes(count)
    print(tag,sha(patch),count.decode())
    git('diff','--check',rev,h)
    if rev==b:
        assert patch==Path('../m1-r4.patch').read_bytes()
        patchid=subprocess.check_output(['git','patch-id','--stable'],input=patch).decode().split()[0]
        print('patch-id',patchid)
        assert patchid=='dc15fbc800c054c9f567f5b445fc5419f1cf5f96'
for rev,folder in [(h,'head'),(p,'r3'),(b,'base')]:
    for path in ws:
        blob=git('cat-file','blob',rev+':'+path)
        if rev==h: assert Path(path).read_bytes()==blob
        if rev==p: assert (Path('/tmp/wp2250-m3/head')/path).read_bytes()==blob
        print(folder,path,g('rev-parse',rev+':'+path),sha(blob))
        target=D/folder/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(blob)
sys.path[:0]=['ops','.claude/dev']
import lease_publish,packet_loop
cls=lease_publish._tinh_lop_tu_write_set(ws)
win=packet_loop._phan_loai_windows(Path.cwd(),b,h,b'')
print('class',cls,'M3',win)
assert cls=='sensitive' and win=='required'
