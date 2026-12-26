from pathlib import Path
import subprocess as sp,sys,time,json,concurrent.futures,tempfile,os
js="""process.title="node";
const s=require('http').createServer((q,r)=>{
    r.setHeader("X-DKMT-Actual-Computer",require('os').hostname());
    if (q.url==="/shutdown") {
        console.log("ack-in-22s"); setTimeout(()=>{r.end("{}"); setTimeout(()=>process.exit(0),420);},22000);
    } else r.end("{}");
}).listen(0,'127.0.0.1',()=>console.log(s.address().port));"""
def measure(exe):
    with tempfile.TemporaryDirectory() as loc, sp.Popen(['node','-e',js],stdout=sp.PIPE,text=True) as child:
        try:
            port=int(child.stdout.readline())
            sid='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+Path(f'/proc/{child.pid}/stat').read_text().rsplit(') ',1)[1].split()[19]
            state=Path(loc)/'state.json'
            state.write_text(json.dumps(dict(mcpPid=child.pid,mcpStartId=sid,port=port,transportMode="direct",localSecret="x"*40)))
            t=time.monotonic()
            out=sp.run([exe,'host','stop','--state-path',str(state)],cwd=loc,env=dict(os.environ,HOME=loc),capture_output=True,text=True,timeout=42)
            print(exe,child.pid,round(time.monotonic()-t,3),out.returncode,child.poll(),json.loads(state.read_text())['mcpPid'],out.stderr)
        finally:
            if child.poll() is None:child.terminate()
with concurrent.futures.ThreadPoolExecutor(2) as pool: list(pool.map(measure,sys.argv[1:]))
