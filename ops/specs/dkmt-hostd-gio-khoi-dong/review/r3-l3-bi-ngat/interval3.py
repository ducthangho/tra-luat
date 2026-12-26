from pathlib import Path
import shutil,sys,os,subprocess as sp
for n,(label,src) in enumerate(zip(['base','r3'],sys.argv[1:])):
    d=Path('interval2-'+label)
    shutil.copytree(src,d,dirs_exist_ok=True)
    p=d/'dkmt-hostd/src/supervisor.rs'
    s=p.read_text()
    def inject(a,b):
        global s
        assert s.count(a)==1,a
        s=s.replace(a,a+'\n'+b)
    inject('fn process_image(pid: u32) -> Option<String> {\n    if pid == 0 {\n        return None;\n    }','''
    if pid==60001 || pid==60002 {
        let stage=STAGE.load(Ordering::SeqCst);
        if stage==2 { return Some("other".into()); }
        return Some(if pid==60001 {"node"} else {"devtunnel"}.into());
    }''')
    if label=='r3':
        inject('fn process_start(pid: u32) -> String {\n    let read = |path: &str| fs::read_to_string(path).unwrap_or_default();','''
    if pid==60001 || pid==60002 { return if STAGE.load(Ordering::SeqCst)==1 {"windows:300"} else {"windows:100"}.into(); }''')
    inject('fn ask_bridge(port: u16, secret: &str, route: &str, limit: Duration) -> Option<(u16, Value)> {','''
    if port==11999 {
        if route=="POST /shutdown" {STAGE.store(REPLACEMENT.load(Ordering::SeqCst),Ordering::SeqCst);}
        return Some((200,Value::Null));
    }''')
    hook='let _ = run_with_timeout(&mut cmd, Duration::from_secs(10));'
    assert s.count(hook)==1
    s=s.replace(hook,'''let _ = &mut cmd;
    // Stub only. No process is ever signaled: model another process at dispatch.
    STAGE.store(1,Ordering::SeqCst);
    println!("DISPATCH pid={pid} at_dispatch=windows:300");''')
    i=s.index('#[cfg(test)]\nmod tests {')
    s=s[:i]+'''static STAGE: AtomicU64=AtomicU64::new(0);
static REPLACEMENT: AtomicU64=AtomicU64::new(1);
'''+s[i:]
    s=s.rstrip()[:-1]+'''
    #[test]
    fn rv_interval(){
        for when in [0,1] {
            for role in ["mcp","tunnel"] {
                let f=stopped("interval");
                let mut v=json!({"port":11999,"mcpPid":0,"tunnelPid":0});
                v[format!("{role}Pid")]=json!(if role=="mcp" {60001} else {60002});
                v[format!("{role}StartId")]=json!("windows:100");
                fs::write(&f.path,v.to_string()).unwrap();
                STAGE.store(when,Ordering::SeqCst);
                println!("CASE already_changed={when} role={role}");
                stop(&RealIo,&f.path,11999,true).unwrap();
            }
        }
        for after in [1,2] {
            STAGE.store(0,Ordering::SeqCst);
            REPLACEMENT.store(after,Ordering::SeqCst);
            let r=stop_bridge(60001,11999,"",false,Duration::from_millis(1));
            println!("WAIT new_image={} ok={}",if after==1 {"node"} else {"other"},r.is_ok());
        }
    }
}
'''
    p.write_text(s)
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','rv_interval','--nocapture'],cwd=p.parents[1],env=dict(os.environ,CARGO_TARGET_DIR=os.environ['CARGO_TARGET_DIR']),text=True,capture_output=True)
    print(label,r.returncode,r.stdout,r.stderr[:900],flush=True)
    r.check_returncode()
