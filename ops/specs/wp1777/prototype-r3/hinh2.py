import sys, os, json, tempfile, subprocess, datetime, collections
sys.path.insert(0, os.path.dirname(__file__))
from proto import dung, ma_moi, GIT
UTC = datetime.timezone.utc
tg = lambda s: datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)
d = tempfile.mkdtemp(prefix="hinh2-"); fx = dung(d); tm = os.path.join(d, "tr"); os.makedirs(tm)
gt = collections.defaultdict(set); dao = collections.Counter(); thu_tu = collections.Counter()
for i in range(60):
    for loai in ("local", "canh", "bare"):
        ma = ma_moi("H", loai); ev = os.path.join(tm, f"{i}{loai}.ev.json"); home = os.path.join(tm, f"{i}{loai}.h"); os.makedirs(home)
        e = {"PATH": os.path.dirname(GIT), "HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TRACE2_EVENT": ev, "GIT_TRACE2_PARENT_SID": ma, "LC_ALL": "C", "GIT_ALLOW_PROTOCOL": "file"}
        a = {"local": [GIT, "-C", fx["Rgoc"], "for-each-ref", "refs/heads"], "canh": [GIT, "-C", fx["Rgoc"], "symbolic-ref", "--no-recurse", "refs/remotes/origin/HEAD"],
             "bare": [GIT, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "-C", d, "ls-remote", "--symref", "file://" + fx["P"], "HEAD", "refs/heads/*"]}[loai]
        subprocess.run(a, capture_output=True, env=e)
        su = [json.loads(x) for x in open(ev)]
        g = su[0]["sid"]
        for x in su:
            vai = "goc" if x["sid"] == g else "con"
            for k in ("evt", "exe", "thread", "hierarchy", "name", "child_class", "use_shell", "category", "key", "value", "nesting", "repo", "code", "child_id"):
                if k in x: gt[(loai, vai, x["event"], k)].add(json.dumps(x[k]))
            if x["event"] == "start": gt[(loai, vai, "start", "argv0")].add(x["argv"][0]); gt[(loai, vai, "start", "len")].add(len(x["argv"]))
            if x["event"] == "cmd_ancestry": gt[(loai, vai, "anc", "")].add(json.dumps(x["ancestry"]))
        ts = [tg(x["time"]) for x in su]
        dao[loai] += sum(1 for a_, b_ in zip(ts, ts[1:]) if b_ < a_)
        thu_tu[(loai, tuple(("g" if x["sid"] == g else "c") + x["event"][:4] for x in su))] += 1
for k in sorted(gt): print(k, sorted(gt[k])[:4], "(n=%d)" % len(gt[k]))
print("so cap time giam theo thu tu dong:", dict(dao))
for k, v in thu_tu.items(): print(v, k[0], " ".join(k[1]))
