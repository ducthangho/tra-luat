from diagnose import *
from contextlib import redirect_stdout
def test():
    case='k2g2210_commit_gay_chan_dung'
    fixed={'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}
    states=[]
    with patch.dict(os.environ,fixed),tempfile.TemporaryDirectory(dir=D) as td:
        for name in ('head','unsorted','order','oid'):
            v=t.chay_suite(script(name), Path(td)/name, {case})[case]
            if v is not None:assert 'commit gây chặn' in str(v),v
            states.append('green' if v is None else 'red')
    print(os.getenv('PYTHONHASHSEED'),*states,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:test()
    else:
        print('PYTHONHASHSEED head noSort reverse wrongOid',flush=True)
        for seed in range(10):
            subprocess.run([sys.executable,'-B',__file__,'child'],env={**os.environ,'PYTHONHASHSEED':str(seed),'PYTHONWARNINGS':'ignore::SyntaxWarning'},check=True)
