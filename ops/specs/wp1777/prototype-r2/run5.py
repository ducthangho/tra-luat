import sys, os, types, importlib.util
sys.path.insert(0, os.path.dirname(__file__))
import run1
from run1 import kb, doc, ghi, thay_pid, L0
from proto import tg, Chan
spec = importlib.util.spec_from_file_location("lp", "/tmp/claude-0/s/032647733717/scratchpad/b1777/ops/lease_publish.py")
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
def rb(ev, ma, r, loai):
    try:
        lp._fx1777_rang_buoc(ev, ma, types.SimpleNamespace(pid=r["pid"], t0=r["t0"], t1=r["t1"]), "x.bare" if loai == "bare" else "x.local")
    except lp.Chan as e:
        raise Chan(e.thong_diep.split("hỏng (")[-1][:60])
run1.rang_buoc = rb
@kb("B3c_phat_lai_doi_ma_pid_goc_va_time")
def _(r, ma, st):
    m0, r0 = L0["bare"]; su = doc(r0["ev"]); dt = r["t0"] - r0["t0"]
    for x in su:
        x["sid"] = thay_pid(ma + x["sid"][len(m0):], r0["pid"], r["pid"])
        if "time" in x: x["time"] = (tg(x["time"]) + dt).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    ghi(r["ev"], su)
for ten in ("sach", "B1_pid_up_dong_nhat", "B3c_phat_lai_doi_ma_pid_goc_va_time", "DKC1_ii_pid_up_chi_trong_start"):
    print(ten, run1.chay(ten, set()))
run1.k.dong()
