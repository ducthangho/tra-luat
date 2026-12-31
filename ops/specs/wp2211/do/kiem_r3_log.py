"""wp2211 r2 (F45 lượt 1): đọc log các job mảnh của gate-packet-loop cho R3.
Dùng: python3 kiem_r3_log.py --ke ky_vong_ke.txt --so-manh 16 <log mảnh>...   hoặc: python3 kiem_r3_log.py --tu-kiem
Mỗi log (thô của GitHub Actions, có thể mang tiền tố giờ ISO mỗi dòng) phải có ĐÚNG MỘT dòng `nền: a/b đạt · BỎ QUA: k` với a == b;
số dòng `  BỎ QUA  <id>: ...` (không tính dòng `BỎ QUA  đột biến`) phải bằng k; không id bị bỏ qua nào thuộc tập ca K2 (`KE_CA` của
ky_vong_ke.txt). Số log phải bằng --so-manh. Ca ngoài K2 được bỏ qua hợp lệ. rc 0 khi mọi log đạt; rc 1 khi có log trượt; rc 2 khi
đầu vào hỏng (thiếu tệp, sai số log, tập K2 rỗng)."""
import re, sys, tempfile
from pathlib import Path
TS = re.compile(r"^\ufeff?\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z ")
NEN = re.compile(r"^nền: (\d+)/(\d+) đạt · BỎ QUA: (\d+)$")
BQ = re.compile(r"^  BỎ QUA  (?!đột biến )(\S+): ")

def k2_tu_ke(p):
    return {d.split()[1] for d in Path(p).read_text(encoding="utf-8").splitlines() if d.startswith("KE_CA ")}

def kiem_mot(van_ban, k2):
    dong = [TS.sub("", d) for d in van_ban.splitlines()]
    nen = [m for m in map(NEN.match, dong) if m]
    if len(nen) != 1: return f"{len(nen)} dòng nền (cần đúng 1)"
    a, b, k = map(int, nen[0].groups())
    if a != b: return f"nền {a}/{b}"
    bq = [m.group(1) for m in map(BQ.match, dong) if m]
    if len(bq) != k: return f"BỎ QUA khai {k}, đếm được {len(bq)} dòng"
    bi = sorted(set(bq) & k2)
    return f"ca K2 bị bỏ qua: {bi}" if bi else None

def main_kiem(ke, so_manh, logs):
    k2 = k2_tu_ke(ke)
    if not k2: print("KIEM_R3: rc=2 tập K2 rỗng"); return 2
    if len(logs) != so_manh: print(f"KIEM_R3: rc=2 có {len(logs)} log, cần {so_manh}"); return 2
    truot = 0
    for p in logs:
        if not Path(p).is_file(): print(f"KIEM_R3: rc=2 thiếu {p}"); return 2
        loi = kiem_mot(Path(p).read_text(encoding="utf-8", errors="replace"), k2)
        truot += bool(loi); print(f"{Path(p).name}: {loi or 'đạt'}")
    rc = 1 if truot else 0
    print(f"KIEM_R3: rc={rc} log={len(logs)} truot={truot} k2={len(k2)}"); return rc

def tu_kiem():
    k2 = {"k2g2210_bien_thua_ke", "k2g2156_a3_kho_nong"}
    t = "2026-12-31T08:00:00.1234567Z "
    ca = [("dat", "nền: 141/141 đạt · BỎ QUA: 0\nTỔNG: ĐẠT\n", None),
          ("dat_tien_to_gio", t + "nền: 141/141 đạt · BỎ QUA: 0\n", None),
          ("bo_qua_ngoai_k2", "  BỎ QUA  ac18_x: OSError\nnền: 140/140 đạt · BỎ QUA: 1\n", None),
          ("bo_qua_dot_bien_khong_tinh", "nền: 141/141 đạt · BỎ QUA: 0\n  BỎ QUA  đột biến m: ca ['a'] không được tính là đã giết\n", None),
          ("bo_qua_k2", "  BỎ QUA  k2g2210_bien_thua_ke: OSError\nnền: 140/140 đạt · BỎ QUA: 1\n", "loi"),
          ("bo_qua_k2_tien_to_gio", t + "  BỎ QUA  k2g2156_a3_kho_nong: x\n" + t + "nền: 140/140 đạt · BỎ QUA: 1\n", "loi"),
          ("thieu_dong_nen", "TỔNG: ĐẠT\n", "loi"),
          ("hai_dong_nen", "nền: 1/1 đạt · BỎ QUA: 0\nnền: 1/1 đạt · BỎ QUA: 0\n", "loi"),
          ("nen_do", "nền: 140/141 đạt · BỎ QUA: 0\n", "loi"),
          ("dem_lech", "nền: 140/140 đạt · BỎ QUA: 1\n", "loi")]
    sai = 0
    for ten, vb, mong in ca:
        loi = kiem_mot(vb, k2); ok = (loi is None) == (mong is None); sai += not ok
        print(f"TU_KIEM {ten}: {loi or 'đạt'} {'ok' if ok else 'SAI'}")
    with tempfile.TemporaryDirectory() as d:
        ke = Path(d, "ke.txt"); ke.write_text("KE_CA k2g2210_bien_thua_ke\nKE_DOT_BIEN x -> y\n", encoding="utf-8")
        l1 = Path(d, "m0.log"); l1.write_text("nền: 1/1 đạt · BỎ QUA: 0\n", encoding="utf-8")
        for ten, args, mong in [("dau_vao_dung", (ke, 1, [l1]), 0), ("sai_so_log", (ke, 16, [l1]), 2),
                                ("thieu_tep", (ke, 1, [Path(d, "khong.log")]), 2)]:
            rc = main_kiem(*args); ok = rc == mong; sai += not ok
            print(f"TU_KIEM {ten}: rc={rc} mong={mong} {'ok' if ok else 'SAI'}")
    print(f"TU_KIEM: {13 - sai}/13"); return 1 if sai else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--tu-kiem"]: sys.exit(tu_kiem())
    if len(a) < 4 or a[0] != "--ke" or a[2] != "--so-manh": print(__doc__); sys.exit(2)
    sys.exit(main_kiem(a[1], int(a[3]), a[4:]))
