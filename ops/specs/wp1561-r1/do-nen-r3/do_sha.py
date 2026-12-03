import copy, importlib.util, json, sys, hashlib
from pathlib import Path
BASE=Path(sys.argv[1])
sp=importlib.util.spec_from_file_location('fx', BASE/'ops/canh_tuoi_audit_test.py')
t=importlib.util.module_from_spec(sp); sp.loader.exec_module(t)
definition = next(s['gia_tri'] for c in json.loads(t.F_BYTE)['ca'] for s in c.get('sua') or []
  if s['duong']=='/dinh_danh_definition' and isinstance(s.get('gia_tri'),dict) and s['gia_tri'].get('trang_thai')=='not_measured')
def g4():
    g=t.gh('vang','vang')
    for rid,fr in ((10,t.F0),(20,t.F0),(30,t.P0),(40,t.P0)):
        t.them(g,rid,fr,'dat',att=2 if rid==20 else 1)
    g.luot[20]['bn']['dinh_danh_definition']=copy.deepcopy(definition)
    t.dat_goi(g,g.luot[20],[('bien_nhan_audit.json',t.bn_byte(g.luot[20]))])
    return g
for lan in (1,2):
    for ten,kw in (('F4a',{}),('F4b',dict(khung_dau=t.viet(t.P0-t.TD(days=14)), dong_tay={t.viet(t.P0-t.TD(days=7)):'dong thu cong'}))):
        rc,bc,nk=t.luot_wd(g4(),**copy.deepcopy(kw))
        s=json.dumps(bc,sort_keys=True,ensure_ascii=True,separators=(',',':'))
        print(lan,ten,rc,hashlib.sha256(s.encode()).hexdigest(), hashlib.sha256(json.dumps(bc['khung'],sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16], bc['T'], bc['F'], bc['P'])
rc,bc,nk=t.luot_wd(g4())
for k in ('sha_master','so_sanh','cau_master','nhip_tim_truoc','kenh_giao_tin','su_kien','thong_bao_hoan','ma_chi_tiet'):
    print(k, json.dumps(bc[k],ensure_ascii=False)[:300])
print('nk', [(x['pt'], x['url'].split('/repos/')[-1][:60]) for x in nk])
