import json,sys,pathlib,os,tempfile
p=pathlib.Path.home()/'.claude.json'; d=json.loads(p.read_text()); ws=sys.argv[2]
if sys.argv[1]=='ghi': d.setdefault('projects',{}).setdefault(ws,{})['hasTrustDialogAccepted']=True
else:
    d.get('projects',{}).pop(ws,None)
    if d.get('projects')=={}: d.pop('projects')
fd,t=tempfile.mkstemp(dir=p.parent); os.write(fd,json.dumps(d,indent=2).encode()); os.close(fd); os.chmod(t,p.stat().st_mode&0o777); os.replace(t,p)
print(sys.argv[1], json.loads(p.read_text()).get('projects'))
