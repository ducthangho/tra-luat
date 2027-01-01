from ranges import *
from types import SimpleNamespace
# Dùng chính tệp test r3 trong scratch. Đồng bộ lại riêng kỳ vọng argv ở phép đo đối chứng.
expect=(dev/'packet_loop_test.py').read_text()
line=expect.split('\n')[23451]+'\n'
assert '"--ancestry-path"' in line and 'f"{h}..{b}"' in line,line
new=line.replace('..{b}"), True','..{b}", "--"), True')
assert new.count('"--"')==2
import inspect
env=t.__dict__.copy()
exec(inspect.getsource(t._k2b_loi_va_argv).replace(line,new),env)
candidate=D/'ranges'/'separated'/'packet_loop.py'
with tempfile.TemporaryDirectory(dir=D) as td:
    with patch.object(t,'_k2b_loi_va_argv',env['_k2b_loi_va_argv']):
        for n,sc in [('separated',candidate),('head',prod)]:
            try:t._k2b_co_lap(t._k2b_loi_va_argv)(t.Ctx(sc,Path(td)))
            except AssertionError as ex:
                assert n=='head' and 'k2b argv' in str(ex)
                print(n,'new argv red',str(ex)[:40],flush=True)
            else:
                assert n=='separated'
                print(n,'new argv green',flush=True)
with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
    for k in ('P','Q'):
        for sep in ('head','separated','onlyP','onlyQ'):
            if sep.startswith('only'):
                sc=D/'ranges'/sep/'packet_loop.py'
                sc.parent.mkdir(exist_ok=True)
                text=source.replace('rv = g("rev-list", *dai)',f'rv = g("rev-list", *dai, "--") if ten == "{sep[-1]}" else g("rev-list", *dai)')
                sc.write_text(text)
                shutil.copyfile(dev/'launcher.py',sc.parent/'launcher.py')
            else:sc=candidate if sep=='separated' else prod
            def setup(w,b,h):
                name=(b if k=='P' else h)+'..'+b
                (w/name).mkdir()
                (w/name/'report.md').write_text('fixture\n')
                g(w,'add','--',name)
                newhead=cm(w,msg='working')
                assert not g(w,'status','--porcelain')
                return {'h':newhead if k=='P' else h}
            with tempfile.TemporaryDirectory(dir=D) as td:
                rc,e,ctx=t._k2b_goi(t.Ctx(sc,Path(td)),setup)
                print(k,sep,rc,e.strip(),flush=True)
                assert rc==(0 if sep in ('separated','only'+k) else 12)
                if rc:assert f'tập {k} lỗi' in e
