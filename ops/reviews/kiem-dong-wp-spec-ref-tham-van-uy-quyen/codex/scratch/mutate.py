from cases import *
x=Repo()
allcases={c[0]:c for c in inputs(x)}
src=P.read_text()
guard='    if "spec_ref" not in ls:\n        return None\n'
load='rc, b = _git_do(root, "--no-replace-objects", "cat-file", "blob", src)'
call='if (loi_ref := _kiem_spec_ref(root, ls)) is not None:'
exc='return f"D4 spec_ref: KHÔNG ĐO ĐƯỢC: không nạp được bộ thu ({type(ex).__name__})"'
block=src[src.index(guard):src.index('        ns = {"__name__": "_bo_thu_d4"')]
ops=[
("M1","null",'if "spec_ref" not in ls:', 'if not ls.get("spec_ref"):'),
("M2","absent",block,block[len(guard):]+'        if "spec_ref" not in ls:\n            return None\n'),
("M3","source",load,'rc, b = 0, (root / "ops/kiem_dong_wp_gate.py").read_bytes()'),
("M4","source",'doc(root, ls, None, None, None)','doc(root, ls, None, "changed", None)'),
("M5","double",call,'if not thieu and (loi_ref := _kiem_spec_ref(root, ls)) is not None:'),
("M6","owner","            thieu.append(loi_ref)","            thieu.extend([loi_ref, loi_ref])"),
("M7","1554",'return f"D4 spec_ref: {ex.ma}: {ex.ly_do}"','return f"D4 spec_ref: {ex.ma}"'),
("M8","oid",'return f"D4 spec_ref: KHÔNG ĐO ĐƯỢC: {ex.ma}: {ex.ly_do}"','return f"D4 spec_ref: {ex.ma}: {ex.ly_do}"'),
("M9","boom",'loi_bat_ngo: {type(ex).__name__}', 'loi_bat_ngo: {ex}'),
("M10","missing",exc,'return None')]
controls=[("RC2","pin",call,"raise SystemExit(2)\n        "+call),("RC1","pin",call,"return 1\n        "+call)]
for mid,name,old,new in ops+controls:
    n=src.count(old)
    assert n==1,(mid,n)
    script=P.with_name(mid+".py")
    script.write_text(src.replace(old,new,1))
    c=allcases[name]
    baseline=check(x,P,c)
    assert not baseline[0],baseline
    labels,r,reads,calls=check(x,script,c)
    print(mid,name,"anchor",n,"rc",baseline[1][0],"->",r[0],"delta",labels,"reads",baseline[2],"->",reads,"events",calls,"KILL" if "CRASH" not in labels and labels else "NO CREDIT")
    assert (mid.startswith("M") and labels and "CRASH" not in labels) or (mid.startswith("RC") and labels==["CRASH"])
print("targeted only",len(ops),"killed",len(controls),"crash controls")
