from more import *
import json,tempfile
with tempfile.TemporaryDirectory(dir=n) as tmp:
    home=Path(tmp); path=home/'state.json'
    def cmd(*args):
        return sp.run([n/'target/debug/dkmt-hostd','host',*args,'--state-path',path],env={**os.environ,'HOME':str(home)},capture_output=True,text=True,timeout=10)
    for has in (True,False):
        with sp.Popen(['node','-e','setInterval(()=>{},1000)']) as p:
            try:
                v=Path(f'/proc/{p.pid}/stat').read_text()
                t=v.rsplit(') ',1)[-1].split()[19]
                st={'port':0,'mcpPid':p.pid}
                if has:st['mcpStartId']='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+str(int(t)+1)
                path.write_text(json.dumps(st))
                res=cmd('stop','--force')
                print('own_node',p.pid,'dated',has,'rc',res.returncode,'poll',p.poll(),'recorded',json.loads(path.read_text())['mcpPid'])
                assert res.returncode==0 and ((p.poll() is None)==has)
            finally:
                if p.poll() is None:p.terminate()
