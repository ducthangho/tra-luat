import json,re,statistics,datetime as dt,collections
d=json.load(open('jobs.json'))
P=[x for x in d['jobs'] if x['concl']=='success' and x['hau_due']]
P.sort(key=lambda x:x['created'])
T=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
rows=[];khong_ban_ghi=[];khong_buoc=[]
for x in P:
    L=open(f"logs/{x['job']}.log",encoding='utf-8',errors='replace').read()
    kh=re.search(r'CI_DANG_KY_KE_HOACH ops/ci_provenance_test\.py: (\S+)',L)
    dat=re.search(r'CI_DANG_KY ops/ci_provenance_test\.py: (\S+)',L)
    cd=None
    for m in re.finditer(r'CI_DANG_KY_THOI_GIAN (\{.*\})',L):
        try: j=json.loads(m.group(1))
        except Exception: continue
        for b in j.get('bo',[]):
            if b['duong_dan']=='ops/ci_provenance_test.py': cd=b['che_do']
    s=x.get('step'); sec=(T(s['completed_at'])-T(s['started_at'])).total_seconds() if s and s.get('completed_at') and s.get('started_at') else None
    if cd is None: khong_ban_ghi.append(x['job'])
    if sec is None: khong_buoc.append(x['job'])
    rows.append(dict(run=x['run'],job=x['job'],event=x['event'],created=x['created'],head=x['head'][:7],ke_hoach=kh.group(1) if kh else None,dat=dat.group(1) if dat else None,che_do=cd,giay_buoc=sec,khoi_nhe=('KHOI_NHE' in L or 'che do nhe' in L.lower())))
print('quan the', len(P), 'khong ban ghi', len(khong_ban_ghi), 'khong buoc', len(khong_buoc))
print('ke_hoach', collections.Counter(r['ke_hoach'] for r in rows))
print('che_do', collections.Counter(r['che_do'] for r in rows))
nhe=[r for r in rows if r['ke_hoach']=='nhe']
print('dau tien nhe:', nhe[0] if nhe else None)
cdv=[r['che_do'] for r in rows if r['che_do']]
print('ty le day_du', sum(c=='day_du' for c in cdv), '/', len(cdv), round(100*sum(c=='day_du' for c in cdv)/len(cdv),1) if cdv else None)
sv=[r['giay_buoc'] for r in rows if r['giay_buoc'] is not None]
print('trung vi buoc', statistics.median(sv) if sv else None, 'n', len(sv), 'min', min(sv), 'max', max(sv))
print('cua so', rows[0]['created'], '->', rows[-1]['created'])
json.dump(rows,open('bang.json','w'),indent=1)
