from pathlib import Path
import subprocess as sp, time, os, json, tempfile
root=Path(__file__).parent
js="""process.title = 'node'; const s = require('http').createServer((q,r)=>{
r.setHeader('X-DKMT-Actual-Computer',require('os').hostname()); r.statusCode=200; r.end('{"ok":true}'); if(q.url==='/shutdown'){console.log('shutdown'); setTimeout(()=>process.exit(0),6200)}
}).listen(0,'127.0.0.1',()=>console.log(s.address().port))"""
with tempfile.TemporaryDirectory(dir=root) as t:
    st=Path(t)/'host.json'
    with sp.Popen(['node','-e',js],stdout=sp.PIPE,text=True) as child:
        try:
            port=int(child.stdout.readline())
            ticks=Path('/proc/%d/stat'%child.pid).read_text().rsplit(') ',1)[-1].split()[19]
            sid='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+ticks
            st.write_text(json.dumps(dict(mcpPid=child.pid, mcpStartId=sid, localSecret='s'*40, port=port,transportMode='direct')))
            before=st.read_bytes()
            with sp.Popen([root/'target/debug/dkmt-hostd','stop','--state-path',st],stdout=sp.PIPE,stderr=sp.PIPE,text=True) as p:
                assert child.stdout.readline().strip()=='shutdown'
                start=time.monotonic(); time.sleep(5.2)
                print('t=5.2s; node rc',child.poll(),'stop rc',p.poll(),'unchanged',before==st.read_bytes())
                out,err=p.communicate(timeout=22)
                print('elapsed',round(time.monotonic()-start,2),'node rc',child.poll(),'stop rc',p.returncode,'stored pid',json.loads(st.read_text())['mcpPid'],'error',err.strip())
        finally:
            if child.poll() is None: child.terminate()
