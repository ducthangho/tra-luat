"""Đối chiếu bảng của đặc tả kiem-dong-wp-spec-ref-5 với nguồn (mục sổ xet_lai_cach_lam dac_ta-1, #1985).

Nguồn đọc bằng `git show` trong kho đang đứng (cần các commit 1c43b0b và 39d2de0):
  H3      = 1c43b0b0223992cee2753667ef19204732d37815:.claude/dev/packet_loop_test.py
  verdict = 39d2de0787deb2b6abe687671c589acd6750f1fc:ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md
dùng:  python3 doi_chieu_bang.py <đặc tả.md>          — so, in từng bảng, rc 0 khi khớp hết
       python3 doi_chieu_bang.py --dung-db                — in bảng DB dựng từ verdict (để dán vào đặc tả)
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


def show(x):
    return subprocess.run(["git", "show", x], capture_output=True, check=True).stdout.decode("utf-8")


def h3_bang():
    s = show(H3)
    a = s.index("_SR_BANG = ["); b = s.index("\n]\n", a)
    n2 = {n: (None if c == "None" else c.strip('"')) for n, c in re.findall(r'\("([a-z0-9_]+)", \{.*?\}, (None|"[^"]*")\)', s[a:b])}
    k = "for ten, dau, sua, buoc in ("; a = s.index(k, s.index("def _sr_tiem")) + len(k) - 1; b = s.index("):\n", a)
    tiem = {e.elts[0].value: e.elts[3].value for e in ast.parse(s[a:b + 1], mode="eval").body.elts}
    n1 = set(re.findall(r'\("sr1985_n1_([a-z0-9_]+)"', s))
    return n2, tiem, n1


def vd_db():
    out = []
    for line in show(VD).splitlines():
        m = re.match(r"\| ([A-Z]\d\d) · (\d+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$", line)
        if m:
            out.append(m.groups())
    return out


def dung_db():
    rows = ["| ID | dòng H3 | nguyên bản (verdict) | biến thể (verdict) | ca phân biệt ở lượt 3 (verdict) | ca giết · hàng tái hiện (r2) |",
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


def spec_bang(t):
    def khoi(tieu_de):
        a = t.index(tieu_de); b = t.find("\n### ", a + 1)
        return t[a:b if b > 0 else len(t)]
    n2 = {}
    for line in khoi("### N2").splitlines():
        m = re.match(r"\| (`[^|]*`(?: \(mới\))?) \| .* \| `?([^|`]+)`? \|$", line)
        if m:
            for ten in re.findall(r"`([a-z0-9_]+)`", m[1]):
                n2[ten] = None if m[2].strip() == "nhận" else m[2].strip()
    tiem = {}
    for line in khoi("### I ").splitlines():
        m = re.match(r"\| `([a-z0-9_]+)`(?: \(mới\))? \| .* \| `?([^|`]+)`? \|$", line)
        if m:
            tiem[m[1]] = None if m[2].strip() == "nhận" else m[2].strip()
    n1 = set(re.findall(r"^\| `([a-z0-9_]+)`(?: \(mới\))? \| ", khoi("### N1"), re.M))
    db = re.findall(r"^\| ([A-Z]\d\d) \| (\d+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$", khoi("### DB"), re.M)
    return n2, tiem, n1, db


def so(ten, h3, sp, moi):
    lech = []
    for k, v in h3.items():
        if k not in sp: lech.append(f"thiếu {k}")
        elif sp[k] != v: lech.append(f"{k}: đặc tả {sp[k]!r} ≠ H3 {v!r}")
    them = set(sp) - set(h3)
    if them != moi: lech.append(f"hàng mới {sorted(them)} ≠ khai {sorted(moi)}")
    print(f"{ten}: H3 {len(h3)} · đặc tả {len(sp)} · mới {len(them)} · lệch {len(lech)}" + ("" if not lech else " — " + "; ".join(lech)))
    return not lech


def main(argv):
    if argv == ["--dung-db"]:
        print(dung_db()); return 0
    t = open(argv[0], encoding="utf-8").read()
    h_n2, h_i, h_n1 = h3_bang()
    s_n2, s_i, s_n1, s_db = spec_bang(t)
    ok = so("N2", h_n2, s_n2, MOI_N2)
    ok &= so("I", h_i, s_i, MOI_I)
    ok &= so("N1", {k: 1 for k in h_n1}, {k: 1 for k in s_n1}, MOI_N1)
    vd = [(i, d, o, v, c) for i, d, o, v, c, *_ in vd_db()]
    sp = [r[:5] for r in s_db]
    lech = [f"{a[0]}" for a, b in zip(vd, sp) if a != b] + ([f"số hàng {len(sp)} ≠ {len(vd)}"] if len(sp) != len(vd) else [])
    print(f"DB: verdict {len(vd)} · đặc tả {len(sp)} · ID riêng {len({r[0] for r in sp})} · lệch nguyên văn {len(lech)}" + ("" if not lech else " — " + ", ".join(lech)))
    ok &= not lech
    print("TỔNG:", "KHỚP" if ok else "LỆCH")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
