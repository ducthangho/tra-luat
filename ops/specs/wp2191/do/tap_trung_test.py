"""Tự kiểm tap_trung.py r3 bằng module giả cùng giao diện với packet_loop_test.py (wp2191 r2, phản chứng F05 lượt 1).

Dùng: python3 tap_trung_test.py <tap_trung.py>. Mỗi kịch bản dựng một thư mục tạm có `packet_loop.py` giả và `packet_loop_test.py`
giả, chạy bộ chạy ở chế độ ghi trên bản ĐÚNG để lấy tệp kỳ vọng, rồi đổi MỘT yếu tố và chạy `--ky-vong`. Dòng mỗi kịch bản:
`<tên> rc=<rc> ky_vong=<rc mong đợi> nhan=<nhãn lỗi đầu tiên> nhan_mong=<nhãn mong đợi> <DAT|SAI>` (đạt khi cả rc lẫn nhãn khớp); dòng cuối giờ UTC rồi `TAP_TRUNG_TEST: <đạt>/<tổng>`.
"""
import datetime
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RUNNER = Path(sys.argv[1]).resolve()

KHUON = r'''
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
CANONICAL = HERE / "packet_loop.py"
ROOT = HERE
CHE_DO = __CHE_DO__
class BoQua(Exception): pass
class _TinDungGia(str): pass
class ChotWp2191(AssertionError): pass
class ConChot(ChotWp2191): pass
def _phan_loai_giet(v):
    return "SONG" if v is None else "BO_QUA" if isinstance(v, BoQua) else "TIN_DUNG_GIA" if isinstance(v, _TinDungGia) else "GIET"
def _cap_thay_the(tim, thay): return [(tim, thay)]
def _phan_loai_dot_bien(ten, cap, goc, goc_test):
    t = cap[0][0]
    if t in goc: return goc, False, []
    if t in goc_test.split("\nMUTANTS = {")[0]: return goc_test, True, []
    return goc, False, [t]
def _doi_chung_khac_ho(dich): return ["dc_a"]
def _controls1187(ten, dich): return []
def _controls1174(ten, dich): return []
def _dot_bien(script): return "X = 2" in Path(script).read_text()
def ca_moi(script):
    if not _dot_bien(script): return
    k = CHE_DO.get("moi", "chot")
    if k == "chot": raise ChotWp2191("k2g2191_a", "giết")
    if k == "sai_ten": raise ChotWp2191("k2g2191_khac", "giết")
    if k == "runtime": raise RuntimeError("fixture hỏng")
    if k == "boqua": raise BoQua("bỏ qua")
    if k == "assert": raise AssertionError("k2g2191_a")
    if k == "chot1": raise ChotWp2191("k2g2191_a")
    if k == "con": raise ConChot("k2g2191_a", "giết")
def ca_cu(script):
    if CHE_DO.get("nen_cu") == "boqua": raise BoQua("nền")
    if CHE_DO.get("cu_bq"): raise BoQua("đột biến harness") from OSError("x")
    if _dot_bien(script) and CHE_DO.get("cu") == "boqua": raise BoQua("bỏ qua") from OSError("x")
    if _dot_bien(script) and CHE_DO.get("cu") != "song": raise AssertionError("cũ chết")
def ca_dc(script):
    if _dot_bien(script) and CHE_DO.get("dc") == "chet": raise AssertionError("đối chứng chết")
CASES = [("k2g2191_a", ca_moi), ("k2g2156_b", ca_cu), ("dc_a", ca_dc)]
#XOA_DC
MUTANTS = {"m_moi": ("X = 1", "X = 2", ["k2g2191_a"]), "m_cu": ("X = 1", "X = 2", ["k2g2156_b"])}
#MUT_HARNESS
def chay_suite(script, tmp, chi_chay=None):
    ket = {}
    for ten, fn in CASES:
        if chi_chay and ten not in chi_chay: continue
        try:
            fn(script); ket[ten] = None
        except Exception as ex:
            if ten.startswith("k2g2191_"):
                ket[ten] = (str if type(ex) is ChotWp2191 and ex.args[:1] == (ten,) else _TinDungGia)(f"{type(ex).__name__}: {ex}") if CHE_DO.get("m2") != "isinstance" else (str if isinstance(ex, ChotWp2191) and ex.args[:1] == (ten,) else _TinDungGia)(f"{type(ex).__name__}: {ex}")
            elif isinstance(ex, BoQua): ket[ten] = ex
            else: ket[ten] = str(f"{type(ex).__name__}: {ex}")
    return ket
'''


def dung(d, che_do=None, them=""):
    (d / "packet_loop.py").write_text("X = 1\n")
    (d / "packet_loop_test.py").write_text(KHUON.replace("__CHE_DO__", repr(che_do or {})).replace("#MUT_HARNESS", them))


def chay(d, *a):
    p = subprocess.run([sys.executable, str(RUNNER), *a], capture_output=True, text=True)
    nhan = next((x.split()[0] for x in p.stdout.splitlines() if x and x.split()[0].isupper() and not x.startswith("TAP_TRUNG")
                 and x.split()[0] != "HET_DO_SAN" and not x[:4].isdigit()), "-")
    return p.returncode, nhan, p.stdout + ("\nSTDERR " + p.stderr[-600:] if "TAP_TRUNG:" not in p.stdout else "")


TIEN_TO = ["--tin-dung", "k2g2191_", "--giu-mau", "k2g2156_"]
KB = []


def kb(rc_mong, nhan_mong):
    def d(f):
        KB.append((f.__name__, f, rc_mong, nhan_mong))
        return f
    return d


def dien_bang_a(kv):
    x = json.loads(kv.read_text()); x["bang_a"] = {t: "A1" for t in x["bang_a"]}; kv.write_text(json.dumps(x))


def ghi_dung(d, che_do=None):
    dung(d, che_do)
    kv = d / "kv.json"
    rc, _, out = chay(d, "--ghi-ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)
    assert rc == 0, out
    dien_bang_a(kv)
    return kv


@kb(0, "-")
def dung_chuan(d):
    kv = ghi_dung(d)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_runtime(d):  # ca đích chết vì lỗi fixture
    kv = ghi_dung(d); dung(d, {"moi": "runtime"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_boqua(d):
    kv = ghi_dung(d); dung(d, {"moi": "boqua"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_sai_ten(d):
    kv = ghi_dung(d); dung(d, {"moi": "sai_ten"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_assert_thuong(d):  # AssertionError mang đúng tên ca nhưng không phải ChotWp2191
    kv = ghi_dung(d); dung(d, {"moi": "assert"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_song(d):
    kv = ghi_dung(d); dung(d, {"moi": "song"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "DOI_CHUNG_CHET")
def doi_chung_chet(d):
    kv = ghi_dung(d); dung(d, {"dc": "chet"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "CU_SONG")
def cu_song(d):  # đột biến cũ không thuộc do_san mà sống lại
    kv = ghi_dung(d); dung(d, {"cu": "song"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(0, "-")
def cu_song_do_san(d):  # đối chứng: đột biến cũ đã sống sẵn ở nền và có trong do_san
    kv = ghi_dung(d, {"cu": "song"})
    assert json.loads(kv.read_text())["do_san"] == ["m_cu"]
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(0, "-")
def do_san_duoc_sua(d):  # đối chứng: đột biến do_san nay chết ⇒ HET_DO_SAN, không lỗi
    kv = ghi_dung(d, {"cu": "song"}); dung(d)
    rc, nhan, out = chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)
    assert "HET_DO_SAN m_cu" in out, out
    return rc, nhan, out


@kb(1, "NEN_DO")
def nen_boqua(d):
    kv = ghi_dung(d); dung(d, {"nen_cu": "boqua"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "MAT_NEO")
def mat_neo(d):
    kv = ghi_dung(d)
    t = (d / "packet_loop_test.py").read_text().replace('"m_moi": ("X = 1"', '"m_moi": ("X = 9"')
    (d / "packet_loop_test.py").write_text(t)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LECH_KY_VONG")
def lech_phan_thay(d):  # đổi phần thay, giữ tên đột biến
    kv = ghi_dung(d)
    t = (d / "packet_loop_test.py").read_text().replace('"m_moi": ("X = 1", "X = 2"', '"m_moi": ("X = 1", "X = 2 "')
    (d / "packet_loop_test.py").write_text(t)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LOI_KY_VONG")
def ky_vong_rong(d):
    ghi_dung(d); (d / "rong.json").write_text("{}")
    return chay(d, "--ky-vong", str(d / "rong.json"), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LECH_KY_VONG")
def ky_vong_thieu_ca(d):  # tệp kỳ vọng thiếu một ID: so tuyệt đối, không so tập con
    kv = ghi_dung(d); x = json.loads(kv.read_text()); x["ca"].remove("dc_a"); kv.write_text(json.dumps(x))
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LOI_TIEN_TO")
def tien_to_rong(d):
    kv = ghi_dung(d)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO, "khong_co_")


@kb(1, "THIEU_ID")
def harness_thieu_doi_chung(d):  # đột biến sửa tệp test: module đột biến xoá đối chứng khỏi CASES
    them = 'MUTANTS["m_h"] = ("#XOA_' + 'DC", "CASES = CASES[:2]", ["k2g2191_a"])\n'
    dung(d, None, them)
    kv = d / "kv.json"
    t = (d / "packet_loop_test.py").read_text()
    (d / "packet_loop_test.py").write_text(t.replace(them, ""))
    rc, _, out = chay(d, "--ghi-ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)
    assert rc == 0, out
    x = json.loads(kv.read_text())
    dung(d, None, them)
    rc0, _, out0 = chay(d, "--ghi-ky-vong", str(d / "kv2.json"), str(d / "packet_loop_test.py"), *TIEN_TO)
    x["dot_bien"]["m_h"] = json.loads((d / "kv2.json").read_text())["dot_bien"]["m_h"]; x["bang_a"]["m_h"] = "A1"
    kv.write_text(json.dumps(x))
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_chot_mot_doi_so(d):  # ChotWp2191(tên) một đối số: chuỗi không mang dạng tuple
    kv = ghi_dung(d); dung(d, {"moi": "chot1"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "KHONG_GIET")
def moi_lop_con_nhanh_isinstance(d):  # nhánh M2 đổi sang isinstance + ca ném lớp con: runner vẫn phải từ chối? (lớp con ghi str ⇒ GIET)
    kv = ghi_dung(d); dung(d, {"moi": "con", "m2": "isinstance"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "CU_SONG")
def harness_boqua_giu_mau(d):  # đột biến sửa tệp test: BoQua của module đột biến là lớp khác lớp của module gốc
    them = 'MUTANTS["m_h2"] = ("#XOA_' + 'DC", "CHE_DO[\'cu_bq\'] = 1", ["k2g2156_b"])\n'
    dung(d, None, them)
    kv = d / "kv.json"
    rc, _, out = chay(d, "--ghi-ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)
    dien_bang_a(kv)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "DO_SAN_LECH")
def do_san_boqua(d):  # đột biến do_san mà đích nay BoQua: không phải "hết đỏ sẵn"
    kv = ghi_dung(d, {"cu": "song"}); dung(d, {"cu": "boqua"})
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LOI_NHOM")
def dich_tron_nhom(d):
    them = 'MUTANTS["m_tron"] = ("X = 1", "X = 2", ["k2g2191_a", "k2g2156_b"])\n'
    dung(d, None, them); kv = d / "kv.json"
    return chay(d, "--ghi-ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "LECH_KY_VONG")
def bang_a_chua_dien(d):
    dung(d); kv = d / "kv.json"
    chay(d, "--ghi-ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO)


@kb(1, "THIEU_TIEU_CHI")
def thieu_tieu_chi(d):
    kv = ghi_dung(d)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO, "--tieu-chi", "A1", "A2")


@kb(0, "-")
def du_tieu_chi(d):  # đối chứng của thieu_tieu_chi
    kv = ghi_dung(d)
    return chay(d, "--ky-vong", str(kv), str(d / "packet_loop_test.py"), *TIEN_TO, "--tieu-chi", "A1")


dat = 0
with tempfile.TemporaryDirectory(prefix="tt_test_") as goc:
    for ten, f, rc_mong, nhan_mong in KB:
        d = Path(goc) / ten
        d.mkdir()
        rc, nhan, out = f(d)
        dong = out.rstrip().splitlines()
        ok = rc == rc_mong and nhan == nhan_mong and bool(dong) and dong[-1].startswith("TAP_TRUNG:")
        if not ok: print(out[-800:])
        dat += ok
        print(f"{ten} rc={rc} ky_vong={rc_mong} nhan={nhan} nhan_mong={nhan_mong} {'DAT' if ok else 'SAI'}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"TAP_TRUNG_TEST: {dat}/{len(KB)}")
sys.exit(0 if dat == len(KB) else 1)
