from more import *
import tempfile,json
root=n/'data'
if not root.exists():
    shutil.copytree(base,root)
    shutil.copytree(n/'target',root/'target')
d=root/'dkmt-hostd'
env={**os.environ,'CARGO_TARGET_DIR':str(root/'target')}
test=base.parent/'scripts/test_dkmt.py'
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
orig='fs::read_to_string(format!("/proc/{}/stat", pid))'
boot='fs::read_to_string("/proc/sys/kernel/random/boot_id")'
cut=""".map(|s| {
    let (name,fields)=s.rsplit_once(") ").unwrap();
    let v:Vec<_>=fields.split(' ').take(20).collect();
    let head=format!("{name}) {}",v.join(" "));
    head[..head.len()-1].to_string()
})"""
empty=""".map(|s| format!("{} () {}",pid,s.rsplit_once(") ").unwrap().1))"""
short=""".map(|s| s.split(' ').take(21).collect::<Vec<_>>().join(" "))"""
changes={'blank':(boot,'Ok(String::new())'),'short':(orig,orig+short),'digits':(orig,orig+cut),'noname':(orig,orig+empty)}
for key,(a,b) in changes.items():
    assert src.count(a)==1
    (d/'src/supervisor.rs').write_text(src.replace(a,b)+t)
    sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env=env,check=True)
    mutant=root/'target/debug/dkmt-hostd'
    with tempfile.TemporaryDirectory(dir=n) as tmp:
        Rig,alive=scope['hostd_cases'](str(n/'target/debug/dkmt-hostd'), Path(tmp))
        with Rig() as r:
            pid=r.old['mcpPid']
            assert r.old.get('mcpStartId') and alive(pid)
            def run(*args):
                p=sp.run([mutant,'host',*args,'--state-path',r.state],env=scope['clean_env'](r.home),capture_output=True,text=True,timeout=25)
                new=json.loads(r.state.read_text())
                if new['mcpPid'] not in [0,pid]:
                    proc=Path(f"/proc/{new['mcpPid']}/stat")
                    actual='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+proc.read_text().rsplit(') ',1)[-1].split()[19]
                    (r.home/'second').write_text(json.dumps({**new,'mcpStartId':actual}))
                print(key,args[0],p.returncode,'before',pid,'stored',new['mcpPid'],'same bytes',r.state.read_bytes()==before,'oldWorks',r.works(),'storedAlive',new['mcpPid']!=0 and alive(new['mcpPid']),'err_unknown','Cannot tell' in p.stderr+p.stdout,flush=True)
            if key=='noname':
                r.state.write_text(json.dumps({k:v for k,v in r.old.items() if k!='mcpStartId'}))
            before=r.state.read_bytes()
            run('stop','--force')
            r.state.write_bytes(before)
            run('start','--port',str(scope['closed_port']()),'--dc-entry',str(r.dc),'--transport-mode','direct')
        ids=[pid]
        if (r.home/'second').exists():ids.append(json.loads((r.home/'second').read_text())['mcpPid'])
        print(key,'cleanup',[(i,alive(i)) for i in ids],flush=True)
        assert all(not alive(i) for i in ids)
