"""Ghi hoặc gỡ đúng một khoá projects[<ws>] trong ~/.claude.json. In UTC, hành động, ws và CHỈ trạng thái của khoá ấy sau đọc lại."""
import json,sys,pathlib,os,tempfile,datetime
hd,ws=sys.argv[1],sys.argv[2]
if hd not in ('ghi','go'): sys.exit('hanh dong phai la ghi hoac go')
p=pathlib.Path.home()/'.claude.json'; d=json.loads(p.read_text())
if hd=='ghi': d.setdefault('projects',{}).setdefault(ws,{})['hasTrustDialogAccepted']=True
else:
    d.get('projects',{}).pop(ws,None)
    if d.get('projects')=={}: d.pop('projects')
fd,t=tempfile.mkstemp(dir=p.parent); os.write(fd,json.dumps(d,indent=2).encode()); os.close(fd); os.chmod(t,p.stat().st_mode&0o777); os.replace(t,p)
m=json.loads(p.read_text()).get('projects',{}).get(ws)
ok=(hd=='ghi' and isinstance(m,dict) and m.get('hasTrustDialogAccepted') is True) or (hd=='go' and m is None)
print(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),hanh_dong=hd,ws=ws,khoa_co_mat=m is not None,trust=(m or {}).get('hasTrustDialogAccepted'),dat=ok),ensure_ascii=False))
sys.exit(0 if ok else 3)
