"""Readback REST (GITHUB_PAT) cho ho so land PR #1673 (#1569 dot-a-rang r2 g2). Dung: python3 readback_1673.py <thu_muc_ra> <wd_run> <dg_run>"""
import json, os, pathlib, sys, urllib.request

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
WD, DG = sys.argv[2], sys.argv[3]
API = "https://api.github.com/repos/ducthangho/tra-luat"
H, M, PR, RUN, M9 = ("19e8945af39dd76c15d8f90ef898fd5ba3559fb0", "9ced44f49c220ca8ea6584fbed55ad31eb5e4ecd", "1673", "49117749372",
                    "48907944090")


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
    f"readback-run-wd-{WD}.json": f"/actions/runs/{WD}",
    f"readback-jobs-wd-{WD}.json": f"/actions/runs/{WD}/jobs?per_page=100",
    f"readback-run-dg-{DG}.json": f"/actions/runs/{DG}",
    f"readback-jobs-dg-{DG}.json": f"/actions/runs/{DG}/jobs?per_page=100",
    f"readback-run-m9-{M9}.json": f"/actions/runs/{M9}",
    f"readback-jobs-m9-{M9}.json": f"/actions/runs/{M9}/jobs?per_page=100",
    "readback-issue-1569.json": "/issues/1569",
    "readback-tham-quyen-7607700193.json": "/issues/comments/7607700193",
    "readback-verdict-luot3-7641630336.json": "/issues/comments/7641630336",
    "readback-so-xet-lai-7641716465.json": "/issues/comments/7641716465",
    "readback-ban-giao-7643675057.json": "/issues/comments/7643675057",
    "readback-audit-uy-quyen-7643981952.json": "/issues/comments/7643981952",
    "readback-so-audit-7673143361.json": "/issues/comments/7673143361",
    "readback-duyet-m7-7673115914.json": "/issues/comments/7673115914",
    "readback-connector-7640397930.json": "/issues/comments/7640397930",
}
for ten, path in ITEMS.items():
    d = get(path)
    p = OUT / ten; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(ten, "ok")
