"""wp2211 r3 (F45 lượt 1, 2; F39 lượt 2): đọc log thô các job mảnh của gate-packet-loop cho R3 (iv).
Dùng: python3 kiem_r3_log.py --ke ky_vong_ke.txt --so-manh N <log>...      hoặc: python3 kiem_r3_log.py --tu-kiem
Không suy gì từ tên hay thứ tự tệp. Mỗi log, sau khi bỏ tiền tố giờ ISO của Actions ở đầu dòng, phải có:
  ĐÚNG MỘT dòng `MẢNH: ca i/N · đột biến - · x/y ca · 0 lượt đột biến · carrier=… · …s · rc=0` (dòng bộ chạy mảnh tự in), với N bằng
  --so-manh, x = y, không lượt đột biến, rc 0;
  ĐÚNG MỘT dòng `nền: a/b đạt · BỎ QUA: k` với a = b và b + k = y (dòng nền thuộc đúng lượt mảnh ấy);
  đúng k dòng `  BỎ QUA  <id>: …` (dòng `BỎ QUA  đột biến …` không tính), không id nào thuộc tập ca K2 (`KE_CA` của tệp kê).
Trên cả bộ: số log bằng N và tập chỉ số i đúng bằng {0, …, N-1}, mỗi chỉ số một lần (log lặp, log của mảnh khác, log thiếu dòng mảnh
đều trượt). rc 0: mọi log đạt và bộ chỉ số đủ; rc 1: log đọc được nhưng trượt; rc 2: đầu vào hỏng (đối số sai, N không phải số
nguyên dương, tệp kê hay log không đọc được, dòng `KE_CA` không đúng một ID, tập K2 rỗng, sai số log)."""
import re, sys, tempfile
from pathlib import Path
TS = re.compile(r"^\ufeff?\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z ")
MANH = re.compile(r"^MẢNH: ca (\d+)/(\d+) · đột biến (\S+) · (\d+)/(\d+) ca · (\d+) lượt đột biến · carrier=(?:có|không) · \d+s · rc=(-?\d+)$")
NEN = re.compile(r"^nền: (\d+)/(\d+) đạt · BỎ QUA: (\d+)$")
BQ = re.compile(r"^  BỎ QUA  (?!đột biến )(\S+): ")

class DauVaoHong(Exception):
    pass

def doc(p):
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        raise DauVaoHong(f"không đọc được {p}: {type(e).__name__}") from e

def k2_tu_ke(p):
    k2 = set()
    for d in doc(p).splitlines():
        if d.startswith("KE_CA"):
            t = d.split()
            if len(t) != 2 or t[0] != "KE_CA": raise DauVaoHong(f"dòng KE_CA hỏng: {d!r}")
            k2.add(t[1])
    if not k2: raise DauVaoHong("tập K2 rỗng")
    return k2

def kiem_mot(van_ban, k2, n):
    """Trả (chỉ số mảnh hay None, lỗi hay None)."""
    dong = [TS.sub("", d) for d in van_ban.splitlines()]
    mm = [m for m in map(MANH.match, dong) if m]
    if len(mm) != 1: return None, f"{len(mm)} dòng MẢNH (cần đúng 1)"
    i, nn, db, x, y, luot, rc = mm[0].groups()
    i, nn, x, y, luot, rc = map(int, (i, nn, x, y, luot, rc))
    if nn != n: return i, f"mảnh {i}/{nn}, cần mẫu số {n}"
    if db != "-" or luot != 0: return i, f"mảnh có đột biến ({db}, {luot} lượt)"
    if rc != 0 or x != y: return i, f"mảnh rc={rc}, {x}/{y} ca"
    nen = [m for m in map(NEN.match, dong) if m]
    if len(nen) != 1: return i, f"{len(nen)} dòng nền (cần đúng 1)"
    a, b, k = map(int, nen[0].groups())
    if a != b: return i, f"nền {a}/{b}"
    if b + k != y: return i, f"nền {b} + bỏ qua {k} khác {y} ca của mảnh"
    bq = [m.group(1) for m in map(BQ.match, dong) if m]
    if len(bq) != k: return i, f"BỎ QUA khai {k}, đếm được {len(bq)} dòng"
    bi = sorted(set(bq) & k2)
    return i, (f"ca K2 bị bỏ qua: {bi}" if bi else None)

def kiem_bo(k2, n, van_ban_logs):
    """Trả (rc, dòng in). Không đọc tệp."""
    if len(van_ban_logs) != n: return 2, [f"có {len(van_ban_logs)} log, cần {n}"]
    ra, chi_so, truot = [], [], 0
    for ten, vb in van_ban_logs:
        i, loi = kiem_mot(vb, k2, n)
        if i is not None: chi_so.append(i)
        truot += bool(loi); ra.append(f"{ten}: mảnh {i if i is not None else '?'}: {loi or 'đạt'}")
    thieu = sorted(set(range(n)) - set(chi_so)); lap = sorted({c for c in chi_so if chi_so.count(c) > 1})
    if thieu or lap:
        truot += 1; ra.append(f"bộ chỉ số mảnh: thiếu {thieu}, lặp {lap}")
    return (1 if truot else 0), ra

def main_kiem(ke, so_manh, logs):
    try:
        n = int(so_manh)
        if n < 1: raise ValueError
    except ValueError:
        print(f"KIEM_R3: rc=2 --so-manh {so_manh!r} không phải số nguyên dương"); return 2
    try:
        k2 = k2_tu_ke(ke)
        vb = [(Path(p).name, doc(p)) for p in logs]
    except DauVaoHong as e:
        print(f"KIEM_R3: rc=2 {e}"); return 2
    rc, ra = kiem_bo(k2, n, vb)
    print("\n".join(ra))
    print(f"KIEM_R3: rc={rc} log={len(logs)} k2={len(k2)}"); return rc

def _log(i, n=16, y=10, k=0, bo=(), rc=0, x=None, gio=""):
    vb = "".join(f"{gio}  BỎ QUA  {t}: OSError\n" for t in bo)
    vb += f"{gio}nền: {y - k}/{y - k} đạt · BỎ QUA: {k}\n{gio}TỔNG: ĐẠT\n"
    return vb + f"{gio}MẢNH: ca {i}/{n} · đột biến - · {y if x is None else x}/{y} ca · 0 lượt đột biến · carrier=không · 12s · rc={rc}\n"

def tu_kiem():
    k2, n = {"k2g2210_bien_thua_ke"}, 4
    dung = [(f"m{i}", _log(i, n)) for i in range(n)]
    g = "2026-12-31T08:00:00.1234567Z "
    def thay(i, vb): return [(t, vb if j == i else v) for j, (t, v) in enumerate(dung)]
    ca = [("dung", dung, 0),
          ("dung_dao_thu_tu", dung[::-1], 0),
          ("dung_tien_to_gio", [(f"m{i}", _log(i, n, gio=g)) for i in range(n)], 0),
          ("bo_qua_ngoai_k2", thay(1, _log(1, n, k=1, bo=["ac18_x"])), 0),
          ("bo_qua_k2", thay(1, _log(1, n, k=1, bo=["k2g2210_bien_thua_ke"])), 1),
          ("bo_qua_k2_tien_to_gio", thay(1, _log(1, n, k=1, bo=["k2g2210_bien_thua_ke"], gio=g)), 1),
          ("log_lap_cung_chi_so", thay(2, dung[3][1]), 1),
          ("mot_log_lap_n_lan", [dung[0]] * n, 1),
          ("log_gia_chi_dong_nen", thay(2, "nền: 0/0 đạt · BỎ QUA: 0\n"), 1),
          ("thieu_dong_manh", thay(2, "nền: 10/10 đạt · BỎ QUA: 0\nTỔNG: ĐẠT\n"), 1),
          ("hai_dong_manh", thay(2, _log(2, n) + _log(2, n).splitlines()[-1] + "\n"), 1),
          ("sai_mau_so", thay(2, _log(2, 16)), 1),
          ("log_ngoai_bo", thay(2, _log(7, 8)), 1),
          ("manh_rc_khac_0", thay(2, _log(2, n, rc=1)), 1),
          ("manh_thieu_ca", thay(2, _log(2, n, x=9)), 1),
          ("nen_khong_khop_manh", thay(2, _log(2, n).replace("nền: 10/10", "nền: 9/9")), 1),
          ("thieu_dong_nen", thay(2, _log(2, n).replace("nền: 10/10 đạt · BỎ QUA: 0\n", "")), 1),
          ("dem_bo_qua_lech", thay(2, _log(2, n).replace("BỎ QUA: 0", "BỎ QUA: 1").replace("nền: 10/10", "nền: 9/9")), 1),
          ("manh_co_dot_bien", thay(2, _log(2, n).replace("· đột biến - ·", "· đột biến 0/8 ·")), 1),
          ("thieu_mot_log", dung[:3], 2)]
    sai = 0
    for ten, bo, mong in ca:
        rc, _ = kiem_bo(k2, n, bo); ok = rc == mong; sai += not ok
        print(f"TU_KIEM {ten}: rc={rc} mong={mong} {'ok' if ok else 'SAI'}")
    with tempfile.TemporaryDirectory() as d:
        ke = Path(d, "ke.txt"); ke.write_text("KE_CA k2g2210_bien_thua_ke\nKE_DOT_BIEN x -> y\n", encoding="utf-8")
        hong = Path(d, "hong.txt"); hong.write_text("KE_CA\n", encoding="utf-8")
        rong = Path(d, "rong.txt"); rong.write_text("KE_DOT_BIEN x -> y\n", encoding="utf-8")
        logs = []
        for i in range(n):
            p = Path(d, f"m{i}.log"); p.write_text(_log(i, n), encoding="utf-8"); logs.append(p)
        tep = [("cli_dung", (ke, str(n), logs), 0), ("cli_thieu_log", (ke, str(n), logs[:3] + [Path(d, "khong.log")]), 2),
               ("cli_thieu_ke", (Path(d, "khong_ke.txt"), str(n), logs), 2), ("cli_ke_dong_thieu_id", (hong, str(n), logs), 2),
               ("cli_ke_rong", (rong, str(n), logs), 2), ("cli_so_manh_khong_so", (ke, "x", logs), 2),
               ("cli_so_manh_0", (ke, "0", []), 2)]
        for ten, args, mong in tep:
            rc = main_kiem(*args); ok = rc == mong; sai += not ok
            print(f"TU_KIEM {ten}: rc={rc} mong={mong} {'ok' if ok else 'SAI'}")
    tong = len(ca) + len(tep)
    print(f"TU_KIEM: {tong - sai}/{tong}"); return 1 if sai else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--tu-kiem"]: sys.exit(tu_kiem())
    if len(a) < 4 or a[0] != "--ke" or a[2] != "--so-manh":
        print(__doc__); print("KIEM_R3: rc=2 đối số sai"); sys.exit(2)
    sys.exit(main_kiem(a[1], a[3], a[4:]))
