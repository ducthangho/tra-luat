import sys, subprocess as sp, re, collections as co, json, pathlib,hashlib,os
P=pathlib.Path
n=P(__file__).parent
s=P('ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3')
t=s/'ban-thu-r3'
h=P('.agents/skills/dieu-khien-may-tinh')
c=n/'copy'
dt=P(str(s)+'-r3.md')
def sh(*cmd):
    return sp.check_output(cmd,text=True)
def git(*cmd):return sh('git',*cmd)
first=git('rev-list','--first-parent','93ada13').splitlines()
for idd in ['0053','0055']:
    adr=next(P('docs/adr').glob(idd+'-*'))
    oid,=re.findall(r'^tran_\w+: ADR-'+idd+r'@([0-9a-f]{40})$',dt.read_text(),re.M)
    for o in (oid,oid+'^1'):
        p=sp.run(['git','cat-file','-e',o+':'+str(adr)],capture_output=True)
        print(o, p.returncode)
    print('in first parent',oid in first)
for i,rev in [('', '11d657e'),('-2','HEAD'),('-3','HEAD')]:
    pa=str(s).removesuffix('-3')+i+'/review/verdict_lop/'
    paths=git('ls-tree','-r','--name-only',rev,pa).splitlines()
    counts=co.Counter()
    for f in paths:
        r=json.loads(git('show',rev+':'+f))
        if r['ket_luan']!='approve':counts.update(set(k['class_slug'] for k in r['findings']))
    print(pa,len(paths),counts)
file=h/'rust/dkmt-hostd/src/supervisor.rs'
source=(c/file).read_text()
def request(s): return s[s.index('fn ask_bridge('):s.index('fn mcp_ready(')]
print('ask_bridge',*[hashlib.sha256(request(x).encode()).hexdigest() for x in [(file).read_text(),source]])
sys.argv=['',str(c),str(n)]
gen=(t/'tu-dong.py').read_text().split('N=4; Q=')[0]
scope={}
exec(gen,scope)
new,L=scope['new'],scope['L']
print('additions',len(new),'prod',sum(k<len(L)-1 for k in new),'test',sum(k>=len(L)-1 for k in new))
print('auto',len(scope['C']),'lines changed',len({k for k,b in scope['C']}),'skips win',len(new&scope['skip']))
for line in (t/'tu-dong.txt').read_text().splitlines():
    if '|' in line:
        ty,row,_,b=line.split(' ',3)
        a,_,b=b.partition(" => ") if "=>" not in L[int(row)-1] else (L[int(row)-1].strip(),"",b[len(L[int(row)-1].strip())+4:])
        print('matched',ty,row,any(k==int(row)-1 and val.strip()==b.strip() and L[k].strip()==a.strip() for k,val in scope['C']))
sys.argv=['',str(c/h/'rust'),str(n)]
scope={'__name__':'fixture'}
exec((t/'dot-bien.py').read_text(),scope)
print('dot-bien',co.Counter(m[1] for m in scope['M']),len(set(scope['m0'].replace(m[2],m[3]) for m in scope['M'])))
w=n/'wcheck'
(w/'src').mkdir(exist_ok=True,parents=True)
(w/'src/supervisor.rs').write_text(source)
sp.run(['python','-B',str((t/'dot-bien-windows.py').resolve())],check=True,cwd=w)
names=set(re.findall(r'mu\("([^"]+)"\)',(w/'src/supervisor.rs').read_text()))
for fn in ['windows-desktop.txt','windows-asus.txt']:
    log=(t/fn).read_text()
    seen=set(re.findall(r'mut-([a-z0-9_]+) rc 101 .*?g22_\w+ [.].. FAILED',log))
    print(fn,'28 passed',log.count('28 passed'),'g16 fail',log.count('g16_windows_permissions_and_busy_file ... FAILED'),len(names),len(seen),names^seen)
tl=h/'references/devtunnel.md'
old=tl.read_text()
new=(c/tl).read_text()
text=next(x for x in new.splitlines() if x.startswith('- Tệp trạng thái ghi PID'))
for label,body in [('old',old),('new',new),('blank',''),('duplicate',new+'\n'+text+'\n'),('reflow',new.replace('cũ là đã hết','cũ là\n  đã hết')),('paragraph',new.replace('cũ là đã hết','cũ là\n\nđã hết')),('spaceblank',new.replace('cũ là đã hết','cũ là\n   \nđã hết')),('neg',new.replace('Không đọc được giờ','Đọc được giờ')),('swap',new.replace('Lệch giờ nghĩa','Trùng giờ nghĩa')),('forget',new.replace('báo lỗi và giữ PID','báo thành công và quên PID')),('end',new.replace('21 giây sau khi host','22 giây sau khi host'))]:
    dest=n/'docs-case.md'
    dest.write_text(body)
    rc=sp.run(['python','-B',t/'kiem-tai-lieu.py',dt,dest],capture_output=True,text=True)
    print(label,rc.returncode,rc.stdout.strip())
