from ranges import *
import shutil
real=t._k2b_goi
seen=[]
def observe(ctx,build):
    rc,e,d=real(ctx,build)
    w,b,h=d['root'],d['base'],d['h']
    assert not d['gia'] and rc==0 and not e.strip()
    assert not g(w,'status','--porcelain')
    assert g(w,'ls-remote','--heads','origin','refs/heads/master').split()[0]==b
    head=g(w,'rev-parse','HEAD')
    position='P' if h==head else 'Q'
    name=(b if position=='P' else h)+'..'+b
    if position=='Q': assert g(w,'rev-parse','HEAD^')==h
    assert g(w,'ls-files','--',name)==name+'/report.md'
    calls=[args for root,args,clean in d['goi'] if root==str(w) and args[0]=='rev-list' and clean is True]
    assert calls==[('rev-list','--ancestry-path',b+'..'+b,'--'),('rev-list',h+'..'+b,'--')]
    for label,args in zip('PQ',calls):
        both=[]
        for cmd in (args[:-1],args):
            p=subprocess.run(['git',*cmd],cwd=w,capture_output=True)
            both.append(p.returncode)
            if p.returncode:assert b'both revision and filename' in p.stderr
            assert not p.stdout
        assert both==[128 if label==position else 0,0]
        print('fixture',position,'clean, tracked, H',h,'checkout',head,'argv',args,'rc without/with',both,flush=True)
    seen.append(position)
    return rc,e,d
case='k2g2210_ten_trung_khoang_commit'
argv='k2g2210_loi_git_va_argv'
with tempfile.TemporaryDirectory(dir=D) as td:
    with patch.object(t,'_k2b_goi',observe):
        got=t.chay_suite(prod,Path(td),{case})
    assert got=={case:None} and seen==['P','Q'],(got,seen)
    for pos in 'PQ':
        name='k2g2210_bo_gach_'+pos.lower()
        s=t.MUTANTS[name][0]
        prefix=s[:-len(', "--")')]
        for nature,replacement in [('pathspec',prefix+', "--", wf)'),('misplaced',prefix.replace('f"{','"--", f"{')+')')]:
            assert source.count(s)==1
            f=D/'mutants'/(nature+pos)/'packet_loop.py'
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(source.replace(s,replacement))
            shutil.copyfile(dev/'launcher.py',f.parent/'launcher.py')
            got=t.chay_suite(f,Path(td)/f.parent.name,{argv})
            print(nature,pos,replacement,got[argv][:65],flush=True)
            assert type(got[argv]) is str and got[argv].startswith('AssertionError: k2b argv:')
print('2/2 fixture positions and 4/4 additional argv mutants checked')
