# -*- coding: utf-8 -*-
"""wp52 — behavior tests for the real pre-push hook and a real bare remote."""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

sys.dont_write_bytecode = True

SOURCE_ROOT = Path(__file__).resolve().parent.parent
HOOK_SOURCE = SOURCE_ROOT / ".githooks" / "pre-push"
EOL_BASE = "1880346d2be3c0be9a93de7624ee108d99b6c88c"
MODULE = SOURCE_ROOT / ".githooks" / "duyet_truoc_push.py"
MODULE_NGUON = MODULE.read_text(encoding="utf-8")
PHIEN = SOURCE_ROOT / ".claude" / "hooks" / "session-start.sh"
HOOK_DOI = PHIEN_DOI = ("", "", 0)   # dot bien cua hook, cua session-start va cua module: chi case_mutants_die_at_their_own_check dat
NGUON = None
GIT_EXE = shutil.which("git")

if not GIT_EXE:
    raise RuntimeError("git executable is required")


def _run(args, *, cwd, env=None, check=False):
    proc = subprocess.run(
        [str(part) for part in args],
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        raise AssertionError(
            "command failed rc=%d: %s\nstdout:\n%s\nstderr:\n%s"
            % (proc.returncode, " ".join(map(str, args)), proc.stdout, proc.stderr)
        )
    return proc


class PushFixture:
    def __init__(self, root):
        self.root = root
        self.work = root / "work"
        self.remote = root / "remote.git"
        _run(["git", "init", "--quiet", "--initial-branch=main", str(self.work)], cwd=root, check=True)
        _run(["git", "init", "--bare", "--quiet", str(self.remote)], cwd=root, check=True)
        _run(["git", "config", "user.email", "wp52@example.invalid"], cwd=self.work, check=True)
        _run(["git", "config", "user.name", "wp52 pre-push test"], cwd=self.work, check=True)
        _run(["git", "config", "commit.gpgsign", "false"], cwd=self.work, check=True)
        (self.work / "history.txt").write_text("legacy\n", encoding="utf-8", newline="\n")
        _run(["git", "add", "history.txt"], cwd=self.work, check=True)
        _run(["git", "commit", "--quiet", "-m", "legacy"], cwd=self.work, check=True)
        self.legacy = _run(["git", "rev-parse", "HEAD"], cwd=self.work, check=True).stdout.strip()
        (self.work / "history.txt").write_text("legacy\neol\n", encoding="utf-8", newline="\n")
        _run(["git", "commit", "--quiet", "-am", "eol base"], cwd=self.work, check=True)
        self.eol_base = _run(["git", "rev-parse", "HEAD"], cwd=self.work, check=True).stdout.strip()
        (self.work / "history.txt").write_text("legacy\neol\ncurrent\n", encoding="utf-8", newline="\n")
        _run(["git", "commit", "--quiet", "-am", "current"], cwd=self.work, check=True)
        if not HOOK_SOURCE.is_file():
            raise AssertionError("pre-push hook is missing")
        hook = self.work / ".githooks" / "pre-push"
        source = HOOK_SOURCE.read_text(encoding="utf-8")
        if source.count(EOL_BASE) != 1:
            raise AssertionError("production hook must pin the exact EOL base once")
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_text(source.replace(EOL_BASE, self.eol_base).replace(*HOOK_DOI), encoding="utf-8", newline="\n")
        shutil.copyfile(MODULE, self.work / ".githooks" / MODULE.name)
        self.ho_so("HEAD")
        hook.chmod(0o755)
        _run(["git", "config", "core.hooksPath", ".githooks"], cwd=self.work, check=True)
        _run(["git", "remote", "add", "origin", str(self.remote)], cwd=self.work, check=True)

    def commit(self, thong_diep):
        """Commit moi cung cay voi HEAD, khong dong toi cay lam viec."""
        return _run(["git", "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", thong_diep], cwd=self.work, check=True).stdout.strip()

    def ho_so(self, ref, **doi):
        sha = _run(["git", "rev-parse", ref], cwd=self.work, check=True).stdout.strip()
        tep = self.work / ".git" / "tra-luat" / "truoc-push" / f"{sha}.json"
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(json.dumps({"schema": "truoc_push.v1", "sha": sha, "nguon": "ly_do", "chi_tiet": "do ga"} | doi), encoding="utf-8")
        return tep

    def push(self, *refspecs, env=None):
        return _run([GIT_EXE, "push", "origin", *refspecs], cwd=self.work, env=env)

    def remote_ref(self, ref):
        return _run(["git", "--git-dir", str(self.remote), "rev-parse", "--verify", ref], cwd=self.root)

    def replace_required_base(self, replacement):
        hook = self.work / ".githooks" / "pre-push"
        source = hook.read_text(encoding="utf-8")
        if source.count(self.eol_base) != 1:
            raise AssertionError("fixture hook must contain its required base exactly once")
        hook.write_text(
            source.replace(self.eol_base, replacement), encoding="utf-8", newline="\n"
        )

    def install_gate_stubs(self):
        scripts = self.work / "scripts"
        checks = self.work / ".github" / "checks"
        hooks = self.work / ".githooks"
        scripts.mkdir(parents=True, exist_ok=True)
        checks.mkdir(parents=True, exist_ok=True)
        hooks.mkdir(parents=True, exist_ok=True)
        core = scripts / "tl_core"
        core.mkdir(parents=True, exist_ok=True)
        tl_stub = """\
import json
import os
import pathlib
import subprocess
import sys
import tempfile

if os.environ.get("WP52_GATE_CRASH"):
    raise RuntimeError("fixture gate crash")
if os.environ.get("WP52_GATE_FAIL") and "--selftest" in sys.argv:
    print("0/1 dat")
    raise SystemExit(9)
if os.environ.get("WP52_GATE_SILENT") and "--selftest" in sys.argv:
    raise SystemExit(0)
if "--selftest" in sys.argv:
    expected_safe = os.environ.get("WP52_EXPECT_SAFE_DIRECTORY")
    if expected_safe:
        configured = subprocess.check_output(
            ["git", "config", "--global", "--get-all", "safe.directory"], text=True
        ).splitlines()
        same_directory = False
        for value in configured:
            try:
                same_directory = os.path.samefile(value, expected_safe)
            except OSError:
                same_directory = (
                    os.path.normcase(os.path.abspath(value))
                    == os.path.normcase(os.path.abspath(expected_safe))
                )
            if same_directory:
                break
        if not same_directory:
            print(
                "fixture source gitdir is absent from isolated safe.directory: "
                + repr({"expected": expected_safe, "configured": configured})
            )
            raise SystemExit(11)
    with tempfile.TemporaryDirectory(prefix="wp52_abbrev_") as tmp:
        subprocess.run(["git", "init", "--quiet", tmp], check=True)
        subprocess.run(["git", "config", "core.abbrev", "8"], cwd=tmp, check=True)
        effective = subprocess.check_output(
            ["git", "config", "--get", "core.abbrev"], cwd=tmp, text=True
        ).strip()
    if effective != "8":
        print("fixture local core.abbrev override was masked: " + effective)
        raise SystemExit(10)
if "release-bundle" in sys.argv:
    out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b"wp52 deterministic fixture bundle\\n")
    print(json.dumps({
        "ok": True,
        "file_count": 179,
        "reproducible": True,
        "bundle_sha256": "a" * 64,
    }))
elif "release-verify" in sys.argv:
    print(json.dumps({
        "ok": True,
        "expected_file_count": 179,
        "checked_file_count": 179,
        "failed": [],
        "extra_files": [],
        "missing_from_current_manifest": [],
        "required_missing": [],
        "errors": [],
    }))
else:
    print(json.dumps({"ok": True}))
if "--selftest" in sys.argv:
    print("1/1 dat")
"""
        (scripts / "tl.py").write_text(tl_stub, encoding="utf-8", newline="\n")
        (scripts / "tl_boot.py").write_text(
            "print('tl fixture')\n", encoding="utf-8", newline="\n"
        )
        (scripts / "gen_instructions.py").write_text(
            "print('1/1 dat')\n", encoding="utf-8", newline="\n"
        )
        for name in (
            "__init__.py", "deterministic.py", "jsonio.py", "workflow.py", "release.py",
            "live.py", "zip_ingest.py", "ocr.py", "chunking.py", "command_registry.py",
        ):
            (core / name).write_text("# gate fixture\n", encoding="utf-8", newline="\n")
        (hooks / "eol_policy.py").write_text(
            "print('{\"ok\": true, \"violations\": []}')\n",
            encoding="utf-8",
            newline="\n",
        )
        (hooks / "eol_policy_test.py").write_text(
            "print('1/1 dat')\n", encoding="utf-8", newline="\n"
        )
        (checks / "bundle_fragment_check.py").write_text(
            "print('{\"ok\": true}')\n", encoding="utf-8", newline="\n"
        )
        _run(
            ["git", "add", "scripts", ".github/checks", ".githooks/pre-push",
             ".githooks/eol_policy.py", ".githooks/eol_policy_test.py"],
            cwd=self.work,
            check=True,
        )
        _run(["git", "commit", "--quiet", "-m", "gate fixture"], cwd=self.work, check=True)


def case_writer_branch_requires_eol_ancestry(root):
    fx = PushFixture(root)
    _run(["git", "branch", "legacy", fx.legacy], cwd=fx.work, check=True)
    fx.ho_so(fx.legacy)   # co ghi chu: chi con thieu to tien EOL

    blocked = fx.push("legacy:refs/heads/legacy")
    chot("EOL.mot_nhanh", blocked.returncode != 0 and "does not contain the required EOL base" in blocked.stderr, blocked.stderr[-300:])
    if blocked.returncode == 0 or fx.remote_ref("refs/heads/legacy").returncode == 0:
        return False

    allowed = fx.push("HEAD:refs/heads/eol-writer")
    return allowed.returncode == 0 and fx.remote_ref("refs/heads/eol-writer").returncode == 0


def case_master_requires_green_full_gate(root):
    fx = PushFixture(root)
    fx.install_gate_stubs()
    red_env = os.environ.copy()
    red_env["WP52_GATE_FAIL"] = "1"
    blocked = fx.push("HEAD:refs/heads/master", env=red_env)
    if blocked.returncode == 0 or fx.remote_ref("refs/heads/master").returncode == 0:
        return False
    allowed = fx.push("HEAD:refs/heads/master")
    return allowed.returncode == 0 and fx.remote_ref("refs/heads/master").returncode == 0


def case_master_gates_exact_pushed_snapshot(root):
    fx = PushFixture(root)
    fx.install_gate_stubs()
    tl_path = fx.work / "scripts" / "tl.py"
    green_source = tl_path.read_text(encoding="utf-8")
    marker = "import tempfile\n\n"
    if green_source.count(marker) != 1:
        raise AssertionError("fixture tl.py import marker drifted")
    red_source = green_source.replace(
        marker,
        marker + "if '--selftest' in sys.argv:\n    raise SystemExit(9)\n\n",
    )
    tl_path.write_text(red_source, encoding="utf-8", newline="\n")
    _run(["git", "commit", "--quiet", "-am", "red candidate"], cwd=fx.work, check=True)
    red_candidate = _run(["git", "rev-parse", "HEAD"], cwd=fx.work, check=True).stdout.strip()
    tl_path.write_text(green_source, encoding="utf-8", newline="\n")
    _run(["git", "commit", "--quiet", "-am", "green current tree"], cwd=fx.work, check=True)

    pushed = fx.push("%s:refs/heads/master" % red_candidate)
    return (
        pushed.returncode != 0
        and fx.remote_ref("refs/heads/master").returncode != 0
    )


def case_zero_rc_without_positive_evidence_blocks_master(root):
    fx = PushFixture(root)
    fx.install_gate_stubs()
    silent_env = os.environ.copy()
    silent_env["WP52_GATE_SILENT"] = "1"
    pushed = fx.push("HEAD:refs/heads/master", env=silent_env)
    return (
        pushed.returncode != 0
        and fx.remote_ref("refs/heads/master").returncode != 0
    )


def case_absolute_git_dir_does_not_redirect_snapshot(root):
    fx = PushFixture(root)
    fx.install_gate_stubs()
    linked_env = os.environ.copy()
    linked_env["GIT_DIR"] = str(fx.work / ".git")
    linked_env["WP52_EXPECT_SAFE_DIRECTORY"] = str(fx.work / ".git")
    pushed = fx.push("HEAD:refs/heads/master", env=linked_env)
    if pushed.returncode != 0:
        print("  linked-worktree push stderr:\n" + pushed.stderr[-4000:])
    return (
        pushed.returncode == 0
        and fx.remote_ref("refs/heads/master").returncode == 0
    )


def case_multi_ref_is_atomic_and_delete_tag_are_ignored(root):
    fx = PushFixture(root)
    _run(["git", "branch", "legacy", fx.legacy], cwd=fx.work, check=True)
    fx.ho_so(fx.legacy)

    mixed = fx.push(
        "HEAD:refs/heads/good",
        "legacy:refs/heads/bad",
    )
    chot("EOL.nhieu_ref", mixed.returncode != 0 and "does not contain the required EOL base" in mixed.stderr, mixed.stderr[-300:])
    if mixed.returncode == 0:
        return False
    if fx.remote_ref("refs/heads/good").returncode == 0:
        return False
    if fx.remote_ref("refs/heads/bad").returncode == 0:
        return False

    if fx.push("HEAD:refs/heads/delete-me").returncode != 0:
        return False
    if fx.push(":refs/heads/delete-me").returncode != 0:
        return False
    if fx.remote_ref("refs/heads/delete-me").returncode == 0:
        return False

    _run(["git", "tag", "legacy-tag", fx.legacy], cwd=fx.work, check=True)
    tagged = fx.push("refs/tags/legacy-tag:refs/tags/legacy-tag")
    return tagged.returncode == 0 and fx.remote_ref("refs/tags/legacy-tag").returncode == 0


def case_missing_required_object_blocks_push(root):
    fx = PushFixture(root)
    fx.replace_required_base("f" * 40)
    pushed = fx.push("HEAD:refs/heads/missing-eol-object")
    return (
        pushed.returncode != 0
        and "cannot verify EOL ancestry" in pushed.stderr
        and fx.remote_ref("refs/heads/missing-eol-object").returncode != 0
    )


def case_unexpected_gate_exception_blocks_master(root):
    fx = PushFixture(root)
    fx.install_gate_stubs()
    crash_env = os.environ.copy()
    crash_env["WP52_GATE_CRASH"] = "1"
    pushed = fx.push("HEAD:refs/heads/master", env=crash_env)
    return (
        pushed.returncode != 0
        and "gate tl selftest failed" in pushed.stderr
        and "fixture gate crash" in pushed.stderr
        and fx.remote_ref("refs/heads/master").returncode != 0
    )


def case_missing_python_blocks_with_reason(root):
    restricted_path = root / "git-only-path"
    restricted_path.mkdir()
    no_python_env = os.environ.copy()
    no_python_env["PATH"] = str(restricted_path)
    if shutil.which("python", path=no_python_env["PATH"]) is not None:
        raise AssertionError("wp66 harness restricted PATH unexpectedly contains python")
    if shutil.which("python3", path=no_python_env["PATH"]) is not None:
        raise AssertionError("wp66 harness restricted PATH unexpectedly contains python3")

    fx = PushFixture(root)
    candidates = [GIT_EXE]
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if directory:
            candidate = shutil.which("git", path=directory)
            if candidate:
                candidates.append(candidate)

    runnable_git = None
    probe_failures = []
    seen = set()
    for candidate in candidates:
        identity = os.path.normcase(os.path.realpath(candidate))
        if identity in seen:
            continue
        seen.add(identity)
        try:
            probe = _run(
                [candidate, "ls-remote", str(fx.remote)], cwd=root, env=no_python_env
            )
        except OSError as exc:
            probe_failures.append("%s: %r" % (candidate, exc))
            continue
        if probe.returncode == 0:
            runnable_git = candidate
            break
        probe_failures.append(
            "%s: rc=%d stdout=%r stderr=%r"
            % (candidate, probe.returncode, probe.stdout[-500:], probe.stderr[-500:])
        )
    if runnable_git is None:
        raise AssertionError(
            "wp66 harness could not resolve a runnable git under restricted PATH: %s"
            % "; ".join(probe_failures)
        )

    pushed = _run(
        [runnable_git, "push", "origin", "HEAD:refs/heads/no-python"],
        cwd=fx.work,
        env=no_python_env,
    )
    remote_ref = fx.remote_ref("refs/heads/no-python")
    if (
        pushed.returncode == 0
        or "Python is required" not in pushed.stderr
        or remote_ref.returncode == 0
    ):
        raise AssertionError(
            "wp66 hook did not block the missing-Python push with the required reason: "
            "push_rc=%d remote_ref_rc=%d stderr_tail=%r"
            % (pushed.returncode, remote_ref.returncode, pushed.stderr[-2000:])
        )
    return True


class TinHieuChotCa(AssertionError):
    """Khang dinh cua cac ca INV-24; `ma` la ID chot de dot bien neo dung nguyen nhan."""


def chot(ma, dk, them=""):
    if not dk:
        raise TinHieuChotCa(f"{ma}: {them}")


def nap(fx):
    """Dat module dang do (hay ban dot bien) vao kho do ga, chay voi cwd = kho ay."""
    ten = fx.work / ".githooks" / MODULE.name
    ten.write_text(NGUON or MODULE_NGUON, encoding="utf-8", newline="\n")
    m = types.ModuleType("duyet_truoc_push")
    exec(compile(NGUON or MODULE_NGUON, str(ten), "exec"), m.__dict__)
    os.chdir(fx.work)
    return m


def nhan(ma, mong, m, ham, *a):
    """`mong` None: duoc nhan; chuoi: bi chan va ly do chua chuoi ay."""
    try:
        ham(*a)
        ly = None
    except m.Chan as e:
        ly = str(e)
    chot(ma, ly is None if mong is None else ly is not None and mong in ly, repr(ly))


def case_every_branch_requires_record(root):
    fx = PushFixture(root)
    nap(fx)
    n = [0]

    def day(ma, ly, *cac):
        """Day `cac` SHA trong MOT lan, moi SHA mot ref MOI. `ly` None: moi ref phai len; chuoi: khong ref nao len, stderr chua chuoi ay."""
        n[0] += 1
        ref = [f"refs/heads/n{n[0]}-{i}" for i in range(len(cac))]
        r = fx.push(*(f"{x}:{y}" for x, y in zip(cac, ref)))
        len_ = [fx.remote_ref(y).returncode == 0 for y in ref]
        chot(ma, (all(len_) and r.returncode == 0) if ly is None else (not any(len_) and r.returncode != 0 and ly in r.stderr), f"{len_} {r.stderr[-300:]}")
    co, khac = fx.commit("co"), fx.commit("khac")
    day("A1.thieu", "thieu ho so cho SHA " + co, co)
    huong_dan = fx.push(f"{co}:refs/heads/hd").stderr
    chot("A1.huong_dan", all(f"duyet_truoc_push.py ghi --sha {co} {x} " in huong_dan for x in ("--run-dir", "--ly-do")), huong_dan)
    fx.ho_so(co)
    day("A1.co", None, co)
    fx.ho_so(co, nguon="review", chi_tiet="openai_codex run r")
    day("A1.review", None, co)
    day("A1.nhieu_ref", "thieu ho so cho SHA " + khac, co, khac)
    for ten, ly, doi in (("sha", "khong khop schema/SHA", {"sha": khac}), ("schema", "khong khop schema/SHA", {"schema": "x"}),
                         ("nguon", "khong co nguon hop le", {"nguon": "x"}), ("chi_tiet", "khong co nguon hop le", {"chi_tiet": " "})):
        fx.ho_so(co, **doi)
        day("A1." + ten, ly, co)
    fx.ho_so(co).write_text("{", encoding="utf-8")
    day("A1.json", "KHONG DO DUOC (JSONDecodeError", co)
    fx.ho_so(co)
    (fx.work / ".githooks" / MODULE.name).unlink()
    day("A1.mat_module", "has no valid pre-push record", co)
    chot("A1.xoa_ref", fx.push(":refs/heads/n2-0").returncode == 0 and fx.remote_ref("refs/heads/n2-0").returncode != 0)
    return True


def case_review_run_is_verified(root):
    m, sha = nap(PushFixture(root)), "a" * 40
    dat, chua = "x\nKET_LUAN: approve\n\n", "chua xong hoac rc khac 0"
    for ma, mong, ra, doi in (
            ("dat", None, dat, {}), ("claude", None, dat, {"provider": "anthropic_claude"}), ("agy", None, dat, {"provider": "google_antigravity"}), ("head", "tren SHA khac", dat, {"head": "b" * 40}), ("dang_chay", chua, dat, {"trang_thai": "dang_chay"}),
            ("rc", chua, dat, {"ma_thoat": 1}), ("rc_bool", chua, dat, {"ma_thoat": False}), ("may", "khong phai reviewer may", dat, {"provider": "local_process"}),
            ("bam", "khong khop bam", dat, {"stdout_sha256": "0" * 64}), ("doi_sua", "dong cuoi", "KET_LUAN: changes_requested\n", {}),
            ("khong_o_cuoi", "dong cuoi", dat + "chua xong\n", {}), ("thut_le", "dong cuoi", " KET_LUAN: approve\n", {}), ("im", "dong cuoi", "", {})):
        (root / "stdout.log").write_bytes(ra.encode())
        (root / "run.json").write_text(json.dumps({"head": sha, "trang_thai": "xong", "ma_thoat": 0, "provider": "openai_codex", "run_id": "r",
                                                   "stdout_sha256": hashlib.sha256(ra.encode()).hexdigest()} | doi), encoding="utf-8")
        nhan("A2." + ma, mong, m, m.doc_review, root, sha)
    return True


def case_record_written_then_push_passes(root):
    """Duong lien thong bang CLI that: bi chan -> chay `ghi` -> cung lenh push ay di qua. Hai nguon, moi nguon mot SHA."""
    fx = PushFixture(root)
    nap(fx)
    cli = lambda *a: _run([sys.executable, "-B", ".githooks/duyet_truoc_push.py", *a], cwd=fx.work, env=dict(os.environ, PYTHONIOENCODING="ascii"))
    shutil.rmtree(fx.work / ".git" / "tra-luat")   # lan ghi dau tien tren mot clone chua tung co ghi chu
    so, b, ly_do = root / "so", b"KET_LUAN: approve\n", "  nhánh sổ sách  "
    so.mkdir()
    bam = hashlib.sha256(b).hexdigest()

    def luot(sha):
        (so / "stdout.log").write_bytes(b)
        (so / "run.json").write_text(json.dumps({"head": sha, "trang_thai": "xong", "ma_thoat": 0, "provider": "openai_codex", "run_id": "r7",
                                                 "stdout_sha256": bam}), encoding="utf-8")
    for ten, chi_tiet in (("review", f"openai_codex run r7 stdout {bam}"), ("ly_do", ly_do)):
        sha, ref = fx.commit(ten), "refs/heads/" + ten
        luot(sha)
        r = fx.push(f"{sha}:{ref}")
        chot(f"A3.{ten}_chua_ghi", r.returncode != 0 and fx.remote_ref(ref).returncode != 0 and "thieu ho so cho SHA " + sha in r.stderr, r.stderr[-300:])
        g = cli("ghi", "--sha", sha, *(("--run-dir", str(so)) if ten == "review" else ("--ly-do", ly_do)))
        r = fx.push(f"{sha}:{ref}")
        chot(f"A3.{ten}", g.returncode == 0 and r.returncode == 0 and fx.remote_ref(ref).stdout.strip() == sha, g.stderr + r.stderr[-300:])
        d = json.loads((fx.work / ".git" / "tra-luat" / "truoc-push" / f"{sha}.json").read_text(encoding="utf-8"))
        chot(f"A3.{ten}_noi_dung", d == {"schema": "truoc_push.v1", "sha": sha, "nguon": ten, "chi_tiet": chi_tiet}, repr(d))
        chot(f"A3.{ten}_noi_nguon", f"{ten}: {chi_tiet}" in cli("kiem", sha).stdout)
    dau = _run(["git", "rev-parse", "HEAD"], cwd=fx.work, check=True).stdout.strip()
    g = cli("ghi", "--ly-do", "x")
    chot("A3.mac_dinh_head", g.returncode == 0 and cli("kiem", dau).returncode == 0, g.stderr)
    moi = fx.commit("moi")
    # Moi ve chi sai DUNG mot dieu: so luot khop `moi`, tru ve doi `head`; doi dung ly do va khong de lai tep nao.
    for ma, cua, a, rc, ly in (("ly_do_rong", moi, ("--ly-do", " "), 1, "truoc-push CHAN: --ly-do rong"),
                               ("ref_la", moi, ("--sha", "khong-co", "--ly-do", "x"), 1, "truoc-push CHAN: KHONG DO DUOC: git rev-parse rc="),
                               ("ca_hai", moi, ("--run-dir", str(so), "--ly-do", "x"), 2, "not allowed with argument"),
                               ("khong_gi", moi, (), 2, "--run-dir --ly-do is required"),
                               ("run_sha_khac", sha, ("--run-dir", str(so)), 1, "luot review tren SHA khac")):
        luot(cua)
        g = cli("ghi", "--sha", moi, *a)
        chot("A3." + ma, g.returncode == rc and ly in g.stderr and "Traceback" not in g.stderr, f"rc={g.returncode} {g.stderr[-300:]}")
        chot(f"A3.{ma}_khong_de_lai", not list((fx.work / ".git" / "tra-luat" / "truoc-push").glob(moi + "*")) and len(list((fx.work / ".git" / "tra-luat" / "truoc-push").iterdir())) == 3)
    return True


@contextlib.contextmanager
def moi_truong_sach(root):
    """Bo `PY`, `CLAUDE_*` va moi bien GIT_* cua may; cau hinh git global/system rong: A4 chi thay cau hinh cua kho do ga."""
    cu, rong = dict(os.environ), root / "gitconfig-rong"
    rong.write_text("", encoding="utf-8")
    for k in cu:
        if k == "PY" or k.startswith(("GIT_", "CLAUDE_")):
            del os.environ[k]
    os.environ.update(GIT_CONFIG_GLOBAL=str(rong), GIT_CONFIG_NOSYSTEM="1")
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(cu)


def case_hook_activation(root):
    with moi_truong_sach(root):
        return _hook_activation(root)


def _hook_activation(root):
    fx = PushFixture(root)
    m = nap(fx)
    cau_hinh = lambda: _run(["git", "config", "-z", "--get", "core.hooksPath"], cwd=fx.work).stdout.removesuffix("\0")
    dat = lambda *a: _run(["git", "config", *a], cwd=fx.work, check=True)
    chot("A4.da_bat", m.bat() == "da bat")
    for ma, gia_tri in (("giu_gia_tri_khac", "khac"), ("giu_khoang_trang", " "), ("giu_dau_cach", " .githooks"), ("giu_tieng_viet", "nhánh sổ")):
        dat("core.hooksPath", gia_tri)
        ra = m.bat()
        chot("A4." + ma, "CANH BAO" in ra and cau_hinh() == gia_tri, f"{ra} {cau_hinh()!r}")
    dat("core.hooksPath", "")
    chot("A4.rong_la_chua_co", "vua bat" in m.bat() and cau_hinh() == ".githooks")
    tep = fx.work / ".git" / "config"
    goc = tep.read_bytes()
    tep.write_bytes(goc + b"[hong\n")   # git doc cau hinh ra rc 128: khong do duoc thi bi chan, tep giu nguyen byte
    nhan("A4.khong_doc_duoc", "KHONG DO DUOC core.hooksPath", m, m.bat)
    chot("A4.khong_doc_duoc_giu_tep", tep.read_bytes() == goc + b"[hong\n")
    tep.write_bytes(goc)
    dat("--unset", "core.hooksPath")
    chot("A4.nen_sach", cau_hinh() == "")   # khong con gia tri nao tu may de vay muon
    # Doan LIEN MACH cua hook that, tu `co()` qua khoi chon interpreter toi het dong bat: chay ca doan nen vi tri cua dong duoc do bang hanh vi.
    hook = PHIEN.read_text(encoding="utf-8").replace(*PHIEN_DOI)
    dong = [x for x in hook.splitlines() if "duyet_truoc_push.py" in x]
    chot("A4.mot_dong", len(dong) == 1, repr(dong))
    dau, cuoi = hook.index("\nco() {"), hook.index(dong[0]) + len(dong[0])
    chot("A4.nang_luc", "truoc-push-bat" in next(x for x in hook.splitlines() if x.startswith("# hook-nang-luc:")).split())
    sys.path.insert(0, str(SOURCE_ROOT / "ops"))
    from bash_nen import tim_bash
    bash, ly = tim_bash()
    chot("A4.bash", bash is not None, ly)
    # May ca nhan: chay tu dau hook that toi het dong bat (chua toi buoc cai nao), khong co CLAUDE_CODE_REMOTE => thoat truoc, khong dat gi.
    r = _run([bash, "-c", hook[:cuoi] + "\necho DI-TIEP\n"], cwd=fx.work, env=dict(os.environ, CLAUDE_PROJECT_DIR=fx.work.as_posix()))
    chot("A4.sau_khoi_thoat", r.returncode == 0 and "bo qua" in r.stdout and "DI-TIEP" not in r.stdout and cau_hinh() == "", r.stdout + r.stderr)
    # `python3` trong bash la dung Python dang chay bo nay: tren may Windows ten ay co the chi la loi tat Microsoft Store.
    kich = 'set -euo pipefail\npython3() { "$TEST_PY" "$@"; }\n' + hook[dau:cuoi] + "\necho DI-TIEP\n"
    phien = lambda: _run([bash, "-c", kich], cwd=fx.work, env=dict(os.environ, TEST_PY=sys.executable))
    # Phien 1 bat; phien 2 tren cung clone giu nguyen; bo cau hinh thi phien sau bat lai; gia tri khac thi giu.
    for ma, truoc, in_ra, sau in (("bat_that", None, "vua bat", ".githooks"), ("phien_hai", None, "da bat", ".githooks"),
                                  ("bat_lai", ("--unset", "core.hooksPath"), "vua bat", ".githooks"), ("phien_giu_khac", ("core.hooksPath", "khac"), "CANH BAO", "khac")):
        if truoc:
            _run(["git", "config", *truoc], cwd=fx.work, check=True)
        r = phien()
        chot("A4." + ma, r.returncode == 0 and "DI-TIEP" in r.stdout and in_ra in r.stdout and cau_hinh() == sau, r.stdout + r.stderr)
    (fx.work / ".githooks" / MODULE.name).write_text("raise SystemExit(1)\n", encoding="utf-8")
    r = phien()
    chot("A4.loi_khong_dung_phien", r.returncode == 0 and "DI-TIEP" in r.stdout and "CANH BAO" in r.stdout, r.stdout + r.stderr)
    return True


# (ten, chuoi goc, chuoi thay, ca, ID chot phai do)
DOT_BIEN = (
    ("D0", "if duyet.returncode != 0:", "if False:", case_every_branch_requires_record, "A1.thieu"),
    ("D1", '(d["schema"], d["sha"]) != (SCHEMA, sha)', 'd["schema"] != SCHEMA', case_every_branch_requires_record, "A1.sha"),
    ("D2", 'd["nguon"] not in ("review", "ly_do") or ', "", case_every_branch_requires_record, "A1.nguon"),
    ("D3", 'if r["head"] != sha:', "if False:", case_review_run_is_verified, "A2.head"),
    ("D4", 'type(r["ma_thoat"]) is not int or ', "", case_review_run_is_verified, "A2.rc_bool"),
    ("D5", 'if hashlib.sha256(b).hexdigest() != r["stdout_sha256"]:', "if False:", case_review_run_is_verified, "A2.bam"),
    ("D6", "if x.strip()][-1:]", 'if "approve" in x]', case_review_run_is_verified, "A2.khong_o_cuoi"),
    ("D7", "if not chi_tiet.strip():", "if False:", case_record_written_then_push_passes, "A3.ly_do_rong"),
    ("D9", "if run_dir else ly_do\n", "if run_dir else ly_do.strip()\n", case_record_written_then_push_passes, "A3.ly_do_noi_dung"),
    ("D10", "        if proc.returncode == 0:\n", "        if True:\n", case_writer_branch_requires_eol_ancestry, "EOL.mot_nhanh"),
    ("D8", "    if co:\n        return", "    if co == '.githooks':\n        return", case_hook_activation, "A4.giu_gia_tri_khac"),
    ("D11", "if r.returncode not in (0, 1):", "if False:", case_hook_activation, "A4.khong_doc_duoc"),
    ("D12", '.removesuffix("\\0")', '.removesuffix("\\0").strip()', case_hook_activation, "A4.giu_khoang_trang"),
    ("P1", "bo qua\"\n  exit 0\n", "bo qua\"\n", case_hook_activation, "A4.sau_khoi_thoat"),
    ("P2", " truoc-push-bat\n", " truoc-push-bat-cu\n", case_hook_activation, "A4.nang_luc"),
    ("P3", "if co python3; then PY=python3\nelif co python; then PY=python\n", "if co python3 || co python; then :\n", case_hook_activation, "A4.bat_that"),
)


def case_mutants_die_at_their_own_check(root):
    global NGUON, HOOK_DOI, PHIEN_DOI
    hong = []
    for ten, goc, thay, ca, ma in DOT_BIEN:
        tep = HOOK_SOURCE if ten in ("D0", "D10") else PHIEN if ten[0] == "P" else MODULE
        chot("A5.neo", tep.read_text(encoding="utf-8").count(goc) == 1, ten)
        if tep == MODULE:
            NGUON = MODULE_NGUON.replace(goc, thay)
        elif tep == PHIEN:
            PHIEN_DOI = (goc, thay)
        else:
            HOOK_DOI = (goc, thay)
        (root / ten).mkdir()
        try:
            ca(root / ten)
            hong.append(f"{ten}: SONG")
        except Exception as e:
            if not (isinstance(e, TinHieuChotCa) and str(e).startswith(ma + ": ")):
                hong.append(f"{ten}: chet sai chot {e!r:.200}")
        finally:
            NGUON, HOOK_DOI, PHIEN_DOI = None, ("", "", 0), ("", "", 0)
    chot("A5.dot_bien", not hong, "; ".join(hong))
    return True


CASES = [
    case_writer_branch_requires_eol_ancestry,
    case_master_requires_green_full_gate,
    case_master_gates_exact_pushed_snapshot,
    case_zero_rc_without_positive_evidence_blocks_master,
    case_absolute_git_dir_does_not_redirect_snapshot,
    case_multi_ref_is_atomic_and_delete_tag_are_ignored,
    case_missing_required_object_blocks_push,
    case_unexpected_gate_exception_blocks_master,
    case_missing_python_blocks_with_reason,
    case_every_branch_requires_record,
    case_review_run_is_verified,
    case_record_written_then_push_passes,
    case_hook_activation,
    case_mutants_die_at_their_own_check,
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    passed = 0
    failed = []
    for case in CASES:
        with tempfile.TemporaryDirectory(prefix="wp52_pre_push_") as tmp:
            try:
                ok = bool(case(Path(tmp)))
            except Exception as exc:  # fail loud: the suite must never skip infrastructure failures
                ok = False
                print("  ! %s: %r" % (case.__name__, exc))
            finally:
                os.chdir(SOURCE_ROOT)   # `nap` da vao kho do ga; Windows khong xoa duoc thu muc dang la cwd
        print("%s %s" % ("PASS" if ok else "FAIL", case.__name__))
        if ok:
            passed += 1
        else:
            failed.append(case.__name__)
    print("\n%d/%d dat" % (passed, len(CASES)))
    if failed:
        print("HONG: %s" % ", ".join(failed))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
