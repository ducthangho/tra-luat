#!/usr/bin/env python3
"""Bộ chấm CHUNG cho packet phát lại, hai kiểu bộ test của kho:
  - "ca":    tệp test trong ops/ đăng ký hàm không đối số vào dict `CA` bằng decorator `@ca`;
  - "cases": `.claude/dev/packet_loop_test.py` — danh sách `CASES` gồm (tên, hàm(Ctx)).

    python cham_chung.py <packet> --hieu-chinh            # một lần: đo trên bản vá thật và code gốc, ghi hieu_chinh
    python cham_chung.py <packet> <tệp code ứng viên> [--json out]

Hiệu chỉnh (đọc kết quả ĐO, không khai tay):
  ca ẩn   = MỌI ca của bộ test tại commit MERGE (mới hay đã sửa) TRƯỢT trên code gốc và ĐẠT trên bản vá thật.
            Bản đầu chỉ lấy ca MỚI và ra 0 ca cho CI-PACKET-LOOP-HAU-MERGE, vì packet ấy sửa ca cũ chứ không thêm.
            Ca đạt sẵn trên code gốc không đo được gì về packet nên bị loại.
  hồi quy = ca của bộ test TẠI COMMIT GỐC đạt trên bản vá thật (ca đỏ sẵn trong cây tạm, vd thiếu .git, bị loại).
            `hoi_quy_loc` thu hẹp khi cả bộ quá chậm.
Ca chạy trong một TIẾN TRÌNH CON riêng cho mỗi bộ (cây tạm = `git archive` của commit, chỉ thay tệp code).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

GOC = Path(__file__).resolve().parents[3]
LAP = 3   # số lần chạy bản vá thật khi hiệu chỉnh
KQ = Path(__file__).resolve().parent / "ket_qua"
PACKET = {
    "wp1683": {"merge": "ed9b3d2d1", "code": "ops/gate_output_doi_chieu.py",
               "test": "ops/gate_output_doi_chieu_test.py", "kieu": "ca",
               # ĐÃ ĐO đỏ ngẫu nhiên trên BẢN VÁ THẬT (18-12-2026, 3 lần chấm: a125 ×2, a133 ×1, a209 ×1) — ca sinh đầu
               # vào ngẫu nhiên; LAP=3 có thể tình cờ xanh hết nên loại tường minh.
               "chap_chon": {"a125_ascii_dong_danh_gia", "a133_lop_dong_mien_qua_ho_so", "a209_mien"}},
    "wp1561": {"merge": "764b59dbb", "code": "ops/canh_tuoi_audit.py",
               "test": "ops/canh_tuoi_audit_test.py", "kieu": "ca",
               # Hai ca tiêm lỗi vào `_giu_bang_chung` — hàm phụ MỚI do bản vá gốc tự đặt tên, KHÔNG có trong đặc tả
               # (grep SPEC.md @2148ba98d: 0 lần; các tên khác ca tiêm dùng như _phan_luot, _gop có trong đặc tả). Bản
               # cài độc lập nào cũng ném AttributeError ⇒ đo cấu trúc mã, không đo hành vi. Đo 18-12-2026: 4/4 model trượt.
               "chap_chon": {"n2_nem_dung_lai", "n2_nem_dung_lai_ghi_loi"}},
    "hau-merge": {"merge": "25346df65", "code": "ops/ci_duong_nhanh.py",
                  "test": "ops/ci_duong_nhanh_test.py", "kieu": "ca"},
    "wp1500": {"merge": "168d562b8", "code": ".claude/dev/packet_loop.py",
               "test": ".claude/dev/packet_loop_test.py", "kieu": "cases", "hoi_quy_loc": "r1187_",
               # cả suite packet_loop_test >15 phút/lượt: ứng viên ca ẩn = ca mới + ca có các tiền tố này
               "an_loc": ("r1187_", "wp1500_")},
}

# Chạy trong tiến trình con: nạp module test, chạy các ca được chọn, in JSON {tên: None | lỗi}.
_CON = r'''
import importlib.util, json, sys, tempfile, time
from pathlib import Path
test, kieu, chon = Path(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
sys.dont_write_bytecode = True
sys.path.insert(0, str(test.parent))
spec = importlib.util.spec_from_file_location("bo_test", test)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
if kieu == "ca":
    ds = list(m.CA.items())
else:
    ds = list(m.CASES)
ten_co = [t for t, _ in ds]
if chon == "__liet_ke__":
    print("@@KQ@@" + json.dumps(ten_co)); sys.exit(0)
ket = {}
with tempfile.TemporaryDirectory(prefix="cham-ca-") as td:
    for t, f in ds:
        if t not in chon:
            continue
        try:
            if kieu == "ca":
                f()
            else:
                d = Path(td) / t; d.mkdir()
                f(m.Ctx(test.parent / "packet_loop.py", d))
            ket[t] = None
        except BaseException as e:
            ket[t] = f"{type(e).__name__}: {str(e)[:240]}"
print("@@KQ@@" + json.dumps(ket, ensure_ascii=False))
'''


def _cay(rev, tmp: Path, ten: str, code_thay: Path | None, cfg) -> Path:
    cay = tmp / ten
    cay.mkdir()
    tar = subprocess.run(["git", "-C", str(GOC), "archive", rev], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(cay)], input=tar, check=True)
    if code_thay is not None:
        (cay / cfg["code"]).write_bytes(code_thay.read_bytes())
    return cay


def _chay(cay: Path, cfg, chon, het_gio=3600):
    p = subprocess.run([sys.executable, "-W", "ignore", "-c", _CON, str(cay / cfg["test"]), cfg["kieu"],
                        json.dumps(chon)], cwd=cay, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=het_gio)
    dong = [x for x in p.stdout.splitlines() if x.startswith("@@KQ@@")]
    if not dong:
        raise RuntimeError(f"bo test khong chay duoc (rc={p.returncode}): {(p.stderr or p.stdout)[-600:]}")
    return json.loads(dong[-1][6:])


def _code_tai(rev, cfg, tmp: Path, ten) -> Path:
    f = tmp / ten
    f.write_bytes(subprocess.run(["git", "-C", str(GOC), "show", f"{rev}:{cfg['code']}"], check=True,
                                 capture_output=True).stdout)
    return f


def hieu_chinh(packet):
    cfg = PACKET[packet]
    m, b = cfg["merge"], cfg["merge"] + "^1"
    with tempfile.TemporaryDirectory(prefix="hc-") as td:
        tmp = Path(td)
        that, goc = _code_tai(m, cfg, tmp, "that.py"), _code_tai(b, cfg, tmp, "goc.py")
        cay_m_that = _cay(m, tmp, "m_that", that, cfg)
        cay_m_goc = _cay(m, tmp, "m_goc", goc, cfg)
        cay_b_that = _cay(b, tmp, "b_that", that, cfg)
        ten_m = _chay(cay_m_that, cfg, "__liet_ke__")
        ten_b = _chay(cay_b_that, cfg, "__liet_ke__")
        moi = [t for t in ten_m if t not in set(ten_b)]
        ung = [t for t in ten_m if "an_loc" not in cfg or t in set(moi) or t.startswith(cfg["an_loc"])]
        # Bản vá thật chạy LAP lần; chỉ giữ ca đạt CẢ LAP lần. Đo 18-12-2026: wp1683 có ca sinh đầu vào ngẫu nhiên
        # (a125, a133, a209) đỏ ngẫu nhiên ngay trên bản vá thật — lần hiệu chỉnh đầu tình cờ xanh nên đã giữ chúng.
        ds_that = [_chay(cay_m_that, cfg, ung) for _ in range(LAP)]
        k_that = {t: next((k[t] for k in ds_that if k.get(t) is not None), None) for t in ung}
        k_goc = _chay(cay_m_goc, cfg, ung)
        an = [t for t in ung if k_that.get(t) is None and k_goc.get(t) is not None]
        hq_chon = [t for t in ten_b if t.startswith(cfg.get("hoi_quy_loc", ""))]
        ds_hq = [_chay(cay_b_that, cfg, hq_chon) for _ in range(LAP)]
        k_hq = {t: next((k[t] for k in ds_hq if k.get(t) is not None), None) for t in hq_chon}
        hq = [t for t in hq_chon if k_hq.get(t) is None and t not in cfg.get("chap_chon", ())]
        an = [t for t in an if t not in cfg.get("chap_chon", ())]
    hc = {"packet": packet, "merge": m, "lap": LAP, "ca_tai_merge": len(ten_m), "ca_moi": len(moi), "an": an,
          "an_la_ca_moi": sum(t in set(moi) for t in an),
          "moi_dat_san_tren_goc": [t for t in moi if k_goc.get(t) is None],
          "moi_do_tren_ban_that": {t: k_that[t] for t in moi if k_that.get(t) is not None},
          "hoi_quy": hq, "hoi_quy_do_san": {t: k_hq[t] for t in hq_chon if k_hq.get(t) is not None}}
    KQ.mkdir(exist_ok=True)
    (KQ / f"hieu_chinh-{packet}.json").write_text(json.dumps(hc, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    print(f"[{packet}] ca tai merge {len(ten_m)}, moi {len(moi)} · an (do tren goc, dat tren that) {len(an)} "
          f"(trong do moi {hc['an_la_ca_moi']}) · ca moi dat san tren goc "
          f"{len(hc['moi_dat_san_tren_goc'])} · do tren ban that {len(hc['moi_do_tren_ban_that'])} · "
          f"hoi quy {len(hq)}/{len(hq_chon)} (do san {len(hc['hoi_quy_do_san'])})")
    return 0


def cham(packet, ung_vien: Path, ra: Path | None):
    cfg = PACKET[packet]
    hc = json.loads((KQ / f"hieu_chinh-{packet}.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="cham-") as td:
        tmp = Path(td)
        k_an = _chay(_cay(cfg["merge"], tmp, "m", ung_vien, cfg), cfg, hc["an"])
        k_hq = _chay(_cay(cfg["merge"] + "^1", tmp, "b", ung_vien, cfg), cfg, hc["hoi_quy"])
    an_truot = {t: k_an.get(t, "KHONG CHAY") for t in hc["an"] if k_an.get(t, "x") is not None}
    hq_do = {t: k_hq.get(t, "KHONG CHAY") for t in hc["hoi_quy"] if k_hq.get(t, "x") is not None}
    out = {"packet": packet, "an_dat": len(hc["an"]) - len(an_truot), "an_tong": len(hc["an"]), "an_truot": an_truot,
           "hoi_quy_tong": len(hc["hoi_quy"]), "hoi_quy_do": len(hq_do), "hoi_quy_do_ca": hq_do}
    print(f"[{packet}] test an: {out['an_dat']}/{out['an_tong']} · hoi quy: "
          f"{out['hoi_quy_tong'] - out['hoi_quy_do']}/{out['hoi_quy_tong']}")
    for t, loi in list(an_truot.items())[:10]:
        print(f"  TRUOT {t}: {str(loi)[:200]}")
    for t, loi in list(hq_do.items())[:10]:
        print(f"  DO {t}: {str(loi)[:200]}")
    if ra:
        ra.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("packet", choices=sorted(PACKET))
    p.add_argument("ung_vien", type=Path, nargs="?")
    p.add_argument("--hieu-chinh", action="store_true")
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    if a.hieu_chinh:
        return hieu_chinh(a.packet)
    return cham(a.packet, a.ung_vien, a.json)


if __name__ == "__main__":
    sys.exit(main())
