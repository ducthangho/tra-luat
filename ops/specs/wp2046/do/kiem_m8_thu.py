"""Ma trận phản chứng cho kiem_m8.py (đặc tả r4, N8). Chạy: python3 -I kiem_m8_thu.py; dòng cuối `TONG: <đạt>/<tổng>`.

Mỗi ca dựng một M8 từ bản tốt, đổi đúng một chỗ, chạy kiem_m8.py thật trong tiến trình con và so rc với rc kỳ vọng.
"""
import copy
import pathlib
import subprocess
import sys
import tempfile

import yaml

HERE = pathlib.Path(__file__).resolve().parent
TOT = {
    "nghiem_thu": {"N1": "passed", "N2": "passed", "N3": "passed", "N4": "passed", "N5": "passed",
                   "N6": "owner_waived", "N7": "owner_waived"},
    "moc_10_2_2": {"run": "not_measured", "checkout": "not_measured", "workflow_definition": "not_measured",
                   "gate_output": "not_measured"},
    "ci_master": {"run_id": 52194537715, "conclusion": "failure"},
    "landed": False,
    "no_con_mo": ["CI master run 52194537715 do: no #9999"],
    "windows": {"ci_pr": "PR head: 25 check success"},
}


def doi(f):
    b = copy.deepcopy(TOT)
    f(b)
    return b


CA = [
    ("tot_ci_do_co_no", TOT, 0),
    ("tot_ci_success_khong_can_no", doi(lambda b: (b["ci_master"].update(conclusion="success"), b.pop("no_con_mo"))), 0),
    ("tot_landed_true_du_dieu_kien", doi(lambda b: (b["ci_master"].update(conclusion="success"),
                                                   b["moc_10_2_2"].update({k: "passed" for k in b["moc_10_2_2"]}),
                                                   b.update(landed=True))), 0),
    ("N1_failed", doi(lambda b: b["nghiem_thu"].update(N1="failed")), 1),
    ("N5_not_measured", doi(lambda b: b["nghiem_thu"].update(N5="not_measured")), 1),
    ("N6_passed_thay_owner_waived", doi(lambda b: b["nghiem_thu"].update(N6="passed")), 1),
    ("thua_khoa_N8_failed", doi(lambda b: b["nghiem_thu"].update(N8="failed")), 1),
    ("thua_khoa_other_not_measured", doi(lambda b: b["nghiem_thu"].update(other="not_measured")), 1),
    ("thieu_khoa_N3", doi(lambda b: b["nghiem_thu"].pop("N3")), 1),
    ("gate_output_failed", doi(lambda b: b["moc_10_2_2"].update(gate_output="failed")), 1),
    ("moc_thua_khoa", doi(lambda b: b["moc_10_2_2"].update(khac="passed")), 1),
    ("landed_true_ma_ci_do", doi(lambda b: b.update(landed=True)), 1),
    ("landed_true_ma_moc_chua_do", doi(lambda b: (b["ci_master"].update(conclusion="success"), b.update(landed=True))), 1),
    ("ci_do_khong_no", doi(lambda b: b.pop("no_con_mo")), 1),
    ("ci_do_no_khac_run", doi(lambda b: b.update(no_con_mo=["no khac"])), 1),
    ("run_id_bool", doi(lambda b: b["ci_master"].update(run_id=True)), 1),
    ("landed_chuoi", doi(lambda b: b.update(landed="false")), 1),
    ("thieu_ci_pr", doi(lambda b: b.pop("windows")), 1),
]


def main():
    dat = 0
    with tempfile.TemporaryDirectory() as td:
        for ten, bb, can in CA:
            p = pathlib.Path(td) / f"{ten}.yaml"
            p.write_text(yaml.safe_dump(bb, allow_unicode=True), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", str(HERE / "kiem_m8.py"), str(p)], capture_output=True, text=True)
            cuoi = (r.stdout.strip().split("\n") or [""])[-1]
            ok = r.returncode == can and cuoi == ("KIEM_M8: DAT" if can == 0 else "KIEM_M8: KHONG DAT")
            dat += ok
            print(f"{'DAT' if ok else 'KHONG DAT'}  {ten}: rc={r.returncode} can={can} cuoi={cuoi!r}")
        for ten, noi_dung, can in (("yaml_hong", "a: [", 2), ("khong_phai_mapping", "- 1\n", 2)):
            p = pathlib.Path(td) / f"{ten}.yaml"
            p.write_text(noi_dung, encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", str(HERE / "kiem_m8.py"), str(p)], capture_output=True, text=True)
            ok = r.returncode == can
            dat += ok
            print(f"{'DAT' if ok else 'KHONG DAT'}  {ten}: rc={r.returncode} can={can}")
    tong = len(CA) + 2
    print(f"TONG: {dat}/{tong}")
    return 0 if dat == tong else 1


if __name__ == "__main__":
    sys.exit(main())
