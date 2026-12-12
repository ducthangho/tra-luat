import yaml,datetime,json,pathlib
rows=[]
samples=['null','true','1','1.5','abc','!!binary YQ==','[a, b]','{a: b}','!!set {a: null}','2020-01-01','2020-01-01T00:00:00Z','!!omap [{a: b}]','!!pairs [{a: b}]']
for s in samples:
 x=yaml.safe_load(s)
 a=type(x) is int; b=type(x)==int
 rows.append(dict(yaml=s,type=type(x).__module__+'.'+type(x).__name__,metaclass=type(type(x)).__name__,is_int=a,equal_int=b))
assert all(r['is_int']==r['equal_int'] and r['metaclass']=='type' for r in rows)
paths=[]
for x in [None,pathlib.Path('a'),pathlib.PurePosixPath('a'),pathlib.PureWindowsPath('a')]:
 paths.append(dict(type=type(x).__name__,identity=x is None,equality=x==None,nonidentity=x is not None,inequality=x!=None))
assert all(r['identity']==r['equality'] and r['nonidentity']==r['inequality'] for r in paths)
pathlib.Path('../ra/proof-types-r2.json').write_text(json.dumps(dict(samples=rows,paths=paths,passed=True),ensure_ascii=False,indent=2)+'\n')
print('TYPES 13/13; PATH comparisons 4/4')
