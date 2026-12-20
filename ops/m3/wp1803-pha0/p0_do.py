"""wp1803 pha 0: phep do cho MOT ca. Chay DUOI moi truong va trinh thong dich do bo dieu phoi chon. Chi do, khong sua kho.
dung: p0_do.py <ca: r1252|t62|r927> <so_lan> <out.jsonl> [han_giay]
Nap launcher_test tu checkout master (khong ghi bytecode)."""
import ctypes, json, os, shutil, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
M = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\p0\m"
sys.path.insert(0, os.path.join(M, ".claude", "dev"))
import launcher_test as lt  # noqa: E402

CA, N, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
HAN = float(sys.argv[4]) if len(sys.argv) > 4 else None
k32 = ctypes.windll.kernel32


def song_doc_lap(pid):
    """Doc lap voi os.kill: OpenProcess + GetExitCodeProcess (259 = STILL_ACTIVE)."""
    h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return {"mo_duoc": False, "loi": ctypes.get_last_error() or k32.GetLastError()}
    ma = ctypes.c_ulong()
    ok = k32.GetExitCodeProcess(h, ctypes.byref(ma))
    k32.CloseHandle(h)
    return {"mo_duoc": True, "ok": bool(ok), "exit_code": ma.value, "song": bool(ok) and ma.value == 259}


def ghi(row):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def do_r1252(i):
    with lt.San() as s:
        repo = lt._r1252_kho(s)
        t_goi = time.time()
        han_epoch = t_goi + HAN
        ma = "import time;open('.tl_state/x','w').write(repr(time.time()));time.sleep(30)"
        rc, so, _ = lt._r1252_run(repo, s / "runs", ma, "--deadline-utc", lt.mai_sau(HAN))
        t_xong = time.time()
        x = repo / ".tl_state" / "x"
        t_ghi = float(x.read_text()) if x.exists() and x.read_text().strip() else None
        ghi(dict(ca="r1252", lan=i, han_giay=HAN, rc=rc, trang_thai=so.get("trang_thai"),
                 snapshot_ket_qua=so.get("snapshot_ket_qua"), t_goi=t_goi, han_epoch=han_epoch,
                 t_ghi=t_ghi, ghi_truoc_han=(t_ghi is not None and t_ghi < han_epoch),
                 tre_ghi_so_voi_goi=(t_ghi - t_goi) if t_ghi else None, thoi_luong=t_xong - t_goi,
                 qua_ca=(so.get("trang_thai") == "qua_han" and rc in (124, 125)
                         and so.get("snapshot_ket_qua") in ("ghi_workspace", "khong_do_duoc"))))


def do_t62(i):
    with lt.San() as s:
        repo = lt.tao_repo(s)
        rr = s / "runs"
        dau = s / "chau-con-song.txt"
        (s / "chau.py").write_text("import os, sys, time\nopen(sys.argv[1], 'w').write(str(os.getpid()))\ntime.sleep(60)\n",
                                   encoding="utf-8")
        (s / "giua.py").write_text("import subprocess, sys\nsubprocess.Popen([sys.executable, sys.argv[1], sys.argv[2]])\n",
                                   encoding="utf-8")
        (s / "me.py").write_text("import subprocess, sys, time\nsubprocess.Popen([sys.executable, sys.argv[1], sys.argv[2],\n"
                                 "                  sys.argv[3]]).wait()\ntime.sleep(60)\n", encoding="utf-8")
        t0 = time.time()
        r = lt.chay("run", "--workspace", str(repo), "--run-root", str(rr), "--deadline-utc", lt.mai_sau(3),
                    "--", lt.PY, str(s / "me.py"), str(s / "giua.py"), str(s / "chau.py"), str(dau))
        t_tra = time.time()
        chau = int(dau.read_text().strip()) if dau.exists() and dau.read_text().strip() else None
        moc = []
        for cho in (0, 0.5, 2, 5):
            while time.time() < t_tra + cho:
                time.sleep(0.02)
            moc.append(dict(moc=cho, con_song_that=(lt._con_song_that(chau) if chau else None),
                            doc_lap=(song_doc_lap(chau) if chau else None)))
        so = {}
        for d in rr.iterdir() if rr.exists() else []:
            if (d / "run.json").is_file():
                so = json.loads((d / "run.json").read_text(encoding="utf-8"))
        if chau and song_doc_lap(chau).get("song"):
            subprocess.run(["taskkill", "/F", "/PID", str(chau)], capture_output=True)
        ghi(dict(ca="t62", lan=i, rc=r.returncode, chau=chau, thoi_luong=t_tra - t0, moc=moc,
                 run_json={k: v for k, v in so.items() if any(t in k for t in ("trang_thai", "con", "chau", "giet", "cay", "ly_do", "ma_thoat"))},
                 stderr_cuoi=r.stderr[-300:]))


def do_r927(i):
    d = tempfile.mkdtemp(prefix="p0r927_")
    try:
        cli = lt._bin_python_gia(os.path.join(d, "codex.exe") if False else __import__("pathlib").Path(d) / "codex.exe")
        def thu(nhan):
            p = subprocess.run([str(cli), "-c", "import encodings, json; print('CLI-GIA-SONG')"], capture_output=True, text=True, timeout=60)
            return dict(nhan=nhan, rc=p.returncode, song="CLI-GIA-SONG" in p.stdout, stderr=p.stderr[-200:])
        kq = [thu("khong_cfg")]
        goc = os.path.dirname(os.path.dirname(sys.executable))
        cfg = os.path.join(goc, "pyvenv.cfg")
        co_cfg_venv = os.path.isfile(cfg)
        if co_cfg_venv:
            shutil.copy2(cfg, os.path.join(d, "pyvenv.cfg"))
            kq.append(thu("chep_cfg_venv"))
        ghi(dict(ca="r927", lan=i, py=sys.executable, base_executable=getattr(sys, "_base_executable", None),
                 trong_venv=sys.prefix != sys.base_prefix, co_cfg_venv=co_cfg_venv, thu=kq))
    finally:
        shutil.rmtree(d, ignore_errors=True)


for i in range(1, N + 1):
    {"r1252": do_r1252, "t62": do_t62, "r927": do_r927}[CA](i)
print("XONG", CA, N)
