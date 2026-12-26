from pathlib import Path
import sys
top=Path(__file__).parent
test=Path(sys.argv[1])
source=test.read_text()
scope={'__file__':str(test),'__name__':'fixture'}
exec(source[:source.index('    def in_background(fn')]+'    return Rig,alive\n',scope)
import tempfile,json,time
with tempfile.TemporaryDirectory(dir=top) as d:
    def rig(binname):
        return scope['hostd_cases'](str(top/binname/'debug/dkmt-hostd'), Path(d))
    Rig,alive=rig('target')
    Broken,_=rig('io-target')
    def state(r):
        st=json.loads(r.state.read_text())
        return (st['mcpPid'], 'mcpStartId' in st, alive(r.old['mcpPid']))
    with Rig() as r:
        print('Start: pid, has start, old alive',state(r))
        st={**r.old,'mcpStartId':r.old['mcpStartId']+'0'}
        r.state.write_text(json.dumps(st))
        r.run("stop","--force")
        print('Wrong time, stop --force rc=0',state(r))
        st=json.loads(r.state.read_text())
        st["mcpStartId"]=r.old['mcpStartId']
        r.state.write_text(json.dumps(st))
        r.run("stop")
        print('Restore time only, stop rc=0',state(r),'works',r.works())
        r.state.write_text(json.dumps(r.old))
        r.run("stop")
        print('Restore both, stop rc=0',state(r))
    with Rig() as r:
        print('Before i/o fault',state(r))
        Broken.run(r,'stop','--force')
        print('Error opening only boot_id, stop --force rc=0',state(r),'works',r.works())
    with Rig() as r:
        print('Before i/o fault',state(r))
        r.run=lambda *a,**k:Broken.run(r,*a,**k)
        try:
            r.start()
        finally:
            del r.run
            (r.home/'second').write_text(r.state.read_text())
        print('Error opening only boot_id, changed port, start rc=0',state(r),'old works',r.works(),'new alive',alive(json.loads(r.state.read_text())['mcpPid']))
    print('after cleanup old/new alive',alive(r.old['mcpPid']),alive(json.loads((r.home/'second').read_text())['mcpPid']))
