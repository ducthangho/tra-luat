from pathlib import Path
import os, shutil, subprocess as sp
n=Path.cwd()
t=n/'coverage'
shutil.copytree(os.environ['U'],t,dirs_exist_ok=True)
p=t/'dkmt-hostd/src/supervisor.rs'
s=p.read_text()
b=Path(os.environ['B'])
env=dict(os.environ,CARGO_TARGET_DIR=str(n/'target-coverage'))
extra=r"""
    #[test]
    fn rv_result_identity(){
        let f=running("returned");
        f.edit(|s| {s.url.clear(); s.tunnel_start_id=OURS[1].into();});
        f.starts.lock().unwrap().insert(200,"linux:b-1:300".into());
        let st=start(&f,&opts(),&f.path,None).unwrap();
        let ready=|s:&HostState| serde_json::from_str::<Value>(&status_json(&f,Some(s),18765)).unwrap()["TunnelReady"].clone();
        println!("REPORT result={} disk={}",ready(&st),ready(&f.disk()));
        assert_eq!(ready(&st),json!(false));
    }
    #[test]
    fn rv_retry_child(){
        let f=stopped("retry-child").on("open",|f|{
            f.starts.lock().unwrap().insert(777,"linux:b-1:300".into());
            f.fails.lock().unwrap().push("acl");
        }).on("pause",|f|{
            if f.count("pause")==1{
                f.fails.lock().unwrap().clear();
                f.starts.lock().unwrap().remove(&777);
            }
        });
        tunnel_round(&f,Path::new("x"),&setup(),&f.path);
        println!("RETRY attempts={} pid={} time={:?}",f.count("acl"),f.disk().tunnel_pid,f.disk().tunnel_start_id);
        assert_eq!(f.count("acl"),2);
        assert_eq!(f.disk().tunnel_start_id,"linux:b-1:300");
    }
    #[test]
    fn rv_shorter(){
        let f=running("shorter");
        f.edit(|s|s.tunnel_start_id="linux:b-1:999".into());
        f.starts.lock().unwrap().insert(200,"linux:b-1:99".into());
        let status:Value=serde_json::from_str(&status_json(&f,Some(&f.disk()),18765)).unwrap();
        println!("PREFIX ready={}",status["TunnelReady"]);
        assert_eq!(status["TunnelReady"],false);
    }
"""
def run(name,args,code):
    p.write_text(code)
    r=sp.run(['cargo','+1.83.0','test','--locked','--offline']+args,cwd=p.parents[1],env=env,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    (n/(name+'.txt')).write_text(r.stdout)
    print(name,r.returncode,*[l[:150] for l in r.stdout.splitlines() if any(k in l for k in ['test result','REPORT','RETRY','PREFIX','... FAILED','error['])],sep=' ',flush=True)
    return r.returncode
m=[
 ('ok','    Ok(latest)\n}', '    Ok(latest)\n}'),
 ('return','    Ok(latest)\n}', '    latest.tunnel_start_id.clear();\n    Ok(latest)\n}'),
 ('retry','        if !recorded {','        if !recorded {\n            let start = io.started(pid);'),
 ('prefix','|| start == now {','|| start.starts_with(&now) {')]
for label,a,x in m:
    assert s.count(a)==1,(label,s.count(a))
    variant=s.replace(a,x)
    p.write_text(variant)
    r=sp.run(['python3','-B',str(b/'kiem-giu-nguyen.py'),os.environ['A'],str(p)],capture_output=True,text=True)
    print('T2',label,r.returncode,r.stdout.strip(),flush=True)
    if label!='ok': run('test-'+label,[],variant)
    run('extra-'+label,['--','rv_','--nocapture','--test-threads=1'],variant.rstrip()[:-1]+extra+'}\n')
