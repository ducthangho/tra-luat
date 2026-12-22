"""Read-only static inventory and model of B0's grading decision. No Windows fixture run."""
import ast,hashlib,json,subprocess
from pathlib import Path
B0='30866b0807c382ffc6df4141e51f3938b1680bb0'
raw=subprocess.check_output(['git','show',B0+':.claude/dev/launcher_test.py'])
m=ast.parse(raw)
names={'r27_lenh_run_khong_lay_mau','r1252_bo_kiem_danh_tinh_thu_muc','r1252_du_phong_khong_kiem_danh_tinh','r1252_ghi_theo_duong_dan_sau_con','wp1079_n13_bo_rg_gia','wp1079_n13_bo_shim_installer','wp1079_n13_bo_loc_bash_env'}
rows={}
for a in m.body:
 if not isinstance(a,ast.Assign) or not isinstance(a.targets[0],ast.Name) or a.targets[0].id not in ('DOT_BIEN','DOT_BIEN_HARNESS'):continue
 for x in a.value.elts:
  if not isinstance(x,ast.Tuple) or not isinstance(x.elts[0],ast.Constant):continue
  n=x.elts[0].value
  if n not in names:continue
  assert n not in rows and len(x.elts)==3
  target,=ast.literal_eval(x.elts[2])
  rows[n]=[a.targets[0].id,x.lineno,target]
assert rows.keys()==names
fn=next(f for f in m.body if isinstance(f,ast.FunctionDef) and f.name=='ket_luan_mutant')
ns={}
exec(compile(ast.Module(body=[fn],type_ignores=[]),'B0:ket_luan_mutant','exec'),ns)
def grade(neutral,changed):
 return ns['ket_luan_mutant'](['id'],{'id':(neutral,'id')},{'id':(changed,'id')})[0]
checks=[(a,b,grade(a,b)) for a,b in [('bo_qua','bo_qua'),('qua','qua'),('qua','giet'),('qua','loi')]]
assert [x[2] for x in checks]==['KHONG_DO','SAI','OK','SAI']
print(json.dumps(dict(base=B0,source_hash=hashlib.sha256(raw).hexdigest(),anchors=rows,grading_examples=checks),indent=2))
