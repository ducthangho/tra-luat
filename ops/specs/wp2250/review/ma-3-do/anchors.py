from probe import *
import importlib.util
def miss(module,dirname):
    py,ts=[(D/dirname/'.claude/dev'/n).read_text() for n in ('packet_loop.py','packet_loop_test.py')]
    errors={}
    for k,(a,b,targets) in module.MUTANTS.items():
        text,which,lost=module._phan_loai_dot_bien(k,module._cap_thay_the(a,b),py,ts)
        if lost:errors[k]=lost
    k='m1174_legacy_env_isolation'
    print(dirname,len(module.MUTANTS),'entries; missing:',len(errors),sorted(errors)[:18],'anchor #1174',py.count(module.MUTANTS[k][0]),'targets',module.MUTANTS[k][2],errors.get(k))
    return errors
spec=importlib.util.spec_from_file_location('baseline',D/'base/.claude/dev/packet_loop_test.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
base=miss(old,'base')
head=miss(t,'head')
print('new missing anchors:',set(head)-set(base))
print('removed:',set(old.MUTANTS)-set(t.MUTANTS))
print('new:',len(set(t.MUTANTS)-set(old.MUTANTS)))
