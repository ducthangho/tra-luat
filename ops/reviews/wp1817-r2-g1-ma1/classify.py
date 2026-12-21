import collections,json,re,ast
from pathlib import Path
verdict=Path('reviewruns/2a9cfd8e/stdout.log').read_text()
fixture=set(re.findall(r'^\d+\. `([a-z0-9A-Z_]+)`',verdict.split('**Danh sách đích danh 14')[1].split('- Kèm')[0],re.M))
assert len(fixture)==14
def classify(name,r):
    w=r['when']
    expr=r['expr']
    if expr.startswith(('_t70_', '_r1336_', '_wp831_', '_r1078_', '_wp858_', 'bang(')):
        return 'return-call'
    if w in (['if not LA_WINDOWS'],["if platform.system() not in ('Linux', 'Windows')"]):
        return 'not-on-Windows'
    if w in (['if ly_do'],['if not than'],['if py is None'],['if not bash'],['if vo is None'],['if _k124_locale_giai_ma_duoc()']) or 'symlink' in expr or 'jsonschema' in expr:
        return 'required-environment'
    if name in fixture:return 'required-fixture'
    if name.startswith(('r927_lenh_run_', 'r927_cmdline_tho_', 'r1252_doi_to_tien_', 'r1252_status_va_')):return 'partial-review'
    if 'shell POSIX' in expr:return 'shell-contract-review'
    if w:return 'platform-review'
    raise ValueError((name,r))
for side in ('base','T'):
    d=json.load(open(side+'-returns.json'))
    counts=collections.Counter()
    for name,rows in d['cases'].items():
        for row in rows:
            label=classify(name,row)
            row['category']=label
            counts[label]+=1
    assert counts['required-fixture']==14 and sum(counts.values())==170
    print(side,len(d['cases']),dict(counts))
    Path(side+'-classified.json').write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
