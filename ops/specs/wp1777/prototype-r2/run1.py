import sys, json, tempfile, os, shutil, copy, datetime
sys.path.insert(0, os.path.dirname(__file__))
import proto
from proto import *

def doc(p): return [json.loads(x) for x in open(p)]
def ghi(p, su): open(p, "w").write("".join(json.dumps(x) + "\n" for x in su))
def thay_pid(sid, cu, moi): return sid.replace("-P%08x" % cu, "-P%08x" % moi)

d = tempfile.mkdtemp(prefix="p1777-"); fx = dung(d); tm = os.path.join(d, "tr"); os.makedirs(tm)
k = Kernel(d)
# luot cu L0 de phat lai
L0 = {}
for loai in ("local", "canh", "bare"):
    ma = ma_moi("L0", loai); r = lenh(fx, loai, ma, tm, "L0." + loai, kern=k); L0[loai] = (ma, r)

def T_kernel(r):
    su = doc(r["ev"]) if os.path.exists(r["ev"]) else []
    sp = {pid_sid(x["sid"].rpartition("/")[2]) for x in su} if su else set()
    return "T_ok" if sp == r["kpid"] else f"T_BAC kpid={sorted(r['kpid'])} sid={sorted(sp)}"

def mk(f):
    return f

def up_pid(su):
    g = min({x["sid"] for x in su}, key=len)
    return [pid_sid(s.rpartition("/")[2]) for s in {x["sid"] for x in su} if s != g][0], g

ks = {}
def kb(ten, loai="bare"):
    def dec(f): ks[ten] = (loai, f); return f
    return dec

@kb("sach")
def _(r, ma, st): pass
@kb("DKC1_i_trace_luot_khac")
def _(r, ma, st): shutil.copy(L0["bare"][1]["ev"], r["ev"])
@kb("DKC1_ii_pid_up_chi_trong_start")
def _(r, ma, st):
    su = doc(r["ev"]); pu, g = up_pid(su)
    for x in su:
        if x["event"] == "start" and x["sid"] != g: x["sid"] = thay_pid(x["sid"], pu, pu + 100)
    ghi(r["ev"], su)
@kb("DKC1_iii_ca_nhom_sid_ma_khac")
def _(r, ma, st):
    su = doc(r["ev"]); m2 = ma_moi("LX", "bare")
    for x in su: x["sid"] = m2 + x["sid"][len(ma):]
    ghi(r["ev"], su)
@kb("DKC1_iv_xoa_start_up")
def _(r, ma, st):
    su = doc(r["ev"]); pu, g = up_pid(su); ghi(r["ev"], [x for x in su if not (x["event"] == "start" and x["sid"] != g)])
@kb("DKC1_iv_xoa_tep")
def _(r, ma, st): os.remove(r["ev"])
@kb("DKC1_v_trao_trace_local_canh", "canh")
def _(r, ma, st): shutil.copy(st["local_ev"], r["ev"])
@kb("DKC1_v_trao_pid_local_canh", "canh")
def _(r, ma, st):
    su = doc(r["ev"])
    for x in su: x["sid"] = thay_pid(x["sid"], r["pid"], st["local_pid"])
    ghi(r["ev"], su)
@kb("B1_pid_up_dong_nhat")
def _(r, ma, st):
    su = doc(r["ev"]); pu, g = up_pid(su)
    for x in su:
        if x["sid"] != g: x["sid"] = thay_pid(x["sid"], pu, pu + 100)
    ghi(r["ev"], su)
@kb("B2_nhom_goc_giu_ma_pid_gia")
def _(r, ma, st):
    su = doc(r["ev"])
    for x in su: x["sid"] = thay_pid(x["sid"], r["pid"], 0x99999)
    ghi(r["ev"], su)
@kb("B3_phat_lai_doi_ma")
def _(r, ma, st):
    m0, r0 = L0["bare"]; su = doc(r0["ev"])
    for x in su: x["sid"] = ma + x["sid"][len(m0):]
    ghi(r["ev"], su)
@kb("B3b_phat_lai_doi_ma_va_pid_goc")
def _(r, ma, st):
    m0, r0 = L0["bare"]; su = doc(r0["ev"])
    for x in su: x["sid"] = thay_pid(ma + x["sid"][len(m0):], r0["pid"], r["pid"])
    ghi(r["ev"], su)
@kb("B4_con_la_o_local", "local")
def _(r, ma, st):
    su = doc(r["ev"]); g = su[0]["sid"]; t = su[1]["time"]
    su[2:2] = [{"event": "child_start", "sid": g, "time": t, "child_id": 0, "use_shell": False, "argv": ["git", "x"]},
               {"event": "child_exit", "sid": g, "time": t, "child_id": 0, "pid": 1, "code": 0}]
    ghi(r["ev"], su)
@kb("B5_up_exit_128")
def _(r, ma, st):
    su = doc(r["ev"]); pu, g = up_pid(su)
    for x in su:
        if x["event"] == "exit" and x["sid"] != g: x["code"] = 128
    ghi(r["ev"], su)
@kb("B7_xoa_child_start")
def _(r, ma, st): ghi(r["ev"], [x for x in doc(r["ev"]) if x["event"] != "child_start"])
@kb("B8_exit_truoc_start")
def _(r, ma, st):
    su = doc(r["ev"]); pu, g = up_pid(su)
    st_ = [x for x in su if x["sid"] != g and x["event"] == "start"][0]
    ex = [x for x in su if x["sid"] != g and x["event"] == "exit"][0]
    st_["time"], ex["time"] = ex["time"], st_["time"]
    ghi(r["ev"], su)
@kb("B9_child_start_thua")
def _(r, ma, st):
    su = doc(r["ev"]); c = [x for x in su if x["event"] == "child_start"][0]; su.insert(su.index(c), dict(c, child_id=1)); ghi(r["ev"], su)
@kb("C2_phat_lai_cung_ma_co_dinh")   # chi co nghia khi ma co dinh: phat lai, viet lai PID goc + thoi gian
def _(r, ma, st):
    m0, r0 = L0["bare"]; su = doc(r0["ev"]); dt = r["t0"] - r0["t0"]
    for x in su:
        x["sid"] = thay_pid(x["sid"], r0["pid"], r["pid"])
        if "time" in x: x["time"] = (tg(x["time"]) + dt).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    ghi(r["ev"], su)
@kb("C5_doi_thoi_gian_10s")
def _(r, ma, st):
    su = doc(r["ev"])
    for x in su:
        if "time" in x: x["time"] = (tg(x["time"]) + datetime.timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    ghi(r["ev"], su)
@kb("C10_gia_khong_shell")
def _(r, ma, st):
    su = doc(r["ev"])
    for x in su:
        if x["event"] == "child_start": x["use_shell"] = False
    ghi(r["ev"], su)

def chay(ten, mut, ma_co_dinh=False):
    proto.MUT.clear(); proto.MUT.update(mut)
    loai_dich, f = ks[ten]
    luot = "K" + str(abs(hash((ten, tuple(sorted(mut))))) % 10**8)
    st, kq, tk = {}, "L_DAT", "-"
    for loai in ("local", "canh", "bare"):
        ma = L0[loai][0] if (ma_co_dinh and loai == "bare") else ma_moi(luot, loai)
        r = lenh(fx, loai, ma, tm, luot + "." + loai, kern=k)
        if loai == loai_dich: f(r, ma, st)
        if loai == "local": st["local_ev"], st["local_pid"] = r["ev"], r["pid"]
        if loai == loai_dich: tk = T_kernel(r)
        try:
            rang_buoc(r["ev"], ma, r, "bare" if loai == "bare" else "local")
        except (Chan, OSError, ValueError, KeyError, IndexError) as e:
            kq = "L12:" + str(e)[:48]; break
    return kq, tk

if __name__ == "__main__":
    for ten in ks:
        kq, tk = chay(ten, set(), ma_co_dinh=(ten == "C2_phat_lai_cung_ma_co_dinh"))
        print(f"{ten:34s} {kq:56s} {tk}")
    print("--- dot bien (ca giet mong doi)")
    for mut, ca, co_dinh in (("c3", "DKC1_iii_ca_nhom_sid_ma_khac", False), ("c2", "C2_phat_lai_cung_ma_co_dinh", True),
                             ("c4", "B5_up_exit_128", False), ("c5", "C5_doi_thoi_gian_10s", False), ("c6", "B4_con_la_o_local", False),
                             ("c7", "B7_xoa_child_start", False), ("c8e", "B8_exit_truoc_start", False), ("c9", "B2_nhom_goc_giu_ma_pid_gia", False),
                             ("c10", "C10_gia_khong_shell", False)):
        if mut == "c2":   # c2 = ma co dinh: chay ca voi ma co dinh, khong dot bien kiem; L phai VAN bat vi... khong: ma co dinh = ma L0
            kq, tk = chay(ca, set(), ma_co_dinh=True)
        else:
            kq, tk = chay(ca, {mut})
        print(f"{mut:5s} {ca:34s} {kq:56s} {tk}")
    k.dong()
