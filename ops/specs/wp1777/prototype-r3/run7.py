import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import run6
from run6 import kb, doc, ghi, thay_pid, L0, fmt, tg
import run1
@kb("B3c_bare_phat_lai_doi_ma_pid_time")
def _(r, ma, st):
    m0, r0 = L0["bare"]; su = doc(r0["ev"]); dt = r["t0"] - r0["t0"]
    for x in su:
        x["sid"] = thay_pid(ma + x["sid"][len(m0):], r0["pid"], r["pid"]); x["time"] = fmt(tg(x["time"]) + dt)
    ghi(r["ev"], su)
@kb("RT-L05b_local_phat_lai_doi_ma_pid_time", "local")
def _(r, ma, st):
    m0, r0 = L0["local"]; su = doc(r0["ev"]); dt = r["t0"] - r0["t0"]
    for x in su:
        x["sid"] = thay_pid(ma + x["sid"][len(m0):], r0["pid"], r["pid"]); x["time"] = fmt(tg(x["time"]) + dt)
    ghi(r["ev"], su)
for ten in ("B3c_bare_phat_lai_doi_ma_pid_time", "RT-L05b_local_phat_lai_doi_ma_pid_time"):
    print(ten, run1.chay(ten, set()))
run6.k.dong()
