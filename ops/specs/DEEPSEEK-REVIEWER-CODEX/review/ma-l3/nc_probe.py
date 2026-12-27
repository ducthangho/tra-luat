from pathlib import Path
import sys,json,importlib.util
root=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho')
scratch=Path(__file__).parent/'nc_probe'; scratch.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'.claude/dev'))
import packet_loop_test as T
s=T.CANONICAL.read_text(); a='nc[v]["model_family"] in (*HO_CANON,)'; b='nc[v] in HO_CANON'
assert s.count(a)==1
p=scratch/'packet_loop.py'; p.write_text(s.replace(a,b))
(scratch/'launcher.py').write_bytes((T.HERE/'launcher.py').read_bytes())
controls=T._doi_chung_khac_ho(['ds1899_nc_ho'])
for label,sc in [('candidate',T.CANONICAL),('wrong_hash_lookup',p)]:
 r=T.chay_suite(sc,scratch/label,{'ds1899_nc_ho',*controls})
 print(label,json.dumps({k:{'classification':T._phan_loai_giet(v),'error':str(v)} for k,v in r.items()},ensure_ascii=False),flush=True)
 sp=importlib.util.spec_from_file_location('nc_'+label,sc); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
 nc=m._ngu_canh_lease({**T._R812_LEASE,'spec_hash':'s'*64},'origin/x','0'*40,'l.yaml','o/r')
 try: print(label,'VALID_FIXTURE',m._nc_hop_le(nc),flush=True)
 except Exception as e: print(label,'VALID_FIXTURE_EXCEPTION',type(e).__name__,str(e),flush=True)
