from pathlib import Path
import sys, tempfile, json, time, subprocess
top=Path(__file__).parent
test=Path(sys.argv[1])
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
with tempfile.TemporaryDirectory(dir=top) as d:
    Rig,alive=scope['hostd_cases'](str(top/'target/debug/dkmt-hostd'),Path(d))
    def wait_until(condition):
        for _ in range(600):
            if condition(): return True
            time.sleep(.025)
        return False
    with Rig() as r:
        with subprocess.Popen([top/'paused-target/debug/dkmt-hostd','host','stop','--state-path',r.state],cwd=r.home,env=scope['clean_env'](r.home),stdout=subprocess.PIPE,stderr=subprocess.PIPE) as first:
            try:
                assert wait_until(lambda:(r.home/'checked').exists())
                print('stop 1 checked old',r.old['mcpPid'],alive(r.old['mcpPid']))
                r.run('stop')
                assert not alive(r.old['mcpPid'])
                r.run('start','--transport-mode','direct','--port',str(r.old['port']),'--dc-entry',str(r.dc))
                second=json.loads(r.state.read_text())
                (r.home/'second').write_text(r.state.read_text())
                print('after stop 2 and start',second['mcpPid'],second['mcpStartId']!=r.old['mcpStartId'],r.works())
            finally:
                (r.home/'resume').touch()
            out,err=first.communicate(timeout=12)
            print('stop 1 rc',first.returncode,'stored PID',json.loads(r.state.read_text())['mcpPid'],'new gone',wait_until(lambda:not alive(second['mcpPid'])))
        assert first.returncode==0
