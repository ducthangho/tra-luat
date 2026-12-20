# r3: chạy hàm kiểm v2 của L prototype (danh sách cho phép hình dạng) trên trace Git thật — ma trận cũ + 13 phản chứng RT-L
# của dac_ta/2. T: (a) bản lưu (byte), (b) PID kernel + chuỗi tên sự kiện theo PID từ luồng PERF so với trace L ĐỌC.
import sys, os, types, importlib.util, json, shutil, datetime, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import run1
from run1 import kb, ks, doc, ghi, thay_pid, L0, fx, tm, k
from proto import tg, Chan, pid_sid, ma_moi, lenh, GIT
spec = importlib.util.spec_from_file_location("lp", os.environ.get("LP", "/tmp/claude-0/s/032647733717/scratchpad/b1777/ops/lease_publish.py"))
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
st_R = os.lstat(fx["Rgoc"]); GHIM = {"dinh_danh_R": {"goc": (st_R.st_dev, st_R.st_ino)}}
fmt = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")  # noqa: E731
NHAN = {"local": "x.local", "canh": "x.canh.0", "bare": "x.bare"}


def rb(ev, ma, r, loai):
    p = types.SimpleNamespace(pid=r["pid"], t0=r["t0"], t1=r["t1"], lenh=r["lenh"])
    try:
        lp._fx1777_rang_buoc(ev, ma, p, NHAN[r["_loai"]])
    except lp.Chan as e:
        raise Chan(e.thong_diep.split(": ", 2)[-1][:70])
run1.rang_buoc = rb


def T_kernel(r):
    """T(b): chuỗi tên sự kiện theo PID kernel (PERF) phải BẰNG chuỗi sự kiện theo PID trong trace mà L ĐỌC."""
    try:
        su = doc(r["ev"])
    except Exception:
        su = []
    theo = {}
    for x in su:
        try:
            theo.setdefault(pid_sid(str(x.get("sid", "")).rpartition("/")[2]), []).append(x.get("event"))
        except Chan:
            theo.setdefault(-1, []).append(x.get("event"))
    return "T_ok" if theo == r["kchuoi"] else "T_BAC"
run1.T_kernel = T_kernel

_goc_lenh = run1.lenh
def lenh2(fx_, loai, ma, tm_, nhan, **kw):
    r = _goc_lenh(fx_, loai, ma, tm_, nhan, **kw)
    r["_loai"] = loai
    return r
run1.lenh = lenh2


def con_g(su):
    g = su[0]["sid"]
    return g, [x for x in su if x["sid"] != g]


@kb("RT-L01_spawn_trong_upload_pack")
def _(r, ma, st):
    su = doc(r["ev"]); g, con = con_g(su); c = con[0]["sid"]; t = con[1]["time"]
    i = su.index([x for x in su if x["sid"] == c and x["event"] == "data"][0])
    su[i:i] = [{"event": "child_start", "sid": c, "thread": "main", "time": t, "file": "x", "line": 1, "child_id": 0, "child_class": "?", "use_shell": False, "argv": ["/bin/evil", "x"]},
               {"event": "child_exit", "sid": c, "thread": "main", "time": t, "file": "x", "line": 1, "child_id": 0, "pid": 1, "code": 128, "t_rel": 0.1}]
    ghi(r["ev"], su)
@kb("RT-L02a_ghep_upload_pack_luot_cu_khong_sua_time")
def _(r, ma, st):
    su = doc(r["ev"]); g, con = con_g(su); c = con[0]["sid"]
    m0, r0 = L0["bare"]; s0 = doc(r0["ev"]); g0, con0 = con_g(s0); c0 = con0[0]["sid"]
    moi_c = g + "/" + c0.rpartition("/")[2]
    thay = iter([dict(x, sid=moi_c) for x in s0 if x["sid"] == c0])
    ghi(r["ev"], [next(thay) if x["sid"] == c else x for x in su])
@kb("RT-L02b_dao_time_child_start_exit_va_doi_dong")
def _(r, ma, st):
    su = doc(r["ev"]); cs = [x for x in su if x["event"] == "child_start"][0]; ce = [x for x in su if x["event"] == "child_exit"][0]
    cs["time"], ce["time"] = ce["time"], cs["time"]; su.remove(cs); su.insert(len(su) - 1, cs); ghi(r["ev"], su)
@kb("RT-L03a_trao_trace_local_vao_canh", "canh")
def _(r, ma, st):
    su = doc(st["local_ev"]); ml = su[0]["sid"].split("/")[0]
    for x in su: x["sid"] = thay_pid(ma + x["sid"][len(ml):], st["local_pid"], r["pid"])
    ghi(r["ev"], su)
@kb("RT-L03b_trace_lenh_that_tren_Rp", "local")
def _(r, ma, st):
    ev2 = r["ev"] + ".rp"; e = {"PATH": os.environ["PATH"], "HOME": tm, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TRACE2_EVENT": ev2, "GIT_TRACE2_PARENT_SID": ma, "LC_ALL": "C"}
    p = subprocess.Popen([GIT, "-C", os.path.dirname(fx["Rp"]), "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"], env=e, stdout=subprocess.PIPE); p.communicate()
    su = doc(ev2)
    dt = r["t0"] - tg(su[0]["time"]) + datetime.timedelta(microseconds=500)      # dời time vào cửa sổ: chỉ còn argv/def_repo phân biệt
    for x in su:
        x["sid"] = thay_pid(x["sid"], p.pid, r["pid"]); x["time"] = fmt(tg(x["time"]) + dt)
    ghi(r["ev"], su)
@kb("RT-L03c_argv_goc_va_child_start_tro_D_cmd_name_status")
def _(r, ma, st):
    su = doc(r["ev"])
    for x in su:
        if x["event"] == "start" and x["sid"] == su[0]["sid"]: x["argv"] = [a.replace(fx["P"], fx["D"]) for a in x["argv"]]
        if x["event"] == "child_start": x["argv"] = [x["argv"][0].replace(fx["P"], fx["D"])]
        if x["event"] == "cmd_name" and x["sid"] == su[0]["sid"]: x["name"] = x["hierarchy"] = "status"
    ghi(r["ev"], su)
@kb("RT-L04a_child_exit_pid_bang_pid_cha")
def _(r, ma, st):
    su = doc(r["ev"]); [x.__setitem__("pid", r["pid"]) for x in su if x["event"] == "child_exit"]; ghi(r["ev"], su)
@kb("RT-L04a2_xoa_child_exit_pid")
def _(r, ma, st):
    su = doc(r["ev"]); [x.pop("pid") for x in su if x["event"] == "child_exit"]; ghi(r["ev"], su)
@kb("RT-L04b_xoa_child_id")
def _(r, ma, st):
    su = doc(r["ev"]); [x.pop("child_id") for x in su if x["event"] in ("child_start", "child_exit")]; ghi(r["ev"], su)
@kb("RT-L04c_code_false")
def _(r, ma, st):
    su = doc(r["ev"]); [x.__setitem__("code", False) for x in su if x["event"] in ("exit", "child_exit")]; ghi(r["ev"], su)
@kb("RT-L04d_time_chuoi_19Z_gt_1Z")
def _(r, ma, st):
    su = doc(r["ev"]); g = su[0]["sid"]; b = tg([x for x in su if x["sid"] == g and x["event"] == "start"][0]["time"])
    goc = b.strftime("%Y-%m-%dT%H:%M:%S")
    for x in su:
        if x["sid"] == g and x["event"] == "start": x["time"] = goc + ".19Z"
        if x["sid"] == g and x["event"] == "exit": x["time"] = goc + ".1Z"
    ghi(r["ev"], su)
@kb("RT-L04e_xoa_time_va_dua_exit_len_truoc")
def _(r, ma, st):
    su = doc(r["ev"]); g, con = con_g(su); c = con[0]["sid"]
    [x.pop("time") for x in su if x["event"] in ("child_start", "child_exit")]
    st_ = [x for x in su if x["sid"] == c and x["event"] == "start"][0]; ex = [x for x in su if x["sid"] == c and x["event"] == "exit"][0]
    i, j = su.index(st_), su.index(ex); su[i], su[j] = su[j], su[i]; ex["time"] = st_["time"]; ghi(r["ev"], su)
@kb("RT-L04f_sid_con_pid_0")
def _(r, ma, st):
    su = doc(r["ev"]); g, con = con_g(su); c = con[0]["sid"]
    for x in su:
        if x["sid"] == c: x["sid"] = g + "/-P00000000"
    ghi(r["ev"], su)
@kb("RT-L05_phat_lai_local_cu_doi_ma_pid", "local")
def _(r, ma, st):
    m0, r0 = L0["local"]; su = doc(r0["ev"])
    for x in su: x["sid"] = thay_pid(ma + x["sid"][len(m0):], r0["pid"], r["pid"])
    ghi(r["ev"], su)

@kb("RT-H1_atexit_thua_cuoi", "local")
def _(r, ma, st):
    su = doc(r["ev"]); su.append(dict(su[-1])); ghi(r["ev"], su)
@kb("RT-H2_khoa_thua_version", "local")
def _(r, ma, st):
    su = doc(r["ev"]); su[0]["x"] = 1; ghi(r["ev"], su)
@kb("RT-L04c2_exit_goc_code_false", "local")
def _(r, ma, st):
    su = doc(r["ev"]); [x.__setitem__("code", False) for x in su if x["event"] == "exit"]; ghi(r["ev"], su)


if __name__ == "__main__":
    chon = sys.argv[1:] or list(ks)
    for ten in chon:
        kq, tk = run1.chay(ten, set(), ma_co_dinh=(ten == "C2_phat_lai_cung_ma_co_dinh"))
        print(f"{ten:46s} {kq:72s} {tk}")
    k.dong()
