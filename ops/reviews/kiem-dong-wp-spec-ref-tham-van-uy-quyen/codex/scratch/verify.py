from pathlib import Path
import re,json,subprocess,hashlib
from fixture import Repo, P
import packet_loop as baseline
x=Repo()
print("D5 fixture",baseline._d5_ap(x.root,x.bb))
assert baseline._d5_ap(x.root,x.bb) is False
doc=Path("out/POSITION.md").read_text()
assert re.findall("^## (\\d+)\\.",doc,re.M)==list("1234567")
for label in ["M","Q"]:
    assert re.findall(r"^\| "+label+r"(\d+) \|",doc,re.M)==list(map(str,range(1,11)))
cols=None
for i,s in enumerate(doc.splitlines(),1):
    if s.startswith("|"):
        n=s.count("|")
        if cols is not None:assert n==cols,(i,n,cols)
        cols=n
    else:cols=None
codes=json.loads(Path("scratch/commands.json").read_text())
replay=Path("scratch/replay.log").read_text()
for code in codes:
    t=Path("scratch/logs",code+".txt").read_text()
    sig=t.splitlines()[0].split("→ ")[1]
    utc=sig.split("T")[1].split("Z")[0]
    rc=sig.split("rc=")[1]
    assert "| "+code+" · "+utc+" |" in doc,code
    assert code+" rc "+rc+"\n" in replay,code
    assert ("$ "+codes[code]+"\n") in t,code
assert hashlib.sha256(P.read_bytes()).hexdigest() in doc
assert "cases 27" in replay and "targeted only 10 killed 2 crash controls" in replay
assert not subprocess.check_output(["git","-C","w","status","--porcelain"])
print("OK sections 1-7, Q1-Q10, M1-M10, tables, UTC/rc, replay",len(codes),"commands, hash, w clean")
