"""wp2065: phép đo nghiệm thu, một tệp cho cả ba. Chạy với PYTHONPATH = <cây>/.claude/dev. rc 0 CHỈ khi mọi dòng `ok` và đủ số dòng.
  nghiem_thu.py duong [--nen]      bốn đường của Issue. `--nen`: trên cây B, đòi GIET (lỗi còn hở); không cờ: trên cây H, đòi TIN_DUNG_GIA
  nghiem_thu.py bien k n           biến thể hành vi của sản phẩm (mảnh k/n), đòi GIET
  nghiem_thu.py dot_bien k n       đột biến gd2065_ của MUTANTS qua main() gốc (mảnh k/n), nền là chính các ca đích
  nghiem_thu.py gian k n           chính ca canh gd2065_kep_mgm dưới sự cố của giàn (mảnh k/n): không sự cố nào cho đột biến của giàn điểm
Lệnh hay đối số lạ, mảnh rỗng, k ngoài 0..n-1 ⇒ rc 2.
Mỗi dòng sự cố chỉ `ok` khi sự cố ĐÃ xảy ra ở đúng các lượt đã định và kết quả không mang `CliSapDo` (giàn hỏng ⇒ HONG, không phải ok)."""
import contextlib, importlib.util, io, shutil, subprocess, sys, tempfile
from pathlib import Path
import packet_loop_test as T
try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass
GOC, SRC = Path(tempfile.mkdtemp(prefix="nt2065-")), T.CANONICAL.read_text(encoding="utf-8")
N2, I, G, N1 = "sr1985_n2_dong_nhat_bo_thu", "sr1985_tiem_loi_git", "sr1985_goi_d4", "sr1985_n1_"
KDD = "KHÔNG ĐO ĐƯỢC"


def viet(sua):
    d = Path(tempfile.mkdtemp(prefix="s-", dir=GOC))
    (d / "packet_loop.py").write_text(sua, encoding="utf-8", newline="\n")
    (d / "launcher.py").write_bytes((T.HERE / "launcher.py").read_bytes())
    return d / "packet_loop.py"


def chay(script, ca):
    v = T.chay_suite(script, Path(tempfile.mkdtemp(prefix="t-", dir=GOC)), {ca})[ca]
    return T._phan_loai_giet(v), str(v)


def cham(ds):
    dat = 0
    for ten, dung, hang, v, them in ds:
        nhan = "HONG" if "CliSapDo" in v else "ok" if dung else "LECH"
        dat += nhan == "ok"
        print(f"{nhan:5}{ten:52}{hang:14}{them} {'' if nhan == 'ok' else v[:400]}", flush=True)
        yield nhan
    print(f"TONG: {dat}/{len(KH)}")


def duong(nen):
    """Trên B, `_gd_tiem` chưa có: dùng bản tối giản, một lượt, sản phẩm nguyên vẹn. Trên H: bản trung tính, mọi tổ hợp lượt."""
    K = [("git_bo_thu", N2, "bo_thu"), ("boqua", N2, "boqua"), ("boqua", I, "boqua"), ("boqua_os", N2, "boqua_os"), ("git", N2, "git"), ("git", I, "git"), ("git", G, "git"),
         ("git_con", N1 + "dung", "git_con"), ("doc_tep", N1 + "mien_kep", "doc_tep"), ("doc_tep", N1 + "mien_sai_neo", "doc_tep"), ("doc_tep", N1 + "mien_sai_tac_gia", "doc_tep")]
    if nen:
        T._chay_mot_luot = T.chay_suite          # cây B: tên cũ của cùng một thân
        exec(compile(LOI, "loi", "exec"), T.__dict__)
        T.chay_suite = lambda *a: T._chay_mot_luot(*a)
    trung_tinh = viet(SRC + "\n# trung tính\n")
    for ten, ca, kieu in K:
        for luot in ([(1,)] if nen else [(), (1,), (1, 2), (1, 2, 3)]):
            dem = {"luot": 0, "trung": []}
            go = T._gd_tiem(kieu if luot else None, luot, dem)
            try:
                hang, v = chay(T.CANONICAL if nen else trung_tinh, ca)
            finally:
                go()
            doi = "SONG" if not luot else "BO_QUA" if kieu == "boqua_os" else "GIET" if nen else "TIN_DUNG_GIA"
            trung = [1] if luot and kieu.startswith("boqua") else list(luot)
            # bằng chứng dương rằng chốt KẸP đã bác, không phải nhánh khác: lý do đúng theo tổ hợp lượt
            ly = "" if nen or not luot or kieu == "boqua_os" else "BỎ QUA" if kieu == "boqua" else "đỏ không lặp lại" if luot == (1,) else "bản gốc cũng đỏ"
            yield f"{ten} {ca[7:]} luot={list(luot)}", (hang, dem["trung"]) == (doi, trung) and ly in v, hang, v, dem["trung"]


BIEN = [("A02", '"spec_ref" not in ls', 'not ls.get("spec_ref")', N2), ("A05", "return None\n", f"return '{KDD}'\n", N1 + "khong_khoa"),
        ("H03", "re.fullmatch", "re.match", N2), ("H04", "0-9a-f", "0-9A-Fa-f", N2), ("H05", "{64}", "{63,65}", N2),
        ("B02", "rc != 0 or loai", "loai", I), ("B04", '!= b"commit"', 'not in (b"commit", b"tag")', N2), ("B05", '!= b"commit"', 'not in (b"commit", b"tree")', N2),
        ("B07", '"--literal-pathspecs", ', "", N2), ("B08", '"-z", ', "", N2), ("B09", '"-z", m[2]', '"-z", "HEAD"', N2), ("B11", "and len(muc) == 1", "", I),
        ("B20", 'if rc != 0:\n        return f"{kdd}: git cat-file blob', 'if rc < 0:\n        return f"{kdd}: git cat-file blob', I),
        ("D03", "        if (ly_do", "        elif (ly_do", N1 + "kep"), ("D04", "D4 spec_ref:", "D3 spec_ref:", N1 + "1554"),
        ("D06", "is not None:  # #1985", f'is not None and not ly_do.startswith("{KDD}"):  # #1985', N1 + "kdd"),
        ("D07", "is not None:  # #1985", 'is not None and "spec_sha256_required" not in ls:  # #1985', N1 + "req_null"),
        ("D08", "if (ly_do", "if not thieu and (ly_do", N1 + "kep"), ("D10", '{ly_do}")', '{ly_do}\\nD4 thêm")', N1 + "mien_kep"),
        ("D11", "is not None:  # #1985", 'is not None and ls.get("spec_ref") is not None:  # #1985', N1 + "null"),
        ("D13", "if (ly_do", 'if bb["landed"] and (ly_do', N1 + "d2_sai"),
        ("X08", "    if not sai:\n        m, hh", "    _kiem_spec_ref(root, ls)\n    if not sai:\n        m, hh", G),
        # F01 của lượt review 1: thông điệp đỏ mang đường dẫn tạm, OID rút gọn, OID chữ hoa
        ("M-PATH", 'rc, b = _git_do(root, "cat-file", "blob", blob[1].decode())', "rc, b = 0, (root / duong).read_bytes()", N2),
        ("M-SHORT-OID", "commit {m[2][:12]} không có", "commit {m[2][:7]} không có", I),
        ("M-UPPER-OID", '@([0-9a-f]{40})"', '@([0-9A-Fa-f]{40})"', N2)]


def bien(k, n):
    for ten, a, b, ca in BIEN[k::n]:
        i = SRC.index("_RE_SPEC_REF = " if ten == "M-UPPER-OID" else "def _kiem_spec_ref")
        assert a in SRC[i:], (ten, a)
        hang, v = chay(viet(SRC[:i] + SRC[i:].replace(a, b, 1)), ca)
        yield f"{ten} {ca[7:]}", hang == "GIET", hang, v, ""


CANH = ('("git_keo_dai", tt, I, "git", (1, 2, 3), gia),', '("doc_tep_keo_dai", tt, K, "doc_tep", (1, 2, 3), gia),')


def ban_test(bo_goc, xoa_canh):
    """Nạp một bản đột biến của BỘ TEST như main() làm: trung tính, hay gỡ vế G; `xoa_canh`: xoá luôn hai hàng canh của vế G."""
    d = Path(tempfile.mkdtemp(prefix="g-", dir=GOC))
    for p in T.HERE.glob("*.py"):
        shutil.copyfile(p, d / p.name)
    s = (d / "packet_loop_test.py").read_text(encoding="utf-8") + "\n# trung tính\n"
    for x in CANH if xoa_canh else ():
        assert s.count(x) == 1, x
        s = s.replace(x, "")
    if bo_goc:
        tim, thay, _ = T.MUTANTS["gd2065_t_bo_goc"]
        s = s.replace(tim, thay, 1)
    (d / "packet_loop_test.py").write_text(s, encoding="utf-8", newline="\n")
    m = importlib.util.module_from_spec(sp := importlib.util.spec_from_file_location("nt2065_" + d.name.replace("-", "_"), d / "packet_loop_test.py"))
    sp.loader.exec_module(m)
    m.HERE, m.ROOT = T.HERE, T.ROOT
    return m, d / "packet_loop.py"


def su_co(kieu, X, luot):
    """Sự cố của giàn ở lượt thứ `luot` của CA CANH (1 = M, 2 = G trên bộ gốc, 3 = M). Tiêm ở thư viện chuẩn nên trúng cả hai bộ."""
    st, nap = {"l": 0, "trung": set()}, X._gd_nap_goc
    sao, tam, chay_, mo = shutil.copyfile, tempfile.mkdtemp, subprocess.run, subprocess.Popen.__init__

    def den():
        ok = st["l"] in luot
        ok and st["trung"].add(st["l"])
        return ok

    def dem(m):   # một lượt của ca canh = một lời gọi `_gd_kep_mgm` của module ấy
        i = next(i for i, (t, _) in enumerate(m.CASES) if t == "gd2065_kep_mgm")
        f = m.CASES[i][1]

        def ca(c):
            st["l"] += 1
            return f(c)
        m.CASES[i] = ("gd2065_kep_mgm", ca)
        if kieu == "boqua_os":
            g = m._g

            def _g(*a):
                if den():
                    raise m.BoQua("gd") from OSError(24, "gd")
                return g(*a)
            m._g = _g
        return m
    X._gd_nap_goc = lambda: dem(nap())
    dem(X)

    def nem(ex, f):
        def g(*a, **k):
            if (trung := g.khi(*a, **k)) and den():
                raise ex
            return f(*a, **k)
        g.khi = lambda *a, **k: False
        return g
    if kieu == "sao_enospc":
        shutil.copyfile = nem(OSError(28, "gd"), sao)
        shutil.copyfile.khi = lambda a, b, **k: Path(b).parent.name.startswith("k-")
    if kieu == "mkdtemp_enospc":
        tempfile.mkdtemp = nem(OSError(28, "gd"), tam)
        tempfile.mkdtemp.khi = lambda *a, **k: k.get("prefix") == "sr-"
    if kieu == "git_unicode":
        subprocess.run = nem(UnicodeDecodeError("utf-8", b"\xff", 0, 1, "gd"), chay_)
        subprocess.run.khi = lambda argv, *a, **k: "commit" in argv
    if kieu == "bo_thu_emfile":
        subprocess.Popen.__init__ = nem(OSError(24, "gd"), mo)
        subprocess.Popen.__init__.khi = lambda *a, **k: any("kiem_dong_wp_gate" in f.f_code.co_filename for f in _khung())

    def go():
        shutil.copyfile, tempfile.mkdtemp, subprocess.run, subprocess.Popen.__init__ = sao, tam, chay_, mo
    return go, st


def _khung():
    f = sys._getframe(1)
    while f:
        yield f
        f = f.f_back


SC = ("sao_enospc", "mkdtemp_enospc", "git_unicode", "bo_thu_emfile", "boqua_os")
# (tên, gỡ vế G?, xoá hàng canh?, sự cố, các lượt dính, đòi)
GIAN = [(f"{x} keo_dai", False, False, x, (1, 2, 3), "KHONG") for x in SC] + [(f"{x} mot_lan", False, False, x, (1,), "KHONG") for x in SC] + [
    ("sao_enospc keo_dai, bo_goc, xoá canh", True, True, "sao_enospc", (1, 2, 3), "KHONG"), ("sạch, bo_goc", True, False, None, (), "GIET"),
    ("sạch, bo_goc, xoá canh", True, True, None, (), "SONG"), ("sạch, trung tính", False, False, None, (), "SONG")]


def gian(k, n):
    for ten, bo_goc, xoa, kieu, luot, doi in GIAN[k::n]:
        X, script = ban_test(bo_goc, xoa)
        go, st = su_co(kieu, X, luot)
        try:
            v = X.chay_suite(script, Path(tempfile.mkdtemp(prefix="t-", dir=GOC)), {"gd2065_kep_mgm"})["gd2065_kep_mgm"]
        finally:
            go()
        hang, trung = X._phan_loai_giet(v), sorted(st["trung"])
        # sự cố một lần phải đã xảy ra ở lượt 1; kéo dài thì ít nhất ở lượt 1 (lượt sau có thể không tới vì đã bị bác)
        dung = (hang in ("TIN_DUNG_GIA", "BO_QUA") if doi == "KHONG" else hang == doi) and (trung[:1] == [1] if kieu else trung == [])
        yield ten, dung, hang, str(v).replace("CliSapDo", "Cli-SapDo") if dung else str(v), trung


def dot_bien(k, n):
    import packet_loop_test_manh as M
    moi = [x for x in T.MUTANTS if x.startswith("gd2065_")]
    assert len(moi) == 10, moi
    chon = moi[k::n]
    # một đột biến sản phẩm có trong mọi mảnh: bộ bọc mảnh chỉ đếm được lượt của module gốc
    chon += [x for x in ("gd2065_sp_i",) if x not in chon]
    dich = sorted({t for x in chon for t in T.MUTANTS[x][2]} | {"gd2065_kep_mgm"})
    print("nền:", dich)
    ghi = io.StringIO()
    with contextlib.redirect_stdout(ghi):
        rc, _, _, _ = M.chay(T, dich, lambda ds: set(chon))
    ra = ghi.getvalue()
    print(ra)
    # `main()` không coi BỎ QUA là lỗi, nên rc 0 chưa đủ: đòi nền xanh trọn và dòng `ok` của TỪNG đột biến
    nen = f"nền: {len(dich)}/{len(dich)} đạt · BỎ QUA: 0" in ra
    thieu = [x for x in chon if f"\n  ok  {x} → giết " not in ra]
    print(f"TONG: rc={rc} · nền xanh trọn: {nen} · {len(chon) - len(thieu)}/{len(chon)} đột biến ok · thiếu {thieu}")
    return int(bool(rc or not nen or thieu))


LOI = ""


def manh(a, tong):
    """k n hợp lệ: 0 <= k < n <= tong, nên mọi mảnh khác rỗng."""
    if len(a) != 2 or not all(x.isdecimal() for x in a) or not 0 <= int(a[0]) < int(a[1]) <= tong:
        print(f"đối số mảnh sai: {a!r}; cần k n với 0 <= k < n <= {tong}", file=sys.stderr)
        sys.exit(2)
    return int(a[0]), int(a[1])


if __name__ == "__main__":
    lenh, a = (sys.argv[1:] or [""])[0], sys.argv[2:]
    if lenh == "duong" and a in ([], ["--nen"]):
        nen = bool(a)
        if nen:
            LOI = (Path(__file__).with_name("tiem_nen.py")).read_text(encoding="utf-8")
        KH = range(11 if nen else 44)
        ket = list(cham(duong(nen)))
    elif lenh == "bien":
        k, n = manh(a, len(BIEN))
        KH = BIEN[k::n]
        ket = list(cham(bien(k, n)))
    elif lenh == "gian":
        k, n = manh(a, len(GIAN))
        KH = GIAN[k::n]
        ket = list(cham(gian(k, n)))
    elif lenh == "dot_bien":
        sys.exit(dot_bien(*manh(a, 10)))
    else:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if len(ket) == len(KH) and set(ket) == {"ok"} else 1)
