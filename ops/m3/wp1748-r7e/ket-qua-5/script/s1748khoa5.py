"""wp1748 suat -5: lay khoa, ROI chay lai hai phep kiem moi cua MCR-1642-37 (cay harness == MANIFEST; WSL dich chua co) + kiem cu.
Khong dat => nha khoa, dung (suat chua tieu). Chay bang python -B."""
import datetime, os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, r"C:\tl-win")
import s1748prep5 as p

K = r"C:\tl-win\KHOA.txt"
s = open(K, "rb").read().decode("utf-8")
if s.strip():
    print("KHOA DANG BI GIU:", repr(s)); sys.exit(2)
ep = int(time.time())
now = datetime.datetime.fromtimestamp(ep, datetime.timezone.utc)
z = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
open(K, "wb").write(("\t".join([p.SID, z(now), z(now + datetime.timedelta(hours=2)), "wp1748 M3 suat -5 bu B-posix (#1748, Mission #1642 r36)", z(now)]) + "\n").encode())
print("KHOA", z(now), "EPOCH", ep, flush=True)
ch = p.cay_harness()
rc, o, e = p.run(p.WSL + ["python3", "-B", "-c", "import os;D='/root/wp1748-m3';print(sorted(os.listdir(D)), os.path.lexists(D+'/run5-B'))"])
wsl_ok = rc == 0 and o == "[] False"
rcb, head, _ = p.run(["git", "-C", p.R + r"\B", "rev-parse", "HEAD"])
_, st, _ = p.run(["git", "-C", p.R + r"\B", "status", "--porcelain"])
moi = not any(os.path.exists(x) for x in (p.R + r"\run5", p.R + r"\run5-ghep", p.R + r"\token5.txt"))
sums = p.kiem_sums(p.R + r"\run1", p.R + r"\run1\SHA256SUMS", p.SUMS1)
ok = ch["dat"] and wsl_ok and head == p.B_SHA and st == "" and moi and sums["dat"]
print("CAY_HARNESS", ch, "WSL", o, "B", head, "sach", st == "", "run5_moi", moi, "run1", sums, flush=True)
if not ok:
    open(K, "wb").close(); print("KHONG DAT - NHA KHOA, DUNG"); sys.exit(4)
open(r"C:\tl-win\clock_start_m3_5.txt", "w").write(str(ep) + "\n")
print("DAT - giu khoa, cho bien nhan/token", flush=True)
