from pathlib import Path
import subprocess
def lines(path,ns):
    data=Path("w",path).read_text().splitlines()
    print(path)
    for n in ns:print(n,data[n-1][:183])
lines(".claude/dev/packet_loop.py",[2614,2633,2637,2643,2649,2653,2654,2657,2806,2808,2831,2833,3750,4184,4376,4380,5165,5166,5320,5328,5329,5331,5332,5334,5335,5338])
lines(".claude/dev/packet_loop_test.py",[712,5552,5575,5576,5577,9297,9299,9300,9301,9302,9306,9468,9474,9500])
lines("docs/PROTOCOL_DA_PHIEN.md",[969,970,972,986,987,988,989])
lines("ops/kiem_dong_wp_gate.py",[55,57,59,62,92,109,113,121,122,326,327,332,362,365,379,380,381,393,394,758,759,792,841,844])
ref="refs/remotes/origin/ops/kiem-dong-wp-spec-ref-5-spec-r1:"
s=subprocess.check_output(["git","-C","w","show",ref+"ops/specs/kiem-dong-wp-spec-ref-5-r3.md"]).decode().splitlines()
for i,x in enumerate(s,1):
    if x.startswith(("- F05:","- F08:","### N4","### N5","### N6","message)","Trước **mỗi**","ID của ứng","review độc lập approve","lần tính **4**")):print(i,x)
