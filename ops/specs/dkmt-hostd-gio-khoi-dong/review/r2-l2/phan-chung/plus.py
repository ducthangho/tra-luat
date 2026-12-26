from pathlib import Path
import os,sys,subprocess as sp,shutil
for v,src in zip(('base','r1','r2'),sys.argv[1:]):
    tgt=Path('more-'+v); shutil.copytree(src,tgt,dirs_exist_ok=True)
    path=tgt/'dkmt-hostd/src/supervisor.rs'; text=path.read_text()
    extra=Path('new-cases.rs').read_text()+Path('cases-plus.rs').read_text()
    if v=='r2':
        extra=extra.replace('// CLOCK','f.starts.lock().unwrap().insert(pid,live.into());').replace('// OPEN_CLOCK','f.starts.lock().unwrap().insert(777,if gap {String::new()} else {"linux:b-1:300".into()});').replace('// RETURN_CLOCK','f.starts.lock().unwrap().insert(777,"linux:b-1:300".into());')
    if v=='r1':
        loc='fn process_start(pid: u32) -> String {\n    let read'
        assert text.count(loc)==1
        text=text.replace(loc,'''thread_local! { static FO: std::cell::RefCell<std::collections::HashMap<u32,String>> = std::cell::RefCell::new(std::collections::HashMap::new()); }
fn process_start(pid: u32) -> String {
    if let Some(s)=FO.with(|k| k.borrow().get(&pid).cloned()) { return s; }
    let read''')
        extra=extra.replace('// CLOCK','FO.with(|k| k.borrow_mut().insert(pid,live.into()));').replace('// OPEN_CLOCK','FO.with(|k| k.borrow_mut().insert(777,if gap {String::new()} else {"linux:b-1:300".into()}));').replace('// RETURN_CLOCK','FO.with(|k| k.borrow_mut().insert(777,"linux:b-1:300".into()));')
    path.write_text(text.rstrip()[:-1]+extra+'}\n')
    r=sp.run(['cargo','+1.83.0','test','--locked','--offline','--','rv_new','--test-threads=1','--nocapture'],cwd=path.parents[1],env=dict(os.environ,CARGO_TARGET_DIR=str(Path.cwd()/('target-m'+str(['base','r1','r2'].index(v))))),text=True,stderr=sp.STDOUT,stdout=sp.PIPE)
    Path('more-'+v+'.log').write_text(r.stdout)
    print(v,r.returncode,*[l for l in r.stdout.splitlines() if any(t in l for t in ['force=false known=true','CHECK taken=true gap=true','same=true ok=','error[','test result'])],sep='\n',flush=True)
    r.check_returncode()
