import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac_test as T
anchor='    may_chu = set(git_ra(td.g, "for-each-ref"'
changes={
 'conditional_tag_inside': '    if git_ra(cay, "for-each-ref", "--format=%(objectname)", "refs/tags").strip():\n        raise Dung(3, "UNRELATED_IO_INSIDE_NEO")\n'+anchor,
 'apply_only_inside': '    if td.a.ap_dung:\n        raise Dung(3, "UNRELATED_APPLY_IO_INSIDE_NEO")\n'+anchor,
}
with (R/'oracle-probes.jsonl').open('w') as f:
 for name,replace in changes.items():
  for case in [c for c in T.CA if c.startswith(('m13n1','m13n2'))]:
   grade,detail=T.chay_dot_bien(name,'don_rac',anchor,replace,case)
   row={'name':name,'case':case,'grade':grade,'detail':detail,'anchor':anchor,'replacement':replace}
   f.write(json.dumps(row,ensure_ascii=False)+'\n'); f.flush(); print(json.dumps(row,ensure_ascii=False),flush=True)
 # Check the m13n3 control before deleting the server branch.
 name='unrelated_age_guard_m13n3'
 a='def con_moi(goc: Path) -> bool:\n'
 b=a+'    return True\n'
 case=next(c for c in T.CA if c.startswith('m13n3'))
 grade,detail=T.chay_dot_bien(name,'don_rac',a,b,case)
 row={'name':name,'case':case,'grade':grade,'detail':detail,'anchor':a,'replacement':b}
 f.write(json.dumps(row,ensure_ascii=False)+'\n'); print(json.dumps(row,ensure_ascii=False))
