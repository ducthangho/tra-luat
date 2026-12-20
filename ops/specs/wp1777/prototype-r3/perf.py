import sys, os, json, tempfile, subprocess, socket, struct, threading, time, collections
sys.path.insert(0, os.path.dirname(__file__))
from proto import dung, ma_moi, GIT
d = tempfile.mkdtemp(prefix="perf-"); fx = dung(d); tm = os.path.join(d, "tr"); os.makedirs(tm)
sd = tempfile.mkdtemp(dir="/tmp", prefix="k"); sp = os.path.join(sd, "s")
s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM); s.bind(sp); s.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1); s.settimeout(0.2)
buf = []
def doc():
    while True:
        try: data, anc, fl, _ = s.recvmsg(65536, socket.CMSG_SPACE(12))
        except socket.timeout: continue
        except OSError: return
        pid = [struct.unpack("3i", c[:12])[0] for l, t, c in anc if t == socket.SCM_CREDENTIALS]
        buf.append((pid, fl, data.decode()))
threading.Thread(target=doc, daemon=True).start()
ma = ma_moi("P", "bare"); ev = os.path.join(tm, "b.ev.json"); home = os.path.join(tm, "h"); os.makedirs(home)
e = {"PATH": os.path.dirname(GIT), "HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TRACE2_EVENT": ev, "GIT_TRACE2_PARENT_SID": ma, "LC_ALL": "C", "GIT_ALLOW_PROTOCOL": "file", "GIT_TRACE2_PERF": "af_unix:dgram:" + sp}
subprocess.run([GIT, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "-C", d, "ls-remote", "--symref", "file://" + fx["P"], "HEAD", "refs/heads/*"], capture_output=True, env=e)
time.sleep(0.3)
for pid, fl, data in buf: print(pid, fl, repr(data[:150]))
su = [json.loads(x) for x in open(ev)]
print([(x["sid"][-9:], x["event"]) for x in su])
import datetime
tz = datetime.datetime.now().astimezone().tzinfo
pf = [(p_[0], d_.split("|")[3].strip(), d_[:15]) for p_, f_, d_ in buf]
evs = [(int(x["sid"][-8:], 16), x["event"], datetime.datetime.strptime(x["time"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc).astimezone(tz).strftime("%H:%M:%S.%f")) for x in su]
print("perf==ev (pid,event,HH:MM:SS.us) theo thu tu:", pf == evs, len(pf), len(evs))
for a_, b_ in zip(pf, evs):
    if a_ != b_: print("  lech", a_, b_)
