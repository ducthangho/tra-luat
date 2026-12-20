import sys, os, json, tempfile, subprocess, datetime
sys.path.insert(0, os.path.dirname(__file__))
from proto import dung, ma_moi, GIT
UTC = datetime.timezone.utc
def kieu(v): return type(v).__name__
def do(n=30):
    d = tempfile.mkdtemp(prefix="hinh-"); fx = dung(d); tm = os.path.join(d, "tr"); os.makedirs(tm)
    hinh, lech = {}, {"min_dau": 9, "max_cuoi": -9}
    for i in range(n):
        for loai in ("local", "canh", "bare"):
            ma = ma_moi("H", loai); ev = os.path.join(tm, f"{i}{loai}.ev.json"); home = os.path.join(tm, f"{i}{loai}.h"); os.makedirs(home)
            e = {"PATH": os.path.dirname(GIT), "HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TRACE2_EVENT": ev, "GIT_TRACE2_PARENT_SID": ma, "LC_ALL": "C"}
            a = {"local": [GIT, "-C", fx["Rgoc"], "for-each-ref", "--format=%(refname)%09%(objectname)%09%(symref)", "refs/heads", "refs/remotes"],
                 "canh": [GIT, "-C", fx["Rgoc"], "symbolic-ref", "--no-recurse", "refs/remotes/origin/HEAD"],
                 "bare": [GIT, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "-C", d, "ls-remote", "--symref", "file://" + fx["P"], "HEAD", "refs/heads/*"]}[loai]
            if loai == "bare": e["GIT_ALLOW_PROTOCOL"] = "file"
            t0 = datetime.datetime.now(UTC); p = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e); p.communicate(); t1 = datetime.datetime.now(UTC)
            su = [json.loads(x) for x in open(ev)]
            sids = []
            for x in su:
                if x["sid"] not in sids: sids.append(x["sid"])
            chuoi = tuple(tuple((x["event"], tuple(sorted((k, kieu(v)) for k, v in x.items()))) for x in su if x["sid"] == s) for s in sids)
            thu_tu = tuple(sids.index(x["sid"]) for x in su)
            hinh.setdefault(loai, {}).setdefault((chuoi, thu_tu), 0); hinh[loai][(chuoi, thu_tu)] += 1
            ts = [datetime.datetime.strptime(x["time"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC) for x in su if "time" in x]
            lech["min_dau"] = min(lech["min_dau"], (min(ts) - t0).total_seconds()); lech["max_cuoi"] = max(lech["max_cuoi"], (max(ts) - t1).total_seconds())
            lech.setdefault("co_su_kien_khong_time", set()).update(x["event"] for x in su if "time" not in x)
    return hinh, lech
hinh, lech = do()
for loai, m in hinh.items():
    print("==", loai, "so_hinh_khac_nhau", len(m), "dem", list(m.values()))
    (chuoi, thu_tu) = list(m)[0]
    print("  thu_tu_tien_trinh_theo_dong", thu_tu)
    for i, tt in enumerate(chuoi):
        print("  tien_trinh", i)
        for ev, khoa in tt: print("    ", ev, [k for k, _ in khoa], [t for _, t in khoa])
print(lech)
