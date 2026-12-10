import json,subprocess,os
d=json.load(open('jobs.json'))
for x in d['jobs']:
    if x['concl']!='success' or not x['hau_due']: continue
    j=json.loads(subprocess.run(['gh','api',f"repos/ducthangho/tra-luat/actions/jobs/{x['job']}"],capture_output=True,text=True).stdout)
    st=[s for s in j['steps'] if s['name'].startswith('test registry')]
    x['step']=st[0] if st else None
    p=f"logs/{x['job']}.log"
    if not os.path.exists(p) or os.path.getsize(p)==0:
        with open(p,'wb') as f: subprocess.run(['gh','api',f"repos/ducthangho/tra-luat/actions/jobs/{x['job']}/logs"],stdout=f)
json.dump(d,open('jobs.json','w'),indent=1)
print('xong')
