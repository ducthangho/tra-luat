from collections import Counter
import re
from pathlib import Path
d=Path(__file__).resolve().parent
def norm(t):
    lines=(d/('ruff-'+t+'.log')).read_text().splitlines()
    issues=Counter()
    for line in lines:
        if m:=re.match(r'^(.+?\.py):(\d+):(\d+): (F\d+) (.+)$',line):
            path,ln,col,code,msg=m.groups()
            raw=(d/t/path).read_text().splitlines()[int(ln)-1]
            issues[(path,col,code,msg,raw)]+=1
    assert 'Found %d errors.'%sum(issues.values()) in lines and int((d/('ruff-'+t+'.rc')).read_text())==1
    print(t,sum(issues.values()),Counter(k[3-1] for k in issues.elements()))
    return issues
b=norm('base')
h=norm('head')
print('added:',h-b,'removed:',b-h)
assert h==b
