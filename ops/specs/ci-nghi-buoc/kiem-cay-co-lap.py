#!/usr/bin/env python3
"""Cay co lap: selftest cua mot nhom phai xanh tren cay CHI con tep nhom khai (NHOM_NGHI) + NGHI_CHUNG.
Dung: kiem-cay-co-lap.py <kho da va> <nhom> [--bo TIEN_TO ...]   (rc 0 = xanh). Lich su git giu nguyen (clone --shared)."""
import importlib.util, os, subprocess, sys, tempfile, time
kho, nhom = os.path.abspath(sys.argv[1]), sys.argv[2]
bo = sys.argv[4:] if sys.argv[3:4] == ["--bo"] else []
LENH = {"phan_loai": ["python3 ops/ci_duong_nhanh_test.py"], "bien_nhan": ["python3 ops/bien_nhan_v2_test.py"],
        "lease": ["python3 ops/lease_publish_test.py", "bash ops/environment/update-linux.sh --selftest"],
        "vong_doi_gate": ["python3 .claude/dev/gate_lifecycle_test.py"], "eol": ["python3 .githooks/eol_policy_test.py"],
        "phat_hanh": ["python3 .github/checks/bundle_fragment_check.py --json", "python3 scripts/tl.py golden-test --json",
                      "python3 scripts/tl.py determinism-audit --strict --json", "mkdir -p .claude .githooks docs ops && touch CLAUDE.md .claude/x .githooks/x docs/x ops/x && git add -Af . && git -c user.name=a -c user.email=a@b commit -qnm x && python3 .github/checks/ci_phamvi_test.py"],   # ci_phamvi doi cac muc goc nay TON TAI, khong doc noi dung
        "tl": ["python3 scripts/tl.py --selftest"]}
s = importlib.util.spec_from_file_location("cdn", os.path.join(kho, "ops/ci_duong_nhanh.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
giu = tuple(x for x in m.NHOM_NGHI[nhom] if x not in bo) + m.NGHI_CHUNG
def g(*a, **k): return subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@b", *a], check=True, capture_output=True, **k)
d = tempfile.mkdtemp(prefix=f"colap_{nhom}_"); cay = os.path.join(d, "kho")
g("clone", "-q", "--shared", kho, cay)
ab = subprocess.run(["git", "config", "core.abbrev"], cwd=kho, capture_output=True, text=True).stdout.strip()
if ab: g("config", "core.abbrev", ab, cwd=cay)   # golden-test doc do dai ma rut gon cua HEAD: giu nhu kho nguon
va = g("diff", "--binary", "HEAD", cwd=kho).stdout
if va: g("apply", "--index", cwd=cay, input=va)
tep = [x for x in g("ls-files", "-z", cwd=cay).stdout.decode().split("\0") if x]
xoa = [x for x in tep if not x.startswith(giu)]
g("rm", "-qf", "--pathspec-from-file=-", "--pathspec-file-nul", cwd=cay, input="\0".join(xoa).encode())
g("commit", "-q", "--no-verify", "-m", "cay co lap", cwd=cay)
print(f"{nhom}: giu {len(tep) - len(xoa)}/{len(tep)} tep; bo them {bo}", flush=True)
do = 0
for l in LENH[nhom]:
    t = time.time(); r = subprocess.run(l, shell=True, cwd=cay, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    do |= r.returncode != 0
    print(f"rc={r.returncode} {time.time() - t:.0f}s :: {l}", flush=True)
    ra = os.path.join(d, f"log_{LENH[nhom].index(l)}.txt"); open(ra, "w", encoding="utf-8").write(r.stdout + "\n=== stderr\n" + r.stderr)
    print(f"log day du: {ra}" + ("\n" + (r.stdout + r.stderr)[-1500:] if r.returncode else ""), flush=True)   # may thieu cong cu thi so TEN CA do voi cay day du, dung nhin rc
print(f"KET_QUA {nhom} {'DO' if do else 'XANH'}"); sys.exit(do)
