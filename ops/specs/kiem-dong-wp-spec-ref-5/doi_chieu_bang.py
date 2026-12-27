"""Đối chiếu bảng của đặc tả kiem-dong-wp-spec-ref-5 với nguồn (mục sổ xet_lai_cach_lam dac_ta-1, dac_ta-2; #1985).

Nguồn đọc bằng `git show` trong kho đang đứng (cần các commit 1c43b0b và 39d2de0):
  H3      = 1c43b0b0223992cee2753667ef19204732d37815:.claude/dev/packet_loop_test.py
  verdict = 39d2de0787deb2b6abe687671c589acd6750f1fc:ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md
dùng:  python3 doi_chieu_bang.py <đặc tả.md>             so; rc 0 khi khớp hết
       python3 doi_chieu_bang.py --tu-kiem <đặc tả.md>   bản gốc phải KHỚP, mọi bản làm méo phải LỆCH; rc 0 khi đúng cả
       python3 doi_chieu_bang.py --dung-db               in bảng DB dựng từ verdict
Luật r3: kiểm TỪNG dòng bảng trước khi chuẩn hoá. Mọi dòng mở đầu (sau khoảng trắng) bằng `|` trong khối bảng phải phân tích
được; tên hàng và ID không trùng; dấu "(mới)" thực tế bằng tập khai; DB so CẢ DÒNG với bảng dựng từ verdict.
"""
import ast, re, subprocess, sys

H3 = "1c43b0b0223992cee2753667ef19204732d37815:.claude/dev/packet_loop_test.py"
VD = "39d2de0787deb2b6abe687671c589acd6750f1fc:ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md"
MOI_N2 = {"nhan_rong", "b1_ff10", "b3_oid_ff10", "b3_ns_hoa"}
MOI_I = {"loai_1_dung", "ls_1_dung", "blob_1_khop"}
MOI_N1 = {"path_vang", "kep_lease_id", "kep_packet_id", "kep_generation", "chi_lease_id", "chi_packet_id", "chi_generation"}
CA_GIET_MOI = {"Y01": "N2 `b1_ff10`", "Y02": "N2 `b3_oid_ff10`", "Y03": "N2 `b3_ns_hoa`", "Y05": "I `loai_1_dung`",
               "Y06": "I `ls_1_dung`", "Y08": "N2 `nhan_rong`", "Y09": "CLI `path_vang`", "Y10": "CLI `kep_lease_id`",
               "Y11": "CLI `kep_packet_id`", "Y12": "CLI `kep_generation`"}
TAP_MA = re.compile(r"(?:0|1|2|3|3g|3:-?\d+|4|5t:-?\d+|5l:-?\d+|5b:-?\d+|5h)\Z")
_cache = {}


def show(x):
    if x not in _cache:
        _cache[x] = subprocess.run(["git", "show", x], capture_output=True, check=True).stdout.decode("utf-8")
    return _cache[x]


def h3_bang():
    s = show(H3)
    a = s.index("_SR_BANG = ["); b = s.index("\n]\n", a)
    n2 = {}
    for n, c in re.findall(r'\("([a-z0-9_]+)", \{.*?\}, (None|"[^"]*")\)', s[a:b]):
        assert n not in n2, n
        n2[n] = None if c == "None" else c.strip('"')
    k = "for ten, dau, sua, buoc in ("; a = s.index(k, s.index("def _sr_tiem")) + len(k) - 1; b = s.index("):\n", a)
    tiem = {e.elts[0].value: e.elts[3].value for e in ast.parse(s[a:b + 1], mode="eval").body.elts}
    n1 = re.findall(r'\("sr1985_n1_([a-z0-9_]+)"', s)
    assert len(n1) == len(set(n1))
    return n2, tiem, set(n1)


def vd_db():
    out = []
    for line in show(VD).splitlines():
        m = re.match(r"\| ([A-Z]\d\d) · (\d+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$", line)
        if m:
            out.append(m.groups())
    return out


def dung_db():
    rows = ["| ID | dòng H3 | nguyên bản (verdict) | biến thể (verdict) | ca phân biệt ở lượt 3 (verdict) | ca giết · hàng tái hiện |",
            "|---|---:|---|---|---|---|"]
    for i, d, o, v, c, *_ in vd_db():
        if i in CA_GIET_MOI:
            g = CA_GIET_MOI[i] + " (hàng mới)"
        elif i in ("Y15", "Y16", "Y17"):
            g = "đối chứng chấm: G phải ra `TIN_DUNG_GIA`"
        elif i.startswith("C"):
            g = "trung tính, không chấm"
        else:
            p = c.split(" · ")
            g = {"N2": "N2", "I": "I", "Gọi": "G"}.get(p[0], "CLI") + " `" + (p[1] if p[0] in ("N2", "I", "Gọi") else p[0]) + "`"
        rows.append(f"| {i} | {d} | {o} | {v} | {c} | {g} |")
    return "\n".join(rows)


def khoi(t, tieu_de):
    """Các dòng bảng (mở đầu bằng `|` sau khoảng trắng) trong mục `tieu_de` tới mục `###`/`##` kế tiếp."""
    if t.count(tieu_de) != 1:
        raise ValueError(f"tiêu đề {tieu_de!r} xuất hiện {t.count(tieu_de)} lần")
    a = t.index(tieu_de) + len(tieu_de)
    m = re.search(r"^#{2,3} ", t[a:], re.M)
    return [ln for ln in t[a:a + m.start() if m else len(t)].splitlines() if ln.lstrip().startswith("|")]


def bang_ten(dong, ten_bang, re_hang, nhom_ten, nhom_ma, lech):
    """Trả (tên → mã, tập tên đánh dấu mới). Mọi dòng sau tiêu đề và vạch phải khớp `re_hang`; tên không trùng."""
    if len(dong) < 2 or not re.fullmatch(r"\|(?:-+:?\|)+", dong[1].replace("---:", "---").replace(":", "")):
        lech.append(f"{ten_bang}: thiếu dòng tiêu đề/vạch"); return {}, set()
    ma, moi = {}, set()
    for ln in dong[2:]:
        m = re_hang.fullmatch(ln)
        if not m:
            lech.append(f"{ten_bang}: dòng không phân tích được {ln[:60]!r}"); continue
        ten_o = m[nhom_ten]
        tens = re.findall(r"`([a-z0-9_]+)`", ten_o)
        if not tens or re.sub(r"`[a-z0-9_]+`|\s·\s| \(mới\)$", "", ten_o):
            lech.append(f"{ten_bang}: ô tên lạ {ten_o!r}"); continue
        for n in tens:
            if n in ma:
                lech.append(f"{ten_bang}: tên trùng {n}")
            ma[n] = m[nhom_ma] if nhom_ma else 1
            if ten_o.endswith(" (mới)"):
                moi.add(n)
    return ma, moi


def so_bang(ten_bang, h3, sp, moi_thuc, moi_khai, lech):
    n0 = len(lech)
    for k, v in h3.items():
        if k not in sp: lech.append(f"{ten_bang}: thiếu {k}")
        elif sp[k] != v: lech.append(f"{ten_bang}: {k} đặc tả {sp[k]!r} ≠ H3 {v!r}")
    them = set(sp) - set(h3)
    if them != moi_khai: lech.append(f"{ten_bang}: tên thêm {sorted(them)} ≠ khai {sorted(moi_khai)}")
    if moi_thuc != moi_khai: lech.append(f"{ten_bang}: dấu (mới) thực tế {sorted(moi_thuc)} ≠ khai {sorted(moi_khai)}")
    if set(h3) & moi_thuc: lech.append(f"{ten_bang}: hàng H3 mang dấu (mới) {sorted(set(h3) & moi_thuc)}")
    return f"{ten_bang}: H3 {len(h3)} · đặc tả {len(sp)} · mới {len(moi_thuc)} · lệch {len(lech) - n0}"


def doi_chieu(t):
    lech, dong_in = [], []
    h_n2, h_i, h_n1 = h3_bang()
    try:
        ma_n2 = lambda s: None if s == "nhận" else s  # noqa: E731
        sp, moi = bang_ten(khoi(t, "### N2"), "N2", re.compile(r"\| (.+?) \| (.+) \| `?([^|`]+?)`? \|"), 1, 3, lech)
        sp = {k: ma_n2(v) for k, v in sp.items()}
        bad = [k for k, v in sp.items() if v is not None and not TAP_MA.match(v)]
        if bad: lech.append(f"N2: mã bước lạ {bad}")
        dong_in.append(so_bang("N2", h_n2, sp, moi, MOI_N2, lech))
        sp, moi = bang_ten(khoi(t, "### I "), "I", re.compile(r"\| (.+?) \| (.+) \| (.+) \| `?([^|`]+?)`? \|"), 1, 4, lech)
        sp = {k: ma_n2(v) for k, v in sp.items()}
        dong_in.append(so_bang("I", h_i, sp, moi, MOI_I, lech))
        sp, moi = bang_ten(khoi(t, "### N1"), "N1", re.compile(r"\| (.+?) \| (.+) \| (\d+) \| (.+) \|"), 1, None, lech)
        dong_in.append(so_bang("N1", {k: 1 for k in h_n1}, sp, moi, MOI_N1, lech))
        db_sp, db_vd = khoi(t, "### DB"), dung_db().splitlines()
        n0 = len(lech)
        if db_sp != db_vd:
            for k, (a, b) in enumerate(zip(db_sp, db_vd)):
                if a != b:
                    lech.append(f"DB: dòng {k} lệch {a[:50]!r}"); break
            if len(db_sp) != len(db_vd): lech.append(f"DB: số dòng bảng {len(db_sp)} ≠ {len(db_vd)}")
        ids = [ln.split("|")[1].strip() for ln in db_sp[2:]]
        dong_in.append(f"DB: verdict {len(db_vd) - 2} · đặc tả {len(db_sp) - 2} · ID riêng {len(set(ids))} · lệch {len(lech) - n0}")
    except ValueError as ex:
        lech.append(str(ex))
    return lech, dong_in


def lam_meo():
    """(tên, hàm đổi văn bản). Mỗi hàm đòi chuỗi gốc khớp đúng một chỗ, kẻo phép làm méo không làm gì mà vẫn tính."""
    def thay(cu, moi):
        def f(t):
            if t.count(cu) != 1: raise RuntimeError(f"mốc làm méo khớp {t.count(cu)} chỗ: {cu[:40]!r}")
            return t.replace(cu, moi)
        return f
    def chen_truoc(moc, them):
        def f(t):
            if t.count(moc) != 1: raise RuntimeError(f"mốc chèn khớp {t.count(moc)} chỗ: {moc[:40]!r}")
            return t.replace(moc, them + moc)
        return f
    a01 = next(ln for ln in dung_db().splitlines() if ln.startswith("| A01 |"))
    return [
        ("đổi mã b3_lock thành 3", thay("`b3_x01` | nhánh `refs/heads/test.lock` · `refs/heads/a..b` · `refs/heads/a\\x01b` | `3g` |",
                                       "`b3_x01` | nhánh `refs/heads/test.lock` · `refs/heads/a..b` · `refs/heads/a\\x01b` | `3` |")),
        ("đổi dòng H3 của B32", thay("| B32 | 4384 |", "| B32 | 4387 |")),
        ("xoá hàng path_vang", lambda t: "\n".join(ln for ln in t.split("\n") if not ln.startswith("| `path_vang` (mới)"))),
        ("đổi mã ls_hai", thay("(0, stdout thật lặp hai lần) | `5l:0` |", "(0, stdout thật lặp hai lần) | `5l:1` |")),
        ("bỏ (mới) của nhan_rong", thay("| `nhan_rong` (mới) |", "| `nhan_rong` |")),
        ("bỏ (mới) của loai_1_dung", thay("| `loai_1_dung` (mới) |", "| `loai_1_dung` |")),
        ("bỏ (mới) của path_vang", thay("| `path_vang` (mới) |", "| `path_vang` |")),
        ("chèn nhan sai bước trước bản đúng", chen_truoc("| `nhan` | — | nhận |", "| `nhan` | — | `3` |\n")),
        ("chèn ls_hai sai bước trước bản đúng", chen_truoc("| `ls_hai` |", "| `ls_hai` | `--literal-pathspecs ls-tree` | (0, x) | `5l:1` |\n")),
        ("chèn A01 trùng có khoảng trắng đầu", chen_truoc(a01, " " + a01 + "\n")),
        ("chèn A01 trùng đúng định dạng", chen_truoc(a01, a01 + "\n")),
        ("đổi ô ca giết của A02", thay("| N2 · b3_null | N2 `b3_null` |\n| A03 |", "| N2 · b3_null | N2 `b3_so` |\n| A03 |")),
        ("chèn dòng rác vào N2", chen_truoc("| `nhan` | — | nhận |", "| rác |\n")),
        ("thêm (mới) cho hàng H3 nhan", thay("| `nhan` | — | nhận |", "| `nhan` (mới) | — | nhận |")),
    ]


def main(argv):
    if argv == ["--dung-db"]:
        print(dung_db()); return 0
    if len(argv) == 2 and argv[0] == "--tu-kiem":
        t = open(argv[1], encoding="utf-8").read()
        ok = not doi_chieu(t)[0]
        print(f"gốc: {'KHỚP' if ok else 'LỆCH (sai: gốc phải khớp)'}")
        for ten, f in lam_meo():
            t2 = f(t)
            if t2 == t:
                print(f"{ten}: KHÔNG ĐỔI GÌ (sai)"); ok = False; continue
            lech = doi_chieu(t2)[0]
            print(f"{ten}: {'LỆCH' if lech else 'KHỚP (sai: xanh giả)'}" + (f" — {lech[0]}" if lech else ""))
            ok &= bool(lech)
        print("TỰ KIỂM:", "ĐẠT" if ok else "HỎNG")
        return 0 if ok else 1
    lech, dong_in = doi_chieu(open(argv[0], encoding="utf-8").read())
    print("\n".join(dong_in))
    for x in lech:
        print("  LỆCH:", x)
    print("TỔNG:", "KHỚP" if not lech else "LỆCH")
    return 0 if not lech else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
