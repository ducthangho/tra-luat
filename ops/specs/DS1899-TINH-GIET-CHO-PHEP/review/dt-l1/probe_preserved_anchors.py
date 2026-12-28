import pathlib,sys,types,tempfile,json,time
R=pathlib.Path(__file__).parent;K=R/'candidate';P=K/'.claude/dev/packet_loop_test.py';sys.path.insert(0,str(P.parent));import packet_loop_test as T
source=P.read_text();a='str if type(ex) is ChotDs and not _co_sap_do(ex) else _TinDungGia';assert source.count(a)==1
changes={'neutralize_chain':'str if type(ex) is ChotDs and not (False and _co_sap_do(ex)) else _TinDungGia','allow_subclass':'str if type(ex) is ChotDs and not _co_sap_do(ex) or isinstance(ex, ChotDs) and not _co_sap_do(ex) else _TinDungGia'}
rows=[]
def module(s,name):
    m=types.ModuleType(name);m.__file__=str(P);sys.modules[name]=m;exec(compile(s,str(P),'exec'),m.__dict__);return m
for name,b in changes.items():
    changed=source.replace(a,b,1);m=module(changed,'preserved_'+name)
    anchors=m._moc_khop_sai(m.MUTANTS,m.MUTANTS_NHAM_TEST,m.CANONICAL.read_text(),changed)
    with tempfile.TemporaryDirectory(prefix='preserved-',dir=R) as d:v=m.chay_suite(m.CANONICAL,pathlib.Path(d),{'ds1899_tu_kiem'})['ds1899_tu_kiem']
    row={'variant':name,'replacement':b,'anchor_errors':anchors,'self_check':m._phan_loai_giet(v),'registered_mutants':[]};rows.append(row)
    def new_case(c):
        if name=='allow_subclass':raise type('ChildChot',(m.ChotDs,),{})('subclass')
        try:m.run(R/'crash.py',['init'])
        except Exception as ex:raise m.ChotDs('test assertion wrapping error') from ex
    old=m.CASES;m.CASES=[('ds1899_new_contract',new_case)]
    with tempfile.TemporaryDirectory(prefix='new-contract-',dir=R) as d:v=m.chay_suite(m.CANONICAL,pathlib.Path(d))['ds1899_new_contract']
    m.CASES=old;row['new_contract_expected']='TIN_DUNG_GIA';row['new_contract_actual']=m._phan_loai_giet(v)
    for key,values in T.MUTANTS.items():
        if not key.startswith('t2114_'):continue
        nested=changed
        for x,y in T._cap_thay_the(*values[:2]):assert nested.count(x)==1,(name,key,x);nested=nested.replace(x,y,1)
        tm=module(nested,'combined_'+name+'_'+key)
        with tempfile.TemporaryDirectory(prefix='registered-',dir=R) as d:v=tm.chay_suite(tm.CANONICAL,pathlib.Path(d),{'ds1899_tu_kiem'})['ds1899_tu_kiem']
        row['registered_mutants'].append({'name':key,'classification':tm._phan_loai_giet(v)})
        (R/'preserved-anchors.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    print(json.dumps(row,ensure_ascii=False),flush=True)
