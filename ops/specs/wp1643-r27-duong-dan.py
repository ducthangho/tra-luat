r"""Vet duong dan r27: moi cach viet --receipt x moi thu muc lam viec x hai kich ban, danh sach GitHub tre.
A: receipt co san, goi bang cach viet khac: 0 POST. B: gui that bang ten receipt khac trong cung thu muc, gui lai bang cach viet khac: tong 1 POST.
Truoc do vet moi chuoi ghep tu cac thanh phan la, hai chieu: co thanh phan dung bang '..' (tach theo '/', tren Windows them '\\' va ':') thi phai bi tu choi;
khong co, dang day du khong co '?' va khong qua 150 don vi UTF-16 thi phai duoc nhan dung dang day du. Hai cach tach sai da gap (r25, r26) chay cung phep vet va phai bi bat tren Windows.
Moi ca dung phong bi va ten receipt rieng nen khong phai don giua cac ca.
Cach viet khong tro dung tep that tren he dieu hanh thi bo qua va dem rieng. Dung: python -B duong-dan.py <thu muc chua ops/> [phan] [so phan]; phan chia theo do dai receipt, toi da 10 phan."""
import sys,os,tempfile,shutil,subprocess,collections,itertools
from pathlib import Path
from unittest import mock
sys.path.insert(0,sys.argv[1]+'/ops'); sys.dont_write_bytecode=True
import ban_giao as b, ban_giao_test as tt
I,N=(int(x) for x in (sys.argv[2:4] or (0,1)))
if not 0<=I<N<=10: sys.exit('phan sai: khong do gi')
NT=os.name=='nt'; X='\\\\?\\' if NT else ''; S=os.sep
T=tt.TransportTests(); T.setUp(); so=0; dem=collections.Counter(); bo=collections.Counter(); xau=[]; home=os.getcwd()
def co_cham(x):
    tu=''
    for z in x+'/':
        if z=='/' or NT and z in '\\:':
            if tu=='..': return True
            tu=''
        else: tu+=z
    return False
def vet_chuoi(f):
    sot=oan=n=0; vd=[]
    for dau in ('','\\','\\\\','\\\\.\\','//./','//?/','C:','C:\\','.\\C:','/','//'):
        for c in (1,2,3):
            for p in itertools.product(('..','.','a','a..b','C:','D:','C:..','C:a','','...','.. ','..a'),repeat=c):
                for g in '\\/':
                    goc=dau+g.join(p)+g+'r'; n+=1
                    for x in (goc,str(Path(goc))):
                        full=os.path.abspath(Path(x)); mong=None if co_cham(x) or '?' in full or len(full.encode('utf-16-le','surrogatepass'))>300 else str(Path(full))
                        try: co=str(f(Path(x)))
                        except b.HandoffError: co=None
                        if co!=mong: sot+=mong is None; oan+=mong is not None; vd.append((x,co,mong))
    return n,sot,oan,vd[:6]
def cu(tach):
    def f(p): b.require('..' not in tach(p) and '?' not in os.path.abspath(p) and len(os.path.abspath(p).encode('utf-16-le','surrogatepass'))<=300,'x'); return Path(os.path.abspath(p))
    return f
chuoi=None
if I==0:
    chuoi=vet_chuoi(b.receipt_path); print('chuoi: so, nhan nham, tu choi oan',*chuoi)
    for ten,tach in (('r25',lambda p:Path(p).parts),('r26',lambda p:str(p).replace(os.altsep or os.sep,os.sep).split(os.sep))):
        k=vet_chuoi(cu(tach)); print('doi chung',ten,k[:3])
        if NT and not k[1]: xau.append(('DOI_CHUNG_KHONG_BI_BAT',ten))
    if chuoi[1] or chuoi[2]: xau.append(('CHUOI',*chuoi[:3]))
def link(src,dst):
    if NT:
        import _winapi; _winapi.CreateJunction(str(src),str(dst))
    else: os.symlink(src,dst)
def chay(rc,api):
    e=D/f'env{so}'; e.write_bytes(W.encode())
    with mock.patch.object(sys,'argv',['x','post','--envelope',str(e),'--receipt',rc,'--repo','ducthangho/tra-luat','--issue','42','--actor','dispatcher-bot']),mock.patch.object(b,'gh_api',api):
        try: b.main(); return 'ok'
        except Exception as x: return type(x).__name__+':'+str(x)[:70]
D=Path(tempfile.mkdtemp(prefix='p')).resolve(); sub=None
try:
    nhan=D/'n'; nhan.mkdir(); (nhan/'x').mkdir(); (D/'kh').mkdir(); link(nhan,D/'kh'/'lk'); link(nhan/'x',D/'kh'/'lx')
    if NT:
        for q in 'QRTUVWYZ':
            if not os.path.exists(q+':\\') and subprocess.run(['subst',q+':',str(nhan)],capture_output=True).returncode==0: sub=q+':'; break
    cwds={'nhan':str(nhan),'x':str(nhan/'x'),'goc':D.anchor,'qua_lk':str(D/'kh'/'lk')}
    for n in (120,175,176,200,215,240):
        p=nhan/('s'*(n-len(str(nhan))-1)); p.mkdir(); cwds[f'sau{n}']=str(p)
    if NT and not sub: sys.exit('khong tao duoc o ao: khong do gi')
    def cach_viet(full,ten,c):
        v={'thang':full,'lk':str(D/'kh'/'lk')+S+ten,'lk_len':str(D/'kh'/'lx')+S+'..'+S+ten,'x_len':str(nhan/'x')+S+'..'+S+ten,'cham':str(nhan)+S+'.'+S+ten,'hai_gach':str(nhan)+S+S+ten,'vong':str(nhan)+(S+'x'+S+'..')*40+S+ten,'ten_tran':ten}
        if NT: v.update(mo_rong=X+full,thiet_bi='\\\\.\\'+full,tb_cham='\\\\.\\..\\'+full,tb_cham2='\\\\.\\..\\..\\'+full,tb_xuoi='//./../'+full.replace('\\','/'),nt='\\??\\'+full,hoa=full.upper(),xuoi=full.replace('\\','/'),cham_cuoi=full+'.',cach_cuoi=full+' ',cach_nhieu=full+' '*200,unc='\\\\localhost\\'+full[0]+'$'+full[2:],unc_dai='\\\\?\\UNC\\localhost\\'+full[0]+'$'+full[2:],o_tuong_doi=full[:2]+ten,hoi_len=str(nhan)+'\\a?\\..\\'+ten,subst=sub+'\\'+ten)
        rel=os.path.relpath(full,c); v.update(tuong_doi=rel,tuong_doi_vong=('..'+S+os.path.basename(c)+S)*12+rel); return v
    for dai in (len(str(nhan))+8,100,140,148,149,150,151,170,255,262)[I::N]:
        rong=dai-len(str(nhan))-1; assert 7<=rong<=250,rong
        for cn,c in cwds.items():
            for k in cach_viet(str(nhan)+S+'r',"r",c):
                for kb in 'AB':
                    so+=1; ten=f'{so}'.rjust(rong,'r'); full=str(nhan)+S+ten; that=X+full; os.chdir(c); rc=cach_viet(full,ten,c)[k]
                    W=tt.pack({**T.header,'event_id':f'E{so}'},'x\n'); r=tt.Comments()
                    if kb=='A':
                        r.post(W); Path(that).write_bytes(b.canonical(b.Issue(r.repo,42,[r.actor],r.api).fetch(1)[1]))
                        dung=any(os.path.exists(z) and os.path.samefile(z,that) for z in (rc,rc if rc.startswith('\\\\') else X+os.path.abspath(rc)))
                    elif dai>150: continue
                    else:
                        os.chdir(D); k1=chay(str(nhan)+S+f'g{so}',r.api); assert k1=='ok',k1; os.chdir(c)
                    if not dung: dem[f'KHONG_TRO_DUNG_{kb}']+=1; bo[k]+=1; continue
                    kq=chay(rc,T._hide_listings(r,2).api); dem[f'ca_{kb}']+=1; dem['tu_choi' if 'invalid --receipt' in kq else 'nhan']+=1
                    if co_cham(rc) and 'invalid --receipt' not in kq: dem['NHAN_HAI_CHAM']+=1; xau.append((kb,dai,cn,k,r.posts,kq))
                    if r.posts!=(kb=='B'): dem['GUI_TRUNG']+=1; xau.append((kb,dai,cn,k,r.posts,kq))
finally:
    os.chdir(home)
    if sub: subprocess.run(['subst',sub,'/D'],capture_output=True)
    for q in ('lk','lx'): (os.rmdir if NT else os.unlink)(D/'kh'/q)
    shutil.rmtree(X+str(D),ignore_errors=True)
print(dict(dem)); print('bo qua vi khong tro dung tep:',dict(bo)); print(*xau[:6],sep='\n')
ok=not xau and dem['ca_A'] and dem['tu_choi'] and (N>1 or dem['ca_B'] and dem['nhan']); print('DAT' if ok else 'HONG'); sys.exit(not ok)
