import ast,sys,statistics as s
src=open(sys.argv[1]).read();t=ast.parse(src)
for n in t.body:
    if isinstance(n,ast.Assign) and any(getattr(x,'id','') in('DOT_BIEN','DOT_BIEN_HARNESS','DOT_BIEN_HOOK') for x in n.targets):
        L=[e.end_lineno-e.lineno+1 for e in n.value.elts]; L2=L[-60:]
        print(n.targets[0].id,len(L),'tb=%.2f'%s.mean(L),'60cuoi_tb=%.2f'%s.mean(L2))
