from pathlib import Path
import itertools,sys,tempfile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'head/.claude/dev'))
import packet_loop_test as t
win,audit,p3='windows: <H> mien','full_mutant_audit: <H> mien','mien_p3: <H> p1'
total=0
with tempfile.TemporaryDirectory() as tmp:
    c=t.Ctx(t.CANONICAL,Path(tmp))
    for red in (False,True):
        def change(x,w,h):
            if not h:return
            x.update(ddr=None,p3off=['p1'])
            if red:t._k2b_master(w,lambda:t._k2b_cm(w,'name: v\n',msg='V'))
        rows=[([],{'K5','K6','K7'}),(['\n'.join([win,audit,p3])],set()),([win,audit],{'K5'}),([p3,win],{'K7'}),([audit,p3],{'K6'})]
        rows.extend((list(parts),set()) for parts in itertools.permutations([win,audit,p3]))
        for comments,absent in rows:
            want=absent | ({'K2'} if red else set())
            got=t._p2192_km(c,[('ducthangho',s) for s in comments],them={t._K2B_WF:'name: pr\n'},extra_doi=change)
            print('master_changed',red,comments,'rc',got[0],'missing',sorted(t._p2192_err(got[2])[0]))
            t._p2192_assert(got,12 if want else 0,want,set())
            assert ('khác base.sha' in got[2].decode())==red and 'KHÔNG ĐO ĐƯỢC' not in got[2].decode()
            total+=1
print('FIXTURE OK',total)
