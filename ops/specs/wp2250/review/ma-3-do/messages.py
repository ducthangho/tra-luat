from extra import *
mutations={'pathMsg':(3265,'{wf!r}','?'),'remoteMsg':extra['remoteMsg'],'branchMessage':(3275,'git fetch origin {target_branch}','git fetch origin master'),'mbMsg':extra['mbMsg'],'mbRcMsg':extra['mbRcMsg'],'tipBadMsg':extra['tipBadMsg'],'absentMsg':extra['absentMsg'],'advice':extra['advice']}
probes.update(mutations)
tgt=D/'joint'/'packet_loop.py'
tgt.parent.mkdir(exist_ok=True)
lines=source.splitlines(True)
for n,(i,a,b) in mutations.items():
    assert lines[i-1].count(a)==1,(n,a,lines[i-1])
    lines[i-1]=lines[i-1].replace(a,b)
tgt.write_text(''.join(lines))
shutil.copyfile(dev/'launcher.py',tgt.parent/'launcher.py')
def scenarios(w,b,h):
    g(w,'branch','rel',b)
    g(w,'checkout','-q','rel')
    start=g(w,'rev-parse',b+'^')
    v=cm(w,'name: V\n',msg='V')
    g(w,'push','-q','origin','rel')
    g(w,'checkout','-q','pr')
    case={
        'pathMsg': ('../wf',b,'rel',None,'../wf'),
        'remoteMsg':(wf,b,'absent',None,'refs/heads/absent'),
        'branchMessage':(wf,b,'rel','cat-file','git fetch origin rel'),
        'mbMsg':(wf,v,'master',None,'base.sha '+v),
        'mbRcMsg':(wf,'f'*40,'rel',None,'lỗi rc 128'),
        'tipBadMsg':('.github/workflows/no.yml',b,'rel',None,'tại '+v),
        'absentMsg':(wf,start,'rel',None,'vắng tại base.sha '+start[:12]),
        'advice':(wf,b,'rel',None,'cần cập nhật nhánh và chạy lại CI'),
    }
    for name,(path,base,branch,fault,expected) in case.items():
        for who in ('head',name,'joint'):
            m=t._k2g_mod(tgt if who=='joint' else script(who))
            real=m._git_do
            def git(root,*a,**kw):
                if a[0]==fault:return 1,b''
                return real(root,*a,**kw)
            with patch.object(m,'_git_do',git),redirect_stderr(StringIO()) as err:
                try:m._kiem_phien_ban_wf(w,h,path,base,branch);rc=0
                except SystemExit as ex:rc=ex.code
            print(name,who,rc,err.getvalue().strip(),flush=True)
            assert rc==12 and (expected in err.getvalue())==(who=='head')
if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=D) as td:
        rc,e,_=t._k2b_goi(t.Ctx(prod,Path(td)),scenarios)
        assert rc==0,e
    with tempfile.TemporaryDirectory(dir=D) as td:
        res=t.chay_suite(tgt,Path(td),caseids)
        assert set(res)==caseids
        (tgt.parent/'result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2,default=str))
        print('joint',sum(v is None for v in res.values()),len(res),{k:v for k,v in res.items() if v is not None},flush=True)
