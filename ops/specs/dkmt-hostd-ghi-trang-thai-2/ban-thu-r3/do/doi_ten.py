import sys,re
src=open('/tmp/claude-0/s/652141465725/scratchpad/log4/do_dung.py').read()
exec(src[:src.index("for kind in")])
import shutil
old=H; H=str(home/'dkmt-hostd-r3'); shutil.copy(old,H)
print(start(19211)); d=json.loads(st.read_text()); p=d['mcpPid']; al=lambda x: os.path.exists(f'/proc/{x}')
print('stop',host('stop'),'song',al(p),'mcpPid tren dia',json.loads(st.read_text())['mcpPid'],open(home/'o').read()[-250:])
print('start cong moi',start(19212),'host cu song',al(p)); q=json.loads(st.read_text())['mcpPid']; print('start cung cong',start(19212),open(home/'o').read()[-200:]);
import signal
for x in {p,q,json.loads(st.read_text())['mcpPid']}:
    if x and al(x): os.kill(x,signal.SIGKILL)
