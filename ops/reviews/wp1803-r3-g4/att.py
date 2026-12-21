from finalsetup import *
import zipfile,io
R=BIG/'R'
def snapshot():
    req(git('-C',R,'rev-parse','HEAD')==T and git('-C',R,'rev-parse','HEAD^{tree}')=='b208204c8e69c15381afd79e4f45196e053491ad','identity')
    req(git('-C',R,'status','--porcelain','--ignored','-uall')=='?? input-wp1803.md','unexpected files')
    req(not git('-C',R,'diff','HEAD','--name-only'),'changed')
    return sha(R/'input-wp1803.md')
if sys.argv[1]=='begin':
    lock(first=True)
    try:
        verify('R')
        b=base64.b64decode(Path('packet.b64').read_bytes())
        req(hashlib.sha256(b).hexdigest()=='3fd9eddac51b13bba4556fe63cb5830cb765e977bae79703f51d720fc7bd1aa5','review archive')
        z=zipfile.ZipFile(io.BytesIO(b))
        req(hashlib.sha256(z.read('spec.md')).hexdigest()=='e90fcc98b1d5c3080346ac4b538d6e7f9d74cf153350e79f4a7be7a1d3398b15','spec')
        req(hashlib.sha256(z.read('lease.yaml')).hexdigest()=='d24e6aed4bf86fc2dfdf91125161bc60e42ad7a69e7ce8d555fdecfc66f9d9de','lease')
        parts=[n.encode()+b'\n'+z.read(n) for n in z.namelist()]
        for base,expected in [(B,'93322fdf6bf04266cf58b6117d210bfe25926809f164f7fae21af5b6c83ab50e'),(T+'^','a02bdc94af5add92625bccbc38b54f08e1a114370eb91cd0e0d81358dd223f90')]:
            diff=sp.check_output(['git','-C',R,'diff',base,T])
            req(hashlib.sha256(diff).hexdigest()==expected,'diff')
            parts+=[git('-C',R,'diff','--numstat',base,T).encode(),diff]
        parts.append(git('-C',R,'show','-s','--format=%H %T %P',T,T+'^',B).encode())
        for name,a,b in [('launcher.py',480,552),('launcher.py',650,855),('launcher.py',944,1111),('launcher.py',1425,1574),('launcher.py',3110,3368),('launcher_test.py',1312,1379),('launcher_test.py',2030,2120),('launcher_test.py',15169,15408),('launcher_test.py',18998,19028)]:
            lines=(R/'.claude/dev'/name).read_text(encoding='utf8').splitlines()
            parts.append((name+'\n'+'\n'.join(str(i)+' '+lines[i-1] for i in range(a,b+1))).encode())
        for pat in ['THE_VONG_VA_REVIEW.md','adr/0068*','adr/0069*','adr/0060*']:
            parts.append(next((R/'docs').glob(pat)).read_bytes())
        parts.append(z.read('prompt.md'))
        (R/'input-wp1803.md').write_bytes(b'\n\n'.join(parts))
        pre=snapshot()
        Path('before.txt').write_text(pre)
        log(review_pre=pre,head=T)
    except BaseException:lock(release=True);raise
elif sys.argv[1]=='beat':lock()
else:
    try:
        req(snapshot()==Path('before.txt').read_text(),'changed inputs')
        matches=list((P/'reviewruns').glob('*/run.json'))
        req(len(matches)==1,'runs')
        p=matches[0]
        d=json.loads(p.read_bytes())
        req(d['head']==T and sha(p.parent/'stdout.log')==d['stdout_sha256'],'head or hash')
        log(review_post=snapshot(),id=d['run_id'],head=T,stdout_sha256=d['stdout_sha256'],rc=d['ma_thoat'],status=d['trang_thai'])
        record([now(),sid,'wp1803',T,'agy-ma5','','','',d.get('thoi_luong_giay'),'agy','','','review rc='+str(d['ma_thoat'])])
    finally:lock(release=True)
