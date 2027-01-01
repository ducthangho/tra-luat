"""Dat dung hai dong cho ops/gas_registry_test.py vao .claude/dev/ci_dang_ky_test.py: dong MOI ngay sau muc ops/canh_do_lien_tiep_test.py
o MOI, dong PHU_THUOC ngay sau muc ops/kiem_dong_wp_mo_lai_test.py o PHU_THUOC. Chay: python them_moi.py <goc kho>
Chua co thi them; da co dung hai dong ay dung cho thi khong doi gi; co dang khac thi DUNG."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / ".claude/dev/ci_dang_ky_test.py"
b = p.read_bytes()
khoa = b'    "ops/gas_registry_test.py": '
CAP = [(b'    "ops/canh_do_lien_tiep_test.py": ',
        khoa + b'r"\\ACA: (48)/(48) dat\\nDOI CHUNG: 20/20 dung cho\\nKHUON: 9/9 bi tu choi\\nTONG: DAT\\n?\\Z",\n'),
       (b'    "ops/kiem_dong_wp_mo_lai_test.py": (',
        khoa + b'("ops/gas_harness.js", "ops/gas_harness_cases.json", "references/Code.2.21.2q.gs"),\n')]
so = b.count(b'"ops/gas_registry_test.py"')
if so not in (0, 2) or any(b.count(neo) != 1 for neo, _ in CAP):
    sys.exit("DUNG: muc neo khong dung mot, hoac tep 3 co %d muc" % so)
them = 0
for neo, dong in CAP:
    j = b.index(b"\n", b.index(neo)) + 1
    if b.startswith(dong, j):
        continue
    if so:
        sys.exit("DUNG: muc cua tep 3 khong nam dung cho")
    b = b[:j] + dong + b[j:]
    them += 1
p.write_bytes(b)
print("da them", them, "dong")
