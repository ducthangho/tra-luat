"""#2246 r3, phép thử của người soạn: phá thứ được đo rồi đòi `nghiem_thu.py` ĐỎ. Chạy với PYTHONPATH = <cây H>/.claude/dev.
  pha_nghiem_thu.py TEN [KHO H B PATCH]     bốn đối số sau chỉ cho blob_cach; rc 0 khi phép nghiệm thu đỏ đúng chỗ phải đỏ"""
import contextlib, io, os, runpy, subprocess, sys
from pathlib import Path
import packet_loop_test as T
NT, ten, a = str(Path(__file__).with_name("nghiem_thu.py")), sys.argv[1], sys.argv[2:]


def chay(*doi):
    sys.argv, ra = ["nghiem_thu.py", *doi], io.StringIO()
    sys.stdout.reconfigure(encoding="utf-8")
    ra.reconfigure = lambda **k: None
    rc = 0
    with contextlib.redirect_stdout(ra):
        try:
            runpy.run_path(NT, run_name="__main__")
        except SystemExit as ex:
            rc = ex.code
    return rc, ra.getvalue()


def thieu_m2(v1, goc, mut, luot):
    """`_gd_kep` bỏ lượt M thứ hai khi G đã đỏ (F03)."""
    if goc.read_bytes() != mut.read_bytes():
        if (g := luot(goc)) is not None:
            return T._TinDungGia(f"bản gốc cũng đỏ: {g}; lượt đầu: {v1}")
        return that(v1, goc, mut, lambda ban: g if ban is goc else luot(ban))
    return that(v1, goc, mut, luot)


that = T._gd_kep
if ten == "blob_cach":   # F02: đổi khoảng trắng trong chuỗi, patch-id không đổi
    kho, h, b, va = a
    def g(*x, vao=None, **mt):
        return subprocess.run(["git", "-C", kho, *x], input=vao, capture_output=True, check=True, env={**os.environ, **mt}).stdout
    tep = ".claude/dev/packet_loop_test.py"
    cu = g("show", f"{h}:{tep}")
    moi = cu.replace(b'raise OSError(ma, "gd")', b'raise OSError(ma, "g d")', 1)
    assert moi != cu
    o, cm = g("hash-object", "-w", "--stdin", vao=moi).decode().strip(), str(Path(T.tempfile.mkdtemp()) / "i")
    g("read-tree", h, GIT_INDEX_FILE=cm), g("update-index", "--cacheinfo", f"100644,{o},{tep}", GIT_INDEX_FILE=cm)
    cay = g("write-tree", GIT_INDEX_FILE=cm).decode().strip()
    pi = [g("patch-id", "--stable", vao=g("diff", b, x)).split()[0] for x in (h, cay)]
    dt = {"GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x"}
    c = g("commit-tree", cay, "-m", "x", **dt).decode().strip()
    rc, ra = chay("blob", kho, c, b, va)
    dat = pi[0] == pi[1] and rc == 1 and "KHÔNG ĐẠT" in ra
elif ten == "thieu_m2":
    T._gd_kep = thieu_m2
    rc, ra = chay("duong")
    lech = [x for x in ra.splitlines() if x.startswith("LECH")]
    dat = rc == 1 and "TONG: 28/44" in ra and len(lech) == 16 and all(", 2, " in x for x in lech)   # tám cặp có kẹp, hai tổ hợp lượt [1,2] và [1,2,3]
elif ten == "m2_khong_hong":   # lượt M thứ hai chạy mà sự cố không xảy ra, dấu vẫn ghi đủ ba lượt
    tiem = T._gd_tiem
    def gia(kieu, luot, dem):
        go = tiem(kieu, luot if len(luot) < 3 else luot[:2], dem)
        mot = T._chay_mot_luot
        def chay_gia(*a, **k):
            r = mot(*a, **k)
            if len(luot) == 3 and dem["luot"] == 3:
                dem["trung"].append(3)
            return r
        T._chay_mot_luot = chay_gia
        return go
    T._gd_tiem = gia
    rc, ra = chay("duong")
    lech = [x for x in ra.splitlines() if x.startswith("LECH")]
    dat = rc == 1 and "TONG: 36/44" in ra and len(lech) == 8 and all("([1, 2, 3], 3, [1, 2])" in x for x in lech)
elif ten == "neo_trung":   # F04
    T.CANONICAL = Path(T.tempfile.mkdtemp()) / "packet_loop.py"
    T.CANONICAL.write_bytes(b'# re.fullmatch(r"[0-9a-f]{64}", bam)\n' + (T.HERE / "packet_loop.py").read_bytes())
    rc, ra = chay("bien", "2", "25")
    dat = isinstance(rc, str) and "khớp 2 chỗ" in rc
elif ten in ("dich_rong", "dich_sai", "thieu_dot_bien", "thua_dot_bien"):   # F05, A4
    m = T.MUTANTS["gd2065_sp_i"]
    if ten == "thieu_dot_bien":
        del T.MUTANTS["gd2065_sp_i"]
    else:
        T.MUTANTS["gd2065_x" if ten == "thua_dot_bien" else "gd2065_sp_i"] = (*m[:2], {"dich_rong": [], "dich_sai": ["sr1985_goi_d4"]}.get(ten, m[2]))
    rc, ra = chay("dot_bien", "0", "30")
    dat = rc == 1 and "lệch bảng ghim" in ra
elif ten == "ca_trao":   # F05, A5: vẫn đủ 40 tên, một tên bị tráo
    T.CASES[:] = [("sr1985_extra" if t == "gd2065_kep_mgm" else t, f) for t, f in T.CASES]
    rc, ra = chay("ca")
    dat = rc == 1 and "tập ca lệch" in ra
else:
    sys.exit(2)
print(f"{'bị bắt' if dat else 'LỌT'} {ten}: rc nghiệm thu {str(rc)[:120]!r} · {ra.strip().splitlines()[-1][:200] if ra.strip() else ''}")
sys.exit(int(not dat))
