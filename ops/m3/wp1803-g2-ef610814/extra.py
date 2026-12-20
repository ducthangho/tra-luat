from prep import *
group()
def probe():
    verify('T')
    sys.path.insert(0,str(H/'harness'))
    import runner
    runner.SCR=os.path.join(os.environ['LOCALAPPDATA'],'Temp',sid)
    cfg=json.loads((H/'harness/config.json').read_bytes())
    env={'F':dict(os.environ),'H':runner.build_env(cfg,str(O),'windows',py=str(V))}
    snap=P/'snapshot_final/.claude/dev'
    shutil.copytree(P/'T/.claude/dev',snap)
    path=snap/'launcher.py'
    src=path.read_text(encoding='utf8')
    a='    _ghi_so(thu_muc, ban_ghi, khoa_ky)\n    if a.json:'
    b='    ban_ghi.pop("snapshot_ket_qua", None)\n'+a
    req(src.count(a)==1,'snapshot anchor')
    initial=sha(path)
    path.write_bytes(src.replace(a,b).encode())
    log(supplement='drop final field',before=a,after=b,original=initial,modified=sha(path))
    for name,mode,dev,case in [('snapshot_final','F',snap,'r1252_trang_thai_khac_khong_bi_de'),('trace-H','H',P/'T/.claude/dev','t62_qua_han_ma_khong_giet_het_cay_phai_tra_125'),('trace-F','F',P/'T/.claude/dev','t62_qua_han_ma_khong_giet_het_cay_phai_tra_125')]:
        lock()
        code="""import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
sys.argv=sys.argv[1:]
import launcher_test as lt
old=lt.chay
def trace(*a,**kw):
    r=old(*a,**kw)
    if '--run-root' in a:
        for p in Path(a[a.index('--run-root')+1]).glob('*/run.json'):
            d=json.loads(p.read_bytes())
            print('TRACE',r.returncode,{k:d.get(k) for k in ['pid','ly_do_dung','trang_thai','ma_thoat','job_windows','giet_tron_ven','log_bam_cay_da_chet']})
    return r
if sys.argv[2].startswith('t62'):lt.chay=trace
rc=lt.main()
print('SIGNATURE',lt.LOAI_HONG)
sys.exit(rc)"""
        cmd=[str(V if mode=='H' else F),'-B','-u','-c',code,str(dev),'--lap-ca',case,'--lan','1']
        start=time.time()
        f=O/(name+'.log')
        with f.open('xb') as out:
            rc=sp.call(cmd,env=env[mode],cwd=dev.parents[1],stdout=out,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP)
        dur=round(time.time()-start,2)
        log(supplement=name,rc=rc,seconds=dur,sha256=sha(f))
        record([now(),sid,'wp1803',T,name,int(rc==0),1,case if rc else '',dur,'extra.py','','',f'{mode} supplemental rc={rc}'])
    verify('T')
req(any('"done": true' in line for line in (O/'run.jsonl').read_text().splitlines()),'pair incomplete')
lock(first=True)
try:probe()
finally:lock(release=True)
