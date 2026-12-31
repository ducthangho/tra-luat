"""Bộ kiểm N4 (wp2191 r3): CI PR của exact H đủ sáu context, đọc từ JSON REST đã tải về một thư mục. Không gọi mạng.

Dùng: python3 n4_kiem.py <thư mục> --h <H> --pr <số> --nhanh <head.ref>
Thư mục chứa: checks-<p>.json (`commits/<H>/check-runs?per_page=100&page=<p>`), runs-<p>.json (`actions/runs?head_sha=<H>&…`),
jobs-<run_id>-<attempt>-<p>.json (`actions/runs/<run_id>/attempts/<attempt>/jobs?…`), p = 1, 2, …

Hợp đồng (mỗi vế sai ⇒ dòng `N4 <context>: ĐỎ <lý do>` hoặc `N4 nguồn: ĐỎ <lý do>`):
1. Mỗi nguồn: các trang liên tiếp từ 1; mọi trang cùng `total_count`; trang trước trang cuối đủ 100 bản ghi, trang cuối dưới 100;
   tổng bản ghi = `total_count`; `id` khác nhau.
2. Run của context: `event` `pull_request`, `head_sha` = H, `path` = workflow của context, `pull_requests` có bản ghi
   `number` = PR, `head.ref` = nhánh, `base.ref` `master`. Lấy run `id` lớn nhất; nó phải `completed`/`success`.
3. Jobs của đúng (run, `run_attempt` của run): đúng một job `name` = context; job ấy `run_id`, `run_attempt`, `head_sha` khớp,
   `completed`/`success`, có `check_run_url`.
4. Check-run có `url` = `check_run_url`: đúng một; `id` = đoạn cuối của `url`; `name` = context; `head_sha` = H;
   `check_suite.id` = `check_suite_id` của run; `completed`/`success`; `app.slug` `github-actions`.
5. Không check-run nào cùng `name` và cùng `check_suite.id` có `id` lớn hơn check-run ở vế 4 (check-run của suite khác không xét).
Dòng cuối: `N4: ĐẠT <k>/6` hay `N4: ĐỎ <k>/6`; rc 0 chỉ khi đủ sáu context đạt và không lỗi nguồn.
"""
import json
import sys
from pathlib import Path

CONTEXT = {"gate (ubuntu-latest)": ".github/workflows/ci.yml", "gate-packet-loop (ubuntu-latest)": ".github/workflows/ci.yml",
           "gate-ops (ubuntu-latest)": ".github/workflows/ci.yml", "gate-registry (ubuntu-latest)": ".github/workflows/ci.yml",
           "gate-cong-cu-gop (ubuntu-latest)": ".github/workflows/ci.yml", "kiem-lease-pr": ".github/workflows/lease-pr.yml"}


def doc_nguon(d, tien_to, khoa, loi):
    tr, p = [], 1
    while (d / f"{tien_to}-{p}.json").exists():
        tr.append(json.loads((d / f"{tien_to}-{p}.json").read_text(encoding="utf-8")))
        p += 1
    if not tr:
        loi.append(f"{tien_to}: không có trang 1")
        return []
    tong = {t.get("total_count") for t in tr}
    ban = [b for t in tr for b in t.get(khoa, [])]
    if len(tong) != 1 or any(len(t.get(khoa, [])) != 100 for t in tr[:-1]) or len(tr[-1].get(khoa, [])) >= 100 \
            or len(ban) != next(iter(tong)):
        loi.append(f"{tien_to}: trang chưa đủ hay total_count lệch")
    if len({b.get("id") for b in ban}) != len(ban):
        loi.append(f"{tien_to}: id trùng")
    return ban


def kiem(d, h, pr, nhanh):
    loi_nguon, dong = [], []
    checks = doc_nguon(d, "checks", "check_runs", loi_nguon)
    runs = doc_nguon(d, "runs", "workflow_runs", loi_nguon)
    dat = 0
    for ctx, wf in CONTEXT.items():
        def do(ly_do):
            dong.append(f"N4 {ctx}: ĐỎ {ly_do}")
        ung = [r for r in runs if r.get("event") == "pull_request" and r.get("head_sha") == h and r.get("path") == wf
               and any(p.get("number") == pr and (p.get("head") or {}).get("ref") == nhanh
                       and (p.get("base") or {}).get("ref") == "master" for p in r.get("pull_requests") or [])]
        if not ung:
            do("không có run")
            continue
        run = max(ung, key=lambda r: r["id"])
        if (run.get("status"), run.get("conclusion")) != ("completed", "success"):
            do(f"run {run['id']} {run.get('status')}/{run.get('conclusion')}")
            continue
        jobs = doc_nguon(d, f"jobs-{run['id']}-{run.get('run_attempt')}", "jobs", loi_nguon)
        j = [x for x in jobs if x.get("name") == ctx]
        if len(j) != 1:
            do(f"{len(j)} job tên context")
            continue
        j = j[0]
        if (j.get("run_id"), j.get("run_attempt"), j.get("head_sha"), j.get("status"), j.get("conclusion")) != \
                (run["id"], run.get("run_attempt"), h, "completed", "success") or not j.get("check_run_url"):
            do(f"job {j.get('id')} không khớp run, attempt, H hay không success")
            continue
        c = [x for x in checks if x.get("url") == j["check_run_url"]]
        if len(c) != 1:
            do(f"{len(c)} check-run có url của job")
            continue
        c = c[0]
        if str(c.get("id")) != str(c.get("url", "")).rsplit("/", 1)[-1] or c.get("name") != ctx or c.get("head_sha") != h \
                or (c.get("check_suite") or {}).get("id") != run.get("check_suite_id") \
                or (c.get("status"), c.get("conclusion")) != ("completed", "success") or (c.get("app") or {}).get("slug") != "github-actions":
            do(f"check-run {c.get('id')} không khớp")
            continue
        moi = [x for x in checks if x.get("name") == ctx and (x.get("check_suite") or {}).get("id") == run.get("check_suite_id")
               and x.get("id", 0) > c["id"]]
        if moi:
            do(f"check-run mới hơn cùng tên và suite: {sorted(x['id'] for x in moi)}")
            continue
        dat += 1
        dong.append(f"N4 {ctx}: ĐẠT run {run['id']} attempt {run.get('run_attempt')} check {c['id']}")
    for x in loi_nguon:
        dong.append(f"N4 nguồn: ĐỎ {x}")
    ok = dat == len(CONTEXT) and not loi_nguon
    dong.append(f"N4: {'ĐẠT' if ok else 'ĐỎ'} {dat}/{len(CONTEXT)}")
    return (0 if ok else 1), dong


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        d, h, pr, nhanh = Path(a[0]), a[a.index("--h") + 1], int(a[a.index("--pr") + 1]), a[a.index("--nhanh") + 1]
    except (IndexError, ValueError):
        print("dùng: n4_kiem.py <thư mục> --h <H> --pr <số> --nhanh <head.ref>")
        sys.exit(2)
    rc, dong = kiem(d, h, pr, nhanh)
    print("\n".join(dong))
    sys.exit(rc)
