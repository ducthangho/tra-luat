#!/usr/bin/env python3
"""pl_group.py - chay MOT nhom ID packet_loop_test theo tung ID, ghi JSONL tung dong (flush + fsync).

dung: pl_group.py --repo R --ids F --group K [--only ID] --tmp D --out F.jsonl
Nap module dung cach CI nap (`packet_loop_test_manh.nap`), chay `ca_dang_ky` de ap bo loc nen cua chinh `main()`, roi goi
`chay_suite(CANONICAL, D, chi_chay={id})` cho tung ID theo thu tu nhom (giu ho `wp1174_`/`r813_` cung tien trinh, dung thu tu).
Moi ID: dong {"ev":"start"} truoc, dong {"ev":"result"} sau. Nhan: passed | skipped | failed (nguyen van ly do)."""
import contextlib, io, json, os, sys, traceback


def _w(f, obj):
    f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n")
    f.flush()
    os.fsync(f.fileno())


def phan_loai(T, v):
    if v is None:
        return "passed", None, None
    if isinstance(v, T.BoQua):
        cause = type(v.__cause__).__name__ if v.__cause__ is not None else None
        return "skipped", f"{type(v).__name__}: {v}", cause
    return "failed", f"{type(v).__name__}: {v}", None


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or not {"--repo", "--ids", "--group", "--tmp", "--out"} <= set(d) or \
            set(d) - {"--repo", "--ids", "--group", "--tmp", "--out", "--only"}:
        raise SystemExit(2)
    repo = os.path.abspath(d["--repo"])
    with open(d["--ids"], "rb") as f:
        doc = json.loads(f.read())
    group = doc["packet_loop"]["groups"][int(d["--group"])]
    if "--only" in d:  # tach mot ID khoi nhom (dung cho CA_DAI): ID phai thuoc nhom
        if d["--only"] not in group:
            raise SystemExit(2)
        group = [d["--only"]]
    tmp = os.path.abspath(d["--tmp"])
    os.makedirs(tmp, exist_ok=True)
    sys.path.insert(0, os.path.join(repo, ".claude", "dev"))
    os.chdir(repo)
    sys.argv = ["packet_loop_test.py"]
    from pathlib import Path
    with open(d["--out"], "a", encoding="utf-8") as out:
        import packet_loop_test_manh as M
        T = M.nap()
        with contextlib.redirect_stdout(io.StringIO()):
            reg = M.ca_dang_ky(T)
        thieu = [x for x in group if x not in reg]
        _w(out, dict(ev="group", group=int(d["--group"]), n=len(group), not_in_registry=thieu))
        if thieu:
            return 4
        for i in group:
            _w(out, dict(ev="start", id=i))
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    ket = T.chay_suite(T.CANONICAL, Path(tmp), chi_chay={i})
                if set(ket) != {i}:
                    lab, why, cause = "failed", f"harness: chay_suite tra tap {sorted(ket)[:3]} thay vi dung {i!r}", None
                else:
                    lab, why, cause = phan_loai(T, ket[i])
            except BaseException as ex:  # noqa: BLE001 - SystemExit/KeyboardInterrupt cua ca cung la du lieu
                lab, why, cause = "failed", "harness: ngoai le thoat khoi chay_suite: " + "".join(
                    traceback.format_exception_only(type(ex), ex)).strip(), None
            _w(out, dict(ev="result", id=i, label=lab, reason=why, cause=cause, stdout=buf.getvalue()[-4000:]))
        _w(out, dict(ev="group_done"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
