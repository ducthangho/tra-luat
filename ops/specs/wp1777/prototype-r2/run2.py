import sys, os, tempfile, json
sys.path.insert(0, os.path.dirname(__file__))
from proto import *
def kich_ban(ten, loose_P, bo_tri_P, them_bare=None, them_local=None):
    d = tempfile.mkdtemp(prefix="p1777i-"); fx = dung(d, loose_P=loose_P); tm = os.path.join(d, "tr"); os.makedirs(tm)
    if them_bare and "D" in str(them_bare):
        them_bare = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "url." + Path(fx["D"]).as_uri() + ".insteadOf", "GIT_CONFIG_VALUE_0": Path(fx["P"]).as_uri()}
    if them_local == "Rp": them_local = {"GIT_DIR": fx["Rp"]}
    ino = Ino({"R": fx["R"], "Rp": fx["Rp"], "P": fx["P"], "D": fx["D"]})
    ino.rut()
    tong = []
    for loai in ("local", "canh", "bare"):
        if loai == "bare" and bo_tri_P:   # mo phong _fx1776_P cua L: doc byte refs/HEAD cua P NGOAI cua so Popen
            for p in Path(fx["P"]).rglob("*"):
                if p.is_file() and (p.name in ("HEAD", "packed-refs") or "refs" in p.parts): p.read_bytes()
        r = lenh(fx, loai, ma_moi("I", loai), tm, "I." + loai, ino=ino, them=(them_bare if loai == "bare" else them_local if loai == "local" else None))
        tong += r["ino_truoc"] + r["ino"]
        r_cua_so = len(ref_tep(r["ino"], "R")); p_cua_so = len(ref_tep(r["ino"], "P")); p_ngoai = len(ref_tep(r["ino_truoc"], "P"))
        print(f"  {ten:28s} {loai:5s} rc={r['rc']} cua_so: R_ref={r_cua_so} P_ref={p_cua_so} | P_ref_ngoai_cua_so={p_ngoai}")
    tong += ino.rut()
    print(f"  {ten:28s} CA_LUOT: Rp={len([x for x in tong if x[0]=='Rp'])} D={len([x for x in tong if x[0]=='D'])}")
for a in (("A_sach_P_packed", False, True), ("B_sach_P_loose", True, True), ("C_bo_tri_P_va_insteadOf_D", False, True, "D"),
          ("D_bo_cach_ly_local_GIT_DIR_Rp", False, True, None, "Rp")):
    kich_ban(*a)
