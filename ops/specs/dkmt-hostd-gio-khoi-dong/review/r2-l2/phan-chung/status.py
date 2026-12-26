import subprocess as sp,json,os,tempfile,time
from pathlib import Path
w=Path.cwd()
with tempfile.TemporaryDirectory(dir=w/'tmp') as temp:
    q=Path(temp)/'state.json'
    with sp.Popen([str(w/'devtunnel'),'30']) as child:
        try:
            old=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
            tick=int(Path(f'/proc/{child.pid}/stat').read_text().rsplit(') ',1)[1].split()[19])
            for mode in ['equal','different','absent']:
                state=dict(mcpPid=0,tunnelPid=child.pid,port=1,transportMode='devtunnel')
                if mode!='absent': state['tunnelStartId']=f'linux:{old}:{tick-int(mode=="different")}'
                q.write_text(json.dumps(state))
                for label,prog in [('base',w/'pristine-base/debug/dkmt-hostd'),('r2',w/'pristine-r2/debug/dkmt-hostd'),('no_real_tunnel',w/'extras/no_real_tunnel/run/dkmt-hostd')]:
                    out=sp.run([prog,'host','status','--state-path',q],cwd=temp,env=dict(os.environ,HOME=temp),capture_output=True,text=True,timeout=10)
                    out.check_returncode(); result=json.loads(out.stdout)
                    print(mode,label,'rc',out.returncode,'pid',result['TunnelPid'],'ready',result['TunnelReady'],'stillAlive',child.poll() is None)
        finally:
            if child.poll() is None:child.terminate()
