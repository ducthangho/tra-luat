"""Dat dung mot dong MOI cho ops/gas_registry_test.py ngay sau muc ops/canh_do_lien_tiep_test.py. Chay: python them_moi.py <goc kho>
Chua co dong ay thi them; da co dong cua ban truoc (dung mot, dung cho) thi thay; chay lai lan hai khong doi gi."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / ".claude/dev/ci_dang_ky_test.py"
b = p.read_bytes()
neo = b'    "ops/canh_do_lien_tiep_test.py": '
khoa = b'    "ops/gas_registry_test.py": '
dong = khoa + b'r"\\ACA: (48)/(48) dat\\nDOI CHUNG: 20/20 dung cho\\nKHUON: 9/9 bi tu choi\\nTONG: DAT\\n?\\Z",\n'
if b.count(neo) != 1 or b.count(b'"ops/gas_registry_test.py"') > 1:
    sys.exit("DUNG: muc neo khong dung mot, hoac tep 3 co hon mot muc")
i = b.index(neo); j = b.index(b"\n", i) + 1; k = j
if b'"ops/gas_registry_test.py"' in b:
    if not b.startswith(khoa, j):
        sys.exit("DUNG: muc cua tep 3 khong nam ngay sau muc neo")
    k = b.index(b"\n", j) + 1
p.write_bytes(b[:j] + dong + b[k:])
print("da", "thay" if k > j else "them", "sau dong", b[:j].count(b"\n"))
