"""Driver ngoài kho — rà các VAI nằm ngoài `_ten` và ngoài guard gốc: đường dẫn đi lên cha, lời khai tuyệt đối, ổ đĩa và tiền tố Windows, luồng dữ liệu phụ.
Chỉ đo; mọi phép tra ở đây là so chuỗi và tra danh mục, không cần bí danh. `[]` = lời khai được nhận.
  probe_vai_khac.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py>"""
import contextlib, importlib.util, io, sys
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_vk_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(T)
m, t = T.G(), T.ten_tep("T-v3-pass")
rut = lambda vp: [x.split(": ", 1)[1].split(":")[0] for x in vp]  # noqa: E731
print("python", sys.version.split()[0])
with T.ho_so_tam() as thu:
    print("doi chung, loi khai ten tran:", m.kiem_ho_so({"moc_gate_output": f"measured — {t}"}, thu))
    print("-- 1. loi khai (qua bo trich RE_TEP_DG: chi nhan [A-Za-z0-9_./-]) --")
    for nhan, ref in (("tuyet doi", f"/{t}"), ("tuyet doi that", f"{thu}/{t}"), ("len cha", f"../{thu.name}/{t}"), ("len cha giua chung", f"x/../{t}"), ("o dia, gach xuoi", f"C:/{t}"),
                      ("o dia, gach nguoc", f"C:\\{t}"), ("UNC", f"//srv/share/{t}"), ("tien to nguyen van", f"\\\\?\\C:\\{t}"), ("luong phu", f"{t}:stream"), ("o dia tuong doi", f"C:{t}"),
                      ("cham dau", f"./{t}"), ("hai gach", f".//{t}"), ("gach cuoi", f"{t}/")):
        tr = m.tep_danh_gia("measured — " + ref)
        print(f"  {nhan:20} trich={[x.replace(str(thu), '<goc>') for x in tr]} => {rut(m.kiem_ho_so({'moc_gate_output': 'measured — ' + ref}, thu))}")
    print("-- 2. _tep_trong goi thang (None = tu choi) --")
    for ref in ("C:/x", "C:", "..", "/", ".", "", "x/..", "a\\b", "\\\\?\\C:\\x", f"{t}:stream", f"./{t}"):
        print(f"  {ref!r:45} => {'DUONG DAN' if m._tep_trong(thu, ref) else None}")
    print("-- 3. thu muc provenance do nguoi goi dua vao kiem_ho_so --")
    for nhan, g in (("<prov>/..", thu / ".."), ("<prov>/.", thu / "."), ("<prov>/ (gach cuoi)", Path(str(thu) + "/")), ("<cha>/../<cha>/<prov>", thu.parent / ".." / thu.parent.name / thu.name)):
        print(f"  {nhan:25} => {rut(m.kiem_ho_so({'moc_gate_output': f'measured — {t}'}, g))}")
    print("-- 4. V voi dich co o dia / tien to Windows; menh de (c) = _tep_trong cua module --")
    for dich in ("C:\\x", "C:/x", "\\\\srv\\share\\x", "\\\\?\\C:\\x", "/abs", "..\\..\\x", "sub\\..\\x"):
        c = lambda n: m._tep_trong(thu, n) is not None  # noqa: E731
        print(f"  dich {dich!r:22} sep='\\\\': (a)(b)={m.symlink_hop_le('', dich, lambda n: True, sep=chr(92))} ca V={m.symlink_hop_le('', dich, c, sep=chr(92))} | sep='/': (a)(b)={m.symlink_hop_le('', dich, lambda n: True, sep='/')} ca V={m.symlink_hop_le('', dich, c, sep='/')}")
