"""Readback REST (GITHUB_PAT) cho ho so land PR #1665 (#1570 dot-b-rang r2 g3/g4). Dung: python3 readback_1665.py <thu_muc_ra>"""
import json, os, pathlib, sys, urllib.request

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
API = "https://api.github.com/repos/ducthangho/tra-luat"
H, M, PR, RUN, M9 = ("e972cc04361c02c586a50448b5c9ddb763ade537", "5fbf6db913338ea02f50a6222e8cc1ab926e3b80", "1665", "48680327600",
                    "48575859801")


def get(path):
    rq = urllib.request.Request(API + path, headers={"Authorization": "Bearer " + os.environ["GITHUB_PAT"], "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(rq, timeout=60) as r:
        return json.loads(r.read())


ITEMS = {
    f"readback-pr-{PR}.json": f"/pulls/{PR}",
    f"readback-pr{PR}-comments.json": f"/issues/{PR}/comments?per_page=100",
    f"readback-pr{PR}-reviews.json": f"/pulls/{PR}/reviews?per_page=100",
    f"readback-pr{PR}-review-comments.json": f"/pulls/{PR}/comments?per_page=100",
    f"readback-pr{PR}-commits.json": f"/pulls/{PR}/commits?per_page=100",
    f"readback-checkruns-head-{H[:7]}.json": f"/commits/{H}/check-runs?per_page=100",
    f"readback-runs-head-{H[:7]}.json": f"/actions/runs?head_sha={H}&per_page=100",
    f"readback-commit-{M[:7]}.json": f"/commits/{M}",
    f"readback-runs-merge-{M[:7]}.json": f"/actions/runs?head_sha={M}&per_page=100",
    f"readback-run-{RUN}.json": f"/actions/runs/{RUN}",
    f"readback-jobs-{RUN}.json": f"/actions/runs/{RUN}/jobs?per_page=100",
    f"readback-checkruns-merge-{M[:7]}.json": f"/commits/{M}/check-runs?per_page=100",
    "readback-run-wd-48685062146.json": "/actions/runs/48685062146",
    "readback-jobs-wd-48685062146.json": "/actions/runs/48685062146/jobs?per_page=100",
    "readback-run-dg-48684977941.json": "/actions/runs/48684977941",
    "readback-jobs-dg-48684977941.json": "/actions/runs/48684977941/jobs?per_page=100",
    f"readback-run-m9-{M9}.json": f"/actions/runs/{M9}",
    f"readback-jobs-m9-{M9}.json": f"/actions/runs/{M9}/jobs?per_page=100",
    "readback-issue-1570.json": "/issues/1570",
    "readback-quyet-dinh-r2-7369346576.json": "/issues/comments/7369346576",
    "readback-quyet-dinh-g3-7589205688.json": "/issues/comments/7589205688",
    "readback-ban-giao-g3-7604460186.json": "/issues/comments/7604460186",
    "readback-quyet-dinh-errata-tran-7604643323.json": "/issues/comments/7604643323",
    "readback-lease-g4-7604920780.json": "/issues/comments/7604920780",
    "readback-duyet-merge-7605094597.json": "/issues/comments/7605094597",
    "readback-bien-nhan-merge-7605124218.json": "/issues/comments/7605124218",
    "readback-connector-7590741529.json": "/issues/comments/7590741529",
    "readback-goi-connector-7590401243.json": "/issues/comments/7590401243",
    "readback-audit-uy-quyen-7604592092.json": "/issues/comments/7604592092",
    "readback-kiem-merge-7605051279.json": "/issues/comments/7605051279",
}
for ten, path in ITEMS.items():
    d = get(path)
    p = OUT / ten; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(ten, "ok")
