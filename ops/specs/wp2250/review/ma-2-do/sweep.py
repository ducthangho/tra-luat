from graphs import *
from concurrent.futures import ProcessPoolExecutor
ids={n for n in caseids if n.startswith('k2g2210_')}
def one(pair):
    var,val=pair
    with tempfile.TemporaryDirectory(dir=D) as td:
        tmp=Path(td)
        if val=='temp':val=str(tmp/'fixture_index')
        env=dict(os.environ)
        with patch.dict(os.environ,{var:val}):
            result=t.chay_suite(prod,tmp,ids)
        assert os.environ==env
        errors={k:str(v)[:150] for k,v in result.items() if v is not None}
        print(var,len(ids)-len(errors),'/',len(ids),json.dumps(errors,ensure_ascii=False),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(one,[('GIT_NAMESPACE','case'),('GIT_INDEX_FILE','temp'),('GIT_GRAFT_FILE',os.devnull),('GIT_NO_REPLACE_OBJECTS','1')]))
