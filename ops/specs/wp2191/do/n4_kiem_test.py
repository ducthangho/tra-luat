"""Tự kiểm n4_kiem.py trên JSON dựng tay. Dùng: python3 n4_kiem_test.py <đường dẫn n4_kiem.py>.
Mỗi kịch bản đổi đúng một yếu tố của bộ dữ liệu đúng và đòi rc cùng dòng ĐỎ đúng context (hoặc nguồn).
Hai dòng cuối: giờ UTC, rồi `N4_TEST: <đạt>/<tổng>`; rc 0 chỉ khi đạt hết."""
import copy
import datetime
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("n4", sys.argv[1])
n4 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(n4)
H, H2, PR, NH = "a" * 40, "b" * 40, 2200, "agent/wp2191-r3-g1"
U = "https://api.github.com/repos/o/r/check-runs/"
CTX = list(n4.CONTEXT)


def dung():
    runs = [{"id": 900, "event": "pull_request", "head_sha": H, "path": ".github/workflows/ci.yml", "status": "completed",
             "conclusion": "success", "run_attempt": 2, "check_suite_id": 70,
             "pull_requests": [{"number": PR, "head": {"ref": NH}, "base": {"ref": "master"}}]},
            {"id": 901, "event": "pull_request", "head_sha": H, "path": ".github/workflows/lease-pr.yml", "status": "completed",
             "conclusion": "success", "run_attempt": 1, "check_suite_id": 71,
             "pull_requests": [{"number": PR, "head": {"ref": NH}, "base": {"ref": "master"}}]}]
    checks, jobs = [], {(900, 2): [], (901, 1): []}
    for i, c in enumerate(CTX):
        r = runs[1] if c == "kiem-lease-pr" else runs[0]
        cid = 500 + i
        checks.append({"id": cid, "name": c, "head_sha": H, "status": "completed", "conclusion": "success", "url": U + str(cid),
                       "check_suite": {"id": r["check_suite_id"]}, "app": {"slug": "github-actions"}})
        jobs[(r["id"], r["run_attempt"])].append({"id": 800 + i, "name": c, "run_id": r["id"], "run_attempt": r["run_attempt"],
                                                  "head_sha": H, "status": "completed", "conclusion": "success",
                                                  "check_run_url": U + str(cid)})
    return {"checks": checks, "runs": runs, "jobs": jobs}


def ghi(d, x, bo_trang=None, them_tong=None):
    def mot(ten, khoa, ds):
        tr = [ds[i:i + 100] for i in range(0, len(ds), 100)] or [[]]
        if len(tr[-1]) == 100:
            tr.append([])
        for p, t in enumerate(tr, 1):
            if (ten, p) != bo_trang:
                (d / f"{ten}-{p}.json").write_text(json.dumps({"total_count": len(ds) + (them_tong or {}).get(ten, 0), khoa: t}))
    mot("checks", "check_runs", x["checks"])
    mot("runs", "workflow_runs", x["runs"])
    for (r, a), ds in x["jobs"].items():
        mot(f"jobs-{r}-{a}", "jobs", ds)


KB = []


def kb(rc, phai):
    def g(f):
        KB.append((f.__name__, rc, phai, f))
        return f
    return g


def ck(x, c): return next(k for k in x["checks"] if k["name"] == c)
def jb(x, c): return next(j for js in x["jobs"].values() for j in js if j["name"] == c)


@kb(0, "N4: ĐẠT 6/6")
def doi_chung_dung(x): pass


@kb(0, "N4: ĐẠT 6/6")
def doi_chung_pr_khac_cung_h_xanh(x):
    x["runs"].append({**copy.deepcopy(x["runs"][0]), "id": 950, "check_suite_id": 75,
                      "pull_requests": [{"number": PR + 1, "head": {"ref": "khac"}, "base": {"ref": "master"}}]})
    x["checks"].append({**copy.deepcopy(ck(x, CTX[0])), "id": 590, "url": U + "590", "check_suite": {"id": 75}})


@kb(0, "N4: ĐẠT 6/6")
def doi_chung_suite_doc_lap_do(x):  # check cùng tên, suite khác, mới hơn và đỏ: không xét
    x["checks"].append({**copy.deepcopy(ck(x, CTX[0])), "id": 591, "url": U + "591", "check_suite": {"id": 99}, "conclusion": "failure"})


@kb(0, "N4: ĐẠT 6/6")
def doi_chung_nhieu_trang(x):  # 150 check-run phụ của suite khác ⇒ hai trang
    for i in range(150):
        x["checks"].append({"id": 2000 + i, "name": f"phu-{i}", "head_sha": H, "status": "completed", "conclusion": "success",
                            "url": U + str(2000 + i), "check_suite": {"id": 98}, "app": {"slug": "github-actions"}})


@kb(1, "N4 kiem-lease-pr: ĐỎ")
def job_attempt_cu(x):
    j = x["jobs"][(901, 1)].pop()
    x["runs"][1]["run_attempt"] = 2
    x["jobs"][(901, 2)] = []
    x["jobs"][(901, 1)].append(j)


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def job_cua_run_khac(x): jb(x, CTX[0])["run_id"] = 777


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def check_run_url_tro_check_khac(x): jb(x, CTX[0])["check_run_url"] = U + "501"


@kb(1, "N4 nguồn: ĐỎ checks: id trùng")
def nhan_doi_id(x): x["checks"].append(copy.deepcopy(ck(x, CTX[2])))


@kb(1, "N4 nguồn: ĐỎ checks")
def thieu_trang(x):
    doi_chung_nhieu_trang(x)
    x["_bo"] = ("checks", 2)


@kb(1, "N4 nguồn: ĐỎ checks")
def total_count_lech(x):  # hai trang 100 + 56, total_count khai 166: một trang bản ghi bị nuốt mà trang cuối vẫn dưới 100
    doi_chung_nhieu_trang(x)
    x["_tong"] = {"checks": 10}


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def pr_dung_do_pr_khac_xanh(x):
    ck(x, CTX[0])["conclusion"] = "failure"
    doi_chung_pr_khac_cung_h_xanh(x)


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def check_sai_h(x): ck(x, CTX[0])["head_sha"] = H2


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def run_failure(x): x["runs"][0]["conclusion"] = "failure"


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def check_moi_hon_cung_suite_do(x):
    x["checks"].append({**copy.deepcopy(ck(x, CTX[0])), "id": 600, "url": U + "600", "conclusion": "failure"})


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def job_tro_check_cu(x):  # job trỏ 500, có 505 cùng tên cùng suite mới hơn (xanh)
    x["checks"].append({**copy.deepcopy(ck(x, CTX[0])), "id": 505 + 100, "url": U + "605"})


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def id_lech_url(x): ck(x, CTX[0])["id"] = 499


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def skipped(x): ck(x, CTX[0])["conclusion"] = "skipped"


@kb(1, "N4 kiem-lease-pr: ĐỎ")
def sai_workflow(x): x["runs"][1]["path"] = ".github/workflows/ci.yml"


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def sai_app(x): ck(x, CTX[0])["app"]["slug"] = "khac"


@kb(1, "N4 gate (ubuntu-latest): ĐỎ")
def sai_suite(x): ck(x, CTX[0])["check_suite"]["id"] = 71


dat = 0
for ten, rc_kv, phai, f in KB:
    x = dung()
    f(x)
    with tempfile.TemporaryDirectory() as d:
        ghi(Path(d), x, x.pop("_bo", None), x.pop("_tong", None))
        rc, dong = n4.kiem(Path(d), H, PR, NH)
    ok = rc == rc_kv and any(l.startswith(phai) for l in dong) and (rc_kv == 1 or dong[-1] == phai)
    dat += ok
    print(f"{ten} rc={rc} {'DAT' if ok else 'SAI ' + repr(dong[-3:])}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"N4_TEST: {dat}/{len(KB)}")
sys.exit(0 if dat == len(KB) else 1)
