"""Readback REST (GITHUB_PAT) cho ho so land PR #1605 (#1555 wp1555 r4 g1). Dung: python readback_1605.py <thu_muc_ra>"""
import json, os, pathlib, sys, urllib.request

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
API = "https://api.github.com/repos/ducthangho/tra-luat"
H, M, PR, RUN = "639f37258d990e13f13ce88d1c9a689a5c862675", "daf5a359362274c9f0502ee32e74c24529bf352e", "1605", "47115668554"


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
    "readback-issue-1555.json": "/issues/1555",
    "readback-audit-e5-7379799145.json": "/issues/comments/7379799145",
    "readback-mien-p3-7379351086.json": "/issues/comments/7379351086",
    "readback-codex-review-7379787118.json": "/issues/comments/7379787118",
    "readback-review-claude-7378309874.json": "/issues/comments/7378309874",
    "readback-duyet-bam-7375678126.json": "/issues/comments/7375678126",
    "readback-duyet-bam-exec-7375311905.json": "/issues/comments/7375311905",
    "readback-connector-7378407244.json": "/issues/comments/7378407244",
    "readback-connector-receipt-7378446060.json": "/issues/comments/7378446060",
}
for ten, path in ITEMS.items():
    d = get(path)
    p = OUT / ten; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(ten, "ok")
