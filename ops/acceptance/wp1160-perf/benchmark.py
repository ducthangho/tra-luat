#!/usr/bin/env python3
"""Pha B (wp1837 / F04 / G3): Oracle nghiệm thu phản chứng và benchmark tái lập cho `ai-dang-giu`.

Chạy độc lập ngoài checkout thật trên 5 kho workload tất định (W1, W2, W3, W4a, W4b), đo tiến trình
con thật qua lớp con `subprocess.Popen` (vòng ngoài độc lập cho cả `fixture_ref` lẫn
`--candidate-callable`), tính mô hình F04 (Fw, Iw, M, Gw, Dw, expand_pairs, provenance,
samples_ms/median_ms/p95_ms) và thẩm định 6 điều kiện O1–O6 (fail-closed rc=12).
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib
import io
import json
import math
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ops import lease_publish as lp  # noqa: E402

RC_OK = 0
RC_FAIL = 12
PHASES_REQUIRED = ("ancestry", "phase_1_lease", "phase_2_guard", "phase_3_forecast")
EXPAND_PHASES = ("phase_1_lease", "phase_2_guard", "phase_3_forecast")
MODE_SPEC = {
    "smoke": {"w1": 12, "w2": 24, "w3_refs": 24, "w3_roots": 8, "w4": 12, "repeats": 2},
    "full": {"w1": 120, "w2": 790, "w3_refs": 790, "w3_roots": 80, "w4": 120, "repeats": 3},
}
TARGET_PATH = "ops/lease_publish.py"
_GIT_ENV_FIX = {
    "GIT_AUTHOR_NAME": "wp1837",
    "GIT_AUTHOR_EMAIL": "wp1837@example.invalid",
    "GIT_COMMITTER_NAME": "wp1837",
    "GIT_COMMITTER_EMAIL": "wp1837@example.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
    "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
}


def ep_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, ValueError):
            pass


def _tinh_p95(samples: list[float]) -> float:
    """Phân vị 95 nearest-rank: `sorted(s)[math.ceil(0.95 * len(s)) - 1]` (luôn >= median)."""
    ordered = sorted(samples)
    idx = min(len(ordered) - 1, max(0, math.ceil(0.95 * len(ordered)) - 1))
    return round(ordered[idx], 3)


def giai_git_exe_that() -> str:
    """Giải Git thực thi trực tiếp qua `--exec-path` (tránh `cmd/git.exe` trên Windows gây H3)."""
    p = subprocess.run([lp._git_exe_toi_thieu(), "--exec-path"], capture_output=True, check=True)
    ep = p.stdout.decode("utf-8").strip()
    git = Path(ep).parent.parent / "bin" / ("git.exe" if sys.platform == "win32" else "git")
    if not git.is_file():
        raise RuntimeError(f"KHÔNG_XÁC_ĐỊNH: Git thật suy từ --exec-path không tồn tại: {git}")
    return str(git)


def _git_bytes(cwd: Path, git_exe: str, *args: str, stdin_bytes: bytes | None = None) -> bytes:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(_GIT_ENV_FIX)
    p = subprocess.run([git_exe, "-C", str(cwd), *args], input=stdin_bytes, capture_output=True, env=env)
    if p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} rc={p.returncode}: {p.stderr.decode('utf-8', 'replace').strip()}")
    return p.stdout


def _xoa_chi_doc(path: Path) -> None:
    """Xóa tệp/thư mục chứa loose Git objects mode 0o444 an toàn trên Windows (hạ quyền 0o700 trước khi xóa)."""
    def _ha_quyen(fn, p, _err):
        try:
            os.chmod(p, 0o700)
        except OSError:
            pass
        fn(p)

    if path.is_dir() and not path.is_symlink():
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=_ha_quyen)
        else:
            shutil.rmtree(path, onerror=_ha_quyen)
    else:
        try:
            os.chmod(path, 0o700)
        except OSError:
            pass
        path.unlink()


def _batch_spawns(sum_m: int) -> int:
    """wp1846 H4: một `KhoObject` mở đúng MỘT `cat-file --batch` ở miss đầu tiên rồi dùng lại; không miss ⇒ không mở."""
    return 1 if sum_m > 0 else 0


def _lstat_dd(p: Path) -> tuple[int, int]:
    st = os.lstat(p)
    return (st.st_dev, st.st_ino)


def _lease_yaml(lease_id: str, duong: str, seed: int) -> bytes:
    return (
        f"lease_id: {lease_id}\npacket_id: wp1837\npacket_issue: 1837\n"
        f"nguoi_giu: claude-b-{seed}\nlease_expires_at_utc: '2099-12-31T23:59:59Z'\n"
        f"write_set:\n  - {duong}\n"
    ).encode("utf-8")


def _tao_commit(R: Path, git_exe: str, files: dict[str, bytes], msg: str,
                parent: str | None = None) -> tuple[str, str, dict[str, str]]:
    blobs: dict[str, str] = {}
    trees_by_dir: dict[str, list[tuple[str, str, str]]] = {}
    for rel, data in sorted(files.items()):
        oid = _git_bytes(R, git_exe, "hash-object", "-w", "--stdin", stdin_bytes=data).decode("utf-8").strip()
        blobs[rel] = oid
        parts = rel.split("/")
        key = "" if len(parts) == 1 else "/".join(parts[:-1])
        trees_by_dir.setdefault(key, []).append(("100644 blob", oid, parts[-1]))

    def _build_tree(prefix: str) -> str:
        entries = list(trees_by_dir.get(prefix, []))
        depth = len(prefix.split("/")) if prefix else 0
        child_dirs = sorted({
            d.split("/")[depth] for d in trees_by_dir
            if d and (not prefix or d.startswith(prefix + "/")) and d != prefix
        })
        for sub in child_dirs:
            sub_oid = _build_tree(f"{prefix}/{sub}" if prefix else sub)
            entries.append(("040000 tree", sub_oid, sub))
        lines = b"".join(f"{mt} {oid}\t{name}\n".encode("utf-8") for mt, oid, name in sorted(entries, key=lambda x: x[2]))
        return _git_bytes(R, git_exe, "mktree", stdin_bytes=lines).decode("utf-8").strip()

    root_oid = _build_tree("")
    args = ["commit-tree", root_oid, "-m", msg] + (["-p", parent] if parent else [])
    return _git_bytes(R, git_exe, *args).decode("utf-8").strip(), root_oid, blobs


def _chuyen_sang_alternate(R: Path, alt_obj: Path) -> None:
    """Chuyển toàn bộ object của R sang alt_obj, xóa bằng `_xoa_chi_doc` và gắn alternates POSIX/LF."""
    r_obj = R / ".git" / "objects"
    alt_obj.mkdir(parents=True, exist_ok=True)
    for item in list(r_obj.iterdir()):
        if item.name == "info":
            continue
        dst = alt_obj / item.name
        if item.is_dir():
            for sub in item.rglob("*"):
                if sub.is_file():
                    target = alt_obj / sub.relative_to(r_obj)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if not target.exists():
                        shutil.copy2(sub, target)
            _xoa_chi_doc(item)
        else:
            if not dst.exists():
                shutil.copy2(item, dst)
            _xoa_chi_doc(item)
    info_dir = r_obj / "info"
    info_dir.mkdir(parents=True, exist_ok=True)
    (info_dir / "alternates").write_bytes((alt_obj.resolve().as_posix() + "\n").encode("utf-8"))


def _tao_ghim(R: Path, P: Path, sach: Path, base_dir: Path, git_exe: str, master_oid: str) -> dict[str, Any]:
    return {
        "git_exe": git_exe,
        "duong": {
            "kho_quan_sat": str(R),
            "thu_muc_sach": str(sach.resolve()),
            "gitdir_P": str(P.resolve()),
            "tran_discovery": str(base_dir.resolve()),
        },
        "remote_hop_le": ("origin",),
        "remote_canonical": "origin",
        "nhanh_mac_dinh": "master",
        "upstream": {"refs/heads/master": ("refs/remotes/origin/master", master_oid)},
        "alias_cho_phep": {"refs/remotes/origin/HEAD": "refs/remotes/origin/master"},
        "tran_occurrence": 10000,
        "dinh_danh_R": {
            "goc": _lstat_dd(R), "gitdir": _lstat_dd(R / ".git"), "refs": _lstat_dd(R / ".git" / "refs"),
            "config_sha256": hashlib.sha256((R / ".git" / "config").read_bytes()).hexdigest(),
        },
        "dinh_danh_P": {
            "goc": _lstat_dd(P), "refs": _lstat_dd(P / "refs"),
            "config_sha256": hashlib.sha256((P / "config").read_bytes()).hexdigest(),
        },
    }


def dung_workload(base_dir: Path, name: str, mode: str, seed: int, git_exe: str) -> dict[str, Any]:
    """Dựng 1 trong 5 kho workload tất định (W1, W2, W3, W4a, W4b) trên kho tạm cô lập."""
    cfg = MODE_SPEC[mode]
    wdir = base_dir / name
    R, P, sach, trace = wdir / "R", wdir / "P.git", wdir / "sach", wdir / "trace"
    for d in (R, sach, trace):
        d.mkdir(parents=True, exist_ok=True)
    _git_bytes(R, git_exe, "init", "-q", "-b", "master")

    shared_lease = _lease_yaml(f"lease-shared-{seed}", TARGET_PATH, seed)
    aux_lease = _lease_yaml(f"lease-aux-{seed}", "ops/other.py", seed)
    commits, roots, shared_blobs, all_blobs, ref_map = [], [], set(), set(), {}

    if name in ("W1", "W2", "W4a", "W4b"):
        total_refs = cfg["w1"] if name == "W1" else cfg["w2"] if name == "W2" else cfg["w4"]
        c0, r0, b0 = _tao_commit(
            R, git_exe,
            {"ops/leases/shared.yaml": shared_lease, "ops/leases/aux.yaml": aux_lease, "README.txt": f"s={seed}\n".encode()},
            f"base-c0-{seed}",
        )
        commits.append(c0); roots.append(r0)
        shared_blobs.add(b0["ops/leases/shared.yaml"]); all_blobs.update(b0.values())
        extra = total_refs - 2
        ref_map["master"] = c0
        for i in range(extra):
            ref_map[f"a-{i:04d}"] = c0
        if name == "W4b":
            c1, r1, b1 = _tao_commit(
                R, git_exe,
                {"ops/leases/shared.yaml": shared_lease, "ops/leases/aux.yaml": aux_lease, "README.txt": f"s={seed}-b\n".encode()},
                f"W4b-c1-{seed}", parent=c0,
            )
            commits.append(c1); roots.append(r1); all_blobs.update(b1.values())
            ref_map[f"a-{extra - 1:04d}"] = c1
    elif name == "W3":
        total_refs, n_roots, prev = cfg["w3_refs"], cfg["w3_roots"], None
        for idx in range(n_roots):
            ci, ri, bi = _tao_commit(
                R, git_exe,
                {"ops/leases/shared.yaml": shared_lease, "ops/leases/aux.yaml": aux_lease, f"m/r-{idx:03d}.txt": f"{seed}:{idx}\n".encode()},
                f"W3-c{idx:03d}-{seed}", parent=prev,
            )
            commits.append(ci); roots.append(ri)
            shared_blobs.add(bi["ops/leases/shared.yaml"]); all_blobs.update(bi.values())
            prev = ci
        ref_map["master"] = commits[0]
        for i in range(total_refs - 2):
            ref_map[f"r-{i:04d}"] = commits[i % n_roots]
    else:
        raise ValueError(f"Workload không hợp lệ: {name}")

    p_lines = [f"update refs/heads/{k} {v}".encode("utf-8") for k, v in sorted(ref_map.items())]
    r_lines = [f"update refs/heads/master {ref_map['master']}".encode("utf-8")]
    r_lines += [f"update refs/remotes/origin/{k} {v}".encode("utf-8") for k, v in sorted(ref_map.items())]
    _git_bytes(R, git_exe, "update-ref", "--stdin", stdin_bytes=b"\n".join(r_lines) + b"\n")
    _git_bytes(R, git_exe, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/master")

    _git_bytes(wdir, git_exe, "clone", "-q", "--bare", str(R), str(P))
    _git_bytes(P, git_exe, "update-ref", "--stdin", stdin_bytes=b"\n".join(p_lines) + b"\n")
    _git_bytes(P, git_exe, "symbolic-ref", "HEAD", "refs/heads/master")
    p_refs = _git_bytes(P, git_exe, "for-each-ref", "--format=%(refname)").decode("utf-8").splitlines()
    del_lines = [f"delete {rf}".encode("utf-8") for rf in p_refs if not rf.startswith("refs/heads/")]
    if del_lines:
        _git_bytes(P, git_exe, "update-ref", "--stdin", stdin_bytes=b"\n".join(del_lines) + b"\n")
    _git_bytes(R, git_exe, "remote", "add", "origin", P.resolve().as_uri())

    store_count = 1
    if name in ("W4a", "W4b"):
        _chuyen_sang_alternate(R, wdir / "alt.git" / "objects")
        store_count = 2

    ghim = _tao_ghim(R, P, sach, wdir, git_exe, ref_map["master"])
    manifest_core = {
        "name": name, "mode": mode, "seed": seed,
        "ref_count": 2 + len(ref_map) - 1,
        "distinct_commits": len(set(commits)),
        "distinct_roots": len(set(roots)),
        "distinct_blobs": len(all_blobs),
        "shared_blobs": sorted(shared_blobs),
        "store_count": store_count,
        "commits": sorted(set(commits)),
        "roots": sorted(set(roots)),
        "refs": sorted(ref_map.items()),
    }
    manifest_core["workload_sha256"] = hashlib.sha256(
        json.dumps(manifest_core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {"manifest": manifest_core, "R": R, "P": P, "trace": trace, "ghim": ghim}


class _SpawnTracker:
    """Bọc `subprocess.Popen` bằng lớp con bảo toàn trọn vẹn giao diện Popen và khôi phục trong finally."""

    def __init__(self) -> None:
        self.phase: str = "fixed"
        self.events: list[dict[str, Any]] = []

    @contextlib.contextmanager
    def active(self):
        tracker = self
        OrigPopen = subprocess.Popen

        class TrackedPopen(OrigPopen):
            def __init__(self, args, *pargs, **kwargs):
                t0 = time.monotonic()
                argv = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]
                rec = {"argv": argv, "phase": tracker.phase, "pid": None, "rc": None, "elapsed_ms": 0.0, "t0": t0}
                tracker.events.append(rec)
                try:
                    super().__init__(args, *pargs, **kwargs)
                    rec["pid"] = self.pid
                except Exception:
                    rec["rc"] = -1
                    rec["elapsed_ms"] = round((time.monotonic() - t0) * 1000.0, 3)
                    raise
                self._wp1837_rec = rec

            def wait(self, timeout=None):
                rc = super().wait(timeout=timeout)
                self._wp1837_rec["rc"] = rc
                self._wp1837_rec["elapsed_ms"] = round((time.monotonic() - self._wp1837_rec["t0"]) * 1000.0, 3)
                return rc

            def poll(self):
                rc = super().poll()
                if rc is not None and self._wp1837_rec["rc"] is None:
                    self._wp1837_rec["rc"] = rc
                    self._wp1837_rec["elapsed_ms"] = round((time.monotonic() - self._wp1837_rec["t0"]) * 1000.0, 3)
                return rc

        subprocess.Popen = TrackedPopen  # type: ignore[misc]
        try:
            yield self
        finally:
            subprocess.Popen = OrigPopen  # type: ignore[misc]
            for ev in self.events:
                ev.pop("t0", None)


_PRE_C_BASELINE_SHA = "28594ac54b9dc0b4f418542762ba5c75f8028716"
_PRE_C_MOD_CACHE: dict[str, Any] = {}


def _nap_baseline_mod() -> tuple[Any, bool]:
    """Tải `ops/lease_publish.py` tiền Pha C để so baseline trung thực (fallback đường cũ nếu clone nông)."""
    if "res" in _PRE_C_MOD_CACHE:
        return _PRE_C_MOD_CACHE["res"]
    p = subprocess.run([giai_git_exe_that(), "-C", str(ROOT_DIR), "show", f"{_PRE_C_BASELINE_SHA}:ops/lease_publish.py"],
                       capture_output=True)
    if p.returncode == 0 and p.stdout:
        import atexit, importlib.util
        td = Path(tempfile.mkdtemp(prefix="wp1160_base_"))
        atexit.register(shutil.rmtree, td, True)
        f = td / "lease_publish_pre_c.py"
        f.write_bytes(p.stdout)
        sp = importlib.util.spec_from_file_location("_lp_pre_c_baseline", f)
        assert sp and sp.loader
        mod = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(mod)
        _PRE_C_MOD_CACHE["res"] = (mod, False)
        return mod, False
    _PRE_C_MOD_CACHE["res"] = (lp, True)
    return lp, True


def _chay_baseline(wl: dict[str, Any], repeats: int) -> dict[str, Any]:
    """Chạy baseline in-process `ai-dang-giu --du-bao` (đường cũ tiền Pha C) trên kho wl['R']."""
    base_mod, ep_duong_cu = _nap_baseline_mod()
    samples_ms: list[float] = []
    last_spawns, holders, rc, map_ref = 0, [], RC_FAIL, {}
    for _ in range(repeats):
        buf, tracker = io.StringIO(), _SpawnTracker()
        t0 = time.monotonic()
        goc_cu = getattr(base_mod, "_GOI_GIT_GOC", None)
        if ep_duong_cu and hasattr(base_mod, "_GOI_GIT_GOC"):
            base_mod._GOI_GIT_GOC = None
        try:
            with tracker.active(), contextlib.redirect_stdout(buf):
                rc = base_mod.main(["ai-dang-giu", "--root", str(wl["R"]), "--du-bao", "--nhanh-mac-dinh", "master", TARGET_PATH])
        finally:
            if ep_duong_cu and hasattr(base_mod, "_GOI_GIT_GOC"):
                base_mod._GOI_GIT_GOC = goc_cu
        samples_ms.append(round((time.monotonic() - t0) * 1000.0, 3))
        last_spawns = len(tracker.events)
        holders, map_ref = [], {}
        for ln in buf.getvalue().splitlines():
            if ln.startswith("NGƯỜI_GIỮ "):
                _, _, rhs = ln.partition(": ")
                holders = [] if rhs == "không có" else [x.strip() for x in rhs.split(",") if x.strip()]
            elif ln.startswith("DU_BAO: ") and "\tMAP_REF " in ln:
                lid = ln[len("DU_BAO: "):].split("\t", 1)[0].split(" · ")[0].strip()
                map_ref[lid] = int(ln.split("\tMAP_REF ", 1)[1].split(" ", 1)[0])
    return {
        "workload_sha256": wl["manifest"]["workload_sha256"],
        "seed": wl["manifest"]["seed"],
        "ngan_sach": dict(lp.NGAN_SACH_MAC_DINH),
        "rc": rc,
        "verdict": "DANG_GIU" if rc == lp.RC_DANG_GIU else ("KHONG_CO" if rc == lp.RC_OK else "LOI"),
        "holders": sorted(holders),
        "map_ref": map_ref,
        "real_spawn_count": last_spawns,
        "samples_ms": samples_ms,
        "median_ms": round(statistics.median(samples_ms), 3),
        "p95_ms": _tinh_p95(samples_ms),
    }


def _fixture_ref_candidate(wl: dict[str, Any], luot_idx: int, *,
                           reset_memo: bool = False,
                           inject_untracked_popen: bool = False,
                           skip_guard: bool = False,
                           tamper_nguon: str | None = None) -> dict[str, Any]:
    """Bộ đối chiếu Pha B (`fixture_ref`): `_anh_ref_nguon_fixture` sau cổng `da_chung_nhan` + 1 `KhoObject` lạnh."""
    import yaml

    tracker = _SpawnTracker()
    phase_misses: dict[str, int] = {p: 0 for p in PHASES_REQUIRED}
    phase_hits: dict[str, int] = {p: 0 for p in PHASES_REQUIRED}
    raw_keys_seen: list[list[str]] = []
    raw_key_counts: dict[tuple[str, str], int] = {}
    expand_pairs: list[list[str]] = []
    expand_seen: set[tuple[str, str]] = set()
    doc_calls = failed_spawns = edges = rows = dwell_rereads = 0
    nguon_val = "chua_chung_nhan"
    kho: lp.KhoObject | None = None

    with tracker.active():
        tracker.phase = "fixed"
        bang = lp._anh_ref_nguon_fixture(wl["ghim"], str(wl["trace"]), f"b{luot_idx}", None)
        last_row = bang[-1] if bang else ()
        if isinstance(last_row, tuple) and len(last_row) == 2 and last_row[0] == "nguon_chung_nhan":
            nguon_val = str(last_row[1])
        if tamper_nguon is not None:
            nguon_val = tamper_nguon
        if nguon_val != "da_chung_nhan":
            return {"nguon_chung_nhan": nguon_val, "rc": RC_FAIL, "verdict": "LOI_CHUNG_NHAN"}

        bang_map = dict(bang)
        occ_rows = bang_map.get("occurrence", ())
        mien_lease = set(dict(bang_map.get("mien", ())).get("lease", ()))
        ref_rows = [r for r in occ_rows if isinstance(r, tuple) and len(r) == 8 and r[5] == "cuc_bo" and r[1] in mien_lease]
        fw_count = len(tracker.events)

        tracker.phase = "constructor"
        c0_spawns = len(tracker.events)
        kho = lp.KhoObject(wl["R"])
        iw_count = 1
        ctor_spawns = len(tracker.events) - c0_spawns
        orig_doc = kho.doc

        def tracked_doc(oid: str, loai_mong_doi: str) -> bytes:
            nonlocal doc_calls, dwell_rereads, failed_spawns
            doc_calls += 1
            key = (loai_mong_doi, oid)
            in_memo = key in kho.memo
            before = len(tracker.events)
            try:
                res = orig_doc(oid, loai_mong_doi)
            except Exception:
                if len(tracker.events) > before:
                    failed_spawns += 1
                raise
            if in_memo:
                phase_hits[tracker.phase] += 1
            else:
                phase_misses[tracker.phase] += 1
                prev_cnt = raw_key_counts.get(key, 0)
                if prev_cnt > 0:
                    dwell_rereads += 1
                raw_key_counts[key] = prev_cnt + 1
                if prev_cnt == 0:
                    raw_keys_seen.append([loai_mong_doi, oid])
            return res

        kho.doc = tracked_doc  # type: ignore[method-assign]

        try:
            tracker.phase = "ancestry"
            commit_to_root: dict[str, str] = {}
            ref_commits: list[tuple[str, str]] = []
            for row in ref_rows:
                ref_name, oid = row[1], row[2]
                ref_commits.append((ref_name, oid))
                if oid not in commit_to_root:
                    rt, parents = kho.commit(oid)
                    commit_to_root[oid] = rt
                    edges += len(parents)

            tracker.phase = "phase_1_lease"
            root_leases: dict[str, dict[str, tuple[str, str, str]]] = {}
            cac_lease: list[dict[str, Any]] = []
            seen_bp: set[tuple[str, str]] = set()
            for ref_name, oid in ref_commits:
                rt = commit_to_root[oid]
                if (rt, "phase_1_lease") not in expand_seen:
                    expand_seen.add((rt, "phase_1_lease"))
                    expand_pairs.append([rt, "phase_1_lease"])
                    root_leases[rt] = kho.namespace(rt, "ops/leases")
                for path, (_, loai, blob) in sorted(root_leases[rt].items()):
                    if loai == "blob" and path.endswith((".yaml", ".yml")):
                        rows += 1
                        if (blob, path) not in seen_bp:
                            seen_bp.add((blob, path))
                            lease = yaml.safe_load(kho.doc(blob, "blob").decode("utf-8"))
                            cac_lease.append({"lease": lease, "blob": blob, "path": path, "ref": ref_name})

            if reset_memo:
                kho.memo.clear()

            if not skip_guard:
                tracker.phase = "phase_2_guard"
                for _, oid in ref_commits:
                    rt = commit_to_root[oid]
                    if (rt, "phase_2_guard") not in expand_seen:
                        expand_seen.add((rt, "phase_2_guard"))
                        expand_pairs.append([rt, "phase_2_guard"])
                        if kho.namespace(rt, lp.THU_MUC_SO):
                            raise lp.Chan(RC_FAIL, "KHÔNG_XÁC_ĐỊNH: sổ thu hồi không rỗng")

            tracker.phase = "phase_3_forecast"
            prov_pair_counts: dict[str, int] = {}
            root_forecast: dict[str, dict[str, tuple[str, str, str]]] = {}
            for _, oid in ref_commits:
                rt = commit_to_root[oid]
                if (rt, "phase_3_forecast") not in expand_seen:
                    expand_seen.add((rt, "phase_3_forecast"))
                    expand_pairs.append([rt, "phase_3_forecast"])
                    root_forecast[rt] = kho.namespace(rt, "ops/leases")
                for path, (_, loai, blob) in sorted(root_forecast[rt].items()):
                    if loai == "blob":
                        k = f"{blob}:{path}"
                        prov_pair_counts[k] = prov_pair_counts.get(k, 0) + 1

            if inject_untracked_popen:
                subprocess.run([wl["ghim"]["git_exe"], "--version"], capture_output=True, check=True)

            holders = sorted({
                lp._lease_id_quet(m["lease"].get("lease_id"))
                for m in cac_lease
                if lp._lease_cham_duong(m["lease"], TARGET_PATH)
                and lp._phan_loai_lease(m["lease"]) == "CÒN_HẠN"
                and lp._bia_mo_doi_xung(m["lease"], cac_lease) is not True
                and lp._lease_id_quet(m["lease"].get("lease_id")) is not None
            })
            map_ref = {
                lp._lease_id_quet(m["lease"].get("lease_id")): prov_pair_counts.get(f"{m['blob']}:{m['path']}", 0)
                for m in cac_lease if lp._lease_id_quet(m["lease"].get("lease_id")) is not None
            }
            rc = lp.RC_DANG_GIU if holders else lp.RC_OK
            sum_m = sum(phase_misses.values())
            gw = fw_count + 3 * iw_count + _batch_spawns(sum_m)
            phases_ran = [p for p in PHASES_REQUIRED if (phase_misses[p] + phase_hits[p]) > 0]
            return {
                "candidate_kind": "fixture_ref",
                "nguon_chung_nhan": nguon_val,
                "workload_sha256": wl["manifest"]["workload_sha256"],
                "seed": wl["manifest"]["seed"],
                "ngan_sach": dict(kho.ngan_sach),
                "deadline": round(kho.deadline, 3),
                "store_count": 1 + len(kho.alternates),
                "alternates_count": len(kho.alternates),
                "ref_count": len(ref_commits),
                "rc": rc,
                "verdict": "DANG_GIU" if rc == lp.RC_DANG_GIU else "KHONG_CO",
                "holders": holders,
                "map_ref": map_ref,
                "Fw": fw_count, "Iw": iw_count, "ctor_spawns": ctor_spawns,
                "M_by_phase": phase_misses, "phase_hits": phase_hits,
                "sum_M": sum_m, "Gw": gw, "Dw": dwell_rereads,
                "real_spawn_count": len(tracker.events),
                "doc_calls": doc_calls, "failed_spawns": failed_spawns,
                "tong_bytes": kho.tong_bytes, "edges": edges, "rows": rows,
                "raw_keys": sorted(raw_keys_seen),
                "raw_key_counts": {f"{k[0]}:{k[1]}": v for k, v in sorted(raw_key_counts.items())},
                "expand_pairs": sorted(expand_pairs),
                "provenance_by_pair": prov_pair_counts,
                "cold_invocation": True,
                "phases_present": phases_ran,
            }
        finally:
            if kho is not None:
                kho.dong()


def _nap_callable(spec: str) -> Callable[..., dict[str, Any]]:
    mod_name, sep, fn_name = spec.partition(":")
    if not sep or not mod_name or not fn_name:
        raise ValueError(f"--candidate-callable phải có dạng module:func, nhận {spec!r}")
    return getattr(importlib.import_module(mod_name), fn_name)


def chay_mot_candidate(wl: dict[str, Any], luot_idx: int, *,
                       cand_fn: Callable[..., dict[str, Any]] | None = None,
                       cand_kind: str = "fixture_ref",
                       **kwargs: Any) -> dict[str, Any]:
    """Chạy 1 lượt candidate dưới `_SpawnTracker` vòng ngoài độc lập (bắt mọi Popen ẩn của callable)."""
    outer = _SpawnTracker()
    wl["_spawn_count"] = lambda: len(outer.events)
    try:
        with outer.active():
            res = cand_fn(wl, luot_idx) if cand_fn else _fixture_ref_candidate(wl, luot_idx, **kwargs)
    finally:
        wl.pop("_spawn_count", None)
    res["candidate_kind"] = cand_kind
    res["observed_real_spawn_count"] = len(outer.events)
    return res


def chay_benchmark(mode: str = "smoke", seed: int = 1160, repeats: int | None = None,
                   candidate_callable: str | None = None,
                   tamper_nguon: str | None = None,
                   mutate_w: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Chạy đủ 5 kho workload (W1, W2, W3, W4a, W4b) và gom báo cáo JSON chuẩn F04."""
    rep = repeats if repeats is not None else MODE_SPEC[mode]["repeats"]
    git_exe = giai_git_exe_that()
    git_ver = subprocess.run([git_exe, "--version"], capture_output=True, check=True).stdout.decode("utf-8").strip()
    head_sha = subprocess.run([git_exe, "-C", str(ROOT_DIR), "rev-parse", "HEAD"], capture_output=True, check=True).stdout.decode("utf-8").strip()
    tree_sha = subprocess.run([git_exe, "-C", str(ROOT_DIR), "rev-parse", "HEAD^{tree}"], capture_output=True, check=True).stdout.decode("utf-8").strip()
    cand_fn = _nap_callable(candidate_callable) if candidate_callable else None
    cand_kind = "production_reader" if candidate_callable else "fixture_ref"

    workloads_out: dict[str, Any] = {}
    with tempfile.TemporaryDirectory(prefix="wp1837_bench_") as td:
        base_dir = Path(td)
        for idx, name in enumerate(("W1", "W2", "W3", "W4a", "W4b")):
            wl = dung_workload(base_dir, name, mode, seed, git_exe)
            base_res = _chay_baseline(wl, rep)
            samples_ms, last_cand = [], {}
            mut_kw = (mutate_w or {}).get(name, {})
            for r_i in range(rep):
                t0 = time.monotonic()
                if cand_fn is not None:
                    last_cand = chay_mot_candidate(wl, idx * 10 + r_i, cand_fn=cand_fn, cand_kind=cand_kind)
                else:
                    last_cand = chay_mot_candidate(wl, idx * 10 + r_i, cand_kind=cand_kind,
                                                   tamper_nguon=tamper_nguon, **mut_kw)
                samples_ms.append(round((time.monotonic() - t0) * 1000.0, 3))
            if last_cand.get("nguon_chung_nhan") != "da_chung_nhan":
                return {
                    "meta": {"mode": mode, "seed": seed, "repeats": rep, "candidate_kind": cand_kind},
                    "nguon_chung_nhan": last_cand.get("nguon_chung_nhan", "chua_chung_nhan"),
                    "workloads": {},
                }
            last_cand["samples_ms"] = samples_ms
            last_cand["median_ms"] = round(statistics.median(samples_ms), 3)
            last_cand["p95_ms"] = _tinh_p95(samples_ms)
            workloads_out[name] = {"manifest": wl["manifest"], "baseline": base_res, "candidate": last_cand}

    return {
        "meta": {
            "head_sha": head_sha, "tree_sha": tree_sha, "seed": seed, "mode": mode, "repeats": rep,
            "candidate_kind": cand_kind, "platform": sys.platform, "git_version": git_ver,
            "python_version": sys.version.split()[0],
        },
        "nguon_chung_nhan": "da_chung_nhan",
        "workloads": workloads_out,
    }


def _check_samples(tag: str, block: dict[str, Any], repeats: int, ly_do: list[str]) -> None:
    s = block.get("samples_ms")
    if not isinstance(s, list) or len(s) != repeats or not s:
        ly_do.append(f"O6:{tag}:samples_len")
        return
    exp_med = round(statistics.median(s), 3)
    exp_p95 = _tinh_p95(s)
    if block.get("median_ms") != exp_med or block.get("p95_ms") != exp_p95 or exp_p95 < exp_med:
        ly_do.append(f"O6:{tag}:median_p95_mismatch")


def kiem_dinh_oracle(report: dict[str, Any]) -> tuple[bool, list[str]]:
    """Thẩm định toàn bộ 6 điều kiện O1–O6 (9 hàng F04 coverage.md dòng 244–252)."""
    ly_do: list[str] = []
    if report.get("nguon_chung_nhan") != "da_chung_nhan":
        return False, ["O1:nguon_chua_chung_nhan"]

    meta = report.get("meta") or {}
    mode = meta.get("mode", "smoke")
    if mode not in MODE_SPEC:
        return False, ["O6:invalid_mode"]
    cfg = MODE_SPEC[mode]
    expected_refs = {"W1": cfg["w1"], "W2": cfg["w2"], "W3": cfg["w3_refs"], "W4a": cfg["w4"], "W4b": cfg["w4"]}
    repeats = int(meta.get("repeats", 0))
    wls = report.get("workloads") or {}
    for req in ("W1", "W2", "W3", "W4a", "W4b"):
        if req not in wls:
            return False, [f"O6:missing_workload:{req}"]

    for name in ("W1", "W2", "W3", "W4a", "W4b"):
        m, b, c = wls[name]["manifest"], wls[name]["baseline"], wls[name]["candidate"]
        if c.get("nguon_chung_nhan") != "da_chung_nhan":
            ly_do.append(f"O1:{name}:nguon")
        if m.get("ref_count") != expected_refs[name] or c.get("ref_count") != expected_refs[name]:
            ly_do.append(f"O2:{name}:ref_count_spec")
        if (b.get("holders"), b.get("verdict"), b.get("rc"), b.get("map_ref")) != (
            c.get("holders"), c.get("verdict"), c.get("rc"), c.get("map_ref")
        ):
            ly_do.append(f"O2:{name}:parity")
        if c.get("cold_invocation") is not True:
            ly_do.append(f"O6:{name}:cold_invocation")
        mbp, ph = c.get("M_by_phase") or {}, c.get("phase_hits") or {}
        if set(c.get("phases_present") or ()) != set(PHASES_REQUIRED) or set(mbp) != set(PHASES_REQUIRED) or set(ph) != set(PHASES_REQUIRED):
            ly_do.append(f"O6:{name}:phases")
        elif any((mbp.get(p, 0) + ph.get(p, 0)) <= 0 for p in PHASES_REQUIRED):
            ly_do.append(f"O6:{name}:phase_activity")
        roots_m = set(m.get("roots") or ())
        ep_set = {tuple(x) for x in (c.get("expand_pairs") or ())}
        for ep_ph in EXPAND_PHASES:
            if not roots_m or {rt for rt, p in ep_set if p == ep_ph} != roots_m:
                ly_do.append(f"O6:{name}:expand_phase_missing:{ep_ph}")
        for f_req in ("doc_calls", "failed_spawns", "tong_bytes", "edges", "rows", "phase_hits", "deadline"):
            if f_req not in c:
                ly_do.append(f"O6:{name}:missing_{f_req}")
        if c.get("Iw", 0) < 1 or c.get("Fw", -1) < 0 or c.get("failed_spawns", -1) != 0:
            ly_do.append(f"O6:{name}:bounds_or_failed_spawns")
        if (b.get("workload_sha256"), b.get("seed"), b.get("ngan_sach")) != (
            c.get("workload_sha256"), c.get("seed"), c.get("ngan_sach")
        ) or b.get("workload_sha256") != m.get("workload_sha256"):
            ly_do.append(f"O6:{name}:env_mismatch")
        rkc = c.get("raw_key_counts") or {}
        rks = c.get("raw_keys") or []
        sum_mbp = sum(mbp.values())
        if c.get("sum_M") != sum_mbp or sum_mbp != sum(rkc.values()) or len(rks) != len(rkc):
            ly_do.append(f"O6:{name}:sum_M_or_raw_keys_mismatch")
        # B06(a): ngoài độ dài, raw_keys phải là ĐÚNG tập khoá của raw_key_counts và không trùng khoá
        # (cùng độ dài vẫn có thể lệch tập: thay một khoá thật bằng khoá giả, hoặc lặp khoá này che khoá kia).
        if {f"{tp}:{oid}" for tp, oid in rks} != set(rkc):
            ly_do.append(f"O6:{name}:raw_keys_set")
        if len(rks) != len({tuple(x) for x in rks}):
            ly_do.append(f"O6:{name}:raw_keys_dup")
        # B06(b): số đếm không âm; khoá đã ghi trong raw_key_counts thì phải được đọc thô ít nhất 1 lần.
        for ten_dem, dem, san in (("M_by_phase", mbp, 0), ("phase_hits", ph, 0), ("raw_key_counts", rkc, 1)):
            if not all(v >= san for v in dem.values()):
                ly_do.append(f"O6:{name}:count_range:{ten_dem}")
        if c.get("Dw") != sum(max(0, v - 1) for v in rkc.values()):
            ly_do.append(f"O6:{name}:Dw_mismatch")
        gw_calc = int(c.get("Fw", -1)) + 3 * int(c.get("Iw", -1)) + _batch_spawns(sum_mbp)
        obs = c.get("observed_real_spawn_count")
        if c.get("Gw") != gw_calc or c.get("real_spawn_count") != c.get("Gw") or obs != c.get("Gw"):
            ly_do.append(f"O6:{name}:spawn_accounting")
        _check_samples(f"{name}.base", b, repeats, ly_do)
        _check_samples(f"{name}.cand", c, repeats, ly_do)

    # O2 provenance theo từng cặp (blob, path): W2 - W1 == cfg['w2'] - cfg['w1']
    w1m, _w2m = wls["W1"]["manifest"], wls["W2"]["manifest"]
    w1b, w2b = wls["W1"]["baseline"], wls["W2"]["baseline"]
    w1c, w2c = wls["W1"]["candidate"], wls["W2"]["candidate"]
    delta_refs = cfg["w2"] - cfg["w1"]
    p1, p2 = w1c.get("provenance_by_pair") or {}, w2c.get("provenance_by_pair") or {}
    if len(p1) < 2 or set(p1) != set(p2):
        ly_do.append("O2:provenance_pairs_set")
    else:
        for k, v1 in p1.items():
            if v1 != w1m["ref_count"] or p2.get(k, -1) - v1 != delta_refs:
                ly_do.append(f"O2:provenance_delta:{k}")

    # O3: W1 vs W2 alias invariance
    if w1c.get("Dw") != 0 or w2c.get("Dw") != 0:
        ly_do.append("O3:Dw_nonzero")
    if w1c.get("Iw", 0) < 1 or w1c.get("Gw", 0) < w1c.get("Fw", 0) + 4 or w1c.get("sum_M", 0) < 2:
        ly_do.append("O3:W1_lower_bound")
    if w1c.get("Gw", 10**9) > w1b.get("real_spawn_count", -1):
        ly_do.append("O3:W1_gt_baseline")
    if w2c.get("Gw") != w1c.get("Gw") or w2c.get("Gw", 10**9) >= w2b.get("real_spawn_count", -1):
        ly_do.append("O3:W2_invariance_or_baseline")
    if len(w1c.get("expand_pairs") or ()) > 3 or w2c.get("expand_pairs") != w1c.get("expand_pairs"):
        ly_do.append("O3:expand_pairs")
    if w2c.get("raw_keys") != w1c.get("raw_keys"):
        ly_do.append("O3:raw_keys")

    # O4: W3 đa root phân biệt & shared blob
    w3m, w3b, w3c = wls["W3"]["manifest"], wls["W3"]["baseline"], wls["W3"]["candidate"]
    exp_roots = cfg["w3_roots"]
    if w3c.get("Dw") != 0:
        ly_do.append("O4:D3_nonzero")
    if w3m.get("distinct_commits") != exp_roots or w3m.get("distinct_roots") != exp_roots:
        ly_do.append("O4:distinct_commits_roots")
    raw_trees = {oid for tp, oid in (w3c.get("raw_keys") or []) if tp == "tree"}
    raw_commits = {oid for tp, oid in (w3c.get("raw_keys") or []) if tp == "commit"}
    if len(raw_trees & set(w3m.get("roots") or ())) < exp_roots or len(raw_commits & set(w3m.get("commits") or ())) < exp_roots:
        ly_do.append("O4:raw_roots_or_commits_missing")
    if w3c.get("Gw", 0) < w3c.get("Fw", 0) + 3 * w3c.get("Iw", 0) + 1 or w3c.get("sum_M", 0) < 2 * exp_roots:
        ly_do.append("O4:W3_lower_bound")
    if w3c.get("Gw", 10**9) > w3b.get("real_spawn_count", -1):
        ly_do.append("O4:W3_gt_baseline")
    if len(w3c.get("expand_pairs") or ()) > 3 * exp_roots:
        ly_do.append("O4:expand_pairs_limit")
    sbs = w3m.get("shared_blobs") or ()
    rkc3 = w3c.get("raw_key_counts") or {}
    if not sbs:
        ly_do.append("O4:shared_blobs_empty")
    for sb in sbs:
        if rkc3.get(f"blob:{sb}") != 1:
            ly_do.append(f"O4:shared_blob_reread:{sb[:8]}")

    # O5: W4a vs W4b bác cận chỉ theo store
    w4a, w4b = wls["W4a"]["candidate"], wls["W4b"]["candidate"]
    if w4a.get("store_count") != 2 or w4b.get("store_count") != 2:
        ly_do.append("O5:store_count")
    if w4a.get("Dw") != 0 or w4b.get("Dw") != 0:
        ly_do.append("O5:Dw_nonzero")
    if (w4a.get("Fw"), w4a.get("Iw"), w4a.get("ref_count")) != (w4b.get("Fw"), w4b.get("Iw"), w4b.get("ref_count")):
        ly_do.append("O5:fixed_params_changed")
    # wp1846 H4: thêm commit/root ⇒ thêm MISS (sum_M), nhưng số tiến trình không đổi vì cùng một phiên batch.
    if w4b.get("sum_M", 0) - w4a.get("sum_M", 0) < 2 or w4b.get("Gw") != w4a.get("Gw"):
        ly_do.append("O5:miss_or_Gw_delta_lt_2")
    s4a = {tuple(x) for x in (w4a.get("raw_keys") or ())}
    s4b = {tuple(x) for x in (w4b.get("raw_keys") or ())}
    if not s4a <= s4b:
        ly_do.append("O5:raw_keys_not_superset")
    new_keys = s4b - s4a
    if len(new_keys) < 2 or not any(tp == "commit" for tp, _ in new_keys) or not any(tp == "tree" for tp, _ in new_keys):
        ly_do.append("O5:new_raw_keys_lt_2")
    # B06(c): khoá mới phải là commit/root THẬT của manifest W4b, không phải một cặp (loại, oid) bất kỳ.
    w4bm = wls["W4b"]["manifest"]
    for tp, truong in (("commit", "commits"), ("tree", "roots")):
        hop_le = set(w4bm.get(truong) or ())
        if not any(t == tp and oid in hop_le for t, oid in new_keys):
            ly_do.append(f"O5:new_{tp}_not_in_manifest")

    return (len(ly_do) == 0), ly_do


def main(argv: list[str] | None = None) -> int:
    ep_utf8_stdio()
    ap = argparse.ArgumentParser(description="Benchmark & oracle phản chứng F04 cho ai-dang-giu")
    ap.add_argument("--mode", choices=("smoke", "full"), default="smoke")
    ap.add_argument("--seed", type=int, default=1160)
    ap.add_argument("--repeats", type=int, default=None)
    ap.add_argument("--candidate-callable", default=None, help="Adapter Pha C dạng module:func")
    ap.add_argument("--out", default=None, help="Đường dẫn ghi báo cáo JSON")
    args = ap.parse_args(argv)
    report = chay_benchmark(mode=args.mode, seed=args.seed, repeats=args.repeats,
                            candidate_callable=args.candidate_callable)
    ok, ly_do = kiem_dinh_oracle(report)
    report["oracle"] = {"ok": ok, "ly_do": ly_do}
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        sys.stdout.write(payload + "\n")
    return RC_OK if ok else RC_FAIL


if __name__ == "__main__":
    sys.exit(main())
