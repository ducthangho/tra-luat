#!/usr/bin/env python3
"""selftest.py - bo tu kiem cua harness: TIEN TRINH GIA, repo gia trong thu muc tam. Khong B/T, khong model, khong mang.

dung: selftest.py [--harness H] [--only T01,T02] [--mutants]
Chay tren POSIX (container cua Dispatcher). Nhanh rieng Windows cua reap.py/controller.py (Job object, wsl.exe, powershell)
KHONG do duoc o day - khai thang trong bao cao, khong tinh dat.
--mutants: voi moi dot bien trong BANG_DOT_BIEN, chep harness sang thu muc tam, sua dung MOT cho, chay lai cac ca dich;
dot bien phai lam ca dich DO. Ma thoat 0 chi khi moi ca dat (va, voi --mutants, moi dot bien bi giet)."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
FILES = ["reap.py", "ids_gen.py", "pl_group.py", "scen.py", "runner.py", "wsl_leg.py", "controller.py", "table.py",
         "config.json", "selftest.py", "skip_gen.py", "skip_c.py", "skip_build.py", "probe_acl.py", "wheels_check.py", "r6_table.tsv", "ids/B-Linux.json", "ids/B-Windows.json", "ids/T-Linux.json", "ids/T-Windows.json", "skip/B.json", "skip/T.json"]


class Hong(AssertionError):
    pass


def bang(ok, msg):
    if not ok:
        raise Hong(msg)


def load(H, name):
    spec = importlib.util.spec_from_file_location(f"h_{name}_{abs(hash(H))}", os.path.join(H, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sh(cmd, **k):
    return subprocess.run(cmd, capture_output=True, text=True, **k)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fake_repo(root, extra=None):
    r = os.path.join(root, "repo")
    dev = os.path.join(r, ".claude", "dev")
    os.makedirs(dev)
    fx = os.path.join(HERE_FIX, "fixture")
    for a, b in (("fake_packet_loop_test.py", "packet_loop_test.py"), ("fake_packet_loop_test_manh.py", "packet_loop_test_manh.py"),
                 ("fake_launcher_test.py", "launcher_test.py")):
        shutil.copy(os.path.join(fx, a), os.path.join(dev, b))
    open(os.path.join(dev, "packet_loop.py"), "w").write("STATE = 'ALIVE'\n")
    open(os.path.join(dev, "launcher.py"), "w").write("# stub\n")
    if extra:
        open(os.path.join(dev, "fake_extra.txt"), "w").write(extra)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    for c in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
        bang(sh(["git", "-C", r, *c], env=env).returncode == 0, f"git {c}")
    return r, sh(["git", "-C", r, "rev-parse", "HEAD"]).stdout.strip()


HERE_FIX = HERE


def harness_copy(H, root, repo, head, ids_env=None, cfg_patch=None):
    """Ban sao harness cho ca test: config tro vao repo gia, manifest ID niem phong tu chinh ids_gen cua ban sao."""
    h2 = os.path.join(root, "h")
    os.makedirs(os.path.join(h2, "ids"))
    for f in FILES[:16]:
        shutil.copy(os.path.join(H, f), os.path.join(h2, f))
    cfg = json.load(open(os.path.join(h2, "config.json")))
    idp = os.path.join(h2, "ids", "B-posix.json")
    r = sh([PY, "-B", os.path.join(h2, "ids_gen.py"), "--repo", repo, "--out", idp], env=dict(os.environ, **(ids_env or {})))
    bang(r.returncode == 0, "ids_gen: " + r.stderr[-500:])
    os.makedirs(os.path.join(h2, "skip"))
    skp = os.path.join(h2, "skip", "B.json")
    rows_ = [dict(kind="lt", id="lt_skip", platform="posix", file="x", line=1, cond="c", reason="shell POSIX", cause=None),
             dict(kind="pl", id="skipos_a", platform="posix", file="x", line=2, cond="c", reason="BoQua: nen khong ho tro", cause="OSError"),
             dict(kind="pl", id="fail_a", platform="posix", file="x", line=3, cond="c", reason="khong khop", cause=None)]
    open(skp, "w").write(json.dumps(dict(schema="wp1748_m3_skiplist.v1", sha=head, rows=rows_)))
    cfg["skip_sealed"] = {"B": dict(file="skip/B.json", sha256=sha(skp))}
    cfg.update(B=head, T=head, workers=2, ids_sealed={"B/posix": dict(file="ids/B-posix.json", sha256=sha(idp))},
               scen_steps={}, m3a1_ids=[])
    cfg["timeouts"].update(pl_group=20, pl_ca_dai=20, launcher_id=20, scen_step=20, ids_gen=60)
    cfg["na_list"] = [dict(id="na_x", sha="B", platform="windows", diagnostic="unsupported native operating system", code=[])]
    if cfg_patch:
        cfg_patch(cfg)
    json.dump(cfg, open(os.path.join(h2, "config.json"), "w"), indent=1, sort_keys=True)
    return h2


def runner(h2, repo, head, out, stop=None, env=None, py=None):
    stop = stop if stop is not None else time.time() + 300
    wh = os.path.join(os.path.dirname(h2), "wheels-gia")
    os.makedirs(wh, exist_ok=True)
    return sh([PY, "-B", os.path.join(h2, "runner.py"), "--harness", h2, "--repo", repo, "--sha", head, "--key", "B",
               "--platform", "posix", "--out", out, "--stop-at", str(stop), "--abs-at", str(stop + 60),
               "--python", py or PY, "--wheels", wh], env=env)


def rows(out):
    return {(r["kind"], r["id"]): r for r in map(json.loads, open(os.path.join(out, "results.jsonl")))}


def marker_alive(mark):
    for x in os.listdir("/proc"):
        if x.isdigit():
            try:
                if mark.encode() in open(f"/proc/{x}/cmdline", "rb").read():
                    return True
            except OSError:
                pass
    return False


# ------------------------------------------------------------------ ca
def T01(H, tmp):
    rep = os.path.join(tmp, "r.json")
    r = sh([PY, os.path.join(H, "reap.py"), "--timeout", "10", "--stdout", tmp + "/o", "--stderr", tmp + "/e", "--report", rep,
            "--", PY, "-c", "import sys;print('hi');sys.exit(7)"])
    j = json.load(open(rep))
    bang(r.returncode == 0 and j["rc"] == 7 and not j["timed_out"] and j["remaining_after_kill"] == 0, f"rc con: {j}")
    bang(open(tmp + "/o").read().strip() == "hi", "stdout khong ghi")


def T02(H, tmp):
    mark = f"wp1748st{os.getpid()}a"
    rep = os.path.join(tmp, "r.json")
    code = (f"import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import os,time;os.setsid();time.sleep(300)','{mark}']);"
            "time.sleep(300)")
    t = time.time()
    r = sh([PY, os.path.join(H, "reap.py"), "--timeout", "2", "--stdout", tmp + "/o", "--stderr", tmp + "/e", "--report", rep,
            "--", PY, "-c", code])
    j = json.load(open(rep))
    bang(j["timed_out"] and j["rc"] is None and j["remaining_after_kill"] == 0 and j["leftover_killed"] >= 2, f"het gio: {j}")
    bang(r.returncode == 0 and time.time() - t < 30, "reap khong ket thuc dung")
    bang(not marker_alive(mark), "chau setsid con song sau khi reap bao xong")


def T03(H, tmp):
    mark = f"wp1748st{os.getpid()}b"
    rep = os.path.join(tmp, "r.json")
    code = f"import subprocess,sys;subprocess.Popen([sys.executable,'-c','import os,time;os.setsid();time.sleep(300)','{mark}'])"
    sh([PY, os.path.join(H, "reap.py"), "--timeout", "20", "--stdout", tmp + "/o", "--stderr", tmp + "/e", "--report", rep,
        "--", PY, "-c", code])
    j = json.load(open(rep))
    bang(j["rc"] == 0 and not j["timed_out"] and j["leftover_killed"] >= 1 and j["remaining_after_kill"] == 0, f"mo coi: {j}")
    bang(not marker_alive(mark), "hau due mo coi con song")


def T04(H, tmp):
    repo, head = fake_repo(tmp)
    a, b = tmp + "/a.json", tmp + "/b.json"
    for p in (a, b):
        r = sh([PY, "-B", os.path.join(H, "ids_gen.py"), "--repo", repo, "--out", p])
        bang(r.returncode == 0, r.stderr[-300:])
    bang(open(a, "rb").read() == open(b, "rb").read(), "ids_gen khong tat dinh")
    d = json.load(open(a))
    g = d["packet_loop"]["groups"]
    bang(len(g) == 17 and g[-1] == ["long_a"] and d["packet_loop"]["ca_dai"] == ["long_a"], f"nhom: {len(g)} {g[-1]}")
    bang(sorted(x for y in g for x in y) == sorted(d["packet_loop"]["registry"]), "nhom khong phu so ca")
    bang(g[0] == ["fam_1", "fam_2"] and d["sha"] == head and d["platform"] == "posix", "ho dinh / sha / nen")
    r = sh([PY, "-B", os.path.join(H, "ids_gen.py"), "--repo", repo, "--out", tmp + "/c.json"], env=dict(os.environ, FAKE_FILTER="1"))
    bang("na_x" not in json.load(open(tmp + "/c.json"))["packet_loop"]["registry"], "khong ap bo loc cua main()")


def T05(H, tmp):
    repo, _ = fake_repo(tmp)
    r = sh([PY, "-B", os.path.join(H, "ids_gen.py"), "--repo", repo, "--out", tmp + "/a.json"],
           env=dict(os.environ, FAKE_LT="lt_ok,lt_ok_more"))
    bang(r.returncode != 0 and not os.path.exists(tmp + "/a.json"), "ten la tien to cua ca khac ma khong bi tu choi")


def T06(H, tmp):
    repo, head = fake_repo(tmp)
    h2 = harness_copy(H, tmp, repo, head)
    g = json.load(open(h2 + "/ids/B-posix.json"))["packet_loop"]["groups"]
    res = {}
    for k in range(len(g)):
        o = f"{tmp}/pl{k}.jsonl"
        r = sh([PY, "-B", h2 + "/pl_group.py", "--repo", repo, "--ids", h2 + "/ids/B-posix.json", "--group", str(k), "--tmp",
                f"{tmp}/w{k}", "--out", o])
        bang(r.returncode == 0, r.stderr[-500:])
        res.update({x["id"]: x for x in map(json.loads, open(o)) if x["ev"] == "result"})
    want = {"fail_a": "failed", "skipos_a": "skipped", "skipno_a": "failed", "exit_a": "failed", "na_x": "failed",
            "target_a": "passed", "long_a": "passed", "fam_1": "passed"}
    for i, lab in want.items():
        bang(res[i]["label"] == lab, f"{i}: {res[i]['label']} != {lab}")
    bang(all(res[i]["label"] == "passed" for i in res if i.startswith("ok_")), "ok_* khong dat")
    bang(res["skipos_a"]["cause"] == "OSError" and "unsupported native operating system" in res["na_x"]["reason"], "cause/ly do")
    bang(sorted(res) == sorted(json.load(open(h2 + "/ids/B-posix.json"))["packet_loop"]["registry"]), "thieu/thua ID")


def _all_groups_label(H, tmp):
    repo, head = fake_repo(tmp)
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    r = runner(h2, repo, head, out)
    return repo, head, h2, out, r


def T07(H, tmp):
    repo, head, h2, out, r = _all_groups_label(H, tmp)
    bang(r.returncode == 0, f"runner rc={r.returncode} {r.stderr[-800:]}")
    rs = rows(out)
    ids = json.load(open(out + "/ids.json"))
    bang(len(rs) == len(ids["packet_loop"]["registry"]) + len(ids["launcher"]), "so dong ket qua")
    want = {("pl", "fail_a"): "failed", ("pl", "skipos_a"): "skipped", ("pl", "skipno_a"): "failed", ("pl", "na_x"): "failed",
            ("pl", "ok_3"): "passed", ("pl", "long_a"): "passed", ("lt", "lt_ok"): "passed", ("lt", "lt_fail"): "failed",
            ("lt", "lt_skip"): "skipped", ("lt", "lt_bad"): "failed"}
    for k, lab in want.items():
        bang(rs[k]["label"] == lab, f"{k}: {rs[k]['label']} != {lab}")
    bang(rs[("lt", "lt_skip")]["reason"] == "shell POSIX", "ly do BO QUA khong nguyen van")
    bang("na_diagnostic_ok" not in rs[("pl", "na_x")], "NA ap tren posix")
    log = [json.loads(x) for x in open(out + "/runner.jsonl")]
    env = next(x for x in log if x["ev"] == "env")["env"]
    bang("SECRET_WP1748_ST" not in env and env["HTTPS_PROXY"] == "http://127.0.0.1:9", "moi truong con khong tach biet")


def T08(H, tmp):
    repo, head = fake_repo(tmp)
    h2 = harness_copy(H, tmp, repo, head)
    # ban niem phong NHAT QUAN voi config (tep va bam khop nhau) nhung KHAC ban sinh tu checkout -> phai dung
    p = h2 + "/ids/B-posix.json"
    b = open(p, "rb").read() + b"\n"
    open(p, "wb").write(b)
    cfg = json.load(open(h2 + "/config.json"))
    cfg["ids_sealed"]["B/posix"]["sha256"] = hashlib.sha256(b).hexdigest()
    json.dump(cfg, open(h2 + "/config.json", "w"))
    out = tmp + "/out"
    r = runner(h2, repo, head, out)
    log = [json.loads(x) for x in open(out + "/runner.jsonl")]
    bang(r.returncode == 5 and not any(x["ev"] == "unit_start" for x in log), "lech manifest ID ma van chay")
    # ban niem phong bi sua sau khi niem phong (tep khac bam trong config) -> cung phai dung
    h3 = harness_copy(H, tmp + "/x", repo, head) if os.makedirs(tmp + "/x") is None else None
    open(h3 + "/ids/B-posix.json", "ab").write(b" ")
    r = runner(h3, repo, head, tmp + "/out3")
    bang(r.returncode == 5, "tep niem phong bi sua ma van chay")


def T09(H, tmp):
    repo, head = fake_repo(tmp)
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    r = runner(h2, repo, head, out, stop=time.time() - 1)
    bang(r.returncode == 0, r.stderr[-300:])
    bang({x["label"] for x in rows(out).values()} == {"not_run"}, "qua stop-at ma co ID khong phai not_run")


def T10(H, tmp):
    repo, head = fake_repo(tmp, "fam_crash_x,fam_zz")
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    runner(h2, repo, head, out)
    rs = rows(out)
    bang(rs[("pl", "fam_crash_x")]["label"] == "failed" and rs[("pl", "fam_zz")]["label"] == "not_run",
         f"chet giua nhom: {rs[('pl', 'fam_crash_x')]['label']} / {rs[('pl', 'fam_zz')]['label']}")
    bang(rs[("pl", "fam_1")]["label"] == "passed", "ID chay truoc khi chet bi mat")


def T11(H, tmp):
    repo, head = fake_repo(tmp, "hang_x")
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    t = time.time()
    runner(h2, repo, head, out)
    rs = rows(out)
    bang(rs[("pl", "hang_x")]["label"] == "failed" and time.time() - t < 120, "ID treo khong bi dung/khong la failed")
    log = [json.loads(x) for x in open(out + "/runner.jsonl")]
    rep = [x["report"] for x in log if x["ev"] == "unit_end" and x["report"] and x["report"]["timed_out"]]
    bang(rep and all(x["remaining_after_kill"] == 0 for x in rep), "het gio ma khong chung minh het hau due")


def T12(H, tmp):
    R = load(H, "runner")
    cfg = dict(na_list=[dict(id="na_x", sha="B", platform="windows", diagnostic="unsupported native operating system")])
    ids = dict(packet_loop=dict(groups=[["na_x", "fail_a"]]), launcher=[])
    os.makedirs(tmp + "/pl")
    with open(tmp + "/pl/pl-0.jsonl", "w") as f:
        for i, why in (("na_x", "str: WP1174 UNKNOWN: unsupported native operating system"), ("fail_a", "khac")):
            f.write(json.dumps(dict(ev="start", id=i)) + "\n")
            f.write(json.dumps(dict(ev="result", id=i, label="failed", reason=why, cause=None)) + "\n")
    res = [dict(unit=dict(kind="pl", group=0, only=None, name="pl-0"), report={}, started=True)]
    got = {r["id"]: r for r in R.collect(ids, cfg, res, tmp, "B", "windows")}
    bang(got["na_x"]["label"] == "not_applicable" and got["na_x"]["raw_label"] == "failed", "NA dung chan doan khong ap")
    bang(got["fail_a"]["label"] == "failed", "ID ngoai danh sach bi doi nhan")
    for key, plat in (("T", "windows"), ("B", "posix")):
        g = {r["id"]: r for r in R.collect(ids, cfg, res, tmp, key, plat)}
        bang(g["na_x"]["label"] == "failed", f"NA ap ngoai pham vi {key}/{plat}")
    with open(tmp + "/pl/pl-0.jsonl", "w") as f:
        f.write(json.dumps(dict(ev="result", id="na_x", label="failed", reason="AssertionError: khac", cause=None)) + "\n")
    g = {r["id"]: r for r in R.collect(ids, cfg, res, tmp, "B", "windows")}
    bang(g["na_x"]["label"] == "failed" and g["na_x"]["na_diagnostic_ok"] is False, "NA ap khi chan doan sai")


def T13(H, tmp):
    R = load(H, "runner")
    ok = dict(rc=0, timed_out=False)
    cases = [("LAP x: 1/1 qua, 0 bo qua, 0 hong", ok, "passed"),
             ("  BO QUA x: ly do\nLAP x: 0/1 qua, 1 bo qua, 0 hong", ok, "skipped"),
             ("  HONG x: sai\nLAP x: 0/1 qua, 0 bo qua, 1 hong", dict(rc=1, timed_out=False), "failed"),
             ("LAP x: 1/1 qua, 0 bo qua, 0 hong", dict(rc=1, timed_out=False), "failed"),
             ("LAP x: 0/1 qua, 1 bo qua, 0 hong", dict(rc=1, timed_out=False), "failed"),
             ("LAP y: 1/1 qua, 0 bo qua, 0 hong", ok, "failed"),
             ("LAP x: 1/1 qua, 0 bo qua, 0 hong\nLAP x: 1/1 qua, 0 bo qua, 0 hong", ok, "failed"),
             ("", dict(rc=None, timed_out=True), "failed"), ("LAP x: 1/1 qua, 0 bo qua, 0 hong", None, "failed")]
    for txt, rep, lab in cases:
        got = R.parse_lt("x", txt, rep)[0]
        bang(got == lab, f"parse_lt({txt!r}, {rep}) = {got} != {lab}")
    bang(R.parse_lt("x", "  BO QUA x: ly do\nLAP x: 0/1 qua, 1 bo qua, 0 hong", ok)[1] == "ly do", "ly do BO QUA")


def _obl_base():
    P = dict(outcome="passed")
    win = {
        "r812_nguoi_giu_dau_cheo_nguoc": (dict(raw_label="skipped", cause="OSError", reason="BoQua: đột biến bỏ thay dấu chéo ngược tương đương trên Windows"),
                                          {"id1_cheo_nguoc_cung_dich": P, "id1_cheo_xuoi_cung_dich": P, "id1_dich_khac": P}),
        "r812_r6_receipt_native": (dict(raw_label="skipped", cause="OSError", reason="BoQua: tên tệp byte native (surrogateescape) chỉ có trên POSIX"),
                                   {"id2_goc_nhanh_native": dict(outcome="skipped", cause="OSError", reason="BoQua: tên tệp byte native (surrogateescape) chỉ có trên POSIX"),
                                    "id2_khoi_phuc_state": P, "id2_doi_chung_nul": P}),
        "bien_nhan_sha256_root_xuong_dong_dem_MOT": (dict(raw_label="skipped", cause="OSError", reason="BoQua: nền từ chối tên thư mục có xuống dòng: [WinError 123] x"),
                                                     {"id3_mkdir_lf": dict(outcome="failed", extra=dict(winerror=123)), "id3_dem_mot_hop_le": P})}
    K = dict(outcome="passed", extra=dict(ly_do_dich={"t": "AssertionError: r812 lease: đòi rc=7, được rc=0"}))
    pos = {
        "r812_nguoi_giu_dau_cheo_nguoc": (dict(raw_label="passed"), {"mut:r812_bo_dau_cheo_nguoc": K}),
        "r812_r6_receipt_native": (dict(raw_label="passed"), {"id2_ten_byte_0x80": P, "mut:r812_r6_encode_after_truncate": K}),
        "bien_nhan_sha256_root_xuong_dong_dem_MOT": (dict(raw_label="passed"), {"id3_mkdir_lf": P, "mut:bien_nhan_root_xuong_dong_tach_tu_trai": K,
                                                                               "mut:bien_nhan_root_xuong_dong_tha_vo_dieu_kien": K})}
    return dict(windows=win, posix=pos)


def T14(H, tmp):
    Tb = load(H, "table")
    import copy
    for plat, d in _obl_base().items():
        for i, (row, sc) in d.items():
            ok, cond = Tb.oblig(plat, dict(__id=i, row=row), sc)
            bang(ok, f"{plat} {i}: ca duong khong dat {cond}")
            # doi chung am: lam hong TUNG chung cu mot -> phai khong_dat
            negs = [("row_none", None, sc)]
            for k in row:
                r2 = dict(row)
                r2[k] = "x" if k != "cause" else None
                negs.append((f"row.{k}", r2, sc))
            for s in sc:
                s2 = copy.deepcopy(sc)
                s2[s] = dict(outcome="failed", extra={}) if sc[s].get("outcome") != "failed" else dict(outcome="passed")
                negs.append((f"sc.{s}", row, s2))
                s3 = copy.deepcopy(sc)
                del s3[s]
                negs.append((f"thieu.{s}", row, s3))
            for name, r2, s2 in negs:
                if plat == "windows" and i == "bien_nhan_sha256_root_xuong_dong_dem_MOT" and name == "sc.id3_mkdir_lf":
                    continue  # tao duoc LF -> nhanh "goc phai dat"; do rieng ben duoi
                ok2, _ = Tb.oblig(plat, dict(__id=i, row=r2), s2)
                bang(not ok2, f"{plat} {i}: doi chung am {name} van dat")
    ok3, _ = Tb.oblig("windows", dict(__id="bien_nhan_sha256_root_xuong_dong_dem_MOT", row=dict(raw_label="passed")),
                      {"id3_mkdir_lf": dict(outcome="passed")})
    ok4, _ = Tb.oblig("windows", dict(__id="bien_nhan_sha256_root_xuong_dong_dem_MOT", row=dict(raw_label="skipped", cause="OSError",
                      reason="BoQua: nền từ chối tên thư mục có xuống dòng")), {"id3_mkdir_lf": dict(outcome="passed")})
    bang(ok3 and not ok4, "Windows tao duoc LF: goc phai dat, skip khong duoc tinh")
    ok5, _ = Tb.oblig("windows", dict(__id="bien_nhan_sha256_root_xuong_dong_dem_MOT", row=_obl_base()["windows"]["bien_nhan_sha256_root_xuong_dong_dem_MOT"][0]),
                      {"id3_mkdir_lf": dict(outcome="failed", extra=dict(winerror=5)), "id3_dem_mot_hop_le": dict(outcome="passed")})
    bang(not ok5, "WinError khac 123 van dat")


def T15(H, tmp):
    repo, head, h2, out, r = _all_groups_label(H, tmp)
    bang(r.returncode == 0, "runner")
    root = tmp + "/o2"
    shutil.copytree(out, root + "/B-posix")
    for n in (1, 2):
        rr = sh([PY, "-B", h2 + "/table.py", "--harness", h2, "--out", root])
        bang(rr.returncode == 0, rr.stderr[-500:])
        globals()[f"_t15_{n}"] = {f: open(f"{root}/{f}", "rb").read() for f in ("table.tsv", "obligations.json", "summary.json")}
    bang(_t15_1 == _t15_2, "table khong tat dinh")  # noqa: F821
    s = json.loads(_t15_1["summary.json"])  # noqa: F821
    bang(sorted(s["missing_legs"]) == ["B-windows", "T-posix", "T-windows"], f"luot thieu: {s['missing_legs']}")
    leg = s["legs"]["B-posix"]
    bang(not leg["missing_pairs"] and not leg["duplicate_pairs"] and "pl:fail_a" in leg["failed"] and "lt:lt_skip" in leg["skipped"],
         "tom tat luot")
    lines = _t15_1["table.tsv"].decode().splitlines()  # noqa: F821
    bang(len(lines) == 1 + sum(leg["counts"].values()), "so dong bang")


def T16(H, tmp):
    R = load(H, "runner")
    cfg = json.load(open(os.path.join(H, "config.json")))
    os.environ["SECRET_WP1748_ST"] = "x"
    try:
        R.SCR = tmp
        env = R.build_env(cfg, tmp, "posix", "/venv/bin/python", tmp + "/wh")
    finally:
        del os.environ["SECRET_WP1748_ST"]
    allowed = set(cfg["env"]["common_fixed"]) | set(cfg["env"]["posix_fixed"]) | {"GIT_CONFIG_GLOBAL", "HOME", "TMP", "TEMP", "TMPDIR",
                                                                                "PIP_NO_INDEX", "PIP_FIND_LINKS", "PIP_DISABLE_PIP_VERSION_CHECK"}
    bang(env["PIP_NO_INDEX"] == "1" and env["PIP_FIND_LINKS"] == tmp + "/wh", "pip khong bi khoa ve banh xe cuc bo")
    bang(env["PATH"].split(os.pathsep)[0] == "/venv/bin", "python cua venv khong dung dau PATH")
    bang(set(env) == allowed, f"ten bien ngoai danh sach: {sorted(set(env) ^ allowed)}")
    bang(env["HOME"].startswith(tmp) and "abbrev = 7" in open(env["GIT_CONFIG_GLOBAL"]).read(), "HOME/gitconfig")
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        bang(env[k] == "http://127.0.0.1:9", f"{k} khong chan mang")


def T17(H, tmp):
    C = load(H, "controller")
    p = tmp + "/KHOA.txt"
    open(p, "w").write("sidA\t2026-12-18T10:00:00Z\t2026-12-18T12:00:00Z\twp1748 M3\n")
    now = time.time()
    line = C.lock_beat(p, "sidA", now)
    f = line.rstrip("\n").split("\t")
    bang(f[0] == "sidA" and f[1] == "2026-12-18T10:00:00Z" and f[3] == "wp1748 M3" and len(f) == 5, f"dong: {f}")
    bang(f[2] == C.utc(now + 3600) and f[4] == C.utc(now), "han/nhip tim")
    for content in ("sidB\t2026\t2026\tviec\n", "", "\ufeff", "sidA\tx\n", "sidA\ta\tb\tc\nsidA\ta\tb\tc\n"):
        open(p, "w", encoding="utf-8").write(content)
        bang(C.lock_beat(p, "sidA", now) is None and open(p, encoding="utf-8").read() == content, f"ghi de khoa khong phai cua minh: {content!r}")


def T18(H, tmp):
    repo, head = fake_repo(tmp)
    env = dict(os.environ)
    for m, want in (("m_kill", "passed"), ("m_weak", "failed"), ("m_anchor", "failed")):
        o = f"{tmp}/{m}.json"
        r = sh([PY, "-B", os.path.join(H, "scen.py"), "--repo", repo, "--step", "mut:" + m, "--tmp", f"{tmp}/w-{m}", "--out", o], env=env)
        bang(r.returncode == 0, r.stderr[-500:])
        j = json.load(open(o))
        bang(j["outcome"] == want, f"{m}: {j['outcome']} != {want} ({j.get('reason')})")
    st = sh(["git", "-C", repo, "status", "--porcelain"]).stdout
    bang(not st, f"dot bien cham repo: {st}")


def T19(H, tmp):
    out = tmp + "/back"
    r = sh([PY, "-B", os.path.join(H, "wsl_leg.py"), "--src-harness", H, "--manifest-sha256", "0", "--src-repo", tmp, "--sha", "0",
            "--key", "B", "--python", PY, "--work", tmp + "/w", "--back", out, "--stop-at", "0", "--abs-at", "0"])
    fs = sh(["findmnt", "-no", "FSTYPE", "--target", tmp]).stdout.strip()
    j = json.load(open(out + "/wsl_prep.json"))
    if fs == "ext4":
        bang(r.returncode == 20 and j["why"] == "manifest_hash", f"ext4: {j}")
    else:
        bang(r.returncode == 20 and j["why"] == "not_ext4", f"khong phai ext4 ({fs}) ma khong dung: {j}")


def T20(H, tmp):
    repo, head, h2, out, r = _all_groups_label(H, tmp)
    root = tmp + "/o2"
    shutil.copytree(out, root + "/B-posix")
    p = root + "/B-posix/results.jsonl"
    keep = [x for x in open(p) if '"id": "ok_7"' not in x]
    open(p, "w").writelines(keep + [keep[0]])
    sh([PY, "-B", h2 + "/table.py", "--harness", h2, "--out", root])
    leg = json.load(open(root + "/summary.json"))["legs"]["B-posix"]
    bang("pl:ok_7" in leg["missing_pairs"] and leg["duplicate_pairs"], f"thieu/lap cap khong bi bao: {leg['missing_pairs']} {leg['duplicate_pairs']}")


def T21(H, tmp):
    """Config THAT (khong phai ban sao gia): bon manifest niem phong khop bam, danh sach NA va ba ID khop so ca niem phong."""
    cfg = json.load(open(os.path.join(H, "config.json")))
    reg = {}
    for k, v in cfg["ids_sealed"].items():
        p = os.path.join(H, v["file"])
        bang(sha(p) == v["sha256"], f"bam manifest niem phong {k}")
        d = json.load(open(p))
        key, plat = k.split("/")
        bang(d["sha"] == cfg[key] and d["platform"] == plat, f"danh tinh manifest {k}")
        reg[k] = set(d["packet_loop"]["registry"])
    bang(sorted(reg) == ["B/posix", "B/windows", "T/posix", "T/windows"], "thieu manifest")
    na = {x["id"] for x in cfg["na_list"]}
    bang(len(na) == 13 and all(x["sha"] == "B" and x["platform"] == "windows" for x in cfg["na_list"]), "pham vi NA")
    bang(na == reg["B/windows"] - reg["T/windows"], f"NA khac dung tap B-windows tru T-windows: {sorted(na ^ (reg['B/windows'] - reg['T/windows']))}")
    bang(na <= reg["B/posix"] and na <= reg["T/posix"], "NA phai co mat tren POSIX")
    for i in cfg["m3a1_ids"]:
        bang(all(i in r for r in reg.values()), f"ID M3(a.1) {i} vang o mot so ca")
    bang(sorted(cfg["scen_steps"]) == sorted(cfg["m3a1_ids"]), "kich ban khong phu dung ba ID")
    sk = {}
    for k in "BT":
        v = cfg["skip_sealed"][k]
        p = os.path.join(H, v["file"])
        bang(sha(p) == v["sha256"], f"bam danh sach skip {k}")
        d = json.load(open(p))
        bang(d["sha"] == cfg[k], f"danh tinh danh sach skip {k}")
        sk[k] = d["rows"]
        for r in d["rows"]:
            bang((r["id"] in cfg["m3a1_ids"]) == (r.get("nguon") == "ba_id_cu"), f"ba ID cu phai (va chi) di qua nguon ba_id_cu: {r['id']}")
            if r["kind"] == "pl":
                bang(r["id"] in reg[f"{k}/{r['platform']}"] and r["id"] in reg[f"{k}/{'posix' if r['platform'] == 'windows' else 'windows'}"],
                     f"ID pl {r['id']} vang o so ca mot nen")
    kk = lambda r: (r["kind"], r["id"], r["platform"], r["reason"], r["cause"], r["cond"])  # noqa: E731
    bang(sorted(map(kk, sk["B"])) == sorted(map(kk, sk["T"])), "quyet dinh 1d: B va T khac nhanh nen tang")
    bang(cfg["quyet_dinh_skip"]["sha256"] == "293ec443e8e985958062ab9fac9dcc2289382b67dfbf5f85c6a978afb5c6f1bb", "quyet dinh r7")
    bang(sum(r.get("nguon") == "ba_id_cu" for r in sk["B"]) == 3 and sum(r.get("nguon") == "do_r6" for r in sk["B"]) == 12, "so dong ba_id_cu/do_r6")
    for p, ds in cfg["wheels"].items():
        for w in ds:
            bang(sha(os.path.join(H, w["file"])) == w["sha256"], f"banh xe {w['file']}")
    bang(sha(os.path.join(H, cfg["r6_table"]["file"])) == cfg["r6_table"]["sha256"], "bang r6")
    bang(len(cfg.get("bundle_sha256") or "") == 64 and cfg["order"] == [["B", "windows"], ["B", "posix"], ["T", "windows"], ["T", "posix"]],
         "bundle/thu tu")


def T22(H, tmp):
    repo, head, h2, out, r = _all_groups_label(H, tmp)
    bang(r.returncode == 0, r.stderr[-400:])
    rs = rows(out)
    bang(rs[("lt", "lt_skip")].get("skip_list_match") is True and rs[("pl", "skipos_a")].get("skip_list_match") is True,
         "skip khop danh sach khong duoc danh dau")
    bang(rs[("pl", "fail_a")].get("skip_list_match") is False, "ID failed trong danh sach van bi danh dau khop")
    bang(rs[("lt", "lt_skip")]["label"] == "skipped", "runner tu doi nhan skip (1c la viec cua table)")
    bang("skip_list_match" not in rs[("lt", "lt_ok")], "ID ngoai danh sach bi danh dau")
    # ly do lech nguyen van => khong khop
    h3 = harness_copy(H, tmp + "/y", repo, head) if os.makedirs(tmp + "/y") is None else None
    p = h3 + "/skip/B.json"
    d = json.load(open(p))
    d["rows"][0]["reason"] = "shell POSIX!"
    open(p, "w").write(json.dumps(d))
    cfg = json.load(open(h3 + "/config.json"))
    cfg["skip_sealed"]["B"]["sha256"] = sha(p)
    json.dump(cfg, open(h3 + "/config.json", "w"))
    runner(h3, repo, head, tmp + "/o3")
    bang(rows(tmp + "/o3")[("lt", "lt_skip")]["skip_list_match"] is False, "ly do lech van khop")
    # danh sach bi sua sau niem phong => dung
    open(p, "a").write(" ")
    r = runner(h3, repo, head, tmp + "/o4")
    bang(r.returncode == 5, "danh sach skip bi sua sau niem phong ma van chay")


def T23(H, tmp):
    Tb = load(H, "table")
    def mk(**kw):
        return dict(dict(kind="lt", id="x", label="skipped", raw_label="skipped", reason="r", skip_list_match=True), **kw)
    for other, want in (("passed", "not_applicable"), ("failed", "not_applicable"), ("skipped", "skipped"),
                        ("not_run", "skipped"), ("not_applicable", "skipped"), (None, "skipped")):
        a = mk()
        loaded = {("B", "windows"): [a], ("B", "posix"): ([dict(kind="lt", id="x", label=other, raw_label=other)] if other else [])}
        Tb.cap_cheo(loaded)
        bang(a["label"] == want, f"nen kia {other}: {a['label']} != {want}")
    a = mk()
    Tb.cap_cheo({("B", "windows"): [a], ("T", "posix"): [dict(kind="lt", id="x", label="passed", raw_label="passed")]})
    bang(a["label"] == "skipped", "cap cheo lay nham SHA khac")
    a = mk(skip_list_match=False)
    Tb.cap_cheo({("B", "windows"): [a], ("B", "posix"): [dict(kind="lt", id="x", label="passed", raw_label="passed")]})
    bang(a["label"] == "skipped", "khong khop danh sach van duoc nang")
    a = mk(kind="pl")
    Tb.cap_cheo({("B", "windows"): [a], ("B", "posix"): [dict(kind="lt", id="x", label="passed", raw_label="passed")]})
    bang(a["label"] == "skipped", "cap cheo lay nham loai (pl/lt)")


def T24(H, tmp):
    G = load(H, "skip_gen")
    got = {(r["id"], r["platform"]) for r in G.launcher(os.path.join(HERE_FIX, "fixture", "fake_lt_ast.py"))}
    bang(got == {("a_win", "windows"), ("b_posix", "posix"), ("c_linux", "windows")}, f"skip_gen.launcher: {sorted(got)}")
    p = tmp + "/f.py"
    open(p, "w").write('def ca(f):\n    return f\n\n\n@ca\ndef x():\n    if LA_WINDOWS:\n        return f"BO QUA {1}"\n')
    try:
        G.launcher(p)
        bang(False, "f-string khong bi tu choi")
    except SystemExit:
        pass


def T25(H, tmp):
    """F-01: khoa khong phai cua phien => dung ma 32 TRUOC khi bam harness hay cham repo."""
    C = load(H, "controller")
    for k, content in enumerate(("", "sidB\t2026\t2026\tviec\n", None)):
        lock = tmp + "/KHOA.txt"
        if content is None:
            if os.path.exists(lock):
                os.remove(lock)
        else:
            open(lock, "w").write(content)
        out = tmp + f"/o{k}"
        a = {"--harness": tmp, "--manifest-sha256": "0", "--b-repo": tmp, "--t-repo": tmp, "--bundle": tmp + "/x",
             "--out": out, "--scratch": tmp, "--clock-start": str(time.time()), "--lock": lock, "--session": "sidA",
             "--token-file": tmp + "/tok"}
        rc = C.Ctl(a).run()
        ev = [json.loads(x)["ev"] for x in open(out + "/controller.jsonl")]
        bang(rc == 32 and "hashes" not in ev and "token" not in ev, f"khoa {content!r}: rc={rc} ev={ev}")
    open(lock, "w").write("sidA\t2026-12-18T10:00:00Z\t2026-12-18T12:00:00Z\tM3\n")
    out = tmp + "/ok"
    a.update({"--out": out, "--lock": lock})
    rc = C.Ctl(a).run()
    ev = [json.loads(x) for x in open(out + "/controller.jsonl")]
    bang(rc == 30 and any(e["ev"] == "lock_heartbeat" and e.get("first") for e in ev), f"khoa dung ma khong ghi nhip tim dau: rc={rc}")


def T26(H, tmp):
    """F-02: clone hong => ma 20 + wsl_prep.json (buoc clone), khong ngoai le."""
    fs = sh(["findmnt", "-no", "FSTYPE", "--target", tmp]).stdout.strip()
    if fs != "ext4":
        raise Hong(f"KHONG DO DUOC: {tmp} khong phai ext4 ({fs})")
    hs = tmp + "/hs"
    os.makedirs(hs)
    open(hs + "/a.txt", "w").write("x")
    open(hs + "/MANIFEST.sha256", "w").write(f"{sha(hs + '/a.txt')}  a.txt\n")
    out = tmp + "/back"
    r = sh([PY, "-B", os.path.join(H, "wsl_leg.py"), "--src-harness", hs, "--manifest-sha256", sha(hs + "/MANIFEST.sha256"),
            "--src-repo", tmp + "/khong-co-repo", "--sha", "0" * 40, "--key", "B", "--python", PY, "--work", tmp + "/w", "--back", out,
            "--stop-at", "0", "--abs-at", "0"])
    j = json.load(open(out + "/wsl_prep.json")) if os.path.exists(out + "/wsl_prep.json") else {}
    bang(r.returncode == 20 and j.get("why") == "git" and j.get("step") == "clone" and "Traceback" not in r.stderr,
         f"clone hong: rc={r.returncode} {j} {r.stderr[-300:]}")


def T27(H, tmp):
    """r7 D: python cua venv khong import duoc => dung ma 7 TRUOC khi chay don vi nao."""
    repo, head = fake_repo(tmp)
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    r = runner(h2, repo, head, out, py=tmp + "/khong-co/python")
    log = [json.loads(x) for x in open(out + "/runner.jsonl")]
    bang(r.returncode == 7 and not any(x["ev"] == "unit_start" for x in log), f"venv hong ma van chay: rc={r.returncode}")


def T28(H, tmp):
    """r7 race: don vi chua `wp1174_` chay MOT MINH - khong don vi nao bat dau truoc khi no ket thuc."""
    repo, head = fake_repo(tmp, "wp1174_x")
    h2 = harness_copy(H, tmp, repo, head)
    out = tmp + "/out"
    r = runner(h2, repo, head, out)
    bang(r.returncode == 0, r.stderr[-300:])
    log = [json.loads(x) for x in open(out + "/runner.jsonl")]
    g = json.load(open(h2 + "/ids/B-posix.json"))["packet_loop"]["groups"]
    ten = next(f"pl-{k}" for k, x in enumerate(g) if "wp1174_x" in x)
    ev = [(x["ev"], x.get("unit")) for x in log if x["ev"] in ("unit_start", "unit_end", "unit_alone")]
    i0, i1 = ev.index(("unit_start", ten)), ev.index(("unit_end", ten))
    bang(("unit_alone", ten) in ev and i0 == 1 + ev.index(("unit_alone", ten)), "khong ghi unit_alone")
    bang(all(e[0] != "unit_start" for e in ev[:i0]) and ev[i0 + 1] == ("unit_end", ten), f"co don vi khac chay song song: {ev[:i1 + 2]}")
    bang(rows(out)[("pl", "wp1174_x")]["label"] == "passed", "ID wp1174_x khong chay")


def T29(H, tmp):
    """r7: khuon ly do (bien_nhan) khop dung repr(<thu muc don vi> + hau to); thu muc khac => khong khop."""
    R = load(H, "runner")
    R.SCR = tmp + "/scr"
    pre, suf = "BoQua: nen tu choi: ", "\\x\nroot"
    cfg = dict(na_list=[])
    ids = dict(packet_loop=dict(groups=[["idk"]]), launcher=[])
    os.makedirs(tmp + "/pl")
    res = [dict(unit=dict(kind="pl", group=0, only=None, name="pl-0"), report={}, started=True)]
    sk = [dict(kind="pl", id="idk", platform="windows", reason=None, reason_prefix=pre, reason_suffix=suf, cause="OSError", file="f", line=1)]
    for w, want in ((os.path.join(R.SCR, "w", "pl-0"), True), (os.path.join(R.SCR, "w", "pl-9"), False)):
        with open(tmp + "/pl/pl-0.jsonl", "w") as f:
            f.write(json.dumps(dict(ev="result", id="idk", label="skipped", reason=pre + repr(w + suf), cause="OSError")) + "\n")
        got = R.collect(ids, cfg, res, tmp, "B", "windows", sk)[0]
        bang(got["skip_list_match"] is want, f"khuon ly do {w}: {got}")


def T30(H, tmp):
    """Quyet dinh r7 muc 3: ba ID cu chi thanh not_applicable khi nghia vu dat tren CA HAI nen cua cung SHA."""
    Tb = load(H, "table")
    for nv, want in (({("B", "windows", "x"): True, ("B", "posix", "x"): True}, "not_applicable"),
                     ({("B", "windows", "x"): True, ("B", "posix", "x"): False}, "skipped"),
                     ({("B", "windows", "x"): True}, "skipped"), ({}, "skipped")):
        a = dict(kind="pl", id="x", label="skipped", raw_label="skipped", skip_list_match=True)
        Tb.cap_cheo({("B", "windows"): [a], ("B", "posix"): [dict(kind="pl", id="x", label="passed", raw_label="passed")]}, nv, ("x",))
        bang(a["label"] == want, f"nghia vu {nv}: {a['label']} != {want}")
    a = dict(kind="pl", id="y", label="skipped", raw_label="skipped", skip_list_match=True)
    Tb.cap_cheo({("B", "windows"): [a], ("B", "posix"): [dict(kind="pl", id="y", label="passed", raw_label="passed")]}, {}, ("x",))
    bang(a["label"] == "not_applicable", "ID thuong bi ap dieu kien nghia vu")


def T31(H, tmp):
    """skip_c: ly do khop return trong ham @ca hoac ham no goi truc tiep; khong truy duoc => khong vao danh sach."""
    r = os.path.join(tmp, "repo")
    os.makedirs(r + "/.claude/dev")
    open(r + "/.claude/dev/launcher_test.py", "w").write(
        "LA_WINDOWS = True\ndef ca(f):\n    return f\n\n\ndef _giup():\n    if LA_WINDOWS:\n        return 'BO QUA shell POSIX'\n\n\n"
        "@ca\ndef a_qua_giup():\n    return _giup()\n\n\n@ca\ndef b_truc_tiep():\n    if not hasattr(x, 'y'):\n        return 'khong co y'\n\n\n"
        "@ca\ndef c_khong_truy():\n    return None\n")
    sh(["git", "-C", r, "init", "-q"]); sh(["git", "-C", r, "add", "-A"])
    sh(["git", "-C", r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"])
    head = sh(["git", "-C", r, "rev-parse", "HEAD"]).stdout.strip()
    t6 = tmp + "/t6.tsv"
    open(t6, "w").write("sha\tkey\tnen\tloai\tid\tnhan\tnhan_goc\tcap_cheo\tly_do\n" + "".join(
        f"{head}\tB\twindows\tlt\t{i}\tskipped\tskipped\t\t{w}\n" for i, w in
        (("a_qua_giup", "BO QUA shell POSIX"), ("b_truc_tiep", "khong co y"), ("c_khong_truy", "BO QUA shell POSIX"),
         ("d_moi_truong", "BO QUA nua jsonschema (chua cai); nua stdlib da do"))))
    a = tmp + "/a.json"
    open(a, "w").write(json.dumps(dict(sha=head, rows=[])))
    o = tmp + "/c.json"
    rr = sh([PY, "-B", os.path.join(H, "skip_c.py"), "--repo", r, "--r6", t6, "--key", "B", "--out", o, "--ast", a])
    bang(rr.returncode == 0, rr.stderr[-300:])
    d = json.load(open(o))
    got = {x["id"]: x["ham"] for x in d["rows"]}
    bang(got == {"a_qua_giup": "_giup", "b_truc_tiep": "b_truc_tiep"}, f"danh sach C: {got}")
    bang([x["id"] for x in d["khong_truy_duoc"]] == ["c_khong_truy"], f"khong truy duoc: {d['khong_truy_duoc']}")


def T32(H, tmp):
    """Bao dong phu thuoc cua banh xe niem phong, xet dieu kien theo DUNG may dich; thieu mot goi co dieu kien => bao."""
    W = load(H, "wheels_check")
    for nen in ("win", "linux"):
        kq = W.kiem(os.path.join(H, "wheels", nen), nen)
        bang(not kq["thieu"], f"banh xe {nen} thieu: {kq['thieu']}")
    d = tmp + "/w"
    shutil.copytree(os.path.join(H, "wheels", "win"), d)
    for f in os.listdir(d):
        if f.startswith("typing_extensions"):
            os.remove(os.path.join(d, f))
    kq = W.kiem(d, "win")
    bang(any(x.startswith("typing-extensions") for x in kq["thieu"]), f"bo typing_extensions ma khong bao thieu (py3.12): {kq}")
    bang(not [x for x in W.kiem(d, "linux")["thieu"] if x.startswith("typing")], "linux (py3.14) khong can typing_extensions")


def T33(H, tmp):
    """CHI WINDOWS (do tren may dich, prep goi --only T33): os.kill(pid, 0) cua mot 'ca test' gui Ctrl+C toi ca console;
    controller sinh qua chay_trong_nhom_rieng phai SONG, tien trinh doi chung cung console phai NGAT (Ctrl+C co phat that)."""
    bang(os.name == "nt", "T33 chi do duoc tren Windows")
    log = os.path.join(tmp, "t33.jsonl")
    si = subprocess.STARTUPINFO()
    si.dwFlags |= 1  # STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE
    r = subprocess.run([PY, "-B", os.path.join(HERE_FIX, "fixture", "ctrlc_vai.py"), "O", log, os.path.join(H, "controller.py")],
                       creationflags=0x00000010, startupinfo=si, timeout=120)  # CREATE_NEW_CONSOLE: Ctrl+C o lai console rieng
    kq = {}
    for x in map(json.loads, open(log, encoding="utf-8")):
        kq.setdefault(x["vai"], x)
    bang(r.returncode == 0 and kq.get("O", {}).get("kq") == "XONG", f"O khong xong: rc={r.returncode} {kq}")
    bang(kq.get("Z", {}).get("kill") == "ok", f"os.kill(y,0) khong chay: {kq.get('Z')}")
    bang(kq.get("C", {}).get("kq") != "SONG", f"doi chung khong bi ngat => Ctrl+C khong phat, ca khong do gi: {kq}")
    bang(kq.get("K", {}).get("kq") == "SONG", f"controller trong nhom rieng bi ngat: {kq}")
    bang(kq["K"].get("nhom") == "1", f"thieu dau NHOM_ENV: {kq['K']}")


def T34(H, tmp):
    """POSIX duoc: main() lan goi dau phai di qua chay_trong_nhom_rieng voi CREATE_NEW_PROCESS_GROUP va lo SIGINT; lan chay
    trong nhom (NHOM_ENV=1) phai vao Ctl va go dau truoc khi sinh con."""
    import signal as sg
    C = load(H, "controller")
    argv = []
    for k in ("--harness", "--manifest-sha256", "--b-repo", "--t-repo", "--bundle", "--out", "--scratch", "--clock-start",
              "--lock", "--session", "--token-file", "--win-python", "--wsl-python"):
        argv += [k, "x"]
    goi = []

    class P:
        pid = 4242

        def __init__(self, cmd, **kw):
            goi.append((cmd, kw))

        def wait(self):
            return 7

    class Ctl0:
        def __init__(self, d):
            goi.append(("Ctl", os.environ.get(C.NHOM_ENV)))

        def run(self):
            return 5

    cu = (C.os.name, os.environ.pop(C.NHOM_ENV, None), sg.getsignal(sg.SIGINT), C.Ctl, C.subprocess.Popen)
    try:
        C.os.name = "nt"
        C.Ctl = Ctl0
        C.subprocess.Popen = P
        rc = C.main(argv)
        bang(rc == 7, f"tien trinh goc phai tra rc cua con: {rc}")
        bang(len(goi) == 1 and goi[0][0] != "Ctl", f"lan dau phai tach nhom, khong vao Ctl: {goi}")
        cmd, kw = goi[0]
        bang(kw.get("creationflags", 0) & 0x200 == 0x200, f"thieu CREATE_NEW_PROCESS_GROUP: {kw}")
        bang(kw.get("env", {}).get(C.NHOM_ENV) == "1", "con thieu dau NHOM_ENV")
        bang(cmd[-len(argv):] == argv and os.path.abspath(cmd[2]) == os.path.join(H, "controller.py"), f"lenh con sai: {cmd}")
        bang(sg.getsignal(sg.SIGINT) is sg.SIG_IGN, "tien trinh goc phai lo SIGINT")
        goi.clear()
        os.environ[C.NHOM_ENV] = "1"
        bang(C.main(argv) == 5 and goi == [("Ctl", None)], f"lan trong nhom phai vao Ctl va go dau: {goi}")
    finally:
        C.os.name, C.Ctl, C.subprocess.Popen = cu[0], cu[3], cu[4]
        os.environ.pop(C.NHOM_ENV, None)
        if cu[1] is not None:
            os.environ[C.NHOM_ENV] = cu[1]
        sg.signal(sg.SIGINT, cu[2])


def T35(H, tmp):
    """r7e: kiem_acl dat CHI khi probe rc 0, JSON dat=true va moi ma 0; Ctl.run tren Windows dung ma 34 TRUOC khi bam harness
    khi scratch khong dat ACL (khong de fixture ACL thanh skipped giua M3 nhu suat -2)."""
    C = load(H, "controller")
    fake = tmp + "/hf"
    os.makedirs(fake)
    open(fake + "/MANIFEST.sha256", "w").write("")  # bam khac "0" => sau buoc ACL, Ctl dung o 30 (lech bam)

    def probe(rc, kq, dat=None, raw=None):
        body = raw if raw is not None else json.dumps(dict(dat=all(v == 0 for v in kq.values()) if dat is None else dat, ket_qua=kq))
        open(fake + "/probe_acl.py", "w").write(f"import sys\nopen({fake + '/argv.txt'!r}, 'w').write(repr(sys.argv[1:]))\n"
                                                f"print({body!r})\nsys.exit({rc})\n")
    for rc, kq, dat, raw, mong in ((0, {"a": 0, "b": 0, "c": 0}, None, None, True), (3, {"a": 0, "b": 5, "c": 5}, None, None, False),
                                   (0, {"a": 0, "b": 5}, True, None, False), (0, {}, True, None, False), (0, {}, None, "khong json", False),
                                   (0, {"a": 0}, False, None, False), (3, {"a": 0, "b": 0}, True, None, False)):
        probe(rc, kq, dat, raw)
        got, ct = C.kiem_acl(fake, tmp + "/scr")
        bang(got is mong, f"kiem_acl rc={rc} kq={kq} dat={dat} raw={raw!r}: {got} {ct}")
    probe(3, {"a": 5})
    lock = tmp + "/KHOA.txt"
    open(lock, "w").write("sidA\t2026-12-18T10:00:00Z\t2026-12-18T12:00:00Z\tM3\n")
    open(tmp + "/tok", "w").write("t")
    a = {"--harness": fake, "--manifest-sha256": "0", "--b-repo": tmp, "--t-repo": tmp, "--bundle": tmp + "/x", "--out": tmp + "/o",
         "--scratch": tmp + "/scr", "--clock-start": str(time.time()), "--lock": lock, "--session": "sidA", "--token-file": tmp + "/tok"}
    cu = C.os.name
    try:
        C.os.name = "nt"
        rc = C.Ctl(a).run()
    finally:
        C.os.name = cu
    ev = [json.loads(x) for x in open(tmp + "/o/controller.jsonl")]
    ten = [e["ev"] for e in ev]
    bang(rc == 34 and "acl_scratch" in ten and "hashes" not in ten, f"scratch khong dat ACL phai dung 34 truoc bam: rc={rc} {ten}")
    bang(any(e["ev"] == "stop" and e.get("why") == "acl_scratch" for e in ev), f"thieu ev stop acl_scratch: {ten}")
    goi = open(fake + "/argv.txt").read()
    bang(goi == repr(["--dir", os.path.abspath(tmp + "/scr")]), f"probe ACL phai do DUNG thu muc scratch: {goi}")
    a["--out"] = tmp + "/o2"
    rc = C.Ctl(a).run()
    ten = [json.loads(x)["ev"] for x in open(tmp + "/o2/controller.jsonl")]
    bang(rc == 30 and "acl_scratch" not in ten, f"tren POSIX khong goi probe ACL: rc={rc} {ten}")


CASES = [T01, T02, T03, T04, T05, T06, T07, T08, T09, T10, T11, T12, T13, T14, T15, T16, T17, T18, T19, T20, T21, T22, T23, T24, T25, T26, T27, T28, T29, T30, T31, T32, T34, T35]
CASES_WINDOWS = [T33]  # chi do tren may dich; tren POSIX in KHONG DO DUOC, khong tinh dat

BANG_DOT_BIEN = [
    ("reap_khong_giet_hau_due", "reap.py", "            for x in ds:\n                try:\n                    os.kill(x, signal.SIGKILL)",
     "            for x in ():\n                try:\n                    os.kill(x, signal.SIGKILL)", ["T02", "T03"]),
    ("reap_rc_sau_het_gio", "reap.py", "        killed, remaining = _kill_tree(p, job)", "        killed, remaining = _kill_tree(p, job)\n        rc = rc if rc is not None else 0", ["T02"]),
    ("ids_bo_kiem_tien_to", "ids_gen.py", "any(a != b and b.startswith(a) for a in lt for b in lt)", "False", ["T05"]),
    ("pl_bo_qua_la_dat", "pl_group.py", '        return "skipped", f"{type(v).__name__}: {v}", cause', '        return "passed", None, None', ["T06", "T07"]),
    ("runner_dang_chay_la_not_run", "runner.py", '                    rows[("pl", i)] = dict(label="failed", reason=f"harness: don vi dung giua ID', '                    rows[("pl", i)] = dict(label="not_run", reason=f"harness: don vi dung giua ID', ["T10", "T11"]),
    ("runner_na_bo_chan_doan", "runner.py", '            ok = row["label"] == "failed" and na[i]["diagnostic"] in (row["reason"] or "")', '            ok = row["label"] == "failed"', ["T12"]),
    ("runner_na_moi_nen", "runner.py", 'if x["sha"] == sha_key and x["platform"] == platform}', "}", ["T12"]),
    ("runner_bo_so_manifest_id", "runner.py", '    if got is None or got != sealed["sha256"] or', "    if got is None or", ["T08"]),
    ("runner_bo_kiem_tep_niem_phong", "runner.py", ' or sha256(os.path.join(H, sealed["file"])) != sealed["sha256"]', "", ["T08"]),
    ("runner_bo_stop_at", "runner.py", "    if now >= stop_at:", "    if False:", ["T09"]),
    ("runner_lt_skip_rc1", "runner.py", "    if (q, b, h, rep[\"rc\"]) == (0, 1, 0, 0):", "    if (q, b, h) == (0, 1, 0):", ["T13"]),
    ("runner_env_ke_thua", "runner.py", '    env = dict(e["common_fixed"])', '    env = dict(os.environ, **e["common_fixed"])', ["T16", "T07"]),
    ("table_skip_bo_cause", "table.py", "(row or {}).get(\"cause\") == \"OSError\" and \\", "True and \\", ["T14"]),
    ("table_winerror_bat_ky", "table.py", '(mk.get("extra") or {}).get("winerror") == 123', "True", ["T14"]),
    ("table_bo_dot_bien_posix", "table.py", '            return x.get("outcome") == "passed" and (frag is None or frag in why), x.get("reason") or why[:300]',
     "            return True, None", ["T14"]),
    ("table_bo_dem_thieu_cap", "table.py", '            missing_pairs=sorted(f"{k}:{i}" for k, i in set(want) - set(have)),', "            missing_pairs=[],", ["T20"]),
    ("config_na_them_id", "config.json", '"na_list": [', '"na_list": [{"id": "ok_0", "sha": "B", "platform": "windows", "diagnostic": "x", "code": []}, ', ["T21"]),
    ("runner_skip_bo_ly_do", "runner.py", '(row["reason"] or "").strip() == mong.strip()', "True", ["T22"]),
    ("runner_skip_bo_kiem_bam", "runner.py", '    if sha256(skp) != sks["sha256"] or skd["sha"] != head:', "    if False:", ["T22"]),
    ("table_cap_cheo_bo_nen_kia", "table.py", '            if r["label"] == "skipped" and raw in ("passed", "failed") and them:', '            if r["label"] == "skipped" and them:', ["T23"]),
    ("skipgen_dao_dieu_kien", "skip_gen.py", "                        if _eval(cond, nen):", "                        if not _eval(cond, nen):", ["T24"]),
    ("config_skip_T_bi_sua", "skip/T.json", '"reason":"BoQua: chỉ đo lệnh pwsh trên Windows"', '"reason":"x"', ["T21"]),
    ("ctl_bo_kiem_khoa_dau", "controller.py", "        if first is None:\n            self.log(ev=\"stop\", why=\"lock_not_held\")", "        if False:\n            self.log(ev=\"stop\", why=\"lock_not_held\")", ["T25"]),
    ("wsl_bo_kiem_tung_buoc", "wsl_leg.py", "        if s.returncode:\n            return stop(\"git\", step=ten", "        if False:\n            return stop(\"git\", step=ten", ["T26"]),
    ("runner_bo_kiem_venv", "runner.py", "    if pv.returncode:\n        log(ev=\"leg_stop\", why=\"venv\")", "    if False:\n        log(ev=\"leg_stop\", why=\"venv\")", ["T27"]),
    ("runner_wp1174_vao_pool", "runner.py", '    mot = [u for u in us if u["kind"] == "pl"', '    mot = [u for u in [] if u["kind"] == "pl"', ["T28"]),
    ("runner_khuon_bo_thu_muc", "runner.py", 'repr(os.path.join(SCR, "w", row["unit"]) + x["reason_suffix"])', 'repr(os.path.join(SCR, "w", "pl-9") + x["reason_suffix"])', ["T29"]),
    ("table_ba_id_bo_nghia_vu", "table.py", '                them = nv.get((key, "windows", r["id"])) is True and nv.get((key, "posix", r["id"])) is True',
     '                them = True', ["T30"]),
    ("skipc_bo_ham_goi", "skip_c.py", "            for ten in [i] + sorted(goi & set(funcs)):", "            for ten in [i]:", ["T31"]),
    ("runner_pip_co_mang", "runner.py", '        env.update(PIP_NO_INDEX="1", PIP_FIND_LINKS=wheels, PIP_DISABLE_PIP_VERSION_CHECK="1")', "        pass", ["T16"]),
    ("wheels_bo_dieu_kien", "wheels_check.py", "        if r.marker and not r.marker.evaluate(ENV[nen]):", "        if r.marker:", ["T32"]),
    ("lock_bo_kiem_sid", "controller.py", '    if len(f5) not in (4, 5) or f5[0] != sid:', "    if len(f5) not in (4, 5):", ["T17"]),
    ("ctl_bo_nhom_rieng", "controller.py", "                 creationflags=CREATE_NEW_PROCESS_GROUP)", "                 creationflags=0)", ["T34"]),
    ("ctl_bo_tach_nhom", "controller.py", '    if os.environ.get(NHOM_ENV) != "1":', "    if False:", ["T34"]),
    ("ctl_khong_go_dau_nhom", "controller.py", "    os.environ.pop(NHOM_ENV, None)\n", "", ["T34"]),
    ("ctl_goc_khong_lo_sigint", "controller.py", "        signal.signal(signal.SIGINT, signal.SIG_IGN)\n", "", ["T34"]),
    ("ctl_bo_kiem_acl", "controller.py", '        if os.name == "nt":\n            dat, ct = kiem_acl(', '        if False:\n            dat, ct = kiem_acl(', ["T35"]),
    ("acl_bo_kiem_tung_ma", "controller.py", " and \\\n        all(v == 0 for v in j[\"ket_qua\"].values())", "", ["T35"]),
    ("acl_bo_kiem_rc", "controller.py", "    dat = r.returncode == 0 and isinstance(j, dict)", "    dat = isinstance(j, dict)", ["T35"]),
    ("acl_scratch_sai_cho", "controller.py", 'kiem_acl(H, os.path.abspath(a["--scratch"]))', 'kiem_acl(H, os.path.abspath(a["--out"]))', ["T35"]),
    ("scen_doi_chung_khong_xet", "scen.py", '    giet = all(v == "GIET" for v in dich.values()) and all(v == "SONG" for v in dc.values())',
     "    giet = True", ["T18"]),
]


def run_cases(H, only=None):
    ok, out = True, []
    for c in CASES + CASES_WINDOWS:
        if only and c.__name__ not in only:
            continue
        if c in CASES_WINDOWS and os.name != "nt":
            out.append((c.__name__, "KHONG_DO_DUOC", 0.0, "chi do tren Windows (may dich); khong tinh dat"))
            continue
        tmp = tempfile.mkdtemp(prefix=f"st1748-{c.__name__}-")
        t = time.time()
        try:
            c(H, tmp)
            out.append((c.__name__, "DAT", round(time.time() - t, 1), ""))
        except Exception as ex:  # noqa: BLE001
            ok = False
            out.append((c.__name__, "HONG", round(time.time() - t, 1), f"{type(ex).__name__}: {ex}"[:400]))
    return ok, out


def main(argv):
    d = {}
    i = 0
    while i < len(argv):
        if argv[i] == "--mutants":
            d["--mutants"] = True
            i += 1
        else:
            d[argv[i]] = argv[i + 1]
            i += 2
    H = os.path.abspath(d.get("--harness", HERE))
    only = set(d["--only"].split(",")) if "--only" in d else None
    ok, out = run_cases(H, only)
    for n, s, t, why in out:
        print(f"{n} {s} {t}s {why}", flush=True)
    do = [x for x in out if x[1] != "KHONG_DO_DUOC"]
    print(f"TU KIEM: {sum(s == 'DAT' for _, s, _, _ in do)}/{len(do)} dat" +
          (f" (+{len(out) - len(do)} KHONG DO DUOC tren nen nay)" if len(do) != len(out) else ""), flush=True)
    if "--mutants" not in d:
        return 0 if ok else 1
    giet = 0
    for ten, f, a, b, dich in BANG_DOT_BIEN:
        tmp = tempfile.mkdtemp(prefix=f"st1748-mut-{ten}-")
        os.makedirs(os.path.join(tmp, "ids"))
        os.makedirs(os.path.join(tmp, "skip"))
        for x in FILES:
            shutil.copy(os.path.join(H, x), os.path.join(tmp, x))
        shutil.copytree(os.path.join(HERE_FIX, "fixture"), os.path.join(tmp, "fixture"))
        shutil.copytree(os.path.join(H, "wheels"), os.path.join(tmp, "wheels"))  # T21/T32 doc banh xe that
        s = open(os.path.join(tmp, f), encoding="utf-8").read()
        if s.count(a) != 1:
            print(f"DOT BIEN {ten}: KHONG TIM THAY MO NEO DUY NHAT ({s.count(a)}) - DO", flush=True)
            ok = False
            continue
        open(os.path.join(tmp, f), "w", encoding="utf-8").write(s.replace(a, b))
        if not dich:
            print(f"DOT BIEN {ten}: KHONG CO CA DICH - DO (bang phai co ca giet)", flush=True)
            ok = False
            continue
        r = sh([PY, "-B", os.path.join(tmp, "selftest.py"), "--harness", tmp, "--only", ",".join(dich)])
        hong = [x.split()[0] for x in r.stdout.splitlines() if " HONG " in x]
        k = sorted(set(hong) & set(dich))
        if k:
            giet += 1
        else:
            ok = False
        print(f"DOT BIEN {ten}: {'GIET ' + ','.join(k) if k else 'SONG - DO'}", flush=True)
    print(f"DOT BIEN HARNESS: {giet}/{len(BANG_DOT_BIEN)} bi giet", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
