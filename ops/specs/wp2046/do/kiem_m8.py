"""Kiểm biên bản M8 của wp2046 trước khi xin lời miễn D2 (đặc tả r4, N8). Chỉ đọc, không gọi mạng, không sửa gì.

Dùng: python3 kiem_m8.py <tệp YAML của khối M8>
In từng phép kèm DAT/KHONG DAT, dòng cuối `KIEM_M8: DAT` hay `KIEM_M8: KHONG DAT`; rc 0 hay 1. Đọc hỏng: rc 2.

Bảng trạng thái cho phép (danh sách cho phép, không phải danh sách cấm):
- `nghiem_thu`: tập khoá đúng {N1, N2, N3, N4, N5, N6, N7}. N1–N5 là `passed`. N6, N7 là `owner_waived`.
- `moc_10_2_2`: đúng bốn khoá `run`, `checkout`, `workflow_definition`, `gate_output`; mỗi giá trị là `passed` hay
  `not_measured`. Không khoá nào được `failed` hay giá trị khác.
- `ci_master`: `run_id` số nguyên ≥ 1; `conclusion` là chuỗi khác rỗng (mọi giá trị, kể cả `failure`).
- `landed`: bool. `landed: true` chỉ khi bốn mốc đều `passed` và `ci_master.conclusion == success`; khi ấy D2 không cần miễn.
- `ci_master.conclusion` khác `success` thì `no_con_mo` phải có ít nhất một mục chứa run id ấy.
- `windows.ci_pr` phải có mặt và là chuỗi khác rỗng (CI PR không được miễn; người ghi chép nguồn).
"""
import sys

KHOA_NT = {"N1": "passed", "N2": "passed", "N3": "passed", "N4": "passed", "N5": "passed",
           "N6": "owner_waived", "N7": "owner_waived"}
MOC = ("run", "checkout", "workflow_definition", "gate_output")


def kiem(bb):
    ok = []
    nt = bb.get("nghiem_thu")
    ok.append(("nghiem_thu la mapping", isinstance(nt, dict), type(nt).__name__))
    if isinstance(nt, dict):
        ok.append(("nghiem_thu dung tap khoa", set(nt) == set(KHOA_NT), f"thua={sorted(set(nt) - set(KHOA_NT))} thieu={sorted(set(KHOA_NT) - set(nt))}"))
        for k, v in KHOA_NT.items():
            ok.append((f"nghiem_thu.{k} == {v}", nt.get(k) == v, repr(nt.get(k))))
    moc = bb.get("moc_10_2_2")
    ok.append(("moc_10_2_2 dung bon khoa", isinstance(moc, dict) and sorted(moc) == sorted(MOC), repr(sorted(moc) if isinstance(moc, dict) else moc)))
    if isinstance(moc, dict):
        for k in MOC:
            ok.append((f"moc.{k} thuoc passed/not_measured", moc.get(k) in ("passed", "not_measured"), repr(moc.get(k))))
    ci = bb.get("ci_master")
    rid = ci.get("run_id") if isinstance(ci, dict) else None
    con = ci.get("conclusion") if isinstance(ci, dict) else None
    ok.append(("ci_master.run_id so nguyen >= 1", type(rid) is int and rid >= 1, repr(rid)))
    ok.append(("ci_master.conclusion chuoi khac rong", type(con) is str and bool(con.strip()), repr(con)))
    ld = bb.get("landed")
    ok.append(("landed la bool", type(ld) is bool, repr(ld)))
    tat_ca_dat = isinstance(moc, dict) and all(moc.get(k) == "passed" for k in MOC) and con == "success"
    ok.append(("landed true chi khi bon moc passed va CI master success", ld is not True or tat_ca_dat, f"landed={ld!r} tat_ca_dat={tat_ca_dat}"))
    if con != "success":
        no = bb.get("no_con_mo")
        co = isinstance(no, list) and type(rid) is int and any(isinstance(x, str) and str(rid) in x for x in no)
        ok.append(("CI master khac success thi no_con_mo nhac run id", co, repr(rid)))
    w = bb.get("windows")
    cp = w.get("ci_pr") if isinstance(w, dict) else None
    ok.append(("windows.ci_pr co mat", type(cp) is str and bool(cp.strip()), repr(cp)[:60]))
    return ok


def main(a):
    if len(a) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        import yaml
        bb = yaml.safe_load(open(a[0], encoding="utf-8"))
    except Exception as e:  # đọc hỏng là KHÔNG ĐO ĐƯỢC, không phải ĐẠT
        print(f"loi doc: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if not isinstance(bb, dict):
        print("loi doc: M8 khong phai mapping", file=sys.stderr)
        return 2
    ok = kiem(bb)
    for ten, dat, mo_ta in ok:
        print(f"{'DAT' if dat else 'KHONG DAT'}  {ten}: {mo_ta}")
    tong = all(d for _, d, _ in ok)
    print("KIEM_M8: DAT" if tong else "KIEM_M8: KHONG DAT")
    return 0 if tong else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
