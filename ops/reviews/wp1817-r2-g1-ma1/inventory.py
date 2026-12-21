"""List all explicit return sites in registered cases, recursively following local return calls."""
from pathlib import Path
import ast,json,hashlib,sys
src=Path(sys.argv[1]).read_bytes()
mod=ast.parse(src)
func={n.name:n for n in mod.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def cases():
 return [k for k,v in func.items() if any(isinstance(d,ast.Name) and d.id=='ca' for d in v.decorator_list)]
def walk(n,guards=()):
 if isinstance(n,ast.Return):
  if n.value is not None and not (isinstance(n.value,ast.Constant) and n.value.value is None):yield n,guards
  return
 if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda)):return
 if isinstance(n,ast.If):
  for label,nodes in [('if',n.body),('else',n.orelse)]:
   for item in nodes:yield from walk(item,guards+(label+' '+ast.unparse(n.test),))
  return
 for node in ast.iter_child_nodes(n):yield from walk(node,guards)
def visit(name,stack=()):
 if name in stack:return []
 result=[]
 for node in func[name].body:
  for ret,conds in walk(node):
   val=ret.value
   refs=sorted({x.func.id for x in ast.walk(val) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in func})
   result.append(dict(fn=name,line=ret.lineno,path=[*stack,name],expr=ast.unparse(val),when=conds))
   for ref in refs:result.extend(visit(ref,stack+(name,)))
 return result
assert len(cases())==len(set(cases()))
table={n:visit(n) for n in cases()}
print(len(table),sum(bool(r) for r in table.values()),sum(len(r) for r in table.values()))
Path(sys.argv[2]).write_text(json.dumps(dict(sha256=hashlib.sha256(src).hexdigest(),cases=table),indent=1,ensure_ascii=False)+'\n')
