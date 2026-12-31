"""wp2200 r1: bản của wp2196 r3, chỉ thêm dòng này.
wp2196 r3: bản kê thêm đối chứng của từng đột biến và đối chứng vắng khỏi sổ ca (review lượt 2 F05).
wp2196 r2: in bản kê để so tập (review lượt 1 F05).
Lượt tập trung bằng API có sẵn của kho: packet_loop_test_manh.chay (gọi đúng main() gốc, chấm bằng _legacy_main).
Dùng (ở gốc clone sạch, core.abbrev 7): python3 tt_manh.py <tiền tố ca>…  — nền = mọi ca có tiền tố; đột biến = mọi đột biến có
tập đích khác rỗng và nằm trọn trong nền. In số ca, bản kê (dòng `KE_CA <tên>`, dòng `KE_DOT_BIEN <tên> -> <ca đích,…>`, đã sắp), rồi dòng `TT_MANH: rc=<rc> ca=<n> dot_bien=<m> luot=<k>`."""
import datetime, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(".claude/dev").resolve()))
import packet_loop_test_manh as M
T = M.nap(Path(".claude/dev").resolve())
tien_to = tuple(sys.argv[1:])
nen = [t for t, _ in T.CASES if t.startswith(tien_to)]
chon = sorted(k for k, v in T.MUTANTS.items() if v[2] and set(v[2]) <= set(nen))
print("CA", len(nen), "DOT_BIEN", len(chon))
for t in sorted(nen): print("KE_CA", t)
for k in chon: print("KE_DOT_BIEN", k, "->", ",".join(sorted(T.MUTANTS[k][2])))
co_ten = {t for t, _ in T.CASES}
for k in chon:  # đúng ba nguồn đối chứng mà _legacy_main dùng cho đột biến k
    dc = list(T._doi_chung_khac_ho(T.MUTANTS[k][2])) + list(T._controls1187(k, T.MUTANTS[k][2])) + list(T._controls1174(k, T.MUTANTS[k][2]))
    print("KE_DOI_CHUNG", k, "->", ",".join(sorted(dc)) or "-")
    for t in sorted(set(dc) - co_ten): print("KE_DOI_CHUNG_VANG", k, t)
sys.argv = [sys.argv[0]]
rc, da, _, luot = M.chay(T, nen, lambda ten: set(chon))
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"TT_MANH: rc={rc} ca={len(da)} dot_bien={len(chon)} luot={luot}")
sys.exit(rc)
