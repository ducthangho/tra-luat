import os,subprocess as sp,json,collections
from pathlib import Path
def git(*a):
    return sp.check_output(['git','-C',os.environ['R'],*a]).decode()
carry=collections.Counter()
for i in ['','-2','-3','current']:
    path=('ops/specs/dkmt-hostd-danh-tinh-tien-trinh'+i if i!='current' else os.environ['P'])+'/review/verdict_lop/'
    ref='HEAD' if i else '11d657e'
    files=git('ls-tree','-r','--name-only',ref,'--',path).splitlines()
    count=collections.Counter()
    print(ref,git('rev-parse',ref).strip(),path,len(files))
    for p in files:
        d=json.loads(git('show',ref+':'+p))
        if d['ket_luan']!='approve': count.update({f['class_slug'] for f in d['findings']})
    print('own',dict(count))
    count+=carry
    print('cumulative',dict(count))
    carry=collections.Counter({k:2 for k,v in count.items() if v>=2})
