from pathlib import Path
import json, tempfile, subprocess as sp, os, socket, time
root=Path(__file__).parent
with tempfile.TemporaryDirectory(dir=root) as t:
    st=Path(t)/'state.json'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        with sp.Popen(['node','-e',"process.title='devtunnel';console.log('ok');setInterval(()=>{},1000)"],stdout=sp.PIPE,text=True) as child:
            try:
                assert child.stdout.readline().strip()=='ok'
                stat=Path('/proc/%s/stat'%child.pid).read_text()
                assert '(devtunnel)' in stat
                ticks=stat.rsplit(') ',1)[-1].split()[19]
                sid='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+ticks
                orig=dict(tunnelPid=child.pid,tunnelStartId=sid,port=sock.getsockname()[1],tunnelId='fake')
                st.write_text(json.dumps(orig))
                def run(target,action):
                    p=sp.run([root/target/'debug/dkmt-hostd',action,'--state-path',st],env={**os.environ,'HOME':t,'DKMT_DISABLE_CLOUD_CREDS':'1'},capture_output=True,text=True,timeout=10)
                    s=json.loads(st.read_text())
                    print(target,action,'rc',p.returncode,'ready',json.loads(p.stdout)['TunnelReady'],'stored',s['tunnelPid'],'start kept',s.get('tunnelStartId')==sid,'alive',child.poll() is None,flush=True)
                run('target','status')
                run('io-target','status')
                run('io-target','stop')
                st.write_text(json.dumps(orig))
                run('target','stop')
                child.wait(timeout=3)
            finally:
                if child.poll() is None: child.terminate()
