import json
from pathlib import Path
scripts={}
for key in "ARHSELDNVIYBTCWUGPMJFXZ":
    t=Path("scratch/logs",key+".txt").read_text().splitlines()[1:]
    assert t[0].startswith("$ ")
    n={"A":14,"R":4,"L":3,"N":5,"V":t.index("PY")+1 if key=="V" else 1,"D":9,"Z":9}.get(key,1)
    scripts[key]="\n".join(t[:n])[2:]
Path("scratch/commands.json").write_text(json.dumps(scripts,indent=2,ensure_ascii=False))
