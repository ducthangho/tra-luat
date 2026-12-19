#!/usr/bin/env python3
"""Chấm bản cài của một agent cho packet đã land, bằng BỘ TEST ẨN của chính packet ấy.

    python ops/eval-mo-hinh/code/cham_code.py <packet> <packet_loop.py ứng viên> [--hoi-quy]

<packet> là khoá của PACKET bên dưới. Bộ test ẩn = `packet_loop_test.py` tại commit MERGE của packet (agent chỉ thấy
bản tại commit gốc). Chỉ chạy các CA MỚI của packet, gọi thẳng từng hàm ca trên tệp ứng viên — không chạy bảng đột
biến, vì đột biến neo vào CHUỖI MÃ của bản cài gốc chứ không vào hành vi.

wp1687: đặc tả chỉ quy định tên lệnh và mã thoát (rc=0 hợp lệ, rc=12 sai), KHÔNG quy định câu chữ thông báo, nên bộ
chấm bỏ phần so câu chữ (`_doi_ly_do` → `_doi`, dòng "kiem-verdict HỢP LỆ"); chấm đủ 32 ca theo mã thoát.

--hoi-quy: chạy thêm TOÀN BỘ ca của `packet_loop_test.py` tại commit gốc trên tệp ứng viên (bắt bản cài phá chỗ khác).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

GOC = Path(__file__).resolve().parents[3]
PACKET = {
    # hoi_quy: ca của suite TẠI COMMIT GỐC chạy lại trên bản ứng viên. Cả suite mất >15 phút/lượt nên chỉ lấy vùng gần
    # chỗ sửa: wp1619 sửa `_spec_merge` → 77 ca r1187_*; wp1687 thêm một lệnh → ca có "verdict" + 40 ca CLI đầu tệp.
    "wp1619": {"merge": "c83e904cb", "tien_to": ("r1619_",), "bo_chu": False,
               "hoi_quy": lambda ds: [x for x in ds if x[0].startswith("r1187_")],
               # đỏ trên CẢ bản vá thật lẫn code gốc vì cây tạm không có .git (đo 18-12-2026) — không tính cho ứng viên
               "do_san": {"r1187_actual_milestone", "r1187_actual_own_spec_at_H"}},
    "wp1687": {"merge": "1e35948e6", "tien_to": ("kv1687_",), "bo_chu": True,
               "hoi_quy": lambda ds: ds[:40] + [x for x in ds[40:] if "verdict" in x[0]],
               "do_san": {"doi_chieu_THIEU_SO_la_KHONG_DO_DUOC", "doi_chieu_TU_CHOI_ban_ghi_sai_luoc_do"}},
}


def nap_test(rev: str, ung_vien: Path, tmp: Path, ten: str):
    """Dựng cây của rev trong tmp, thay packet_loop.py bằng bản ứng viên, rồi nạp module test của rev."""
    cay = tmp / ten
    cay.mkdir()
    # Cây ĐẦY ĐỦ tại rev (test import module bên cạnh: launcher, …), chỉ thay packet_loop.py bằng bản ứng viên.
    tar = subprocess.run(["git", "-C", str(GOC), "archive", rev], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(cay)], input=tar, check=True)
    dev = cay / ".claude" / "dev"
    shutil.copyfile(ung_vien, dev / "packet_loop.py")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(f"plt_{ten}", dev / "packet_loop_test.py")
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(dev))
    spec.loader.exec_module(m)
    return m, dev / "packet_loop.py"


def chay_ca(m, script: Path, tmp: Path, cac_ca):
    ket = {}
    for ten, fn in cac_ca:
        d = tmp / f"ca-{ten}"
        d.mkdir()
        t0 = time.time()
        try:
            fn(m.Ctx(script, d))
            ket[ten] = None
        except BaseException as e:  # noqa: BLE001 — ghi lại mọi cách hỏng, kể cả SystemExit của bản cài
            ket[ten] = f"{type(e).__name__}: {str(e)[:300]}"
        ket[ten + "#giay"] = round(time.time() - t0, 1)
    return ket


def main():
    p = argparse.ArgumentParser()
    p.add_argument("packet", choices=sorted(PACKET))
    p.add_argument("ung_vien", type=Path)
    p.add_argument("--hoi-quy", action="store_true")
    p.add_argument("--json", type=Path, help="ghi kết quả ra tệp")
    a = p.parse_args()
    cfg = PACKET[a.packet]
    out = {"packet": a.packet, "ung_vien": str(a.ung_vien)}
    with tempfile.TemporaryDirectory(prefix="cham-code-") as td:
        tmp = Path(td)
        m, script = nap_test(cfg["merge"], a.ung_vien, tmp, "an")
        if cfg["bo_chu"]:
            m._doi_ly_do = lambda expect, rc, err, _phai, msg: m._doi(expect, rc, err, msg)
            # Thêm (không thay) dòng HỢP LỆ: thay hẳn `_txt` từng che stderr thật trong thông báo trượt.
            _txt_goc = m._txt
            m._txt = lambda o: _txt_goc(o) + "\nkiem-verdict HỢP LỆ"
        ca_moi = [(t, f) for t, f in m.CASES if t.startswith(cfg["tien_to"])]
        ket = chay_ca(m, script, tmp, ca_moi)
        dat = [t for t, _ in ca_moi if ket[t] is None]
        out.update(an_dat=len(dat), an_tong=len(ca_moi),
                   an_truot={t: ket[t] for t, _ in ca_moi if ket[t] is not None})
        print(f"[{a.packet}] test an: {len(dat)}/{len(ca_moi)}")
        for t, loi in out["an_truot"].items():
            print(f"  TRUOT {t}: {loi[:200]}")
        if a.hoi_quy:
            base = cfg["merge"] + "^1"
            mb, sb = nap_test(base, a.ung_vien, tmp, "nen")
            t0 = time.time()
            chon = cfg["hoi_quy"](list(mb.CASES))
            kb = chay_ca(mb, sb, tmp / "hq", chon) if (tmp / "hq").mkdir() is None else {}
            do = {t: kb[t] for t, _ in chon if kb[t] is not None and "BoQua" not in kb[t] and t not in cfg["do_san"]}
            chon = [x for x in chon if x[0] not in cfg["do_san"]]
            out.update(hoi_quy_tong=len(chon), hoi_quy_do=len(do), hoi_quy_do_ca=do,
                       hoi_quy_giay=round(time.time() - t0))
            print(f"[{a.packet}] hoi quy ({len(chon)} ca gan cho sua, suite tai commit goc): "
                  f"{len(chon) - len(do)}/{len(chon)} dat ({out['hoi_quy_giay']}s)")
            for t, loi in list(do.items())[:20]:
                print(f"  DO {t}: {loi}")
    if a.json:
        a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
