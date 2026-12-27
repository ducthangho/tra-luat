from pathlib import Path
import sys, subprocess,collections,json
sys.path[:0]=["w/.claude/dev","w/ops"]
import packet_loop as P, kiem_dong_wp_gate as G
root=Path("w").resolve()
refs=dict(x.split() for x in subprocess.check_output(["git","-C",root,"for-each-ref","--format=%(refname) %(objectname)","refs/remotes/origin","refs/tags/luu-tru"],text=True).splitlines() if not x.startswith("refs/remotes/origin/HEAD "))
trees,blobs=G._quet(root,refs)
def norm(v):
    if isinstance(v,dict):return ("d",[(norm(k),norm(x)) for k,x in v.items()])
    if isinstance(v,(list,tuple)):return ("l",[norm(x) for x in v])
    return (type(v).__name__,repr(v))
def read(f,b):
    try:return ("ok",f(b))
    except Exception as e:return ("err",type(e).__name__)
def cmp(b):
    p,g=read(P._yaml_cay,b),read(G.doc_yaml,b)
    if p[0]=="ok" and g[0]=="ok":
        if norm(p[1])!=norm(g[1]):return "diff"
        if not isinstance(p[1],dict):return "non_map"
        return "ref" if "spec_ref" in p[1] else "no_ref"
    return p[0]+"-"+g[0]
print("refs",len(refs),"trees with leases",len(trees),"blobs",len(blobs))
cs={k:cmp(b) for k,b in blobs.items()}
print("all",collections.Counter(cs.values()))
for group in ("refs/remotes/origin/","refs/tags/luu-tru/"):
    hits={o:(ref,path) for ref,c,t in trees if ref.startswith(group) for path,o in t.items()}
    print(group, "refs",sum(r.startswith(group) for r in refs),"unique blobs",len(hits),collections.Counter(cs[o] for o in hits))
    for o in [o for o in sorted(hits) if cs[o]=="ref"][:2]:
        print(*hits[o],o,str(G.doc_yaml(blobs[o])["spec_ref"])[:85])
    for o in hits:
        if b"wp1554-r5-g1-claude" in blobs[o] and cs[o]=="ref":
            ls=G.doc_yaml(blobs[o])
            if ls.get("lease_id")=="wp1554-r5-g1-claude":
                print("1554",*hits[o],o,ls["spec_ref"])
                Path("scratch/1554.json").write_text(json.dumps(ls["spec_ref"]))
                try: G.doc_dac_ta(root,ls,None,None,None)
                except G._Dung as e:print(e.quyet_dinh,e.ma,e.ly_do)
for k,b in (("null",b"spec_ref: null"),("pair",b"spec_ref: a\nspec_ref: b"),("deep",b"spec_ref: "+b"["*650+b"]"*650)):
    print(k,read(P._yaml_cay,b),read(G.doc_yaml,b))
