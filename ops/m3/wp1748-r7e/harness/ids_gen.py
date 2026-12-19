#!/usr/bin/env python3
"""ids_gen.py - sinh manifest ID TAT DINH tu chinh checkout (mot SHA, mot nen).

dung: ids_gen.py --repo R --out F [--simulate-platform Windows]
  packet_loop: so ca qua `packet_loop_test_manh.ca_dang_ky` (bo loc nen cua chinh `main()` cua SHA ay), chia 16 manh bang
               `chia(..., 16)` cua SHA ay, cong nhom `CA_DAI` (chia() loai nhom nay) thanh nhom thu 17.
  launcher:    `[f.__name__ for f in launcher_test.CA]`, thu tu dang ky.
`--simulate-platform` CHI dung trong container de niem phong manifest Windows truoc; controller KHONG bao gio truyen co nay.
Ghi JSON chuan tac (sort_keys, separators gon, ensure_ascii=False, LF cuoi)."""
import contextlib, io, json, os, platform, subprocess, sys


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or not {"--repo", "--out"} <= set(d) or set(d) - {"--repo", "--out", "--simulate-platform"}:
        raise SystemExit(2)
    repo, out = os.path.abspath(d["--repo"]), os.path.abspath(d["--out"])
    sim = d.get("--simulate-platform")
    if sim:
        if sim not in ("Windows", "Linux"):
            raise SystemExit(2)
        platform.system = lambda: sim
    sha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    dev = os.path.join(repo, ".claude", "dev")
    sys.path.insert(0, dev)
    os.chdir(repo)
    sys.argv = ["packet_loop_test.py"]
    import packet_loop_test_manh as M
    T = M.nap()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        reg = list(M.ca_dang_ky(T))
    if len(reg) != len(set(reg)):
        raise SystemExit("ids_gen: so ca packet_loop co ten trung")
    groups = [list(g) for g in M.chia(reg, 16)]
    ca_dai = [t for t in reg if t in M.CA_DAI]
    if any(not g for g in groups):
        raise SystemExit("ids_gen: co manh rong")
    if sorted([x for g in groups for x in g] + ca_dai) != sorted(reg):
        raise SystemExit("ids_gen: 16 manh + CA_DAI khong phu dung so ca")
    if ca_dai:
        groups.append(ca_dai)
    sys.argv = ["launcher_test.py"]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        import launcher_test as L
    lt = [f.__name__ for f in L.CA]
    if len(lt) != len(set(lt)) or any(a != b and b.startswith(a) for a in lt for b in lt):
        raise SystemExit("ids_gen: ten ca launcher trung hoac la tien to cua ca khac (--lap-ca khop theo tien to)")
    doc = dict(schema="wp1748_m3_ids.v1", sha=sha,
               platform="windows" if platform.system() == "Windows" else "posix",
               packet_loop=dict(registry=reg, groups=groups, ca_dai=ca_dai), launcher=lt)
    raw = (json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
    with open(out, "wb") as f:
        f.write(raw)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
