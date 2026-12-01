"""Sinh tệp đánh giá Gate output theo từng bước của một attempt."""
import argparse
import hashlib
import json
import os
from os import fspath
from pathlib import Path
import re
import sys

from ci_provenance import API, goi_that, lay, lay_json, lay_trang

REPO = f"{API}/repos/ducthangho/tra-luat"
BIEN_TOKEN = ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")


JSON_OK = "JSON_OK"   # dau hieu dac biet: object JSON dau tien trong output cua buoc co khoa cap ngoai `ok` == True
# "CUOI:<regex>": dong TONG/TỔNG CUOI CUNG cua buoc phai khop (bo con trong cung buoc cung in "TỔNG: ĐẠT" — chi dong cuoi la tong ket).
# "KHONG:<regex>": KHONG dong nao cua buoc duoc khop (vd mot bo con ĐỎ trong ci_dang_ky_test).
TL_SELFTEST = "== tl selftest"   # buoc tl selftest: than lenh la khoi bash dai, nhan dien bang dau hieu cua chinh no
TL_SELFTEST_PATS = [r"^== tl selftest (\d+)/\1 ==$", r'^\{"ok": true, "status": "pass", "name": "tl-selftest", "returncode": 0']

# (tien to ten job, [(chuoi nhan dien BUOC trong than lenh `run`, [regex dau hieu duong BAT BUOC trong output buoc ay])])
LUAT = [
    ("chuan-bi", [("ops/ci_duong_nhanh.py", [r"^che_do=(day_du|duong_nhanh)$"])]),
    ("gate-cong-cu-gop", [("ops/cong_cu_test.py --gop", [r"^SỐ LIỆU GOM: ca=(\d+) · đột biến=(\d+) · lỗi đột biến=0$"])]),
    ("gate-cong-cu (", [("ops/cong_cu.py kiem-tra", [r"^cong_cu_test: (\d+)/\1 đạt;", r"^MẢNH \d+/\d+: (\d+)/\1 đột biến bán kính 1"])]),
    ("gate-nhanh-manh", [("ops/nhanh_don_duoc_test.py", [r"^targeted_mutant_gate MANH \d+/\d+: rc=0 · passed (\d+)/\1$"])]),
    ("gate-nhanh-gop", [("--gop-dich", [r"^targeted_mutant_gate: DAT"])]),
    # v2 (phien dieu phoi #1206, 17-11-2026, ho so land #1353): #1343 tach gate-packet-loop thanh 16 MANH + job GOM. Moi manh: TONG DAT
    # va dong MANH tu khai rc=0 voi N/N ca; job gom: "GOM: ĐẠT · 16 mảnh". Luat manh dung TRUOC luat gom (tien to dai hon truoc).
    ("gate-packet-loop-manh", [(".claude/dev/packet_loop_test_manh.py", ["CUOI:^TỔNG: ĐẠT$", r"^MẢNH: ca \d+/16 · .* · (\d+)/\1 ca · .*· rc=0$"])]),
    ("gate-packet-loop (", [("packet_loop_test_manh.py --gom", [r"^GOM: ĐẠT · 16 mảnh · \d+ ca bắt buộc"])]),
    ("gate-ops", [
        ("ops/ci_duong_nhanh_test.py", ["CUOI:^TONG: DAT$"]),
        ("ops/bien_nhan_v2_test.py", [r"^bien_nhan_v2_test: (\d+)/\1 ca đạt", "CUOI:^TỔNG: ĐẠT$"]),
        ("ops/chay_lease_publish_test.sh", [r"^lease_publish: (\d+)/\1 đạt; đã chạy=\1, bỏ qua=0$"]),
        ("scripts/don-nhanh_test.ps1", [r"^don-nhanh: (\d+)/\1 dat$"]),
        (".claude/dev/gate_lifecycle_test.py", [r"^gate lifecycle tests: (\d+)/\1 ca QUA \(bo qua 0, hong 0\)$"]),
    ]),
    ("gate-registry", [(".claude/dev/ci_dang_ky_test.py --chay", ["CUOI:^TỔNG: ĐẠT$", r"KHONG:^CI_DANG_KY \S+: ĐỎ"])]),
    ("gate (", [
        (".claude/dev/codex_cred_test.py", ["CUOI:^TỔNG: ĐẠT$"]),
        (".claude/dev/idiom_py_test.py", ["CUOI:^TỔNG: ĐẠT$"]),
        (".githooks/eol_policy_test.py", [r"^(\d+)/\1 dat$"]),
        (".githooks/pre_push_test.py", [r"^(\d+)/\1 dat$"]),
        (".githooks/eol_policy.py --all --json", [JSON_OK]),
        (".github/checks/bundle_fragment_check.py --json", [JSON_OK]),
        ("scripts/gen_instructions.py --selftest", [r"^== gen_instructions selftest (\d+)/\1 ==$"]),
        ("scripts/tl_core/command_registry_test.py", [r"^OK$"]),
        (TL_SELFTEST, TL_SELFTEST_PATS),
        ("scripts/tl.py workflow-audit --strict --json", [JSON_OK]),
        ("scripts/tl.py golden-test --json", [JSON_OK]),
        ("scripts/tl.py doc-claims-check --strict --json", [JSON_OK]),
        ("scripts/tl.py determinism-audit --strict --json", [JSON_OK]),
        (".github/checks/ci_phamvi.py --kiem-bam", [r"^OK ci_phamvi"]),
        (".github/checks/ci_phamvi_test.py", [r"^== ci_phamvi_test (\d+)/\1 ==$"]),
        ("scripts/tl.py release-check --full --json", [JSON_OK]),
        ("scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json", [JSON_OK]),
        ("scripts/tl.py release-bundle --out dist/a.zip", [r"^bundle sha256 = [0-9a-f]{64}$"]),
    ]),
    ("launcher (", [("launcher_test.py", [r"^(\d+)/\1 ca DA CHAY QUA", r"^DOT BIEN: (\d+)/\1 dat"])]),
]


def buoc(b):
    """Tach log job thanh cac buoc `##[group]Run`: lenh = dong dau + cac dong echo (mau 36;1m), ra = output con lai."""
    out, cur = [], None
    for l in b.decode("utf-8", "replace").splitlines():
        l = re.sub(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l).rstrip("\r")
        if l.startswith("##[group]Run "):
            cur = {"lenh": [l[13:]], "ra": []}
            out.append(cur)
        elif cur is None:
            continue
        elif "\x1b[36;1m" in l:
            cur["lenh"].append(re.sub(r"\x1b\[[0-9;]*m", "", l))
        elif not l.startswith("##["):
            cur["ra"].append(l)
    return out


def json_ok(ra):
    txt = "\n".join(ra)
    for m in re.finditer(r"^\{", txt, re.M):
        try:
            obj = json.JSONDecoder().raw_decode(txt[m.start():])[0]
        except ValueError:
            continue
        return isinstance(obj, dict) and obj.get("ok") is True
    return False


def khop(pat, ra):
    if pat.startswith("CUOI:"):
        tong = [l.strip() for l in ra if re.match(r"^(TỔNG|TONG):", l)]
        return tong[-1] if tong and re.search(pat[5:], tong[-1]) else None
    if pat.startswith("KHONG:"):
        xau = next((l for l in ra if re.search(pat[6:], l)), None)
        return None if xau else f"khong co /{pat[6:]}/"
    if pat == JSON_OK:
        return "ok:true" if json_ok(ra) else None
    return next((l for l in ra if re.search(pat, l)), None)


def dem_duong(pat, dong):
    if pat == JSON_OK or pat.startswith("KHONG:"):
        return True
    mau = pat[5:] if pat.startswith("CUOI:") else pat
    nhom = re.search(mau, dong).groups()
    return all(any(int(c) for c in so) for so in nhom if so and so.isdecimal())


def tim_buoc(ds, nhan):
    if nhan == TL_SELFTEST:
        return [b for b in ds if any(x.strip().startswith("python scripts/tl.py --selftest") or "tl.py --selftest" in x for x in b["lenh"])
                and any(re.search(TL_SELFTEST_PATS[0], l) for l in b["ra"])]
    return [b for b in ds if any(nhan in x for x in b["lenh"])]


def danh_gia(ten, ds):
    for tien_to, buoc_luat in LUAT:
        if not ten.startswith(tien_to):
            continue
        bang = []
        for nhan, pats in buoc_luat:
            bs = tim_buoc(ds, nhan)
            if not bs:
                return "not_measured", f"thieu buoc [{nhan}]"
            for p in pats:
                m = next((x for x in (khop(p, b["ra"]) for b in bs) if x is not None and x.strip()), None)
                if m is None:
                    return "not_measured", f"buoc [{nhan}] thieu dau hieu duong /{p}/"
                if not dem_duong(p, m):
                    return "not_measured", f"buoc [{nhan}] co dem bang 0 /{p}/"
                bang.append(f"[{nhan[:40]}] {m.strip()[:90]}")
        return "passed", " | ".join(bang)
    return "not_measured", "khong co luat cho loai job nay"


def am(ds, nhan):
    """Phan chung: xoa dau hieu duong CHI cua buoc `nhan` (cac buoc khac giu nguyen)."""
    for _, buoc_luat in LUAT:
        for n, pats in buoc_luat:
            if n == nhan:
                for b in tim_buoc(ds, n):
                    b["ra"] = [l for l in b["ra"] if not any(p != JSON_OK and not p.startswith("KHONG:") and re.search(p.split(":", 1)[1] if p.startswith("CUOI:") else p, l) for p in pats)]
                    if JSON_OK in pats:
                        b["ra"] = [l.replace('"ok": true', '"ok": false') for l in b["ra"]]
                return ds
    raise SystemExit(f"khong co buoc {nhan!r} trong LUAT")


def sinh(run_id, attempt, ra=None, am_buoc=None, *, goi=None):
    if not all(isinstance(n, str) and re.fullmatch(r"[1-9][0-9]*", n) for n in (run_id, attempt)):
        print("run va attempt phai la so nguyen duong dang thap phan chuan", file=sys.stderr)
        return 2
    if (ra is None) == (am_buoc is None):
        print("can dung mot trong --out va --am-buoc", file=sys.stderr)
        return 2
    am_job = None
    if am_buoc is not None:
        if not (isinstance(am_buoc, (tuple, list)) and len(am_buoc) == 2
                and all(isinstance(x, str) and str.__len__(x) for x in am_buoc)):
            print("--am-buoc can hai chuoi khong rong", file=sys.stderr)
            return 2
        am_job, am_buoc = am_buoc
    else:
        try:
            ra = fspath(ra)
        except Exception:
            # __fspath__ la ma cua ben goi va co the nem loi khi chuyen doi.
            ra = None
        if not isinstance(ra, str) or not str.__len__(ra):
            print("--out can duong dan dang chuoi khong rong", file=sys.stderr)
            return 2
        ra = Path(ra)
    if goi is None:
        if not any(os.environ.get(k) for k in BIEN_TOKEN):
            print("thieu token GitHub", file=sys.stderr)
            return 2
        goi = goi_that

    repo = REPO
    run_url = f"{repo}/actions/runs/{run_id}"
    run, _ = lay_json(goi, run_url)
    trang = lay_trang(goi, f"{run_url}/attempts/{attempt}/jobs", "jobs")
    if not trang["du"]:
        print("danh sach job khong du", file=sys.stderr)
        return 3
    jobs = trang["jobs"]
    kq, out = [], [f"# Danh gia Gate output run {run_id} attempt {attempt} head {run['head_sha']} — luat dau hieu duong THEO BUOC"
                   f" (danh_gia_gate.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})", ""]
    for j in sorted(jobs, key=lambda j: (j["name"], j["id"])):
        if am_job is not None and not j["name"].startswith(am_job):
            continue
        if j["conclusion"] == "skipped":
            # v3 (connector P2 r4629096903, PR #1419): job skipped KHONG duoc bien mat khoi kq — neu khong, moc tong ra passed chi
            # tu cac job con lai du gate chinh khong chay. Skipped => not_measured; muon mien phai co waiver rieng cua chu kho.
            kq.append("not_measured")
            out.append(f"JOB {j['id']} {j['name']}: skipped -> not_measured (khong suy pass)")
            continue
        b = lay(goi, f"{repo}/actions/jobs/{j['id']}/logs")
        ds = buoc(b)
        if am_job is not None:
            ds = am(ds, am_buoc)
        tt, ct = danh_gia(j["name"], ds)
        if j["conclusion"] != "success":
            tt, ct = "failed", f"conclusion={j['conclusion']}"
        kq.append(tt)
        out.append(f"JOB {j['id']} {j['name']} [{','.join(j['labels'])}] conclusion={j['conclusion']} log_sha256={hashlib.sha256(b).hexdigest()} -> {tt}: {ct}")
    moc = "passed" if kq and all(x == "passed" for x in kq) else ("failed" if "failed" in kq else "not_measured")
    out += ["", f"MOC_GATE_OUTPUT: {moc} ({kq.count('passed')}/{len(kq)} job co dau hieu duong)"]
    if am_job is not None:
        print(out[-1])
        return 0 if moc != "passed" else 1
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
    print(out[-1])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    lenh = ap.add_subparsers(dest="lenh", required=True)
    tao = lenh.add_parser("sinh")
    tao.add_argument("--run", required=True)
    tao.add_argument("--attempt", required=True)
    cach = tao.add_mutually_exclusive_group(required=True)
    cach.add_argument("--out", type=Path)
    cach.add_argument("--am-buoc", nargs=2, metavar=("TIEN_TO_JOB", "CHUOI_BUOC"))
    args = ap.parse_args(argv)
    return sinh(args.run, args.attempt, args.out, args.am_buoc)


if __name__ == "__main__":
    sys.exit(main())
