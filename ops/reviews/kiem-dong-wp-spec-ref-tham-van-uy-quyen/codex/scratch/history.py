from subprocess import check_output
from collections import Counter
import json
def get(ref,path):
    return check_output(["git","-C","w","show",ref+":"+path]).decode()
for n,suffix,stage,loai in [(4,"r2-review","r2-review","ma"),(5,"spec-r1","spec-review","dac_ta")]:
    pid=f"kiem-dong-wp-spec-ref-{n}"
    ref=f"refs/remotes/origin/ops/{pid}-{suffix}"
    occur=Counter()
    for i in range(1,4):
        v=json.loads(get(ref,f"ops/specs/{pid}/review/verdict_lop/{loai}-{i}.json"))
        vd=get(ref,f"ops/reviews/{pid}-{stage}-{i}-codex/VERDICT.md")
        classes=Counter(f["class_slug"] for f in v["findings"])
        if v["ket_luan"]!="approve":occur.update(classes.keys())
        print(n,i,v["ket_luan"],classes, "verdict lines",len(vd.splitlines()))
        if i==3:
            for s in vd.splitlines():
                if s.startswith(("### F0","| F09 | `acceptance-observation` | **P","| F13 | `acceptance-observation` | **P")):print(s[:174])
    print("appearances",dict(occur))
    if n==5:
        for i in [1,2,3]:
            s=get(ref,f"ops/specs/{pid}-r{i}.md")
            print("r",i,len(s.splitlines()))
        for x in s.splitlines()[621:626]:print(x)
        script=get(ref,f"ops/specs/{pid}/doi_chieu_bang.py")
        print("parser lines",len(script.splitlines()))
        for i,x in enumerate(script.splitlines(),1):
            if i in [121,123,124,125,126]: print(i,x)
    else:
        s=get(f"refs/remotes/origin/ops/{pid}-spec-r1",f"ops/specs/{pid}-r2.md")
        print("r2 lines",len(s.splitlines()))
        print(*[x[:185] for x in s.splitlines() if "N3" in x and ("đột biến" in x or "reviewer" in x)][:3],sep="\n")
        tests=get("1c43b0b",".claude/dev/packet_loop_test.py")
        print("N1",tests.count('("sr1985_n1_'))
