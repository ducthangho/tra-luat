"""python do_dot_bien.py <gốc checkout B, hay dấu -> <gốc checkout T>: phép đo A1 của đặc tả wp2018. rc 0 khi mọi hàng đạt.
Mỗi hàng chạy máy đột biến thật của launcher_test.py trong tiến trình riêng, chỉ với các mục có t56 trong đích.
`nguyen`: t56 như trong checkout. `yeu`: t56 bị làm yếu, chốt cuối luôn đúng; launcher chạy đúng, nên phép đo hỏi bảng đột biến có phát hiện ca bị yếu không.
`neo_hong`: mục của DOT_BIEN_HARNESS có neo không khớp đúng một chỗ trong launcher_test.py ngoài bảng ấy (các mục ấy sửa chính tệp test)."""
import hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, contextlib
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stderr.reconfigure(encoding="utf-8", errors="replace")
T56, R16 = "t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con", "r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO"
BAM = {"launcher.py": "ad0f302215339dc1405ef6541b8431ae80cd9dee02d6a20c79eed2678bb5934d", "B": "90d8801a80859fd882c07f117878d79e6e09eae32cd5f76360aa3995819c4d48", "T": "5b8c5f9414d464955e3bff163e387b20ae5fe27fe2ed8d93bc4f0fa18f9848fc"}
CU, MOI = "khong_chup_prompt", "ban_chup_trao_duong_dan_goc"
CHOT1, CHOT2 = "con khong chay", "con doc phai ban DA DOI: 'KE TAN CONG DA DOI'"
def mot(goc, ep):
    tam = Path(tempfile.mkdtemp(prefix="do_db_"))
    try:
        dev = tam / ".claude" / "dev"; shutil.copytree(Path(goc).resolve() / ".claude" / "dev", dev, ignore=shutil.ignore_patterns("__pycache__")); p = dev / "launcher_test.py"
        if ep == "yeu":
            s = p.read_text(encoding="utf-8"); i = s.index(f"def {T56}():"); j = s.index("\n@ca\n", i); than = s[i:j]; c = 'bang(ra.read_text(encoding="utf-8") == "NOI DUNG GOC",'
            if than.count(c) != 1: sys.exit("KHONG THAY DUNG MOT chot cuoi cua t56")
            p.write_text(s[:i] + than.replace(c, "bang(True,") + s[j:], encoding="utf-8", newline="\n")
        sys.path.insert(0, str(dev)); sp = importlib.util.spec_from_file_location("launcher_test", p); t = importlib.util.module_from_spec(sp); sys.modules["launcher_test"] = t; sp.loader.exec_module(t)
        loc = [x for x in t.DOT_BIEN if T56 in x[2]]; tin, goc_chot = [], t.chot_tu_ca_khac
        def nghe(e, fn): tin.append((fn.__name__, str(e))); return goc_chot(e, fn)   # máy hỏi hàm này đúng một lần cho mỗi ca chết bằng TinHieuChotCa
        ra = io.StringIO()
        with patch.dict(t.chay_dot_bien.__globals__, {"DOT_BIEN": loc, "DOT_BIEN_HARNESS": [], "DOT_BIEN_HOOK": [], "chot_tu_ca_khac": nghe}), contextlib.redirect_stdout(ra): kq = t.chay_dot_bien()
        dong = {m[1]: m[2] for m in re.finditer(r"^  (\S+) +(OK|SAI|KHONG DO DUOC)\b", ra.getvalue(), re.M)}
        truoc, moc1, sau = p.read_text(encoding="utf-8").partition("\nDOT_BIEN_HARNESS = ["); _, moc2, sau = sau.partition("\n]\n\n\ndef chay_dot_bien()"); ngoai = truoc + "\n\n\ndef chay_dot_bien()" + sau   # như máy tách
        neo = [x[0] for x in t.DOT_BIEN_HARNESS for c, _ in ([x[1]] if isinstance(x[1], tuple) else x[1]) if ngoai.count(c) != 1]
        print("KQ" + json.dumps({"harness": bool(t.DOT_BIEN_HARNESS and moc1 and moc2), "neo_hong": neo, "dich": {x[0]: list(x[2]) for x in loc}, "ket_qua": dong, "kq": list(kq), "t56": [x for n, x in tin if n == T56]}, ensure_ascii=False))
    finally: shutil.rmtree(tam, ignore_errors=True)
if sys.argv[1] == "--mot": mot(*sys.argv[2:]); sys.exit()
B, T = sys.argv[1:3]; cu, moi = {CU: [T56, R16]}, {CU: [T56, R16], MOI: [T56]}
HANG = [(B, "nguyen", dict(dich=cu, ket_qua={CU: "OK"}, kq=[0, 0], t56=[CHOT1])), (B, "yeu", dict(dich=cu, ket_qua={CU: "OK"}, kq=[0, 0], t56=[CHOT1])),
        (T, "nguyen", dict(dich=moi, ket_qua={CU: "OK", MOI: "OK"}, kq=[0, 0], t56=[CHOT1, CHOT2])), (T, "yeu", dict(dich=moi, ket_qua={CU: "OK", MOI: "SAI"}, kq=[1, 0], t56=[CHOT1]))]
for vai, goc in (("B", B), ("T", T)):   # đúng tệp mà đặc tả khoá, không phải một checkout nào khác
    for tep, bam in (("launcher.py", BAM["launcher.py"]), ("launcher_test.py", BAM[vai])):
        if goc != "-" and hashlib.sha256((Path(goc) / ".claude" / "dev" / tep).read_bytes()).hexdigest() != bam: sys.exit(f"SAI TEP {vai} {tep}")
HANG = [(g, e, m | dict(harness=True, neo_hong=[])) for g, e, m in HANG if g != "-"]; dat = 0
for goc, ep, mong in HANG:
    p = subprocess.run([sys.executable, "-B", __file__, "--mot", goc, ep], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=400, env=dict(os.environ, PYTHONUTF8="1"))
    m = re.search(r"^KQ(.*)$", p.stdout, re.M); co = json.loads(m[1]) if m and p.returncode == 0 else "HONG " + p.stderr[-400:]
    dat += co == mong; print("DAT" if co == mong else "TRUOT", "B" if goc == B else "T", ep, co, flush=True)
print(f"DO_DOT_BIEN {dat}/{len(HANG)}"); sys.exit(0 if dat == len(HANG) else 1)
