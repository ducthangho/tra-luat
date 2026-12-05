"""Run the three pinned WP1640 defensive fixtures on 64-bit Windows."""
import argparse
import contextlib
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

PREFIX = "ops/fixtures/wp1640/"
MODULE = "wp1615_lease_wire"
PINS = {
    "reference/wp1615_lease_wire.py": ("0133421c2e62f7b4e63463d33527d74db61101b5", "7ff87c6441626aa48f7c37938dfdb38e8473aca7f26cbe35fa5487785a344f75"),
    "suite.py": ("2a83982dcfdeeeccb46ce72827782c34086250f4", "b3480d52ca01a5195d4f606b16b0d4eb06c1469c60dd83ed66a2207c438eeb1c"),
    "specs/wp1624-local-lease-v2.md": ("031ca3f52c802590c443e25cb394955c742bb727", "988f8c6458583e367888711d3579f4e84a7ea6e243108e471057d84d5c2844b7"),
}
CASES = [f"W{i:02}" for i in range(1, 15)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(path):
    path = Path(path)
    require(path.is_absolute() and ".." not in path.parts, f"Expected absolute path: {path}")
    for item in (path, *path.parents):
        if os.path.lexists(item):
            require(not item.lstat().st_file_attributes & 1024, f"Reparse point: {item}")
    return path


def digest(path):
    return hashlib.sha256(checked(path).read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, checked(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def guard(ssh, root):
    original = subprocess.Popen
    signature = inspect.signature(original)

    def popen(*args, **kwargs):
        call = signature.bind(*args, **kwargs).arguments
        argv = call["args"]
        if (call.get("shell") or call.get("executable") is not None or
                not isinstance(argv, (list, tuple)) or not argv or
                not all(isinstance(arg, str) for arg in argv) or Path(argv[0]) != ssh):
            raise PermissionError("Only direct calls to pinned OpenSSH are permitted")
        cwd = checked(call["cwd"])
        env = call["env"]
        require(cwd.is_relative_to(root) and cwd.is_dir(), "Expected private child cwd")
        for key in ("HOME", "USERPROFILE", "ProgramData", "TEMP", "TMP"):
            require(Path(env[key]) == cwd, f"Unexpected fixture environment: {key}")
        require(set(env) <= {"HOME", "USERPROFILE", "ProgramData", "TEMP", "TMP", "SystemRoot"},
                "Unexpected fixture environment key")
        return original(*args, **kwargs)

    def audit(event, args):
        if event in {"os.system", "os.startfile", "os.startfile/2", "os.spawn", "os.exec", "os.posix_spawn"}:
            raise PermissionError(f"Disallowed process API: {event}")

    sys.addaudithook(audit)
    subprocess.Popen = popen
    checks = {}
    for key, probe in (("popen_shell_blocked", lambda: subprocess.Popen([str(ssh)], shell=True)),
                       ("os_system_blocked", lambda: os.system(""))):
        try:
            probe()
        except PermissionError:
            checks[key] = True
        else:
            checks[key] = False
    return checks


def run_suite(suite, receipt):
    tests = unittest.defaultTestLoader.loadTestsFromTestCase(suite.FixtureWire)
    ids = {test.id(): test._testMethodName.split("_")[1] for test in tests}
    require(len(ids) == 14 and sorted(ids.values()) == CASES, "Unexpected case inventory")
    cases = receipt["cases"]

    class Result(unittest.TestResult):
        def addSuccess(self, test):
            super().addSuccess(test)
            cases[ids[test.id()]] = {"status": "pass", "detail": ""}

    result = Result()
    tests.run(result)
    receipt["suite_rc"] = int(not result.wasSuccessful())
    for status, rows in (("fail", result.failures), ("error", result.errors), ("skip", result.skipped)):
        for test, detail in rows:
            case = ids.get(getattr(test, "test_case", test).id())
            if case:
                cases[case] = {"status": status, "detail": detail}
            else:
                receipt.setdefault("fixture_errors", []).append(detail)
    require(result.testsRun == 14 and receipt["suite_rc"] == 0 and
            all(row["status"] == "pass" for row in cases.values()), "Expected 14 passing tests")


def qualify(args, receipt):
    require(sys.platform == "win32" and sys.maxsize > 2**32 and sys.flags.isolated and
            sys.dont_write_bytecode, "Use 64-bit Windows Python with -I -B")
    repo = checked(args.repo).resolve(strict=True)
    require(re.fullmatch("[0-9a-f]{40}", args.commit), "Expected a full commit ID")
    ssh = checked(args.ssh_keygen)
    canonical = checked(Path(os.environ["SystemRoot"]) / "System32/OpenSSH/ssh-keygen.exe")
    require(ssh == canonical and ssh.is_file() and ssh.resolve() == canonical.resolve(), "Wrong OpenSSH")
    environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}

    def git(*argv):
        return subprocess.check_output(["git", "--no-replace-objects", "-C", repo, *argv], env=environment)

    require(Path(os.fsdecode(git("rev-parse", "--show-toplevel")).strip()) == repo, "Wrong repository")
    require(git("rev-parse", "HEAD").decode().strip() == args.commit and
            not git("status", "--porcelain", "--untracked-files=all"), "Unexpected HEAD or dirty checkout")
    receipt["tree"] = git("rev-parse", "HEAD^{tree}").decode().strip()
    receipt["ssh_keygen"] = str(ssh.resolve())
    fixture_dir = checked(repo / PREFIX)
    sources = [fixture_dir, *(Path(p).absolute() for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p)]
    for directory in sources:
        require(not any(os.path.lexists(directory / name) for name in (MODULE, MODULE + ".py", MODULE + ".pyc")),
                f"Shadow module in {directory}")
    require(MODULE not in sys.modules, "Unexpected preloaded validator")
    cwd = Path.cwd().resolve()
    sys.path[:] = [entry for entry in sys.path if entry and Path(entry).resolve() != cwd
                   and not Path(entry).resolve().is_relative_to(repo)]
    with tempfile.TemporaryDirectory(prefix="wp1640-") as tmp:
        root = checked(Path(tmp)).resolve()
        require(not root.is_relative_to(repo), "Fixture temp inside checkout")
        for name, (oid, sha) in PINS.items():
            path = PREFIX + name
            checked(repo / path)
            entry = git("ls-tree", "-z", args.commit, "--", path)
            require(entry == f"100644 blob {oid}\t{path}\0".encode(), f"Wrong Git entry: {path}")
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git("cat-file", "blob", oid))
            require(digest(target) == sha, f"Wrong extracted bytes: {name}")
        module_name, suite_name, schema_name = PINS
        module_path = root / module_name
        receipt.update(module_path=PREFIX + module_name, module_blob=PINS[module_name][0],
                       module_sha256=digest(module_path), suite_sha256=digest(root / suite_name),
                       schema_sha256=digest(root / schema_name), loaded_file=str(module_path))
        system_root = os.environ["SystemRoot"]
        os.environ.clear()
        os.environ.update(SystemRoot=system_root, PATH=str(ssh.parent), PATHEXT=".EXE",
                          TEMP=tmp, TMP=tmp, HOME=tmp, USERPROFILE=tmp, ProgramData=tmp,
                          SSH_AUTH_SOCK=str(root / "absent-agent"), NoDefaultCurrentDirectoryInExePath="1")
        tempfile.tempdir = tmp
        with contextlib.chdir(root):
            require(Path(shutil.which("ssh-keygen") or "") == ssh, "OpenSSH search mismatch")
            receipt["negative_checks"] = guard(ssh, root)
            require(all(receipt["negative_checks"].values()), "Process guard failed")
            module = load(MODULE, module_path)
            suite = load("wp1640_suite", root / suite_name)
            require(suite.wire is module, "Unexpected suite import")
            run_suite(suite, receipt)
            require(sys.modules[MODULE] is module and Path(module.__file__) == module_path
                    and Path(suite.__file__) == root / suite_name, "Module identity changed")
            for name, (_, sha) in PINS.items():
                require(digest(root / name) == sha, f"Fixture changed: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("repo", "commit", "ssh-keygen", "out"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args()
    out = checked(args.out)
    require(not out.resolve().is_relative_to(checked(args.repo).resolve()), "Receipt inside checkout")
    receipt = {"commit": args.commit, "suite_rc": None, "driver_rc": 1, "negative_checks": {},
               "cases": {key: {"status": "not_run", "detail": ""} for key in CASES}}
    with out.open("x", encoding="utf-8") as stream:
        try:
            qualify(args, receipt)
            receipt["driver_rc"] = 0
        except Exception as exc:
            receipt["error"] = f"{type(exc).__name__}: {exc}"
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    return receipt["driver_rc"]


if __name__ == "__main__":
    raise SystemExit(main())
