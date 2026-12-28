import sys,pathlib,tempfile,json,types
R=pathlib.Path(__file__).parent;K=R/'candidate';P=K/'.claude/dev/packet_loop_test.py';sys.path.insert(0,str(P.parent));import packet_loop_test as T
results=[]
def collected(c):
    errors=[]
    try:T.case_ds1899_begin(c)
    except Exception as e:errors.append(str(e))
    if errors:raise T.ChotDs('table failures: '+repr(errors))
old=T.CASES;T.CASES=[('ds1899_collected',collected)]
for name,script,expected in [('healthy',T.CANONICAL,'SONG'),('real_cli_failure',R/'product-fault/packet_loop.py','TIN_DUNG_GIA')]:
    with tempfile.TemporaryDirectory(prefix='regression-',dir=R) as d:
        value=T.chay_suite(script,pathlib.Path(d))['ds1899_collected']
    actual=T._phan_loai_giet(value);results.append({'variant':name,'expected':expected,'actual':actual,'passed':actual==expected,'detail':str(value)[:1200]})
T.CASES=old
text=P.read_text();a='str if type(ex) is ChotDs and not _co_sap_do(ex) else _TinDungGia';b='str if isinstance(ex, ChotDs) and not _co_sap_do(ex) else _TinDungGia';assert text.count(a)==1
M=types.ModuleType('subclass_regression');M.__file__=str(P);sys.modules[M.__name__]=M;exec(compile(text.replace(a,b),str(P),'exec'),M.__dict__)
for mod,name in [(T,'exact_type'),(M,'allow_subclass')]:
    def child(c):raise type('ChildChot',(mod.ChotDs,),{})('ordinary subclass')
    saved=mod.CASES;mod.CASES=[('ds1899_child',child)]
    with tempfile.TemporaryDirectory(prefix='subclass-',dir=R) as d:value=mod.chay_suite(mod.CANONICAL,pathlib.Path(d))['ds1899_child']
    mod.CASES=saved
    actual=mod._phan_loai_giet(value);results.append({'variant':name,'expected':'TIN_DUNG_GIA','actual':actual,'passed':actual=='TIN_DUNG_GIA'})
(R/'new-regression.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print(json.dumps(results,ensure_ascii=False,indent=2))
