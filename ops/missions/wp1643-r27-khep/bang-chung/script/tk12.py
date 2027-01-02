import sys,subprocess,shutil,os,re,tempfile,errno
from pathlib import Path
from unittest import mock
S=Path('/tmp/claude-0/s/029559652709/scratchpad'); W=S/'tk12'; src=(S/'r27w/ops/ban_giao.py').read_text()
M={'doi_chung':[],
'F5_dung_lai_gio_dau':[("result.returncode, _utc_now())","result.returncode, _LUU.setdefault('t', _utc_now()))"),("def strict(raw):","_LUU = {}\n\n\ndef strict(raw):")],
'F7_xoa_dau_khi_ID_hong':[("            save_attempt(where, [posted])\n","            save_attempt(where, [posted])\n            if not (isinstance(posted.value, dict) and positive(posted.value.get('id'))): (where / 'sent').unlink()\n")],
'F7_xoa_dau_khi_OSError':[("            save_attempt(where, [posted])\n","            try: save_attempt(where, [posted])\n            except OSError: (where / 'sent').unlink(); raise\n")],
'F9_dua_truoc_link':[("        created = True\n        try:\n            os.link","        created = not path.exists()\n        try:\n            os.link"),("            created = False\n","")]}
P={}
for n,ch in M.items():
    d=W/n
    if not d.exists(): shutil.copytree(S/'r27w',d,symlinks=True,ignore=shutil.ignore_patterns('.git'))
    t=src
    for a,b in ch: assert t.count(a)==1,(n,a,t.count(a)); t=t.replace(a,b)
    (d/'ops/ban_giao.py').write_text(t); P[n]=subprocess.Popen([sys.executable,'-B','ops/ban_giao_test.py'],cwd=d,stderr=subprocess.PIPE,stdout=subprocess.DEVNULL,text=True)
for n,p in P.items(): e=p.communicate()[1]; print(n,'rc',p.returncode,'FAIL',len(re.findall('^FAIL: ',e,re.M)),'ERROR',len(re.findall('^ERROR: ',e,re.M)),e.strip().split('\n')[-3:][0])
# F8: ghi loi hai lan lien tiep, dung /dev/full qua tep that bang RawIO gia loi
sys.dont_write_bytecode=True; sys.path.insert(0,str(S/'r27w/ops')); import ban_giao as m, io
for lan in (1,9):
    d=Path(tempfile.mkdtemp()); goc=tempfile.NamedTemporaryFile; dem=[0]
    class R(io.FileIO):
        def write(self,b):
            dem[0]+=1
            if dem[0]<=lan: raise OSError(errno.ENOSPC,f'lan {dem[0]}')
            return super().write(b)
    def tao(**k):
        x=goc(**k); ten=x.name; fd=os.dup(x.fileno()); x.file.close(); x.file=io.BufferedWriter(R(fd,'w')); x._closer.file=x.file; return x
    with mock.patch.object(m.tempfile,'NamedTemporaryFile',tao):
        try: m.freeze(d/'r',b'abc'); k='ok'
        except BaseException as e: k=repr(e)
    print('F8 loi',lan,'lan:',k,'con lai',[(p.name,p.stat().st_size) for p in d.iterdir()])
