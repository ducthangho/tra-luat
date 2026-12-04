"""Driver ngoài kho — bảng nối đột biến base → head (R2 của đặc tả wp1553 r3): mỗi tên `d2b_*` trong MUTANTS của packet_loop_test.py và mỗi tên trong
DOT_BIEN của gate_output_doi_chieu_test.py, ở hai gốc. In TSV: bảng · tên · trạng thái (GIU_NGUYEN · DOI_NEO · DOI_DICH · MOI · BO) · đích cũ · đích mới · neo cũ · neo mới.
  bang_noi_dot_bien.py <gốc nền> <gốc ứng viên>"""
import importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True


def nap(goc, tep, ten):
    p = Path(goc).resolve() / tep
    sys.path.insert(0, str(p.parent))
    sp = importlib.util.spec_from_file_location(ten, p)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    sys.path.pop(0)
    return m


def d2b(goc, ten):
    T = nap(goc, ".claude/dev/packet_loop_test.py", ten)
    return {k: (v[0], v[1], tuple(v[2]), k in T.MUTANTS_NHAM_TEST) for k, v in T.MUTANTS.items() if k.startswith("d2b_")}


def mod(goc, ten):
    T = nap(goc, "ops/gate_output_doi_chieu_test.py", ten)
    return {t: (cu, moi, (dich,), False) for t, cu, moi, dich in T.DOT_BIEN}


r = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731
for bang, f in (("MUTANTS.d2b", d2b), ("DOT_BIEN.module", mod)):
    a, b = f(sys.argv[1], bang.replace(".", "_") + "_nen"), f(sys.argv[2], bang.replace(".", "_") + "_uv")
    dem = {}
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        tt = "MOI" if x is None else "BO" if y is None else "GIU_NGUYEN" if x == y else "DOI_DICH" if x[2] != y[2] and x[:2] == y[:2] else "DOI_NEO" if x[2] == y[2] else "DOI_NEO+DICH"
        dem[tt] = dem.get(tt, 0) + 1
        if tt != "GIU_NGUYEN":
            print("\t".join((bang, k, tt, r(x and x[2]), r(y and y[2]), r(x and x[0]), r(y and y[0]), r(x and x[1]), r(y and y[1]), "harness" if y and y[3] else "")))
    print(f"# {bang}: nền {len(a)} · ứng viên {len(b)} · {dem}")
