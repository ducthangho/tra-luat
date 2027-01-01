import sys
from pathlib import Path
sys.path.insert(0,str(Path('.claude/dev').resolve()))
import packet_loop_test_manh as M
t=M.nap()
k='m1174_legacy_env_isolation'
assert k in t.MUTANTS
rc,da,_,luot=M.chay(t,[],lambda ids:{k})
print(k,rc,len(da),luot)
sys.exit(rc)
