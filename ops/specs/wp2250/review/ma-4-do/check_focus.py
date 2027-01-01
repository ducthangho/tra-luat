from collections import Counter
from pathlib import Path
import re
d=Path(__file__).resolve().parent
def read(where):
    f=(where/'focus.log').read_text()
    cases=re.findall(r'^KE_CA (\S+)$',f,re.M)
    pairs=re.findall(r'^KE_DOT_BIEN (\S+) -> (\S+)$',f,re.M)
    controls=re.findall(r'^KE_DOI_CHUNG (\S+) -> (\S+)$',f,re.M)
    results=re.findall(r'^  ok  (\S+) → giết 1 ca đích · 3 đối chứng khác họ còn sống$',f,re.M)
    assert len(set(cases))==len(cases)
    assert len(set(results))==len(results)==len(pairs)==len(controls)
    assert Counter(results)==Counter(k for k,v in pairs)==Counter(k for k,v in controls)
    assert all(len(set(v.split(',')))==3 for k,v in controls)
    assert set(v for k,v in pairs)<=set(cases)
    assert 'KE_DOI_CHUNG_VANG' not in f
    return set(cases),set(pairs),set(controls)
assert (d/'focus.rc').read_text().strip()=='0'
f=(d/'focus.log').read_text()
assert 'nền: 37/37 đạt · BỎ QUA: 0' in f and 'TỔNG: ĐẠT' in f and f.endswith('TT_MANH: rc=0 ca=37 dot_bien=97 luot=97\n')
a,b,c=read(d)
x,y,z=read(Path('/tmp/wp2250-m3'))
assert len(a)==37 and len(b)==97 and x<a and y<b and z<c
case='k2g2210_ten_trung_khoang_commit'
assert a-x=={case}
assert b-y=={('k2g2210_bo_gach_'+pos,case) for pos in 'pq'}
print('ca',len(a),'dot_bien',len(b),'doi_chung',len(c)*3,'bo_qua 0')
print('new',sorted(a-x),sorted(b-y))
