"""Đối chiếu bảng của đặc tả kiem-dong-wp-spec-ref-6 với nguồn (#1985; kế nhiệm của -5, vá F09 lượt 3 của -5).

Nguồn đọc bằng `git show` trong kho đang đứng (cần các commit 1c43b0b và 39d2de0):
  H3      = 1c43b0b0223992cee2753667ef19204732d37815:.claude/dev/packet_loop_test.py
  verdict = 39d2de0787deb2b6abe687671c589acd6750f1fc:ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md
dùng:  python3 doi_chieu_bang.py <đặc tả.md>             so; rc 0 khi khớp hết
       python3 doi_chieu_bang.py --tu-kiem <đặc tả.md>   bản gốc phải KHỚP, mọi bản làm méo phải LỆCH; rc 0 khi đúng cả
       python3 doi_chieu_bang.py --dung-db               in bảng DB dựng từ verdict
Luật: mỗi bảng N1, N2, I được tách THEO Ô (dấu `|` không có `\\` đứng trước). Khối bảng phải là đúng một dải dòng liền nhau,
mỗi dòng bắt đầu bằng `|` ở cột 0; dòng 0 là tiêu đề, phải bằng đúng danh sách ô khai ở TIEU_DE; dòng 1 là vạch, đúng số ô;
mọi dòng còn lại đúng số ô của tiêu đề, từng ô đúng dạng của cột. Mã bước của MỌI hàng (H3 hay mới) phải thuộc TAP_MA.
DB so cả dòng với bảng dựng từ verdict.
"""
import ast, re, subprocess, sys

H3 = "1c43b0b0223992cee2753667ef19204732d37815:.claude/dev/packet_loop_test.py"
VD = "39d2de0787deb2b6abe687671c589acd6750f1fc:ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md"
MOI = {"N2": {"nhan_rong", "b1_ff10", "b3_oid_ff10", "b3_ns_hoa"},
       "I": {"loai_1_dung", "ls_1_dung", "blob_1_khop"},
       "N1": {"path_vang", "kep_lease_id", "kep_packet_id", "kep_generation", "chi_lease_id", "chi_packet_id", "chi_generation"}}
TIEU_DE = {"N2": ["hàng", "đầu vào", "mã bước"],
           "I": ["hàng", "lệnh bị tiêm", "thay (rc, stdout)", "mã bước"],
           "N1": ["hậu tố", "đầu vào (so với lease đúng)", "rc", "dòng mong đợi"]}
MUC = {"N2": "### N2", "I": "### I ", "N1": "### N1"}
CA_GIET_MOI = {"Y01": "N2 `b1_ff10`", "Y02": "N2 `b3_oid_ff10`", "Y03": "N2 `b3_ns_hoa`", "Y05": "I `loai_1_dung`",
               "Y06": "I `ls_1_dung`", "Y08": "N2 `nhan_rong`", "Y09": "CLI `path_vang`", "Y10": "CLI `kep_lease_id`",
               "Y11": "CLI `kep_packet_id`", "Y12": "CLI `kep_generation`"}
TAP_MA = re.compile(r"(?:0|1|2|3|3g|3:-?\d+|4|5t:-?\d+|5l:-?\d+|5b:-?\d+|5h)\Z")
O_TEN = re.compile(r"`[a-z0-9_]+`(?: · `[a-z0-9_]+`)*(?: \(mới\))?\Z")
O_MA = re.compile(r"(?:`([^`|]+)`|(nhận))\Z")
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
    return {"N2": n2, "I": tiem, "N1": dict.fromkeys(n1, 1)}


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


def o(ln):
    """Tách một dòng bảng thành danh sách ô (đã strip) ở MỌI dấu `|`. Không mô phỏng luật thoát của Markdown: `khoi(..., True)` đã
    bác mọi dòng có dấu chéo ngược đứng ngay trước `|`, nên trong N1, N2, I mỗi `|` là một dấu phân cột và cách tách là duy nhất."""
    if not (ln.startswith("|") and ln.endswith("|")) or len(ln) < 2:
        return None
    return [x.strip() for x in ln[1:-1].split("|")]


def khoi(t, tieu_de, cam_thoat=False):
    """Các dòng của khối bảng trong mục `tieu_de` (tới tiêu đề `##`/`###` kế tiếp), xác định theo RANH GIỚI trước khi xét dạng:
    khối bắt đầu ở dòng đầu tiên của mục có `|` sau khoảng trắng và kết thúc ở dòng trống đầu tiên sau đó. ValueError (LỆCH) khi
    mục không có khối, một dòng trong khối không mở và đóng bằng `|` ở cột 0, hay một dòng của mục NGOÀI khối có dấu `|` chưa
    thoát (hàng bảng thiếu dấu mở đầu, hàng tách bằng dòng trống, bảng thứ hai). Ngoài khối, MỌI `|` (thoát hay không) là LỆCH.
    `cam_thoat`: trong khối, dấu chéo ngược đứng ngay trước `|` là LỆCH (loại chỗ nhập nhằng, không đếm chẵn lẻ)."""
    hit = [m.start() for m in re.finditer(r"(?m)^" + re.escape(tieu_de), t)]
    if len(hit) != 1:
        raise ValueError(f"tiêu đề {tieu_de!r} ở đầu dòng xuất hiện {len(hit)} lần")
    a = hit[0] + len(tieu_de)
    m = re.search(r"^#{2,3} ", t[a:], re.M)
    dong = t[a:a + m.start() if m else len(t)].split("\n")[1:]
    dau = next((k for k, ln in enumerate(dong) if ln.lstrip().startswith("|")), None)
    if dau is None:
        raise ValueError(f"{tieu_de}: không có bảng")
    cuoi = next((k for k in range(dau, len(dong)) if not dong[k].strip()), len(dong))
    for k in range(dau, cuoi):
        if not (dong[k].startswith("|") and dong[k].endswith("|")):
            raise ValueError(f"{tieu_de}: dòng trong khối bảng sai dạng {dong[k][:60]!r}")
        if cam_thoat and chr(92) + "|" in dong[k]:
            raise ValueError(f"{tieu_de}: dòng trong khối bảng có dấu chéo ngược trước | {dong[k][:60]!r}")
    for k, ln in enumerate(dong):
        if not dau <= k < cuoi and "|" in ln:
            raise ValueError(f"{tieu_de}: dòng ngoài khối bảng có dấu | {ln[:60]!r}")
    return dong[dau:cuoi]


def doc_bang(t, ten, lech):
    """Trả (tên → mã bước hay 1, tập tên mang dấu (mới)). Kiểm tiêu đề, vạch, số ô, dạng từng ô TRƯỚC khi chuẩn hoá."""
    dong = khoi(t, MUC[ten], True); td = TIEU_DE[ten]
    if len(dong) < 2 or o(dong[0]) != td:
        lech.append(f"{ten}: dòng tiêu đề {dong[0] if dong else None!r} ≠ {td}"); return {}, set()
    v = o(dong[1])
    if v is None or len(v) != len(td) or not all(re.fullmatch(r":?-+:?", x) for x in v):
        lech.append(f"{ten}: dòng vạch sai {dong[1]!r}"); return {}, set()
    ma, moi = {}, set()
    for ln in dong[2:]:
        c = o(ln)
        if c is None or len(c) != len(td):
            lech.append(f"{ten}: số ô {None if c is None else len(c)} ≠ {len(td)}: {ln[:60]!r}"); continue
        if not O_TEN.fullmatch(c[0]):
            lech.append(f"{ten}: ô tên lạ {c[0]!r}"); continue
        if ten == "N1":
            gt = 1
            if c[2] not in ("0", "12"):
                lech.append(f"N1: rc lạ {c[2]!r} ở {c[0]}")
        else:
            m = O_MA.fullmatch(c[-1])
            if not m or (m[1] is not None and not TAP_MA.match(m[1])):
                lech.append(f"{ten}: mã bước lạ {c[-1]!r} ở {c[0]}"); continue
            gt = None if m[2] else m[1]
        for n in re.findall(r"`([a-z0-9_]+)`", c[0]):
            if n in ma:
                lech.append(f"{ten}: tên trùng {n}")
            ma[n] = gt
            if c[0].endswith(" (mới)"):
                moi.add(n)
    return ma, moi


def doi_chieu(t):
    lech, dong_in = [], []
    h3 = h3_bang()
    try:
        for ten in ("N2", "I", "N1"):
            n0 = len(lech)
            sp, moi = doc_bang(t, ten, lech)
            for k, v in h3[ten].items():
                if k not in sp: lech.append(f"{ten}: thiếu {k}")
                elif sp[k] != v: lech.append(f"{ten}: {k} đặc tả {sp[k]!r} ≠ H3 {v!r}")
            if set(sp) - set(h3[ten]) != MOI[ten]: lech.append(f"{ten}: tên thêm {sorted(set(sp) - set(h3[ten]))} ≠ khai {sorted(MOI[ten])}")
            if moi != MOI[ten]: lech.append(f"{ten}: dấu (mới) thực tế {sorted(moi)} ≠ khai {sorted(MOI[ten])}")
            dong_in.append(f"{ten}: H3 {len(h3[ten])} · đặc tả {len(sp)} · mới {len(moi)} · lệch {len(lech) - n0}")
        db_sp, db_vd = khoi(t, "### DB"), dung_db().splitlines()
        n0 = len(lech)
        if db_sp != db_vd:
            k = next((k for k, (a, b) in enumerate(zip(db_sp, db_vd)) if a != b), min(len(db_sp), len(db_vd)))
            lech.append(f"DB: dòng {k} lệch {(db_sp[k] if k < len(db_sp) else None)!r:.60}; số dòng {len(db_sp)} so {len(db_vd)}")
        ids = [ln.split("|")[1].strip() for ln in db_sp[2:]]
        dong_in.append(f"DB: verdict {len(db_vd) - 2} · đặc tả {len(db_sp) - 2} · ID riêng {len(set(ids))} · lệch {len(lech) - n0}")
    except ValueError as ex:
        lech.append(str(ex))
    return lech, dong_in


def lam_meo():
    """(tên, hàm đổi văn bản). Mỗi mốc phải khớp ĐÚNG một chỗ (một dòng nguyên vẹn khi xoá dòng), kẻo phép làm méo rỗng."""
    def thay(cu, moi):
        def f(t):
            if t.count(cu) != 1: raise RuntimeError(f"mốc làm méo khớp {t.count(cu)} chỗ: {cu[:40]!r}")
            return t.replace(cu, moi)
        return f
    def xoa_dong(dau):
        def f(t):
            ds = t.split("\n"); k = [i for i, ln in enumerate(ds) if ln.startswith(dau)]
            if len(k) != 1: raise RuntimeError(f"mốc xoá dòng khớp {len(k)} dòng: {dau!r}")
            return "\n".join(ds[:k[0]] + ds[k[0] + 1:])
        return f
    def chen_truoc(moc, them):
        def f(t):
            if t.count(moc) != 1: raise RuntimeError(f"mốc chèn khớp {t.count(moc)} chỗ: {moc[:40]!r}")
            return t.replace(moc, them + moc)
        return f
    def chen_sau_bang(tieu_de, tao):
        """Chèn `tao(hàng cuối)` ngay sau hàng cuối của bảng trong mục `tieu_de` (khối tính như `khoi`)."""
        def f(t):
            hit = [m.start() for m in re.finditer(r"(?m)^" + re.escape(tieu_de), t)]
            if len(hit) != 1: raise RuntimeError(f"mốc mục khớp {len(hit)} chỗ: {tieu_de!r}")
            ds = t.split("\n"); k = t[:hit[0]].count("\n")
            dau = next(i for i in range(k + 1, len(ds)) if ds[i].lstrip().startswith("|"))
            cuoi = next(i for i in range(dau, len(ds)) if not ds[i].strip())
            return "\n".join(ds[:cuoi] + [tao(ds[cuoi - 1])] + ds[cuoi:])
        return f
    B = chr(92)
    a01 = next(ln for ln in dung_db().splitlines() if ln.startswith("| A01 |"))
    a02 = next(ln for ln in dung_db().splitlines() if ln.startswith("| A02 |"))
    return [
        # bốn bản của -5 r2
        ("đổi mã b3_lock thành 3", thay("`refs/heads/a\\x01b` | `3g` |", "`refs/heads/a\\x01b` | `3` |")),
        ("đổi dòng H3 của B32", thay("| B32 | 4384 |", "| B32 | 4387 |")),
        ("xoá hàng path_vang", xoa_dong("| `path_vang` (mới) |")),
        ("đổi mã ls_hai", thay("(0, stdout thật lặp hai lần) | `5l:0` |", "(0, stdout thật lặp hai lần) | `5l:1` |")),
        # bảy bản xanh giả của review lượt 2 của -5
        ("bỏ (mới) của nhan_rong", thay("| `nhan_rong` (mới) |", "| `nhan_rong` |")),
        ("bỏ (mới) của loai_1_dung", thay("| `loai_1_dung` (mới) |", "| `loai_1_dung` |")),
        ("bỏ (mới) của path_vang", thay("| `path_vang` (mới) |", "| `path_vang` |")),
        ("chèn nhan sai bước trước bản đúng", chen_truoc("| `nhan` | — | nhận |", "| `nhan` | — | `3` |\n")),
        ("chèn ls_hai sai bước trước bản đúng", chen_truoc("| `ls_hai` |", "| `ls_hai` | `--literal-pathspecs ls-tree` | (0, x) | `5l:1` |\n")),
        ("chèn A01 trùng có khoảng trắng đầu", chen_truoc(a01, " " + a01 + "\n")),
        ("chèn A01 trùng đúng định dạng", chen_truoc(a01, a01 + "\n")),
        # ba bản thêm của -5 r3
        ("đổi ô ca giết của A02", thay("| N2 · b3_null | N2 `b3_null` |\n| A03 |", "| N2 · b3_null | N2 `b3_so` |\n| A03 |")),
        ("chèn dòng rác vào N2", chen_truoc("| `nhan` | — | nhận |", "| rác |\n")),
        ("thêm (mới) cho hàng H3 nhan", thay("| `nhan` | — | nhận |", "| `nhan` (mới) | — | nhận |")),
        # mười một bản của review lượt 3 của -5 (F09)
        ("mã BAD ở loai_1_dung", thay("(1, `commit\\n`) | `5t:1` |", "(1, `commit\\n`) | `BAD` |")),
        ("mã BAD ở ls_1_dung", thay("(1, stdout thật) | `5l:1` |", "(1, stdout thật) | `BAD` |")),
        ("mã BAD ở blob_1_khop", thay("(1, byte đúng) | `5b:1` |", "(1, byte đúng) | `BAD` |")),
        ("thêm ô 3 trước nhận của nhan", thay("| `nhan` | — | nhận |", "| `nhan` | — | `3` | nhận |")),
        ("thêm ô 3 trước nhận của loai_khong_xd", thay("(0, `commit`) | nhận |", "(0, `commit`) | `3` | nhận |")),
        ("thêm ô rc 12 trước rc 0 ở khong_khoa", thay("bỏ cả ba khoá `spec_*` | 0 |", "bỏ cả ba khoá `spec_*` | 12 | 0 |")),
        ("thay tiêu đề N2 bằng hàng nhan bước 3", thay("| hàng | đầu vào | mã bước |", "| `nhan` | — | `3` |")),
        ("thay tiêu đề I bằng dòng rác", thay("| hàng | lệnh bị tiêm | thay (rc, stdout) | mã bước |", "| rác | rác | rác | rác |")),
        ("mã lạ ở loai_128", thay("(128, `commit\\n`) | `5t:128` |", "(128, `commit\\n`) | `5x:128` |")),
        ("mã BAD ở nhan", thay("| `nhan` | — | nhận |", "| `nhan` | — | `BAD` |")),
        ("đổi ID A02 thành A01", thay(a02, a02.replace("| A02 |", "| A01 |", 1))),
        # sáu bản của review lượt 1 của -6 (F01): hàng thiếu dấu | mở đầu liền sau hàng cuối, cả bốn bảng; cột thừa; hàng tách
        ("N1: hàng trùng không dấu mở đầu cuối bảng", chen_sau_bang("### N1", lambda h: h[1:])),
        ("N2: hàng trùng không dấu mở đầu cuối bảng", chen_sau_bang("### N2", lambda h: h[1:])),
        ("I: hàng trùng không dấu mở đầu cuối bảng", chen_sau_bang("### I ", lambda h: h[1:])),
        ("DB: hàng trùng không dấu mở đầu cuối bảng", chen_sau_bang("### DB", lambda h: h[1:])),
        ("N2: hàng không dấu mở đầu có cột thừa", chen_sau_bang("### N2", lambda h: "`nhan` | — | `3` | nhận |")),
        ("N2: hàng tách khỏi bảng bằng dòng trống", chen_sau_bang("### N2", lambda h: "\n| `nhan` | — | `3` |")),
        # bảy bản của review lượt 2 của -6 (F02): dấu chéo ngược (số chẵn, số lẻ) trước | ở N1, N2, I; | đã thoát ngoài khối
        ("N2: hai dấu chéo ngược trước |, thêm ô mã bước", thay("| `nhan` | — | nhận |", "| `nhan` | — " + B * 2 + "| `3` | nhận |")),
        ("N2: một dấu chéo ngược trước | trong ô đầu vào", thay("| `nhan` | — | nhận |", "| `nhan` | a" + B + "|b | nhận |")),
        ("I: hai dấu chéo ngược trước |, thêm ô mã bước", thay("(0, `commit`) | nhận |", "(0, `commit`) " + B * 2 + "| `3` | nhận |")),
        ("I: bốn dấu chéo ngược trước |, thêm ô mã bước", thay("(0, `commit`) | nhận |", "(0, `commit`) " + B * 4 + "| `3` | nhận |")),
        ("N1: hai dấu chéo ngược trước |, thêm ô rc", thay("bỏ cả ba khoá `spec_*` | 0 |", "bỏ cả ba khoá `spec_*` " + B * 2 + "| 12 | 0 |")),
        ("N2: | đã thoát ở dòng ngoài khối", chen_sau_bang("### N2", lambda h: "\n`nhan` " + B + "| — " + B + "| `3`")),
        ("DB: | đã thoát ở dòng ngoài khối", chen_sau_bang("### DB", lambda h: "\nA01 " + B + "| 4368")),
    ]


def main(argv):
    if argv == ["--dung-db"]:
        print(dung_db()); return 0
    if len(argv) == 2 and argv[0] == "--tu-kiem":
        t = open(argv[1], encoding="utf-8").read()
        ok = not doi_chieu(t)[0]
        print(f"gốc: {'KHỚP' if ok else 'LỆCH (sai: gốc phải khớp)'}")
        for ten, f in lam_meo():
            try:
                t2 = f(t)
            except RuntimeError as ex:
                print(f"{ten}: MỐC HỎNG ({ex})"); ok = False; continue
            lech = doi_chieu(t2)[0]
            print(f"{ten}: {'LỆCH' if lech else 'KHỚP (sai: xanh giả)'}" + (f" — {lech[0]}" if lech else ""))
            ok &= bool(lech)
        print(f"TỰ KIỂM: {'ĐẠT' if ok else 'HỎNG'} ({len(lam_meo())} bản làm méo)")
        return 0 if ok else 1
    lech, dong_in = doi_chieu(open(argv[0], encoding="utf-8").read())
    print("\n".join(dong_in))
    for x in lech:
        print("  LỆCH:", x)
    print("TỔNG:", "KHỚP" if not lech else "LỆCH")
    return 0 if not lech else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
