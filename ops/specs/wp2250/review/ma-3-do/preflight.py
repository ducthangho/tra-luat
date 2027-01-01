from pathlib import Path
import sys,hashlib,subprocess,json,re
from collections import Counter
D=Path(__file__).resolve().parent
def git(*args):return subprocess.check_output(['git','--no-optional-locks',*args]).decode().strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=Path('../runs-rv/cd44bee2')
run=json.loads((r/'run.json').read_text())
cp=json.loads((r/'checkpoint.json').read_text())
assert sha(r/'prompt.snapshot')==cp['prompt_sha256']==run['prompt_sha256']==Path('../rvm1-3.sha').read_text().strip()
assert sha(D/'diff.patch')==sha(Path('../m1-r3.patch'))
assert run['head']==cp['head']==git('rev-parse','HEAD')=='4648541b219d23489a32a2cb1d2ee0adbf58b51a'
assert git('rev-parse','HEAD^{tree}')=='9c66e687f9d9e846869bfc5144692750e8271eb9'
assert git('rev-parse','HEAD~3')=='af10b8cc5de743a3cf2b470a6de3b00ddf4a711d'
assert git('remote','get-url','origin')=='https://github.com/ducthangho/tra-luat.git'
assert Path(run['workspace'])==Path.cwd()
assert run['ref']==git('branch','--show-current')=='m1-k2-base-b'
assert run['run_id']==cp['checkpoint_id']
assert git('config','--get','core.abbrev')=='7'
print('HEAD, base, repo, branch, tree, prompt, run OK', run['run_id'],sha(r/'prompt.snapshot'),sha(D/'diff.patch'))
def normalized(which):return Counter(re.sub(r'(\.py):[0-9]+:',r'\1:',x) for x in (D/f'ruff-{which}.log').read_text().splitlines() if '.py:' in x)
assert normalized('head')==normalized('base') and sum(normalized('head').values())==16
print('RUFF DELTA 0',sum(normalized('head').values()))
s=(D/'focus.log').read_text()
assert 'TT_MANH: rc=0 ca=36 dot_bien=95 luot=95' in s and 'nền: 36/36 đạt · BỎ QUA: 0' in s
targets={x.split()[1] for x in s.splitlines() if x.startswith('KE_DOT_BIEN ')}
actual=[x.split()[1] for x in s.splitlines() if 'giết 1 ca đích · 3 đối chứng khác họ còn sống' in x]
assert len(targets)==95 and set(actual)==targets and len(actual)==95
assert 'KE_DOI_CHUNG_VANG' not in s
print('TT_MANH 36/36 95 targets, 3 controls each')
sys.path[:0]=['ops','.claude/dev']
import lease_publish,packet_loop
ws=git('diff','--name-only','af10b8c','HEAD').splitlines()
assert ws==['.claude/dev/packet_loop.py','.claude/dev/packet_loop_test.py']
for p in ws:
    assert sha(Path(p))==sha(D/'head'/p)
    assert (D/'base'/p).read_bytes()==subprocess.check_output(['git','show','af10b8c:'+p])
    print(sha(Path(p)),p)
print('class',lease_publish._tinh_lop_tu_write_set(ws),'M3',packet_loop._phan_loai_windows(Path.cwd(),git('rev-parse','af10b8c'),run['head'],b''))
