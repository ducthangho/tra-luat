"""#2195: phép đo nghiệm thu, một tệp. Chạy với PYTHONPATH = <cây>/.claude/dev. rc 0 CHỈ khi mọi dòng `ok` và đủ số dòng.
  nghiem_thu.py duong [--nen]      bốn đường của #2065. `--nen`: trên cây B, đòi GIET (lỗi còn hở), riêng BoQua đã được #2181 chặn; không cờ: trên cây H, đòi TIN_DUNG_GIA
  nghiem_thu.py bien k n           biến thể hành vi của sản phẩm (mảnh k/n), đòi GIET
  nghiem_thu.py dot_bien k n       đột biến gd2065_ của MUTANTS qua main() gốc (mảnh k/n), nền là chính các ca đích
  nghiem_thu.py ca                 40 ca của năm nhóm sr1985_, gd2065_, moc_, trung2188_, cham2181_ đều xanh trên cây H
Lệnh hay đối số lạ, mảnh rỗng, k ngoài 0..n-1 ⇒ rc 2.
`ok` đòi đúng hạng, đúng tập lượt mà sự cố đã xảy ra, và đúng câu đầu của lý do bác. Lệch bất kỳ vế nào, kể cả vì giàn hỏng, là `LECH`."""
import contextlib, io, sys, tempfile
from pathlib import Path
import packet_loop_test as T
try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass
GOC, SRC = Path(tempfile.mkdtemp(prefix="nt2195-")), T.CANONICAL.read_text(encoding="utf-8")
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
        nhan = "ok" if dung else "LECH"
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
            doi = "SONG" if not luot else "BO_QUA" if kieu == "boqua_os" else "GIET" if nen and kieu != "boqua" else "TIN_DUNG_GIA"
            trung = [1] if luot and kieu.startswith("boqua") else list(luot)
            # bằng chứng dương rằng chốt KẸP đã bác, và G hay M thứ hai ra đúng thứ phải ra
            ly = "BỎ QUA không có OSError" if luot and kieu == "boqua" else "" if nen or not luot or kieu == "boqua_os" else "đỏ không lặp lại: None; lượt đầu: ChotSr1985: " if luot == (1,) else f"bản gốc cũng đỏ: ChotSr1985: ('{ca}', "
            yield f"{ten} {ca[7:]} luot={list(luot)}", (hang, dem["trung"]) == (doi, trung) and v.startswith(ly), hang, v, dem["trung"]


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


def ca():
    """A5: mọi ca của năm nhóm phải có trong kết quả và phải xanh."""
    ds = {t for t, _ in T.CASES if t.startswith(("sr1985_", "gd2065_", "moc_", "trung2188_", "cham2181_"))}
    ket = T.chay_suite(T.CANONICAL, Path(tempfile.mkdtemp(prefix="a-", dir=GOC)), ds)
    do = {t: str(v)[:400] for t, v in ket.items() if v is not None}
    print(f"TONG: {len(ket) - len(do)}/40 ca xanh · đỏ {do}")
    return int(len(ds) != 40 or set(ket) != ds or bool(do))


def dot_bien(k, n):
    import packet_loop_test_manh as M
    moi = [x for x in T.MUTANTS if x.startswith("gd2065_")]
    assert len(moi) == 17, moi
    chon = moi[k::n]
    # một đột biến sản phẩm có trong mọi mảnh: bộ bọc mảnh chỉ đếm được lượt của module gốc
    chon += [x for x in ("gd2065_sp_i",) if x not in chon]
    dich = sorted({t for x in chon for t in T.MUTANTS[x][2]} | {"gd2065_kep_mgm", "gd2065_kep_canh"})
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
    elif lenh == "ca" and not a:
        sys.exit(ca())
    elif lenh == "dot_bien":
        sys.exit(dot_bien(*manh(a, 17)))
    else:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if len(ket) == len(KH) and set(ket) == {"ok"} else 1)
