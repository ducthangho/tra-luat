#!/usr/bin/env python3
"""wp1851: chay ca hanh vi cho ma registry GAS (props_, cfg_, rootId_, qEsc_, regSS_ cua 2.21.2q) qua ops/gas_harness.js.

Chay: python ops/gas_registry_test.py
Khi dat in dung bon dong (CI ghim nguyen van bang mau MOI trong .claude/dev/ci_dang_ky_test.py):
  CA: <n>/<n> dat
  DOI CHUNG: <d>/<d> dung cho
  KHUON: <k>/<k> bi tu choi
  TONG: DAT
CA: moi ca trong ops/gas_harness_cases.json dat tren tep .gs that.
DOI CHUNG: moi ca (mot ca that bi sua sai mot cho, hay mot ham gia trong GS_GIA) phai ra DO voi ly do chi dung phep so lien quan;
  rieng D10 (chi dao thu tu khoa cua ky vong) phai van DAT. Do la kiem cac phep so cua bo khung, khong phai dot bien ma kho.
KHUON: moi tep ca sai khuon hay tep .gs khong nap duoc phai bi tu choi (rc 2, dong HA TANG), khong in ket qua nao.
Ket cuc: rc 0 khi TONG: DAT; rc 1 khi co lech; rc 2 khi khong danh gia duoc (thieu node, tep .gs khac ban ghim, phan hoi sai).
"""
import copy
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")

ROOT = pathlib.Path(__file__).resolve().parents[1]
GS = ROOT / "references" / "Code.2.21.2q.gs"
GS_SHA256 = "8fabb594c534247da6bc25fce191d2391da68f4e1ced3eaad3938055f5a8f957"
HARNESS = ROOT / "ops" / "gas_harness.js"
CASES = ROOT / "ops" / "gas_harness_cases.json"
GIAY_NODE = 300


class HaTang(Exception):
    pass


def goi(node, ds, gs_van=None):
    """Chay bo khung tren danh sach ca `ds`, voi tep .gs that hay noi dung `gs_van`; tra (rc, stdout, stderr)."""
    with tempfile.TemporaryDirectory() as d:
        ca, gs = pathlib.Path(d) / "ca.json", GS
        ca.write_text(json.dumps(ds, ensure_ascii=False), encoding="utf-8", newline="\n")
        if gs_van is not None:
            gs = pathlib.Path(d) / "gia.gs"
            gs.write_text(gs_van, encoding="utf-8", newline="\n")
        r = subprocess.run([node, str(HARNESS), str(gs), str(ca)], stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=GIAY_NODE)
    return r.returncode, r.stdout, r.stderr


def ket_qua(node, ds, ten, gs_van=None):
    """Nhu `goi`, tra list ket qua da kiem khuon phan hoi."""
    rc, out, err = goi(node, ds, gs_van)
    if rc != 0:
        raise HaTang(f"{ten}: bo khung rc={rc}: {err.strip()[-400:]}")
    dong = out.splitlines()
    if len(dong) != 1:
        raise HaTang(f"{ten}: bo khung phai in dung mot dong, in {len(dong)}")
    d = json.loads(dong[0])
    if not isinstance(d, dict) or set(d) != {"ket_qua"} or not isinstance(d["ket_qua"], list):
        raise HaTang(f"{ten}: phan hoi sai khuon")
    kq = d["ket_qua"]
    if [x.get("id") if isinstance(x, dict) else None for x in kq] != [c["id"] for c in ds]:
        raise HaTang(f"{ten}: id ket qua khong dung thu tu ca gui di")
    for x in kq:
        if set(x) != {"id", "ket", "ly_do"} or x["ket"] not in ("DAT", "DO") or not isinstance(x["ly_do"], str) \
                or (x["ket"] == "DAT") != (x["ly_do"] == ""):
            raise HaTang(f"{ten}: ket qua {x.get('id')} sai khuon")
    return kq


def _sua(bo=None, **moi):
    return lambda c: (c["mong"].pop(bo) if bo else None, c["mong"].update(moi))


def _dao_khoa(c):
    for k in ("props_sau", "v211_props_sau"):
        c["mong"][k] = dict(reversed(c["mong"][k].items()))


# (ten, id ca goc, ham sua ca, dau ly do phai co; "" = phai DAT). Moi muc chi cham mot phep so.
DOI_CHUNG = [
    ("D1 tra: so 0 khac chuoi '0'", "C05", _sua(tra="0"), "tra "),
    ("D2 nem: thong diep", "S02", lambda c: c["mong"]["nem"].update(thong_diep="khac"), "thong diep "),
    ("D3 nem: danh tinh loi goc", "S02", lambda c: c["mong"]["nem"].update(goc=True), "khong phai loi goc cua do gia"),
    ("D4 seq: thieu ensureRegTabs_", "S06", lambda c: c["mong"]["seq"].pop(), "seq "),
    ("D5 props_sau: thieu AUTO", "S07", lambda c: c["mong"]["props_sau"].pop("TL_REGSHEET_ID_AUTO"), "props_sau "),
    ("D6 v211_props_sau: cache khong bi xoa", "S06", _sua(v211_props_sau={}), "v211_props_sau "),
    ("D7 la_v211_props: chuoi khong phai V211_.props", "C01", _sua(la_v211_props=True), "gia tri tra khong phai V211_.props"),
    ("D8 tra thay vi nem", "R01", _sua("tra",nem={"thong_diep": "ROOT_P"}), "tra thay vi nem"),
    ("D9 nem thay vi tra", "P05", _sua("nem",tra={}), "nem \"het quota\" thay vi tra"),
    ("D10 thu tu khoa khong tinh", "S04", _dao_khoa, ""),
    ("D11 khoa __proto__ trong kho khong bi roi", "R02", lambda c: c["fx"].update(props={"__proto__": "x"}), "props_sau "),
]

# Ma that khong tra duoc cac loai gia tri nay nen dung ham gia: (ten, khoa cua cfg_, phan ky vong, dau ly do).
GS_GIA = """var V211_ = { props: null }, _REQ_REGISTRY_ID_ = '', VONG = {};
VONG.a = VONG;
var GIA = { loi: () => new Error('x'), ngay: () => new Date(0), map: () => new Map(), set: () => new Set(), re: () => /x/,
  thua: () => [, 1], vong: () => VONG, nem_null: () => { throw null; }, mat: () => { V211_ = null; return 1; } };
function cfg_(k) { return GIA[k](); }
"""
DOI_CHUNG_GIA = [
    ("D12 Error khac {}", "loi", {"tra": {}}, 'tra {"$k":"Error"'),
    ("D13 Date khac {}", "ngay", {"tra": {}}, 'tra {"$k":"Date"'),
    ("D14 Map khac {}", "map", {"tra": {}}, 'tra {"$k":"Map"'),
    ("D15 Set khac {}", "set", {"tra": {}}, 'tra {"$k":"Set"'),
    ("D16 RegExp khac {}", "re", {"tra": {}}, 'tra {"$k":"RegExp"'),
    ("D17 lo cua mang thua khac null", "thua", {"tra": [None, 1]}, 'tra [{"$k":"lo"},1]'),
    ("D18 vong tham chieu", "vong", {"tra": {}}, 'tra {"a":{"$k":"vong"}}'),
    ("D19 throw null khong phai loi goc", "nem_null", {"nem": {"thong_diep": "null", "goc": True}},
     "nem gia tri khong phai Error: null; khong phai loi goc cua do gia"),
    ("D20 khong doc duoc V211_.props sau loi goi", "mat", {"tra": 1}, "v211_props_sau khong doc duoc: "),
]

# (ten, ham sua danh sach ca, noi dung .gs thay the hay None): bo khung phai tu choi ca luot.
KHUON = [
    ("K1 khoa la trong fx", lambda ds: ds[0]["fx"].update(la=1), None),
    ("K2 id ca trung", lambda ds: ds.append(ds[0]), None),
    ("K3 duong nem khong co", lambda ds: ds[0]["fx"].update(nem={"Drive.Files.copy#1": "x"}), None),
    ("K4 mong.tra la -0", lambda ds: ds[0].update(mong={**ds[0]["mong"], "tra": -0.0}), None),
    ("K5 mong.v211_props_sau khong vo huong", lambda ds: ds[0]["mong"].update(v211_props_sau={"A": []}), None),
    ("K6 mong.tra co $k la", lambda ds: ds[0]["mong"].update(tra={"$k": "Error"}), None),
    ("K7 .gs nem luc nap", lambda ds: None, GS_GIA + "throw new Error('hong luc nap');\n"),
    ("K8 .gs sai cu phap", lambda ds: None, GS_GIA + "function (\n"),
    ("K9 .gs thieu V211_", lambda ds: None, "var _REQ_REGISTRY_ID_ = '';\n"),
]


def chay():
    if not GS.is_file() or hashlib.sha256(GS.read_bytes()).hexdigest() != GS_SHA256:
        raise HaTang(f"{GS.relative_to(ROOT).as_posix()} khong co hoac khac ban ghim")
    node = shutil.which("node")
    if not node:
        raise HaTang("khong tim thay node tren PATH")
    ds = json.loads(CASES.read_text(encoding="utf-8"))
    kq = ket_qua(node, ds, "ca")
    for x in kq:
        if x["ket"] != "DAT":
            print(f"DO {x['id']}: {x['ly_do']}", file=sys.stderr)
    dem = [("CA", sum(x["ket"] == "DAT" for x in kq), len(kq), "dat")]

    goc, that, gia = {c["id"]: c for c in ds}, [], []
    for i, (_, id_goc, sua, _) in enumerate(DOI_CHUNG, 1):
        that.append({**copy.deepcopy(goc[id_goc]), "id": f"Z{i:02d}"})
        sua(that[-1])
    for i, (ten, k, mong, _) in enumerate(DOI_CHUNG_GIA, 1):
        gia.append({"id": f"Y{i:02d}", "mo_ta": ten, "ham": "cfg_", "doi_so": [k], "fx": {},
                    "mong": {**mong, "seq": [], "props_sau": {}, "v211_props_sau": None}})
    dung = 0
    for (ten, _, _, dau), x in zip(DOI_CHUNG + DOI_CHUNG_GIA,
                                   ket_qua(node, that, "doi chung") + ket_qua(node, gia, "doi chung gia", GS_GIA)):
        ok = x["ket"] == ("DO" if dau else "DAT") and x["ly_do"].startswith(dau) and "; " not in x["ly_do"][len(dau):]
        dung += ok
        if not ok:
            print(f"DOI CHUNG SAI {ten}: {x['ket']} {x['ly_do'][:300]}", file=sys.stderr)
    dem.append(("DOI CHUNG", dung, len(that) + len(gia), "dung cho"))

    tu_choi = 0
    for ten, hong, gs_van in KHUON:
        h = copy.deepcopy(ds)
        hong(h)
        rc, out, err = goi(node, h, gs_van)
        ok = rc == 2 and out == "" and err.startswith("HA TANG: ")
        tu_choi += ok
        if not ok:
            print(f"KHUON LOT {ten}: rc={rc} {err.strip()[:200]}", file=sys.stderr)
    dem.append(("KHUON", tu_choi, len(KHUON), "bi tu choi"))
    return dem


def main():
    try:
        dem = chay()
    except (HaTang, KeyError, OSError, ValueError, subprocess.SubprocessError) as e:
        print(f"HA TANG: {type(e).__name__}: {e}")
        return 2
    dat = all(a == b for _, a, b, _ in dem)
    print("\n".join(f"{ten}: {a}/{b} {duoi}" for ten, a, b, duoi in dem) + "\nTONG: " + ("DAT" if dat else "DO"))
    return 0 if dat else 1


if __name__ == "__main__":
    sys.exit(main())
