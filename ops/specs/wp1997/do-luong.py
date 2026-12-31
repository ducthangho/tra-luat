"""Đo luồng ra khi lượt `may --ap-dung` dừng sau tác động: clone chờ đủ hạn `a` bị xoá, rồi clone `m` hỏng HEAD.
Gọi trọn CLI qua bash để đóng, gộp hay làm hỏng fd 2, ở hai chế độ bộ đệm của Python (mặc định, và PYTHONUNBUFFERED=1). Dùng: python3 do-luong.py <don_rac.py>"""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path

G1 = Path(__file__).with_name("do-chot-g1.py")
nguon = G1.read_text(encoding="utf-8").split("\nfor ten, pha in (")[0]
g1 = {"__name__": "g1"}
exec(compile(nguon, str(G1), "exec"), g1)
CHAY = ("import importlib.util,sys\ns=importlib.util.spec_from_file_location('dr',sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)\n"
        "m.gh=lambda d,p='GET',x=None: [] if '/pulls' in d else {'state':'closed'} if '/issues/' in d else {'default_branch':'master'}\n"
        "raise SystemExit(m.main(sys.argv[2:]))")

def do(dich, ten, fd2, fd1, dem):
    with tempfile.TemporaryDirectory(prefix="luong-") as d:
        t = Path(d).resolve()
        g, mc, k, c = g1["g"], t / "mc.git", t / "kho", t / "goc"
        g("init", "-q", "--bare", mc), g("clone", "-q", mc, k)
        (k / "a.txt").write_text("a"), g("add", ".", cwd=k), g("commit", "-qm", "x", cwd=k), g("push", "-q", "origin", "HEAD:master", cwd=k)
        c.mkdir()
        a, m = c / f"a{g1['HAN']}", c / "m"
        g("clone", "-q", mc, a), g("clone", "-q", mc, m), g1["head"](m, k)
        for r, _, f in g1["os"].walk(c):
            for x in f:
                g1["os"].utime(Path(r) / x, (g1["CU"],) * 2)
        them = ["--bien-nhan", t / "bn.json"] if dich == "tệp" else []
        r = sp.run(["bash", "-c", f'E={t}/e O={t}/o; "$@" {fd1} {fd2}', "x", sys.executable, "-B", "-c", CHAY, Path(sys.argv[1]).resolve(), "may",
                    "--repo", "o/r", "--remote", mc, "--guong", t / "guong", "--kho", k, "--goc-clone", c, "--sao-luu", t / "sl", "--ap-dung", *them], env={**{x: y for x, y in os.environ.items() if x != "PYTHONUNBUFFERED"}, **dem})
        chu = f.read_text(encoding="utf-8") if (f := t / ("bn.json" if them else "o")).exists() else ""
        try:
            j, het = json.JSONDecoder().raw_decode(chu)
            kq = "JSON trọn" if not chu[het:].strip() else f"JSON đứng đầu, sau đó: {chu[het:].strip()[:8]}"
        except ValueError:
            j, kq = {}, f"không có JSON đứng đầu: {chu[:8]!r}"
        print(f"{'không đệm' if dem else 'mặc định':9} | đích {dich:10} | fd 2 {ten:9} | rc={r.returncode} | a {'còn' if a.exists() else 'mất'} | {kq} | dung={j.get('dung', {}).get('ma')}")


for dem in ({}, {"PYTHONUNBUFFERED": "1"}):
    for dich in ("stdout", "tệp"):
        for ten, fd2 in (("mở riêng", '2>"$E"'), ("đóng", "2>&-"), ("gộp", "2>&1"), ("/dev/full", "2>/dev/full")):
            do(dich, ten, fd2, '>"$O"', dem)
    do("stdout hỏng", "mở riêng", '2>"$E"', ">/dev/full", dem)
