import datetime, os, sys, time
K = r"C:\tl-win\KHOA.txt"
SID = "session_015GtxrYExCsKSeTKZXdryuH"
R = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
s = open(K, "rb").read().decode("utf-8")
if s.strip():
    print("KHOA DANG BI GIU:", repr(s)); sys.exit(2)
for p in (os.path.join(R, "run4"), os.path.join(R, "run4-ghep"), os.path.join(R, "token4.txt"), r"C:\tl-win\clock_start_m3_4.txt"):
    if os.path.exists(p):
        print("DA CO", p); sys.exit(3)
ep = int(time.time())
now = datetime.datetime.fromtimestamp(ep, datetime.timezone.utc)
z = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
open(K, "wb").write(("\t".join([SID, z(now), z(now + datetime.timedelta(hours=2)), "wp1748 M3 suat -4 bu B-posix (#1748, Mission #1642 r35)", z(now)]) + "\n").encode())
open(r"C:\tl-win\clock_start_m3_4.txt", "w").write(str(ep) + "\n")
print("KHOA", z(now), "EPOCH", ep, flush=True)
