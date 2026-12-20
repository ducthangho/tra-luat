from prep import *
group()
lock(first=True)
try:
    import ctypes,importlib.util
    r=P.parent/'codex1803g2'/'T'
    req(git('-C',r,'rev-parse','HEAD')==T and not git('-C',r,'status','--porcelain'),'wrong source')
    path=r/'.claude/dev/launcher.py'
    s=importlib.util.spec_from_file_location('orig',path)
    m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
    for code in (0,259):
        start=time.time()
        p=sp.Popen([str(F),'-B','-c',f'import sys;sys.stdin.read(1);sys.exit({code})'],stdin=sp.PIPE)
        key=m._khoa_danh_tinh(p.pid)
        def sample():
            return dict(wait=ctypes.windll.kernel32.WaitForSingleObject(ctypes.c_void_p(int(p._handle)),0),same=m._khoa_danh_tinh(p.pid)==key,alive=m._con_song_dung_khoa(p.pid,key))
        before=sample()
        p.stdin.close()
        rc=p.wait(20)
        after=sample()
        log(sha=T,pid=p.pid,code=code,rc=rc,before=before,after=after)
        record([now(),sid,'wp1803',T,'PID-'+str(code),int(not after['alive']),1,'old_alive' if after['alive'] else '',round(time.time()-start,2),'diag.py','','',str(after)])
finally:lock(release=True)
