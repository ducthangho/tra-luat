"""Kiểm mốc đo của wp2191 (F11 lượt 2). Dùng: python3 kiem_moc.py <tệp đặc tả> <thư mục do>.
`moc.json` khai cho TỪNG `*.log`: `dong_gio` (chỉ số dòng, âm là đếm từ cuối), `gio` (nguyên văn dòng ấy), `dong_tong`, `tong` (nguyên
văn dòng kết quả). Đỏ khi: một `*.log` không có mục hay một mục không có log; dòng ở vị trí khai khác nguyên văn; đặc tả không chứa
nguyên văn `gio` của một log trên cùng dòng với tên log, hoặc một dòng đặc tả nhắc `$DO/<log>` mang mốc giờ khác `gio`. Dòng cuối: `KIEM_MOC: <đạt>/<tổng>`; rc 0 chỉ khi đạt hết."""
import json, re, sys
from pathlib import Path
spec, do = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), Path(sys.argv[2])
moc = json.loads((do / "moc.json").read_text(encoding="utf-8"))
logs = {p.name for p in do.glob("*.log")}
dat, tong, loi = 0, 0, []
for ten in sorted(logs | set(moc)):
    tong += 1
    if ten not in logs or ten not in moc:
        loi.append(f"{ten}: {'thiếu log' if ten not in logs else 'thiếu mục moc.json'}")
        continue
    m, ds = moc[ten], (do / ten).read_text(encoding="utf-8").splitlines()
    try:
        ok = ds[m["dong_gio"]] == m["gio"] and ds[m["dong_tong"]] == m["tong"]
    except (IndexError, KeyError) as ex:
        ok = False
    nhac = [d for d in spec if f"`$DO/{ten}`" in d]
    gio_spec = [g for d in nhac for g in re.findall(r"(?:\d{4}-\d\d-\d\dT)?\d\d:\d\d:\d\dZ", d)]
    ok = ok and m["gio"] in gio_spec and all(g == m["gio"] for g in gio_spec)
    dat += ok
    if not ok:
        loi.append(f"{ten}: vị trí, nguyên văn hay dòng đặc tả lệch")
for x in loi:
    print("LECH", x)
print(f"KIEM_MOC: {dat}/{tong}")
sys.exit(0 if dat == tong else 1)
