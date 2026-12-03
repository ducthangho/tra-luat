"""Ca offline và tự kiểm ma trận nghiệm thu wp1473 r2, đợt A."""
import ast
import builtins
from contextlib import redirect_stderr, redirect_stdout
from functools import partial
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import ci_provenance as cp

OPS = Path(__file__).resolve().parent
ROOT = OPS.parent
BO_SINH = OPS / "danh_gia_gate.py"
V3 = OPS / "land/pr1378-wp1319-provenance/danh_gia_gate.py"
SPEC = OPS / "specs/wp1473-r2.md"
SPEC_SHA = "1b2629136a6dd30711c9c65c55158c8184d952fc8b7afd1614c11c15ae46392a"
SO_DK = ROOT / ".claude/dev/ci_dang_ky_test.py"
TEN_TEST = "ops/danh_gia_gate_test.py"
DAU_RUN = "https://api.github.com/repos/ducthangho/tra-luat/actions/runs/41"
DAU_JOB = "https://api.github.com/repos/ducthangho/tra-luat/actions/jobs/"
HEAD = "a" * 40


def bam(data):
    return hashlib.sha256(data).hexdigest()


def nap(path, ten):
    spec = importlib.util.spec_from_file_location(ten, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nap_v3():
    byte = V3.read_bytes()
    if bam(byte) != "0ea9a5e9b5a663ea6050a934b6116b1d8fcc51b23207510fe9cd056342058faf":
        raise ValueError("băm bộ sinh tham chiếu v3 lệch")

    def nhap(ten, *args, **kwargs):
        # v3 đọc GITHUB_PAT ngay khi nạp; fixture chỉ có môi trường rỗng.
        return SimpleNamespace(environ={}) if ten == "os" else builtins.__import__(ten, *args, **kwargs)

    mod = SimpleNamespace(__file__=str(V3), __name__="wp1473_v3",
                          __builtins__=dict(vars(builtins), __import__=nhap))
    exec(compile(byte, str(V3), "exec"), vars(mod))
    return mod


class TinHieuChotCa(AssertionError):
    """Chỉ được phát khi hậu điều của đúng ca đích trượt."""


def doi(ten, dung, chi_tiet):
    if not dung:
        raise TinHieuChotCa(ten, chi_tiet)


def job(so, ten="chuan-bi", kl="success"):
    return {"id": so, "name": ten, "conclusion": kl, "labels": ["ubuntu-latest"]}


def log(*buoc):
    return "".join(f"##[group]Run {nhan}\n{ra}\n##[endgroup]\n" for nhan, ra in buoc).encode()


LOG_CHUAN = log(("python ops/ci_duong_nhanh.py", "che_do=day_du"))


class RestGia:
    def __init__(self, jobs=(), *, trang=None, logs=None):
        self.trang = {1: (len(jobs), list(jobs))} if trang is None else trang
        self.logs = {} if logs is None else logs
        self.goi = []

    def __call__(self, url):
        self.goi.append(url)
        if url == DAU_RUN:
            data = {"run_attempt": 2, "head_sha": HEAD}
        elif url == DAU_RUN + "/jobs?per_page=100&page=1":
            data = {"total_count": 1, "jobs": [job(22)]}
        elif url == DAU_RUN + "/attempts/2/jobs?per_page=100&page=1":
            data = {"total_count": 1, "jobs": [job(22)]}
        elif m := re.fullmatch(re.escape(DAU_RUN) + r"/attempts/1/jobs\?per_page=100&page=(\d+)", url):
            tong, jobs = self.trang[int(m[1])]
            data = {"total_count": tong, "jobs": jobs}
        elif m := re.fullmatch(re.escape(DAU_JOB) + r"(\d+)/logs", url):
            return 200, self.logs.get(int(m[1]), LOG_CHUAN)
        else:
            raise ValueError(f"REST ngoài fixture: {url}")
        return 200, json.dumps(data).encode()


def sinh(mod, tmp, rest, *args):
    ra = tmp / "out.txt"
    rc = cli(mod, rest, *args, "--out", str(ra))
    if rc != 0:
        raise RuntimeError(f"fixture sinh hỏng: rc={rc}")
    return ra.read_bytes()


def cli(mod, rest, *args, run="41", attempt="1"):
    with patch.object(mod, "sinh", partial(mod.sinh, goi=rest)):
        return mod.main(["sinh", "--run", run, "--attempt", attempt, *args])


# Dữ liệu dương viết riêng, phủ mọi bước và mẫu LUAT v3.
BUOC_GATE = (
    (".claude/dev/codex_cred_test.py", "TỔNG: ĐẠT"),
    (".claude/dev/idiom_py_test.py", "TỔNG: ĐẠT"),
    (".githooks/eol_policy_test.py", "5/5 dat"),
    (".githooks/pre_push_test.py", "5/5 dat"),
    (".githooks/eol_policy.py --all --json", '{"ok": true}'),
    (".github/checks/bundle_fragment_check.py --json", '{"ok": true}'),
    ("scripts/gen_instructions.py --selftest", "== gen_instructions selftest 5/5 =="),
    ("scripts/tl_core/command_registry_test.py", "OK"),
    ("python scripts/tl.py --selftest", '== tl selftest 5/5 ==\n{"ok": true, "status": "pass", "name": "tl-selftest", "returncode": 0}'),
    ("scripts/tl.py workflow-audit --strict --json", '{"ok": true}'),
    ("scripts/tl.py golden-test --json", '{"ok": true}'),
    ("scripts/tl.py doc-claims-check --strict --json", '{"ok": true}'),
    ("scripts/tl.py determinism-audit --strict --json", '{"ok": true}'),
    (".github/checks/ci_phamvi.py --kiem-bam", "OK ci_phamvi"),
    (".github/checks/ci_phamvi_test.py", "== ci_phamvi_test 5/5 =="),
    ("scripts/tl.py release-check --full --json", '{"ok": true}'),
    ("scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json", '{"ok": true}'),
    ("scripts/tl.py release-bundle --out dist/a.zip", "bundle sha256 = " + "f" * 64),
)
GATE = "gate (ubuntu-latest)"
GOP = "gate-cong-cu-gop (ubuntu-latest)"
GOP_BUOC = "ops/cong_cu_test.py --gop"
CONG_CU = "gate-cong-cu (ubuntu-latest)"
CONG_CU_BUOC = "ops/cong_cu.py kiem-tra"
LOG_DAY_DU = (
    ("chuan-bi", LOG_CHUAN),
    (GOP, log((GOP_BUOC, "SỐ LIỆU GOM: ca=5 · đột biến=8 · lỗi đột biến=0"))),
    (CONG_CU, log((CONG_CU_BUOC, "cong_cu_test: 5/5 đạt;\nMẢNH 1/8: 5/5 đột biến bán kính 1"))),
    ("gate-nhanh-manh (ubuntu-latest)", log(("ops/nhanh_don_duoc_test.py", "targeted_mutant_gate MANH 1/8: rc=0 · passed 5/5"))),
    ("gate-nhanh-gop (ubuntu-latest)", log(("--gop-dich", "targeted_mutant_gate: DAT"))),
    ("gate-packet-loop-manh (ubuntu-latest)", log((".claude/dev/packet_loop_test_manh.py", "TỔNG: ĐẠT\nMẢNH: ca 1/16 · buoc · 5/5 ca · xong · rc=0"))),
    ("gate-packet-loop (ubuntu-latest)", log(("packet_loop_test_manh.py --gom", "GOM: ĐẠT · 16 mảnh · 5 ca bắt buộc"))),
    ("gate-ops (ubuntu-latest)", log(
        ("ops/ci_duong_nhanh_test.py", "TONG: DAT"),
        ("ops/bien_nhan_v2_test.py", "bien_nhan_v2_test: 5/5 ca đạt\nTỔNG: ĐẠT"),
        ("ops/chay_lease_publish_test.sh", "lease_publish: 5/5 đạt; đã chạy=5, bỏ qua=0"),
        ("scripts/don-nhanh_test.ps1", "don-nhanh: 5/5 dat"),
        (".claude/dev/gate_lifecycle_test.py", "gate lifecycle tests: 5/5 ca QUA (bo qua 0, hong 0)"),
    )),
    ("gate-registry (ubuntu-latest)", log((".claude/dev/ci_dang_ky_test.py --chay", "TỔNG: ĐẠT"))),
    (GATE, log(*BUOC_GATE)),
    ("launcher (ubuntu-latest)", log(("launcher_test.py", "5/5 ca DA CHAY QUA\nDOT BIEN: 5/5 dat"))),
)


def rest_day_du():
    jobs = [job(i, ten) for i, (ten, _) in enumerate(LOG_DAY_DU, 1)]
    return RestGia(jobs, logs={i: byte for i, (_, byte) in enumerate(LOG_DAY_DU, 1)})


def doi_buoc(nhan, ra):
    return tuple((n, ra if n == nhan else r) for n, r in BUOC_GATE)


def danh_gia(mod, ten, *buoc):
    return mod.danh_gia(ten, mod.buoc(log(*buoc)))


def ca_dem_moi_nhom(mod, reg, tmp):
    ca = (
        (GATE, doi_buoc(".githooks/eol_policy_test.py", "0/0 dat")),
        (GATE, doi_buoc("scripts/gen_instructions.py --selftest", "== gen_instructions selftest 0/0 ==")),
        ("gate-ops", (
            ("ops/ci_duong_nhanh_test.py", "TONG: DAT"),
            ("ops/bien_nhan_v2_test.py", "bien_nhan_v2_test: 5/5 ca đạt\nTỔNG: ĐẠT"),
            ("ops/chay_lease_publish_test.sh", "lease_publish: 0/0 đạt; đã chạy=0, bỏ qua=0"),
            ("scripts/don-nhanh_test.ps1", "don-nhanh: 5/5 dat"),
            (".claude/dev/gate_lifecycle_test.py", "gate lifecycle tests: 5/5 ca QUA (bo qua 0, hong 0)"),
        )),
        (GOP, ((GOP_BUOC, "SỐ LIỆU GOM: ca=5 · đột biến=0 · lỗi đột biến=0"),)),
    )
    for ten, buoc in ca:
        tt, ct = danh_gia(mod, ten, *buoc)
        doi("ca_dem_moi_nhom", tt == "not_measured" and "co dem bang 0" in ct, ct)


def ca_dong_dau(mod, reg, tmp):
    tt, ct = danh_gia(mod, GATE, *doi_buoc(".githooks/eol_policy_test.py", "0/0 dat\n5/5 dat"))
    doi("ca_dong_dau", tt == "not_measured" and "co dem bang 0" in ct, ct)


def ca_xuyen_buoc(mod, reg, tmp):
    buoc = list(doi_buoc(".githooks/eol_policy_test.py", "0/0 dat"))
    buoc.append((".githooks/eol_policy_test.py", "5/5 dat"))
    tt, ct = danh_gia(mod, GATE, *buoc)
    doi("ca_xuyen_buoc", tt == "not_measured" and "co dem bang 0" in ct, ct)


def ca_selftest_dem(mod, reg, tmp):
    nhan, ra = BUOC_GATE[8]
    tt, ct = danh_gia(mod, GATE, *doi_buoc(nhan, ra.replace("5/5", "0/0")))
    doi("ca_selftest_dem", tt == "not_measured" and "co dem bang 0" in ct, ct)


def ca_so_ngoai_nhom(mod, reg, tmp):
    tt, ct = danh_gia(mod, CONG_CU, (CONG_CU_BUOC, "cong_cu_test: 5/5 đạt;\nMẢNH 0/8: 5/5 đột biến bán kính 1"))
    doi("ca_so_ngoai_nhom", tt == "passed", ct)


def ca_job_attempt(mod, reg, tmp):
    rest = RestGia([job(11)])
    data = sinh(mod, tmp, rest)
    doi("ca_job_attempt", b"\nJOB 11 " in data and b"\nJOB 22 " not in data
        and DAU_RUN + "/attempts/1/jobs?per_page=100&page=1" in rest.goi, rest.goi)


def ca_header_attempt(mod, reg, tmp):
    data = sinh(mod, tmp, RestGia([job(11)]))
    doi("ca_header_attempt", data.startswith(b"# Danh gia Gate output run 41 attempt 1 head "), data[:100])


def ca_du_trang(mod, reg, tmp):
    jobs = [job(i, kl="skipped") for i in range(1, 104)]
    data = sinh(mod, tmp, RestGia(trang={1: (103, jobs[:100]), 2: (103, jobs[100:])}))
    ids = {int(i) for i in re.findall(rb"^JOB (\d+) ", data, re.M)}
    doi("ca_du_trang", data.count(b"\nJOB ") == 103 and ids == set(range(1, 104)), len(ids))


def ca_trang_thieu(mod, reg, tmp):
    ra = tmp / "out.txt"
    jobs = [job(i, kl="skipped") for i in range(1, 102)]
    for trang in ({1: (100, jobs[:100]), 2: (100, jobs[100:])},
                  {1: (100, jobs[:100]), 2: (100, [jobs[99]])}):
        rc = cli(mod, RestGia(trang=trang), "--out", str(ra))
        doi("ca_trang_thieu", rc == 3 and not ra.exists(), (rc, ra.exists()))


def than(data):
    return data.partition(b"\n")[2]


THAN_XEP = (
    "\nJOB 2 a: skipped -> not_measured (khong suy pass)\n"
    "JOB 3 a: skipped -> not_measured (khong suy pass)\n"
    "JOB 1 b: skipped -> not_measured (khong suy pass)\n"
    "\nMOC_GATE_OUTPUT: not_measured (0/3 job co dau hieu duong)\n"
).encode()


def ca_xep_job(mod, reg, tmp):
    rest = RestGia([job(1, "b", "skipped"), job(3, "a", "skipped"), job(2, "a", "skipped")])
    data = than(sinh(mod, tmp, rest))
    doi("ca_xep_job", data == THAN_XEP, data)


def ca_byte_utf8(mod, reg, tmp):
    data = sinh(mod, tmp, RestGia([job(3, "đã bỏ qua", "skipped")]))
    mong = ("\nJOB 3 đã bỏ qua: skipped -> not_measured (khong suy pass)\n"
            "\nMOC_GATE_OUTPUT: not_measured (0/1 job co dau hieu duong)\n").encode("utf-8")
    doi("ca_byte_utf8", b"\r" not in data and than(data) == mong, data)


def ca_bam_ban_sao(mod, reg, tmp):
    tep = Path(mod.__file__)
    lenh = ("import sys; from pathlib import Path; "
            "from danh_gia_gate_test import nap, sinh, RestGia, job; "
            "sinh(nap(Path(sys.argv[1]), 'wp1473_ban_sao'), Path(sys.argv[2]), RestGia([job(11)]))")
    env = {k: os.environ[k] for k in ("HOME", "USERPROFILE", "APPDATA", "SystemRoot") if k in os.environ}
    env["PYTHONPATH"] = str(OPS)
    kq = subprocess.run([sys.executable, "-B", "-c", lenh, str(tep), str(tmp)],
                        cwd=tmp, env=env, capture_output=True)
    if kq.returncode != 0:
        raise RuntimeError(f"bộ sinh trong scratch: rc={kq.returncode}: {kq.stderr.decode(errors='replace')}")
    data = (tmp / "out.txt").read_bytes()
    doi("ca_bam_ban_sao", tep.parent == tmp and data.split(b"\n", 1)[0].endswith(
        f"(danh_gia_gate.py sha256 {bam(tep.read_bytes())})".encode()), data[:240])


def ca_tao_thu_muc(mod, reg, tmp):
    ra = tmp / "a" / "b" / "out.txt"
    try:
        rc = cli(mod, RestGia([job(11)]), "--out", str(ra))
    except FileNotFoundError as exc:
        if Path(exc.filename) != ra or ra.parent.exists():
            raise
        doi("ca_tao_thu_muc", False, "chưa tạo thư mục cha của --out")
    doi("ca_tao_thu_muc", rc == 0 and ra.is_file(), rc)


def nut_ast(mod):
    return list(ast.walk(ast.parse(Path(mod.__file__).read_bytes())))


def ca_http_chung(mod, reg, tmp):
    nhap_urllib = any(
        isinstance(n, ast.Import) and any(x.name.split(".")[0] == "urllib" for x in n.names)
        or isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "urllib"
        for n in nut_ast(mod)
    )
    doi("ca_http_chung", mod.goi_that is cp.goi_that and not nhap_urllib, "HTTP phải dùng ci_provenance.goi_that")
    for bien in ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN"):
        rest = RestGia([job(11)])
        token = f"fixture-{bien}"
        env = SimpleNamespace(environ={bien: token})
        ra = tmp / f"{bien}.txt"

        def mo(yeu_cau, *, timeout):
            doi("ca_http_chung", yeu_cau.get_header("Authorization") == f"Bearer {token}", bien)
            status, data = rest(yeu_cau.full_url)
            tra_loi = io.BytesIO(data)
            tra_loi.status = status
            return tra_loi

        with patch.object(mod, "os", env), patch.object(cp, "os", env), \
                patch.object(cp.urllib.request, "build_opener", return_value=SimpleNamespace(open=mo)), \
                patch.object(cp.urllib.request, "urlopen", side_effect=AssertionError("HTTP ngoài fixture")):
            rc = mod.main(["sinh", "--run", "41", "--attempt", "1", "--out", str(ra)])
        doi("ca_http_chung", rc == 0 and rest.goi[0:1] == [DAU_RUN] and ra.is_file(), (bien, rc, rest.goi))


def ca_thieu_token(mod, reg, tmp):
    rest = RestGia([job(11)])
    ra = tmp / "out.txt"
    with patch.object(mod, "os", SimpleNamespace(environ={})), patch.object(mod, "goi_that", rest):
        rc = mod.main(["sinh", "--run", "41", "--attempt", "1", "--out", str(ra)])
    doi("ca_thieu_token", rc == 2 and not rest.goi and not ra.exists(), (rc, rest.goi))


def ca_id_chuan(mod, reg, tmp):
    for sai in (None, True, 41, b"41"):
        for run, attempt in ((sai, "1"), ("41", sai)):
            gia = RestGia([job(11)])
            ra = tmp / "khong-ghi" / "out.txt"
            rc = mod.sinh(run, attempt, ra, goi=gia)
            doi("ca_id_chuan", rc == 2 and not gia.goi and not ra.parent.exists(), (run, attempt, rc))
    for sai in ("0", "0005", "01", "abc", "5\n"):
        for run, attempt in ((sai, "1"), ("41", sai)):
            # Cho đột biến đi hết đường thành công nếu lỡ nhận đầu vào sai.
            def rest(url):
                url = url.replace(f"/runs/{run}", "/runs/41", 1)
                url = url.replace(f"/attempts/{attempt}/", "/attempts/1/", 1)
                return gia(url)

            gia = RestGia([job(11)])
            ra = tmp / "out.txt"
            rc = cli(mod, rest, "--out", str(ra), run=run, attempt=attempt)
            doi("ca_id_chuan", rc == 2 and not gia.goi and not ra.exists(), (run, attempt, rc))


def ca_doc_danh_gia(mod, reg, tmp):
    from gate_output_doi_chieu import doc_danh_gia

    kq, loi = doc_danh_gia(sinh(mod, tmp, rest_day_du()))
    n = len(LOG_DAY_DU)
    doi("ca_doc_danh_gia", not loi and kq is not None and kq["moc"] == ("passed", n, n)
        and set(kq["jobs"]) == set(range(1, n + 1))
        and all(j["tt"] == "passed" for j in kq["jobs"].values()), (loi, kq))


def ca_hoi_quy_v3(mod, reg, tmp):
    v3 = nap_v3()
    rest = rest_day_du()

    def raw(url):
        if url == "actions/runs/41/jobs?per_page=100":
            return json.dumps({"jobs": rest.trang[1][1]}).encode()
        return rest("https://api.github.com/repos/ducthangho/tra-luat/" + url)[1]

    ra = tmp / "v3.txt"
    with patch.object(v3, "raw", raw), patch.object(sys, "argv", ["danh_gia_gate.py", "41", str(ra)]):
        rc = v3.main()
    if rc != 0:
        raise RuntimeError(f"fixture v3 hỏng: rc={rc}")
    # v3 ghi qua text mode, nên Windows dịch LF thành CRLF.
    mong = than(ra.read_text(encoding="utf-8").encode("utf-8"))
    doi("ca_hoi_quy_v3", than(sinh(mod, tmp, rest_day_du())) == mong, "thân tệp lệch v3")


def ca_skipped(mod, reg, tmp):
    rest = RestGia([job(1), job(2, "gate-ops", "skipped")])
    data = sinh(mod, tmp, rest)
    doi("ca_skipped", b"\nJOB 2 gate-ops: skipped -> not_measured (khong suy pass)\n" in data
        and b"MOC_GATE_OUTPUT: not_measured (1/2 job co dau hieu duong)\n" in data
        and DAU_JOB + "2/logs" not in rest.goi, data)


def ca_am_buoc(mod, reg, tmp):
    rest = rest_day_du()
    for nhan, rc_mong, moc in ((".claude/dev/codex_cred_test.py", 0, "not_measured (0/1"),
                              ("ops/ci_duong_nhanh.py", 1, "passed (1/1")):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            rc = cli(mod, rest, "--am-buoc", "gate (", nhan)
        doi("ca_am_buoc", rc == rc_mong and f"MOC_GATE_OUTPUT: {moc}" in stdout.getvalue(),
            (nhan, rc, stdout.getvalue()))
    rest = RestGia([job(11)])
    nhan = ".claude/dev/codex_cred_test.py"
    rc = cli(mod, rest, "--am-buoc", "", nhan)
    doi("ca_am_buoc", rc == 2 and not rest.goi, rc)
    ra = tmp / "khong-ghi" / "out.txt"
    rc = mod.sinh("41", "1", ra, ("", nhan), goi=rest)
    doi("ca_am_buoc", rc == 2 and not rest.goi and not ra.parent.exists(), rc)


def ca_dau_vao_truc_tiep(mod, reg, tmp):
    class DuongDan:
        def __init__(self, gia_tri):
            self.gia_tri = gia_tri

        def __fspath__(self):
            if isinstance(self.gia_tri, Exception):
                raise self.gia_tri
            return self.gia_tri

    class KhongPhaiCap:
        def __bool__(self):
            raise AssertionError("khong duoc thu truthiness")

    ra = tmp / "khong-ghi" / "out.txt"
    cap = ("gate (", ".claude/dev/codex_cred_test.py")
    sai = [
        ("ca hai che do", ra, cap),
        ("thieu che do", None, None),
        ("ca hai che do rong", "", []),
        ("tep rong", "", None),
        ("tep bytes", b"out.txt", None),
        ("tep bool", False, None),
        ("tep so", 1, None),
        ("tep vat la", KhongPhaiCap(), None),
        ("PathLike rong", DuongDan(""), None),
        ("PathLike bytes", DuongDan(b"out.txt"), None),
        ("PathLike sai kieu", DuongDan(1), None),
        ("PathLike nem loi", DuongDan(RuntimeError("fixture")), None),
        ("cap vat la", None, KhongPhaiCap()),
        ("cap so", None, 1),
        ("cap chuoi", None, "ab"),
        ("cap dict", None, {0: cap[0], 1: cap[1]}),
        ("cap rong", None, []),
        ("cap thieu", None, cap[:1]),
        ("cap thua", None, (*cap, "thua")),
        ("job rong", None, ("", cap[1])),
        ("buoc rong", None, (cap[0], "")),
        ("job sai kieu", None, (True, cap[1])),
        ("buoc sai kieu", None, (cap[0], b"buoc")),
    ]
    truoc = set(tmp.iterdir())
    for ten, tep, am in sai:
        for tiem in (True, False):
            rest = rest_day_du()
            moi_truong = Mock()
            moi_truong.get.return_value = "token-gia"
            with patch.object(mod, "os", SimpleNamespace(environ=moi_truong)), patch.object(mod, "goi_that", rest):
                rc = mod.sinh("41", "1", tep, am, goi=rest if tiem else None)
            doi("ca_dau_vao_truc_tiep", rc == 2 and not rest.goi and not moi_truong.mock_calls
                and set(tmp.iterdir()) == truoc, (ten, tiem, rc, rest.goi, moi_truong.mock_calls))

    for tep in (str(ra), ra, DuongDan(str(ra))):
        rc = mod.sinh("41", "1", tep, goi=RestGia([job(11)]))
        doi("ca_dau_vao_truc_tiep", rc == 0 and ra.is_file(), (type(tep), rc))
        ra.unlink()
    for am in (cap, list(cap)):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            rc = mod.sinh("41", "1", am_buoc=am, goi=rest_day_du())
        doi("ca_dau_vao_truc_tiep", rc == 0 and "not_measured (0/1" in stdout.getvalue()
            and not ra.exists(), (am, rc, stdout.getvalue()))


def ca_dang_ky(mod, reg, tmp):
    loi, _, _ = reg.kiem()
    thieu = f"test sống chưa đăng ký: {TEN_TEST}"
    loi_khac = [x for x in loi if x != thieu]
    if loi_khac:
        raise RuntimeError(f"sổ đăng ký có lỗi ngoài ca: {loi_khac}")
    doi("ca_dang_ky", not loi and TEN_TEST in reg.MOI, loi)
    mau = reg.MOI[TEN_TEST]
    hoan = "A.c17: CHƯA ĐO ĐƯỢC (hoãn sang C.c15)\n"
    xanh = "CA: 27/27 dat\nDOT BIEN: 30/30 bi giet dung ly do\nDOI CHUNG: 1/1 dat\nTONG: DAT\n"
    for stdout in (xanh, hoan + xanh):
        doi("ca_dang_ky", reg.bang_chung_xanh(stdout, mau), stdout)
    for stdout in ("TONG: DO\n" + xanh, "noise\n" + xanh, hoan * 2 + xanh,
                   hoan.replace("C.c15", "C.c16") + xanh, xanh.replace("27/27", "26/27"),
                   xanh.replace("30/30", "0/0"), xanh.replace("TONG: DAT", "TONG: DO"), xanh + "noise\n"):
        doi("ca_dang_ky", not reg.bang_chung_xanh(stdout, mau), stdout)


def ca_ham_chung(mod, reg, tmp):
    ten = ("lay", "lay_json", "lay_trang")
    ham = {n.name for n in nut_ast(mod) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    doi("ca_ham_chung", not ham.intersection(ten)
        and all(getattr(mod, t) is getattr(cp, t) for t in ten), "hàm REST lệch đối tượng")


def ca_luat_v3(mod, reg, tmp):
    doi("ca_luat_v3", mod.LUAT == nap_v3().LUAT, "LUAT lệch v3")


def ca_mau_am(mod, reg, tmp):
    mau = r"KHONG:^hong (\d+)$"
    luat = [("fixture", [("kiem", [r"^dat (\d+)$", mau])])]
    with patch.object(mod, "LUAT", luat):
        tt, ct = danh_gia(mod, "fixture", ("kiem", "dat 5\nhong 0"))
    doi("ca_mau_am", tt == "not_measured" and mau in ct, ct)


def ca_nhan_dien_selftest(mod, reg, tmp):
    nhan, ra = BUOC_GATE[8]
    buoc = (*doi_buoc(nhan, ra.replace("5/5", "0/0")), (nhan, ra))
    ds = mod.buoc(log(*buoc))
    tim = mod.tim_buoc(ds, mod.TL_SELFTEST)
    tt, ct = mod.danh_gia(GATE, ds)
    doi("ca_nhan_dien_selftest", len(tim) == 2 and tt == "not_measured" and "co dem bang 0" in ct, (len(tim), ct))


def ca_write_bytes(mod, reg, tmp):
    lenh = [n for n in nut_ast(mod) if isinstance(n, ast.Call)]
    pp = [n.func.attr for n in lenh if isinstance(n.func, ast.Attribute)]
    ghi_ra = [n for n in lenh if isinstance(n.func, ast.Attribute) and n.func.attr == "write_bytes"
              and isinstance(n.func.value, ast.Name) and n.func.value.id == "ra"]
    ghi_open = any(
        (isinstance(n.func, ast.Name) and n.func.id == "open"
         or isinstance(n.func, ast.Attribute) and n.func.attr == "open")
        and any(isinstance(x, ast.Constant) and isinstance(x.value, str) and set(x.value) & set("wax+")
                for x in [*n.args[1:], *(k.value for k in n.keywords if k.arg == "mode")])
        for n in lenh
    )
    doi("ca_write_bytes", len(ghi_ra) == 1 and "write_text" not in pp and not ghi_open, pp)


def ca_failed(mod, reg, tmp):
    data = sinh(mod, tmp, RestGia([job(1, kl="failure")]))
    doi("ca_failed", b" -> failed: conclusion=failure\n" in data
        and b"MOC_GATE_OUTPUT: failed (0/1 job co dau hieu duong)\n" in data, data)


MA_TRAN = [
    ("A.c01", "ca_dem_moi_nhom", "khong_kiem_dem"),
    ("A.c01", "ca_dem_moi_nhom", "chi_nhom_dau"),
    ("A.c02", "ca_dong_dau", "bo_qua_dong_khong"),
    ("A.c03", "ca_xuyen_buoc", "bo_qua_buoc_dem_khong"),
    ("A.c04", "ca_selftest_dem", "mien_selftest"),
    ("A.c05", "ca_so_ngoai_nhom", "kiem_so_ngoai_nhom"),
    ("A.c06", "ca_job_attempt", "jobs_khong_attempt"),
    ("A.c07", "ca_header_attempt", "header_attempt_moi"),
    ("A.c08", "ca_du_trang", "chi_trang_dau"),
    ("A.c09", "ca_trang_thieu", "ghi_du_trang_thieu"),
    ("A.c10", "ca_xep_job", "khong_xep"),
    ("A.c10", "ca_xep_job", "chi_xep_ten"),
    ("A.c11", "ca_byte_utf8", "crlf"),
    ("A.c11", "ca_byte_utf8", "thieu_lf_cuoi"),
    ("A.c12", "ca_bam_ban_sao", "bam_hang"),
    ("A.c13", "ca_tao_thu_muc", "khong_tao_cha"),
    ("A.c14", "ca_http_chung", "http_rieng"),
    ("A.c15", "ca_thieu_token", "khong_kiem_token"),
    ("A.c16", "ca_id_chuan", "id_match_dau_dong"),
    ("A.c17", "ca_doc_danh_gia", "doi_dinh_dang_job"),
    ("A.c18", "ca_hoi_quy_v3", "doi_mau_che_do"),
    ("A.c19", "ca_skipped", "skip_dang_cu"),
    ("A.c20", "ca_am_buoc", "khong_xoa_dau_hieu"),
    ("A.c21", "ca_dang_ky", "xoa_dang_ky"),
    ("A.c22", "ca_ham_chung", "boc_lay_trang"),
    ("A.c23", "ca_luat_v3", "doi_mau_so_lieu_gom"),
    ("A.c24", "ca_mau_am", "kiem_dem_mau_am"),
    ("A.c25", "ca_nhan_dien_selftest", "loc_dem_khi_nhan_dien"),
    ("A.c26", "ca_write_bytes", "ghi_text"),
    ("A.c27", "ca_failed", "khong_ep_failed"),
    ("A.x01", "ca_dau_vao_truc_tiep", "chap_nhan_ca_hai_che_do"),
]

CHON_DAU = 'if x is not None and x.strip()), None)'
KHOP_DAU = 'if re.search(pat, l)), None)\n\n\ndef dem_duong'
XEP = 'sorted(jobs, key=lambda j: (j["name"], j["id"]))'
GHI = r'ra.write_bytes(("\n".join(out) + "\n").encode("utf-8"))'
LAY_TRANG = 'trang = lay_trang(goi, f"{run_url}/attempts/{attempt}/jobs", "jobs")'
DOT_BIEN = {
    "khong_kiem_dem": ("if not dem_duong(p, m):", "if False:"),
    "chi_nhom_dau": ("for so in nhom if", "for so in nhom[:1] if"),
    "bo_qua_dong_khong": (KHOP_DAU, KHOP_DAU.replace("re.search(pat, l)", "re.search(pat, l) and dem_duong(pat, l)")),
    "bo_qua_buoc_dem_khong": (CHON_DAU, CHON_DAU.replace("x.strip()", "x.strip() and dem_duong(p, x)")),
    "mien_selftest": ('if pat == JSON_OK or pat.startswith("KHONG:"):', 'if pat in (JSON_OK, TL_SELFTEST_PATS[0]) or pat.startswith("KHONG:"):'),
    "kiem_so_ngoai_nhom": (".groups()", r".groups() + tuple(re.findall(r'\d+', dong))"),
    "jobs_khong_attempt": (LAY_TRANG, 'trang = lay_trang(goi, f"{run_url}/jobs", "jobs")'),
    "header_attempt_moi": ("attempt {attempt} head", "attempt {run['run_attempt']} head"),
    "chi_trang_dau": (LAY_TRANG, 'trang = dict(lay_json(goi, f"{run_url}/attempts/{attempt}/jobs?per_page=100&page=1")[0], du=True)'),
    "ghi_du_trang_thieu": ('if not trang["du"]:', "if False:"),
    "khong_xep": (XEP, "jobs"),
    "chi_xep_ten": (XEP, 'sorted(jobs, key=lambda j: j["name"])'),
    "crlf": (GHI, GHI.replace(r"\n", r"\r\n")),
    "thieu_lf_cuoi": (GHI, GHI.replace(r' + "\n"', "")),
    "bam_hang": ('hashlib.sha256(Path(__file__).read_bytes()).hexdigest()', "hashlib.sha256(b'').hexdigest()"),
    "khong_tao_cha": ('    ra.parent.mkdir(parents=True, exist_ok=True)\n', ""),
    "http_rieng": ("from ci_provenance import API, goi_that, lay, lay_json, lay_trang",
                  "from ci_provenance import API, lay, lay_json, lay_trang\nfrom urllib.request import urlopen as goi_that"),
    "khong_kiem_token": ("if not any(os.environ.get(k) for k in BIEN_TOKEN):", "if False:"),
    "id_match_dau_dong": ('re.fullmatch(r"[1-9][0-9]*", n)', 're.match(r"[1-9][0-9]*$", n)'),
    "doi_dinh_dang_job": ("}] conclusion={j", "}] ket_luan={j"),
    "doi_mau_che_do": ("^che_do=(day_du|duong_nhanh)$", "^che_do=(duong_nhanh)$"),
    "skip_dang_cu": ("skipped -> not_measured (khong suy pass)", "skipped (khong tinh)"),
    "khong_xoa_dau_hieu": ("ds = am(ds, am_buoc)", "pass"),
    "boc_lay_trang": ("from ci_provenance import API, goi_that, lay, lay_json, lay_trang",
                    "from ci_provenance import API, goi_that, lay, lay_json, lay_trang as _lay_trang"
                    "\n\ndef lay_trang(*args):\n    return _lay_trang(*args)\n"),
    "doi_mau_so_lieu_gom": ("^SỐ LIỆU GOM:", "^GOM:"),
    "kiem_dem_mau_am": ("if re.search(pat[6:], l)), None)",
                       "if re.search(pat[6:], l) and dem_duong(pat[6:], l)), None)"),
    "loc_dem_khi_nhan_dien": ("any(re.search(TL_SELFTEST_PATS[0], l) for l in b",
                             "any(re.search(TL_SELFTEST_PATS[0], l) and dem_duong(TL_SELFTEST_PATS[0], l) for l in b"),
    "ghi_text": (GHI, r'ra.write_text("\n".join(out) + "\n", encoding="utf-8")'),
    "khong_ep_failed": ('if j["conclusion"] != "success":', "if False:"),
    "chap_nhan_ca_hai_che_do": ("if (ra is None) == (am_buoc is None):", "if ra is None and am_buoc is None:"),
}


def doc_chot():
    try:
        byte = SPEC.read_bytes()
    except OSError as exc:
        raise ValueError(f"KHÔNG ĐO ĐƯỢC: {SPEC}: {exc}") from exc
    if bam(byte) != SPEC_SHA:
        raise ValueError("băm đặc tả lệch")
    return set(re.findall(r"^\| (A\.c[0-9]{2}) \|", byte.decode("utf-8"), re.M))


def kiem_ma_tran():
    chot = doc_chot()
    khai = {id_c for id_c, _, _ in MA_TRAN}
    bat_buoc = {id_c for id_c in khai if re.fullmatch(r"A\.c[0-9]{2}", id_c)}
    sai_dang = {id_c for id_c in khai if not re.fullmatch(r"A\.[cx][0-9]{2}", id_c)}
    if not chot or chot != bat_buoc or sai_dang:
        raise ValueError(f"mã chốt thiếu={chot - bat_buoc}, thừa={bat_buoc - chot}, sai dạng={sai_dang}")
    ids = [db for _, _, db in MA_TRAN]
    if len(ids) != len(set(ids)) or set(ids) != set(DOT_BIEN) | {"xoa_dang_ky"}:
        raise ValueError("đột biến thiếu, thừa hoặc trùng")
    ten_ca = {ca for _, ca, _ in MA_TRAN}
    if any(not ca.startswith("ca_") or not callable(globals().get(ca)) for ca in ten_ca):
        raise ValueError(f"ca đích không hợp lệ: {ten_ca}")


def dot_bien(src, db):
    cu, moi = DOT_BIEN[db]
    if src.count(cu) != 1:
        raise ValueError(f"neo đột biến {db} phải xuất hiện đúng một lần")
    return src.replace(cu, moi, 1)


def chay(ten, src, reg, *, xoa_dang_ky=False):
    with TemporaryDirectory(prefix="wp1473-a-") as thu_muc, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        tmp = Path(thu_muc)
        tep = tmp / BO_SINH.name
        tep.write_bytes(src)
        mod = nap(tep, "wp1473_ban_sao")
        if xoa_dang_ky:
            ban_sao = tmp / SO_DK.name
            dong = SO_DK.read_bytes().splitlines(keepends=True)
            moc = f'    "{TEN_TEST}":'.encode()
            if sum(d.startswith(moc) for d in dong) != 1:
                raise ValueError("neo đăng ký cần đúng một dòng")
            ban_sao.write_bytes(b"".join(d for d in dong if not d.startswith(moc)))
            # Nạp mã đột biến từ scratch, vẫn để registry quét cây thật có tệp test.
            reg = SimpleNamespace(__file__=str(SO_DK), __name__="wp1473_so_dang_ky_dot_bien")
            exec(compile(ban_sao.read_bytes(), str(ban_sao), "exec"), vars(reg))
        globals()[ten](mod, reg, tmp)


def main():
    kiem_ma_tran()
    src = BO_SINH.read_bytes()
    reg = nap(SO_DK, "wp1473_so_dang_ky")
    co_consumer = (OPS / "gate_output_doi_chieu.py").is_file()
    if not co_consumer:
        print("A.c17: CHƯA ĐO ĐƯỢC (hoãn sang C.c15)")
    do = [(id_c, ca, db) for id_c, ca, db in MA_TRAN if id_c != "A.c17" or co_consumer]
    ca_nen = list(dict.fromkeys(ca for _, ca, _ in do))
    for ca in ca_nen:
        chay(ca, src, reg)
    for id_c, ca, db in do:
        sua = src if db == "xoa_dang_ky" else dot_bien(src.decode("utf-8"), db).encode("utf-8")
        try:
            chay(ca, sua, reg, xoa_dang_ky=db == "xoa_dang_ky")
        except TinHieuChotCa as exc:
            if type(exc) is not TinHieuChotCa or exc.args[0] != ca:
                raise ValueError(f"{id_c} {db}: sai tín hiệu ca đích") from exc
        else:
            raise ValueError(f"{id_c} {db}: đột biến sống")
    chay("ca_xep_job", src + b"\n", reg)
    print(f"CA: {len(ca_nen)}/{len(ca_nen)} dat")
    print(f"DOT BIEN: {len(do)}/{len(do)} bi giet dung ly do")
    print("DOI CHUNG: 1/1 dat")
    print("TONG: DAT")


if __name__ == "__main__":
    main()
