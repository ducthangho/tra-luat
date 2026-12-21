from pathlib import Path
import ast,json,hashlib,subprocess
base='30866b0807c382ffc6df4141e51f3938b1680bb0'
path='.claude/dev/launcher_test.py'
s=subprocess.check_output(['git','-C',str(Path(__file__).resolve().parents[3]),'show',base+':'+path]).decode()
rows=[]
functions={x.name:x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
helpers={'_wp831_cai_rg_chon_ban_chay_duoc','_r1078_python_ham_ke_thua','_wp858_cai_chon_ban_chay_duoc'}
for f in ast.parse(s).body:
 if not isinstance(f,ast.FunctionDef) or not any(isinstance(d,ast.Name) and d.id=='ca' for d in f.decorator_list):continue
 guards=[]
 for node in f.body:
  if isinstance(node,ast.If):
   condition=ast.unparse(node.test)
   if condition in ['LA_WINDOWS',"platform.system() != 'Linux'","os.name == 'nt'","not (os.open in os.supports_dir_fd and hasattr(os, 'O_NOFOLLOW'))",'not m._CO_DIR_FD',"LA_WINDOWS or not hasattr(os, 'mkfifo')"]:
    for x in node.body:
     if isinstance(x,ast.Return) and isinstance(x.value,ast.Constant) and isinstance(x.value.value,str):
      guards.append(dict(guard=condition,line=x.lineno,reason=x.value.value))
 for node in f.body:
  if isinstance(node,ast.Return) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id in helpers:
   g=functions[node.value.func.id].body[0]
   assert isinstance(g,ast.If) and ast.unparse(g.test)=='LA_WINDOWS'
   guards.append(dict(guard='LA_WINDOWS',via=node.value.func.id,line=g.body[0].lineno,reason=g.body[0].value.value))
 partial=[dict(line=n.lineno,reason=n.value.value) for n in ast.walk(f) if isinstance(n,ast.Return) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) and n.value.value.startswith(('phan sandbox can /proc','bo qua: nen tu choi doi ten'))]
 rows.append(dict(id=f.name,source=f.lineno,guards=guards,partial=partial))
assert len(rows)==len(set(x['id'] for x in rows))==483
print(len(rows),sum(bool(x['guards']) for x in rows))
Path('inventory.json').write_text(json.dumps(dict(base=base,path=path,sha256=hashlib.sha256(s.encode()).hexdigest(),cases=rows),indent=2,ensure_ascii=False)+'\n')
