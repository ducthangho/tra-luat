import json,subprocess,glob,sys
runs=[]
for f in sorted(glob.glob('runs-*.json')): runs+=json.load(open(f))['workflow_runs']
out=[]
for r in runs:
    j=json.loads(subprocess.run(['gh','api',f"repos/ducthangho/tra-luat/actions/runs/{r['id']}/jobs?filter=latest&per_page=100"],capture_output=True,text=True).stdout or '{}')
    for x in j.get('jobs',[]):
        if x['name'].startswith('gate-registry') and 'ubuntu-latest' in x.get('labels',[]):
            st=[s for s in x.get('steps',[]) if s['name']=='test registry']
            out.append(dict(run=r['id'],attempt=r['run_attempt'],event=r['event'],created=r['created_at'],head=r['head_sha'],branch=r['head_branch'],job=x['id'],name=x['name'],concl=x['conclusion'],step=st[0] if st else None))
json.dump(dict(n_runs=len(runs),jobs=out),open('jobs.json','w'),indent=1)
print(len(runs),len(out))
