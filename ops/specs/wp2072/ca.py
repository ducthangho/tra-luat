"""Tiêu chí A2 của wp2072: chạy mọi ca đọc tài liệu thật (`adr_song_*`, `doctrine_*`, `r1187_docs_positive`, `r1187_doc_anchors`) của packet_loop_test trên cây đang đứng.

Dùng, từ gốc cây T: python3 -B ops/specs/wp2072/ca.py   (hoặc đường dẫn tuyệt đối tới tệp này)
Mã 0 khi mọi ca đạt và đủ mặt; 1 khi có ca đỏ hay thiếu tên. Dòng cuối: `CA: N/N`.
"""
import sys
import tempfile
import traceback
from pathlib import Path

TIEN_TO = ("adr_song_", "doctrine_scan_", "doctrine_inv_")   # ba nhóm đọc protocol và ADR thật
CA_BO_SUNG = ("r1187_docs_positive", "r1187_doc_anchors")     # hai ca r1187 đọc docs/adr và PROTOCOL thật

sys.dont_write_bytecode = True
goc = Path.cwd() / ".claude" / "dev"
sys.path.insert(0, str(goc))
import packet_loop_test as m  # noqa: E402

chon = [(ten, f) for ten, f in m.CASES if ten.startswith(TIEN_TO) or ten in CA_BO_SUNG]
da_chon = {ten for ten, _ in chon}
dat = 0
for ten, f in chon:
    try:
        with tempfile.TemporaryDirectory(prefix="wp2072_") as d:
            f(m.Ctx(goc / "packet_loop.py", Path(d)))
        dat += 1
    except BaseException:  # noqa: BLE001 - ca đỏ theo mọi kiểu đều phải đếm
        print(f"[DO] {ten}\n{traceback.format_exc()[-600:]}")
nhom = [t for t in TIEN_TO if not any(x[0].startswith(t) for x in chon)]
thieu = [t for t in CA_BO_SUNG if t not in da_chon]
print(f"nhóm rỗng: {nhom}")
print(f"ca bổ sung thiếu: {thieu}")
print(f"CA: {dat}/{len(chon)}")
raise SystemExit(0 if chon and not nhom and not thieu and dat == len(chon) else 1)
