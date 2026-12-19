#!/usr/bin/env python3
"""Chấm lại các lượt đã chạy (bài làm còn trong thư mục lượt) sau khi hiệu chỉnh đổi. Ghi thêm một dòng vào
ket_qua/code.jsonl mang `cham_lai: true`; bao_cao_code.py lấy dòng SAU CÙNG của mỗi thư mục lượt.

    python cham_lai.py wp1683 [wp1500 ...]
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
KQ = THU_MUC / "ket_qua" / "code.jsonl"
sys.path.insert(0, str(THU_MUC))
from phat_lai import PACKET  # noqa: E402


def main(cac_packet):
    dong = [json.loads(x) for x in KQ.read_text(encoding="utf-8").splitlines() if x.strip()]
    moi_nhat = {d["thu_muc"]: d for d in dong}
    them = []
    for d in moi_nhat.values():
        if d["packet"] not in cac_packet or not d.get("model_da_chay"):
            continue
        cfg = PACKET[d["packet"]]
        uv = Path(d["thu_muc"]) / "kho" / cfg["code_test"][0]
        with tempfile.NamedTemporaryFile(suffix=".json") as f:
            p = subprocess.run([sys.executable, "-W", "ignore", str(THU_MUC / f"{cfg['cham']}.py"), d["packet"],
                                str(uv), "--json", f.name], capture_output=True, text=True, timeout=3600)
            c = json.loads(Path(f.name).read_text(encoding="utf-8")) if p.returncode == 0 else {}
        if not c:
            print(f"LOI cham lai {d['thu_muc']}: {(p.stderr or p.stdout)[-300:]}", file=sys.stderr)
            continue
        moi = {**d, **{k: c.get(k) for k in ("an_dat", "an_tong", "hoi_quy_tong", "hoi_quy_do", "hoi_quy_do_ca")},
               "an_truot": c.get("an_truot"), "cham_lai": True}
        them.append(moi)
        print(f"{d['packet']} {d['model_yeu_cau']}: an {moi['an_dat']}/{moi['an_tong']} hoi quy "
              f"{moi['hoi_quy_tong'] - moi['hoi_quy_do']}/{moi['hoi_quy_tong']}")
    with open(KQ, "a", encoding="utf-8") as f:
        for m in them:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
