import subprocess,shutil,os,hashlib
R='/tmp/claude-0/s/652141465725/scratchpad'; A=R+'/proto1874-m/.agents/skills/dieu-khien-may-tinh/rust'
W=R+'/wm7/r'; O=R+'/win-test9'; os.makedirs(O,exist_ok=True)
shutil.copytree(A,W,ignore=shutil.ignore_patterns('target'),dirs_exist_ok=True)
P=W+'/dkmt-hostd/src/supervisor.rs'; src=open(A+'/dkmt-hostd/src/supervisor.rs').read()
M=[('g16-bo-dat-quyen','        io.lock_acl(&tmp)?;\n',''),('g16-bo-thu-lai','        for _ in 0..14 {','        for _ in 0..0 {')]
def build(name,text):
    open(P,'w').write(text)
    r=subprocess.run('cargo +1.83.0 test --locked --offline --release --no-run --target x86_64-pc-windows-gnu --message-format=short'.split(),cwd=W+'/dkmt-hostd',capture_output=True,text=True,env={**os.environ,'CARGO_TARGET_DIR':R+'/wm7/t'})
    l=[x for x in r.stderr.splitlines() if 'Executable' in x]; assert l,(name,r.stderr[-900:])
    print([x for x in r.stderr.splitlines() if 'warning' in x])
    exe=l[0].split('(')[1].rstrip(')'); d=f'{O}/{name}.exe'; shutil.copy(exe,d); subprocess.run(['x86_64-w64-mingw32-strip',d],check=True)
    print(hashlib.sha256(open(d,'rb').read()).hexdigest(),name,flush=True)
build('wp1874-r3-test',src)
for n,a,b in M:
    assert src.count(a)==1,n; build('dotbien-1874-'+n,src.replace(a,b))
A2=A; A=R+'/master-r3/.agents/skills/dieu-khien-may-tinh/rust'; shutil.copytree(A,W,ignore=shutil.ignore_patterns('target'),dirs_exist_ok=True); build('nen-c423bf06-test',open(A+'/dkmt-hostd/src/supervisor.rs').read()); shutil.copytree(A2,W,ignore=shutil.ignore_patterns('target'),dirs_exist_ok=True)
