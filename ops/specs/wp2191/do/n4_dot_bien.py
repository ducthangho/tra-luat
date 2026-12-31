"""Đột biến n4_kiem.py, đo bằng n4_kiem_test.py: mỗi đột biến phải làm bộ tự kiểm đỏ. Dòng áp chót: giờ UTC; dòng cuối `DOT_BIEN_N4: <giết>/<tổng>`."""
import datetime, subprocess, sys, tempfile
from pathlib import Path
goc = open('n4_kiem.py').read()
DB = [("bo_dem_trang", 'or len(ban) != next(iter(tong)):', 'or False:'),
      ("bo_id_trung", 'if len({b.get("id") for b in ban}) != len(ban):', 'if False:'),
      ("bo_loc_pr", 'and any(p.get("number") == pr and', 'and any(True or p.get("number") == pr and'),
      ("bo_path", 'and r.get("path") == wf', ''),
      ("bo_run_ket_luan", 'if (run.get("status"), run.get("conclusion")) != ("completed", "success"):', 'if False:'),
      ("job_bo_attempt", '(run["id"], run.get("run_attempt"), h, "completed", "success")', '(j.get("run_id"), j.get("run_attempt"), h, "completed", "success")'),
      ("job_bo_run_id", '(j.get("run_id"), j.get("run_attempt"), j.get("head_sha")', '(run["id"], j.get("run_attempt"), j.get("head_sha")'),
      ("check_theo_ten", 'c = [x for x in checks if x.get("url") == j["check_run_url"]]', 'c = [x for x in checks if x.get("name") == ctx][:1]'),
      ("bo_id_url", 'str(c.get("id")) != str(c.get("url", "")).rsplit("/", 1)[-1] or ', ''),
      ("bo_check_h", 'or c.get("head_sha") != h \\', '\\'),
      ("bo_suite", '                or (c.get("check_suite") or {}).get("id") != run.get("check_suite_id") \\\n', ''),
      ("bo_app", ' or (c.get("app") or {}).get("slug") != "github-actions"', ''),
      ("bo_moi_hon", '        if moi:\n', '        if False:\n'),
      ("moi_hon_moi_suite", 'and (x.get("check_suite") or {}).get("id") == run.get("check_suite_id")\n', '\n')]
giet = 0
for ten, a, b in DB:
    assert goc.count(a) == 1, ten
    d = Path(tempfile.mkdtemp()); (d / 'n4_kiem.py').write_text(goc.replace(a, b))
    p = subprocess.run([sys.executable, 'n4_kiem_test.py', str(d / 'n4_kiem.py')], capture_output=True, text=True)
    sai = [l.split()[0] for l in p.stdout.splitlines() if " SAI " in l]
    giet += p.returncode != 0 and bool(sai)
    print(f"{ten} rc={p.returncode} sai={sai}{' ' + p.stderr[-200:] if not sai else ''}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"DOT_BIEN_N4: {giet}/{len(DB)}")
sys.exit(0 if giet == len(DB) else 1)
