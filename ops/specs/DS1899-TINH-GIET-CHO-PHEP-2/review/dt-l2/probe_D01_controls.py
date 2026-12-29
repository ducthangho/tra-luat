import sys,tempfile,importlib.util,json
from pathlib import Path
r=Path(__file__).resolve().parent;k=r/"candidate";sys.path.insert(0,str(k/".claude/dev"));import packet_loop_test as T
name="t2114_canh_moi_ho";target="ds1899_tu_kiem";standard=set(T._doi_chung_khac_ho([target]));pure={"moc_kiem_TU_NO_co_rang","phan_loai_dot_bien_san_pham_neo_trung_test_van_DO","dot_bien_test_neo_chet_van_DO"}; rows=[]
with tempfile.TemporaryDirectory(dir=r/"tmp") as temp:
 root=Path(temp)
 for label in ("original","mutant"):
  source=Path(T.__file__).read_text(encoding="utf-8")
  if label=="mutant":
   for old,new in T._cap_thay_the(*T.MUTANTS[name][:2]):assert source.count(old)==1;source=source.replace(old,new,1)
  d=root/label;d.mkdir();f=d/"packet_loop_test.py";f.write_text(source,encoding="utf-8");(d/"packet_loop.py").write_bytes(T.CANONICAL.read_bytes());(d/"launcher.py").write_bytes((T.HERE/"launcher.py").read_bytes())
  sp=importlib.util.spec_from_file_location("d01_"+label,f);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);m.HERE=T.HERE;m.ROOT=T.ROOT
  result=m.chay_suite(d/"packet_loop.py",d/"cases",chi_chay={target}|standard|pure);actual={n:m._phan_loai_giet(v) for n,v in result.items()}
  row={"variant":label,"target":actual[target],"standard_controls":{n:actual[n] for n in sorted(standard)},"proposed_controls":{n:actual[n] for n in sorted(pure)}};rows.append(row);print(json.dumps(row),flush=True)
  assert actual[target]==("SONG" if label=="original" else "GIET") and all(actual[n]=="SONG" for n in pure) and all(actual[n]==("SONG" if label=="original" else "TIN_DUNG_GIA") for n in standard)
(r/"D01-controls.json").write_text(json.dumps(rows,indent=2));print("D01 reproduced; independently scoped controls pass in both variants")
