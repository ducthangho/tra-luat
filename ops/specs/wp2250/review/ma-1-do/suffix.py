from graphs import *
def test(name):
    def setup(x,w,h):
        if not h:return
        x['lease']['target_branch_neu_land']=x['runs'][0]['pull_requests'][0]['base']['ref']=x['pr_pulls'][0]['base']['ref']='release'
        g(w,'push','-q','origin','master:refs/heads/team/refs/heads/release')
        print(name,g(w,'ls-remote','--heads','origin','refs/heads/release'))
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(variant(name),Path(tmp)),doi=setup)
        print(name,rc,t._txt(e))
        assert rc=={'head':12,'noRemote':0}[name]
for name in ('head','noRemote'):test(name)
