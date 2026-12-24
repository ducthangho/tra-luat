# start A mo host voi Desktop Commander that; A bi dong bang (SIGSTOP) ngay khi host co PID, tuc cha ban, lenh stop dung host. Host la con cua A.
import sys; sys.argv=['x','0']
src=open('/tmp/claude-0/s/652141465725/scratchpad/log4/dua.py').read(); exec(src[:src.index('P=24000')])
def tt(p):
    try: return open(f'/proc/{p}/stat').read().rsplit(')',1)[1].split()[0]
    except OSError: return 'het'
def mot(k,port):
    n=Nha(k); 
    o=open(n.d/'A','w+'); A=subprocess.Popen([n.h,'host','start','--transport-mode','direct','--public-url','https://x.example','--port',str(port),'--dc-entry',str(n.d/'dc.js'),'--state-path',str(n.st)],env=n.env,stdin=subprocess.DEVNULL,stdout=o,stderr=o); pid=0; t0=time.monotonic()
    while not pid:
        time.sleep(.002)
        try: pid=(n.song() or [0])[0]
        except Exception: pass
    A.send_signal(signal.SIGSTOP); time.sleep(3); con=open(f'/proc/{pid}/stat').read().rsplit(')',1)[1].split()[1]==str(A.pid)
    r=n.host('stop'); s=tt(pid); A.send_signal(signal.SIGCONT); rc=A.wait(); o.seek(0); A=[(rc,(time.monotonic()-t0)*1000,o.read())]; print('host la con cua A:',con)
    print(k,'| stop rc',r[0],'giay',round(r[1]/1000,1),'| /proc cua host ngay sau stop:',s,'|',r[2].strip()[-150:] if r[0] else 'ok','| start A rc',A[0][0],'giay',round(A[0][1]/1000,1),A[0][2].strip()[-90:],'| song',len(n.song()),flush=True); n.dep()
T=[threading.Thread(target=mot,args=(k,25100+10*i)) for i,k in enumerate(BIN)]; [t.start() for t in T]; [t.join() for t in T]
