#!/usr/bin/env python3
"""skip_gen.py - sinh DANH SACH NIEM PHONG cac ca skip theo nhanh nen tang (quyet dinh wp1748-r6-skip-nen-tang, muc 1a/4).

dung: skip_gen.py --repo R --out F
Chi doc ma cua chinh SHA trong checkout R. Hai nguon, ca hai ket thuc bang kiem lai co chot:
  launcher_test.py  : AST - moi ham `@ca` co `if <dieu kien nen tang>: return "<chuoi>"`. Dieu kien duoc DANH GIA cho hai nen
                      (Windows: LA_WINDOWS=True, os.name='nt', platform.system()='Windows'; POSIX: nguoc lai, Linux). Chuoi phai
                      la hang chuoi (khong f-string) => ly do do duoc phai khop NGUYEN VAN. Dieu kien la, hoac danh gia loi => dung.
  packet_loop_test.py: noi suy - ca dang ky qua `_native1342` (skip tren POSIX, ly do f-string duoc kiem mau roi the 'Linux')
                      va tap `WINDOWS_ONLY` (skip ngoai Windows, ly do lay tu chay_suite).
Ba ID cua M3(a.1) bi LOAI khoi danh sach (giu nghia vu rieng). Ghi JSON chuan tac."""
import ast, contextlib, io, json, os, re, subprocess, sys

M3A1 = {"r812_nguoi_giu_dau_cheo_nguoc", "r812_r6_receipt_native", "bien_nhan_sha256_root_xuong_dong_dem_MOT"}
NEN = {"windows": dict(LA_WINDOWS=True, osname="nt", system="Windows"), "posix": dict(LA_WINDOWS=False, osname="posix", system="Linux")}


class _Os:
    def __init__(self, name):
        self.name = name


class _Pl:
    def __init__(self, s):
        self._s = s

    def system(self):
        return self._s


def _eval(cond, nen):
    v = NEN[nen]
    o = _Os(v["osname"])
    if nen == "posix":
        o.mkfifo = True
    return bool(eval(compile(cond, "<cond>", "eval"), {"__builtins__": {"hasattr": hasattr}},
                     dict(LA_WINDOWS=v["LA_WINDOWS"], os=o, platform=_Pl(v["system"]))))


def launcher(path):
    src = open(path, encoding="utf-8").read()
    out = []
    for f in ast.parse(src).body:
        if not isinstance(f, ast.FunctionDef) or not any(isinstance(d, ast.Name) and d.id == "ca" for d in f.decorator_list):
            continue
        for st in ast.walk(f):
            if not isinstance(st, ast.If):
                continue
            cond = ast.unparse(st.test)
            if not re.search(r"LA_WINDOWS|os\.name|platform\.system|sys\.platform", cond):
                continue
            for b in st.body:
                if isinstance(b, ast.Return) and isinstance(b.value, (ast.Constant, ast.JoinedStr)):
                    if isinstance(b.value, ast.JoinedStr):
                        raise SystemExit(f"skip_gen: {f.name}:{b.lineno} ly do la f-string, khong khop nguyen van duoc")
                    if not isinstance(b.value.value, str):
                        continue
                    for nen in NEN:
                        if _eval(cond, nen):
                            out.append(dict(kind="lt", id=f.name, platform=nen, file=".claude/dev/launcher_test.py",
                                            line=st.lineno, cond=cond, reason=b.value.value, cause=None))
    return out


def packet_loop(repo):
    dev = os.path.join(repo, ".claude", "dev")
    sys.path.insert(0, dev)
    os.chdir(repo)
    sys.argv = ["packet_loop_test.py"]
    import packet_loop_test_manh as M
    T = M.nap()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        M.ca_dang_ky(T)  # ap bo loc nen nhu CI
    src = open(os.path.join(dev, "packet_loop_test.py"), encoding="utf-8").read()
    mau = 'raise BoQua(f"ca native Windows (kernel32) — nền {platform.system()} không đo, KHÔNG tính đạt") from OSError("kernel32 unavailable")'
    if src.count(mau) != 1:
        raise SystemExit("skip_gen: mau ly do _native1342 khong khop dung mot lan")
    line = src[:src.index(mau)].count("\n") + 1
    out = []
    import packet_loop_test as P
    allc = [t for t, _ in P.CASES]
    for ten, fn in P.CASES:
        if getattr(fn, "__qualname__", "") == "_native1342.<locals>.ca":
            out.append(dict(kind="pl", id=ten, platform="posix", file=".claude/dev/packet_loop_test.py", line=line,
                            cond='os.name != "nt"', reason="BoQua: ca native Windows (kernel32) — nền Linux không đo, KHÔNG tính đạt",
                            cause="OSError"))
    wl = sorted(P.WINDOWS_ONLY)
    l2 = src[:src.index('        if ten in WINDOWS_ONLY and platform.system() != "Windows":')].count("\n") + 1
    if 'ket[ten] = BoQua("chỉ đo lệnh pwsh trên Windows")' not in src:
        raise SystemExit("skip_gen: ly do WINDOWS_ONLY doi")
    for ten in wl:
        if ten in allc:
            out.append(dict(kind="pl", id=ten, platform="posix", file=".claude/dev/packet_loop_test.py", line=l2,
                            cond='ten in WINDOWS_ONLY and platform.system() != "Windows"',
                            reason="BoQua: chỉ đo lệnh pwsh trên Windows", cause=None))
    return out


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(d) != {"--repo", "--out"}:
        raise SystemExit(2)
    repo, out = os.path.abspath(d["--repo"]), os.path.abspath(d["--out"])
    sha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    rows = launcher(os.path.join(repo, ".claude", "dev", "launcher_test.py")) + packet_loop(repo)
    rows = [r for r in rows if r["id"] not in M3A1]
    keys = [(r["kind"], r["id"], r["platform"]) for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("skip_gen: mot ID co hai nhanh skip tren cung nen - khong biet ly do nao la dung")
    if any(r["platform"] == p for r in rows for p in ("windows",) if r["kind"] == "pl"):
        raise SystemExit("skip_gen: packet_loop co ca skip Windows ngoai M3(a.1) - can xet tay")
    both = {(r["kind"], r["id"]) for r in rows if r["platform"] == "windows"} & {(r["kind"], r["id"]) for r in rows if r["platform"] == "posix"}
    if both:
        raise SystemExit(f"skip_gen: ID skip tren CA HAI nen (khong co nen kia de cap cheo): {sorted(both)[:5]}")
    doc = dict(schema="wp1748_m3_skiplist.v1", sha=sha, rows=sorted(rows, key=lambda r: (r["platform"], r["kind"], r["id"])))
    with open(out, "wb") as f:
        f.write((json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
