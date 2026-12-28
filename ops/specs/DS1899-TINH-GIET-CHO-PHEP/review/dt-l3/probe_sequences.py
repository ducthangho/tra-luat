"""Reviewer self-check: a failed call followed by a valid call must retain evidence."""
import json,sys,types,tempfile,subprocess,resource
from pathlib import Path
R=Path(__file__).parent;P=R/'candidate/.claude/dev/packet_loop_test.py';sys.path.insert(0,str(P.parent))
source=P.read_text();old='    if so is not None: so.append(_DS_MO)'
fixed=source.replace(old,'    dau = (_DS_MO, object())\n    if so is not None: so.append(dau)',1).replace('if x != _DS_MO] + [loi] * bool(loi)','if x is not dau] + [loi] * bool(loi)',1)
assert fixed!=source
cli=R/'sequence_cli.py';cli.write_text('import sys\nsys.stdout.buffer.write(bytes.fromhex(sys.argv[2]))\n')
valid='đã khởi tạo packet 55 (mission 1) — executor deepseek, reviewer codex, state awaiting_lease\n'.encode().hex()
slow=R/'sequence_slow.py';slow.write_text('import time\ntime.sleep(0.25)\n');real_run=subprocess.run
rows=[]
for variant,text in [('r3',source),('unique_marker',fixed),('remove_identity',source)]:
 m=types.ModuleType('sequence_'+variant);m.__file__=str(P);sys.modules[m.__name__]=m;exec(compile(text,str(P),'exec'),m.__dict__)
 for fault in ['argument','doctor_fd','spawn_fd','parser','outside_table','timeout']:
  for after in ['stop','success_then_return','success_then_assert']:
   observed={}
   def case(c):
    class BadArg:
     def __str__(self):raise ValueError('argument preparation failed')
    limits=resource.getrlimit(resource.RLIMIT_NOFILE)
    if fault=='doctor_fd':m._ANH_SACH.clear()
    if fault=='spawn_fd':m.anh_doctor()
    try:
     if fault=='timeout':subprocess.run=lambda *a,**kw:real_run(*a,timeout=0.05,**kw)
     if fault.endswith('_fd'):resource.setrlimit(resource.RLIMIT_NOFILE,(0,limits[1]))
     if fault=='argument':m.run(cli,['init',BadArg()])
     elif fault=='parser':m.run(cli,['status',('{"a":'+'['*(sys.getrecursionlimit()+100)).encode().hex()])
     elif fault=='timeout':m.run(slow,['init'])
     elif fault=='outside_table':m.run(cli,['init',b'not an allowed result\n'.hex()])
     else:m.run(cli,['init',valid])
    except Exception as ex:observed['exception']=type(ex).__name__;observed['pending_after_failure']=len(m._DS_DAU)
    finally:resource.setrlimit(resource.RLIMIT_NOFILE,limits);subprocess.run=real_run
    if after!='stop':m.run(cli,['init',valid]);observed['pending_after_success']=len(m._DS_DAU)
    if after=='success_then_assert':raise m.ChotDs('aggregated earlier failure')
   m.CASES=[('ds1899_sequence',case)]
   with tempfile.TemporaryDirectory(dir=R/'tmp') as d:v=m.chay_suite(m.CANONICAL,Path(d))['ds1899_sequence']
   rows.append({'variant':variant,'fault':fault,'after':after,'classification':m._phan_loai_giet(v),**observed})
 m.CASES=[('ds1899_tu_kiem',m.case_ds1899_tu_kiem)]
 with tempfile.TemporaryDirectory(dir=R/'tmp') as d:v=m.chay_suite(m.CANONICAL,Path(d))['ds1899_tu_kiem']
 rows.append({'variant':variant,'existing_selfcheck':m._phan_loai_giet(v),'detail':str(v)})
(R/'sequences.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
for variant in ['r3','unique_marker','remove_identity']:
 rs=[r for r in rows if r['variant']==variant];bad=[r for r in rs if 'classification' in r and r['classification']!='TIN_DUNG_GIA']
 print(variant,'wrong',len(bad),'selfcheck',rs[-1]['existing_selfcheck']);print(json.dumps(bad,ensure_ascii=False))
assert [len([r for r in rows if r['variant']==v and 'classification' in r and r['classification']!='TIN_DUNG_GIA']) for v in ['r3','unique_marker','remove_identity']]==[8,0,8]
assert all(r['existing_selfcheck']=='SONG' for r in rows if 'existing_selfcheck' in r)
