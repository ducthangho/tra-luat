"""wp2210 r2: đo một đối chứng dưới đúng một đột biến (F38 review lượt 1).
Dùng (ở gốc clone sạch của H, core.abbrev 7): python3 doi_chung.py <tên đột biến> <ca đối chứng> <ca đích>
Áp các cặp (tìm, thay) của MUTANTS[<tên>] lên BẢN SAO packet_loop.py trong thư mục tạm (mỗi mỏ neo phải xuất hiện đúng một lần), rồi
gọi chay_suite của bộ test gốc trên bản sao ấy, chỉ cho hai ca. Lượt nền chạy cùng hai ca trên bản gốc. In một dòng mỗi lượt và dòng
`DOI_CHUNG: rc=<rc> nen=<d/s> dot_bien=<d/s>` (d = ca đối chứng đạt và ca đích đạt ở nền; s = đối chứng đạt, ca đích đỏ dưới đột biến).
rc 0 khi và chỉ khi: nền cả hai ca đạt; dưới đột biến đối chứng đạt và ca đích đỏ."""
import datetime, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
DEV = Path(".claude/dev").resolve()
sys.path.insert(0, str(DEV))
import packet_loop_test_manh as M
T = M.nap(DEV)
ten, doi_chung, dich = sys.argv[1:4]
for t in (doi_chung, dich):
    if t not in {x for x, _ in T.CASES}: sys.exit(f"KHÔNG ĐO ĐƯỢC: không có ca {t}")
if ten not in T.MUTANTS: sys.exit(f"KHÔNG ĐO ĐƯỢC: không có đột biến {ten}")
goc = (DEV / "packet_loop.py").read_text(encoding="utf-8")
than = goc
for neo, thay in T._cap_thay_the(*T.MUTANTS[ten][:2]):
    if than.count(neo) != 1: sys.exit(f"KHÔNG ĐO ĐƯỢC: mỏ neo của {ten} xuất hiện {than.count(neo)} lần")
    than = than.replace(neo, thay, 1)
if than == goc: sys.exit(f"KHÔNG ĐO ĐƯỢC: {ten} không đổi gì")
def luot(nhan, ma):
    d = Path(tempfile.mkdtemp(prefix=f"dc2210-{nhan}-"))
    (d / "packet_loop.py").write_text(ma, encoding="utf-8", newline="\n")
    shutil.copy(DEV / "launcher.py", d / "launcher.py")
    ket = T.chay_suite(d / "packet_loop.py", d / "run", chi_chay={doi_chung, dich})
    dat = {t: ket.get(t, "VẮNG") is None for t in (doi_chung, dich)}
    print(f"{nhan}: {doi_chung}={'đạt' if dat[doi_chung] else 'đỏ'} {dich}={'đạt' if dat[dich] else 'đỏ'}")
    return dat
n, m = luot("nen", goc), luot("dot_bien", than)
ok_n, ok_m = n[doi_chung] and n[dich], m[doi_chung] and not m[dich]
rc = 0 if ok_n and ok_m else 1
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"DOI_CHUNG: rc={rc} nen={'d' if ok_n else 'x'} dot_bien={'s' if ok_m else 'x'}")
sys.exit(rc)
