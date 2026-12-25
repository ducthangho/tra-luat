import shutil,subprocess,sys
from pathlib import Path
S=Path('/tmp/claude-0/s/862171019894/scratchpad'); G=S/'w1907'
P='scripts/devtunnel-host.ps1'; M='references/devtunnel.md'
L=[('goc',P,'',''),('T17-6-gio',P,"'MINUTE', '/MO', '30'","'HOURLY', '/MO', '6'"),('T17-interval',P,'IntervalMin = 30','IntervalH = 6'),
('T18-6',M,'mỗi 30 phút','mỗi 6 giờ'),('T18-sau',M,'mỗi 30 phút','mỗi sáu giờ'),('T18-ngat-dong(xanh)',M,'mỗi 30 phút','mỗi 30\n> phút')]
for i,(t,f,a,b) in enumerate(L):
    d=S/f'dbpy/{i}'; k=d/'.agents/skills/dieu-khien-may-tinh'
    if not k.exists(): shutil.copytree(G/'.agents/skills/dieu-khien-may-tinh',k,ignore=shutil.ignore_patterns('target'))
    p=k/f; x=(G/'.agents/skills/dieu-khien-may-tinh'/f).read_text('utf-8')
    if a: assert x.count(a)==1,(t,x.count(a)); x=x.replace(a,b)
    p.write_text(x,'utf-8')
    r=subprocess.run([sys.executable,'scripts/test_dkmt.py','--only','docs:watchdog'],cwd=k,capture_output=True,text=True); print(t,r.returncode,[l[:140] for l in r.stdout.splitlines()])
