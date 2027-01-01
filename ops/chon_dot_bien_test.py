#!/usr/bin/env python3
"""Bộ test của `ops/chon_dot_bien.py`: kho git thật, tệp đích và bộ mẫu; mỗi ca đòi ĐÚNG tập mục được chọn. Đột biến chạy trên bản sao trong bộ nhớ, chỉ
`TinHieuChotCa` của ca đích mới là giết."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

NGUON = Path(__file__).resolve().parent / "chon_dot_bien.py"
MA = '''"""Đích."""
import os
K = 1
K2 = K + 1
BANG_KE = {}
for ten in ("x",):
    BANG_KE[ten] = K


def a():
    return K2


def b(x):
    y = x
    return y + 2


def c():
    return 3


# giữa hai hàm
def d():
    return BANG_KE


def e():
    return 5
V = e()


def f():
    return V


def g():
    return b(4)


def h():
    return os.sep


def rieng():
    x = 1
    return x - 2


try:
    def i():
        return 6
except ImportError:
    pass


def j():
    return i
if __name__ == "__main__":
    os._exit(b(1))
'''
BO = '''"""Bộ."""
import sys
import json as thu
if sys.argv is None:
    sys.exit(1)
MOI = "0"
MOI2 = MOI
if sys:
    SO = 7
if MOI:
    SO2 = MOI

    def trong():
        return giup5()


def giup():
    return 1


class Gian:
    def lam(self):
        return SO


class Ke:
    HANG = 4

    def dem(self):
        return 8


class Ke2:
    def dem(self):
        return 9


def giup2():
    return giup3


LAP = 1
LAP = LAP + 1


def giup3():
    return 4, LAP


def giup5():
    return 5


def ca1_a():
    return giup()


def ca2_b(k):
    return k.dem()


def ca3_c():
    return 3


def ca4_d(k):
    return k.HANG, giup2()


def ca5_e():
    return SO2, thu


def ca6_f():
    return trong()


CA = {f.__name__: f for f in (ca1_a, ca2_b, ca3_c)}
DOT_BIEN = (
    ("m_a", "ma.py", "return K2", "return 0", "ca1_a"),
    ("m_b", "ma.py", "return y + 2", "return 0", "ca2"),
    ("m_c", "ma.py", "return 3",
     "return "
     "0", "ca3_c"),
    ("m_k", "ma.py", "K = 1", "K = 2", "ca3_c"),
    ("m_k2", "ma.py", "K + 1", "K + 2", "ca3_c"),
    ("m_t", "x.yml", "a: 1", "a: 2", "ca3_c"),
    ("m_d", "ma.py", "return BANG_KE", MOI2, "ca3_c"),
    ("m_4", "ma.py", "x = 1", "0", "ca4_d"),
    ("m_5", "ma.py", "return x - 2", "0", "ca5_e"),
    ("m_6", "ma.py", "def rieng():", "0", "ca6_f"),
    ("m_f", "ma.py", "return V", "0", "ca3_c"),
    ("m_g", "ma.py", "return b(4)", "0", "ca3_c"),
    ("m_h", "ma.py", "return os.sep", "0", "ca3_c"),
    ("m_cd", "ma.py", "return 3\\n\\n\\n# giữa hai hàm\\ndef d():", "0", "ca3_c"),
    ("m_gc", "ma.py", "# giữa hai hàm", "0", "ca3_c"),
)
NHAN = "s"
DOT_BIEN += tuple((f"{NHAN}_{i}", "ma.py", cu, "0", "ca3_c") for i, cu in enumerate((
    "K + 1",
    "def c()",
))) + tuple((a, "ma.py", b, MOI2, "ca3_c") for a, b in (("m_v", "def c():"),))
TU_KIEM = (("tk_e", "ma.py", "return 5", "0", "ca3_c"), ("tk_1", "ma.py", "return 3", "0", "ca1_a"))


def phan_hang():
    return Gian


def chay_con():
    return 0


def chay_ca(ten):
    return 0


def chay_dot_bien():
    return 0


def main():
    return ca1_a
'''
CA = {}


class TinHieuChotCa(AssertionError):
    pass


def ca(f):
    CA[f.__name__] = f
    return f


def bang(thay, mong, viec):
    if thay != mong:
        raise TinHieuChotCa(f"{viec}: được {thay}, mong {mong}")


def git(kho, *a):
    r = subprocess.run(["git", "-C", str(kho), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], capture_output=True, check=True,
                       env={k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")})
    return r.stdout.decode().strip()


class Kho:
    def __init__(self, m):
        self.m, self.tam = m, tempfile.TemporaryDirectory(prefix="chon-db-")
        self.goc = Path(self.tam.name)
        git(self.goc, "init", "-q")
        self.dat = {"ma.py": MA, "bo_test.py": BO, "x.yml": "a: 1\n"}
        self.ghi()
        git(self.goc, "add", ".")
        git(self.goc, "commit", "-qm", "goc")
        self.moc = git(self.goc, "rev-parse", "HEAD")

    def ghi(self, **them):
        for t, chu in {**self.dat, **them}.items():
            (self.goc / t).write_text(chu, encoding="utf-8", newline="\n")

    def chon(self, ma=(), bo=(), yml=(), moc=None, bang_=None):
        """Áp các cặp (cũ, mới) rồi trả danh sách tên được chọn, mục tự kiểm đứng sau; "DU" khi chạy đủ."""
        ra = {}
        for t, cap in (("ma.py", ma), ("bo_test.py", bo), ("x.yml", yml)):
            chu = self.dat[t]
            for cu, moi in cap:
                assert chu.count(cu) == 1, cu
                chu = chu.replace(cu, moi)
            ra[t] = chu
        for t, chu in ra.items():
            (self.goc / t).write_text(chu, encoding="utf-8", newline="\n")
        ns = {}
        exec(compile(ra["bo_test.py"], "bo", "exec"), ns)
        tk, bang_ = (ns["TU_KIEM"], ns["DOT_BIEN"]) if bang_ is None else ((), bang_)
        env = {self.m.BIEN: self.moc if moc is None else moc}
        with contextlib.redirect_stdout(io.StringIO()) as o:
            ds, bo_qua, ds_tk = self.m.loc(self.goc, "bo_test.py", bang_, lambda d: (d[0], d[1], d[2], d[4]), tk, env)
        bang(env, {}, "biến phải bị gỡ khỏi env")
        if bo_qua is None:
            bang(([d[0] for d in ds + ds_tk], o.getvalue().startswith("CHON DOT BIEN: chay du (")), ([d[0] for d in (*bang_, *tk)], True), "lượt đủ phải giữ trọn bảng và in lý do")
            return "DU"
        bang(len(ds) + bo_qua, len(bang_), "số chạy cộng số bỏ qua")
        return [d[0] for d in ds + ds_tk]


@ca
def c01_khong_sua_gi_thi_khong_chon(k):
    bang(k.chon(), [], "không sửa")
    bang(k.chon(bo=[('"""Bộ."""', '"""Bộ mới."""')]), [], "chỉ lời ở tệp bộ")
    bang(k.chon(bo=[("def main():\n", "# ghi chú\ndef main():\n"), ("    return giup()", "    return giup()  # ghi chú")]), [], "chú thích không phải sửa")


@ca
def c02_chi_cho_bi_sua(k):
    bang(k.chon(ma=[("    y = x\n", "    y = x + 0\n")]), ["m_b", "m_gc"], "sửa hàm b")
    bang(k.chon(ma=[("    y = x\n    return y + 2", "    return y + 2")]), ["m_b", "m_gc"], "xoá dòng trong hàm b")
    bang(k.chon(ma=[("def b(x):", "@os.path.basename\ndef b(x):")]), ["m_b", "m_gc"], "thêm decorator")
    bang(k.chon(ma=[("def d():\n    return", "def d():\n    pass\n    return")]), ["m_d", "m_cd", "m_gc"], "neo bắc hai đơn vị, sửa đơn vị sau")
    bang(k.chon(ma=[("def e():\n", "def z():\n    return 0\n\n\ndef e():\n")]), ["m_gc"], "neo nằm ngoài mọi đơn vị thì chạy khi tệp đổi")


@ca
def c03_gia_tri_mo_dun_lan_bac_cau(k):
    bang(k.chon(ma=[("K = 1\n", "K = 1 * 1\n")]), ["m_a", "m_k", "m_k2", "m_d", "m_cd", "m_gc", "s_0"], "K đổi: K2 và vòng for dùng K, a dùng K2, d dùng BANG_KE")
    bang(k.chon(ma=[("def e():\n    return 5", "def e():\n    y = 5\n    return 5")]), ["m_f", "m_gc", "tk_e"], "V dựng từ e()")
    bang(k.chon(ma=[("V = e()", "def V():\n    return 0")]), ["m_f", "m_gc"], "giá trị bị thay bằng hàm cùng tên")
    b = [("m_j", "ma.py", "return i\n", "0", "ca3_c")]
    bang(k.chon(bang_=b, ma=[("K = 1\n", "K = 1 * 1\n")]), [], "hàm khai trong try không dùng K")
    bang(k.chon(ma=[("import os\n", "import os, re\n")]), ["m_h", "m_gc"], "câu import đổi thì chỉ hàm dùng tên nó khai")
    bang(k.chon(ma=[("K2 = K + 1\n", "")]), ["m_a", "m_k2", "m_gc", "s_0"], "tên bị xoá mà hàm a còn dùng")


@ca
def c04_ca_dich_va_thu_no_voi_toi(k):
    bang(k.chon(bo=[("    return k.dem()", "    return k.dem() + 1")]), ["m_b"], "ca đích khai bằng tiền tố")
    bang(k.chon(bo=[("def giup():\n    return 1", "def giup():\n    return 5")]), ["m_a", "tk_1"], "hàm giúp của ca1")
    bang(k.chon(bo=[("        return 8", "        return 9")]), ["m_b", "m_4"], "phương thức của lớp mà ca nhận qua tham số")
    bang(k.chon(bo=[("        return 9", "        return 10")]), ["m_b"], "lớp thứ hai có cùng tên phương thức")
    bang(k.chon(bo=[("    HANG = 4", "    HANG = 5")]), ["m_b", "m_4"], "thuộc tính của lớp")
    bang(k.chon(bo=[("def giup3():\n    return 4, LAP", "def giup3():\n    return 5, LAP")]), ["m_4"], "với tới qua hai chặng")
    bang(k.chon(bo=[("import json as thu", "import re as thu")]), ["m_5"], "tên nhập khai có bí danh")
    bang(k.chon(bo=[("def giup5():\n    return 5", "def giup5():\n    return 6")]), ["m_d", "m_5", "m_6", "s_0", "s_1", "m_v"], "qua hàm khai bên trong `if`; mọi tên trong câu ấy đi cùng nhau")
    bang(k.chon(bo=[("LAP = 1\n", "LAP = 2\n")]), ["m_4"], "tên khai hai lần, chỉ lần đầu đổi")
    bang(k.chon(bo=[("def giup():\n    return 1\n", "")]), ["m_a", "tk_1"], "hàm giúp bị xoá")


@ca
def c05_hang_khai_moi_hay_doi(k):
    bang(k.chon(bo=[('"return K2", "return 0"', '"return K2", "return 9"')]), ["m_a"], "hàng đổi")
    bang(k.chon(bo=[('     "return "\n', "")]), ["m_c"], "xoá thuần một dòng trong hàng")
    bang(k.chon(bo=[('    ("m_t",', '    ("m_moi", "ma.py", "y = x", "y = 0", "ca2_b"),\n    ("m_t",')]), ["m_moi"], "hàng mới")
    bang(k.chon(bo=[('MOI = "0"', 'MOI = "1"')]), ["m_d", "m_5", "m_6", "s_0", "s_1", "m_v"], "hằng mà hàng, câu sinh mục và ca dùng qua một tên khác")
    bang(k.chon(bo=[('    "def c()",\n)', '    "def  c()",\n)')]), ["s_0", "s_1", "m_v"], "câu sinh mục đổi")
    bang(k.chon(bo=[('(a, "ma.py", b, MOI2,', '(a, "ma.py", b, "7",')]), ["s_0", "s_1", "m_v"], "mục sinh mang sẵn tên trong vòng lặp")
    bang(k.chon(bo=[('NHAN = "s"', 'NHAN = "t"')]), ["t_0", "t_1", "m_v"], "tên mà câu sinh mục dùng đổi")
    bang(k.chon(bo=[('("tk_e", "ma.py", "return 5", "0"', '("tk_e", "ma.py", "return 5", "1"')]), ["tk_e"], "hàng tự kiểm đổi")


@ca
def c06_khung_doi_thi_du(k):
    for ham in ("phan_hang():\n    return Gian", "chay_con():\n    return 0", "chay_ca(ten):\n    return 0", "chay_dot_bien():\n    return 0", "main():\n    return ca1_a"):
        bang(k.chon(bo=[(f"def {ham}", f"def {ham} or 1")]), "DU", ham)
    bang(k.chon(bo=[("        return SO", "        return SO + 1")]), "DU", "lớp giàn mà khung dùng")
    bang(k.chon(bo=[("    SO = 7", "    SO = 6")]), "DU", "câu mức mô-đun không gắn tên")
    bang(k.chon(bo=[("    SO2 = MOI\n", "")]), "DU", "bỏ một phần câu không gắn tên")
    bang(k.chon(bo=[("if sys.argv is None:\n    sys.exit(1)\n", "")]), "DU", "bỏ hẳn một câu không gắn tên")
    bang(k.chon(bo=[("(ca1_a, ca2_b, ca3_c)", "(ca1_a, ca3_c)")]), "DU", "bỏ một ca khỏi `CA` mà hàm của nó còn nguyên")


@ca
def c07_khong_do_duoc_thi_du(k):
    bang(k.chon(moc=""), "DU", "thiếu mốc")
    bang(k.chon(moc="abc"), "DU", "mốc không phải SHA")
    bang(k.chon(moc="0" * 40), "DU", "mốc không có thật")
    bang(k.chon(ma=[("def c():", "def c(:")]), "DU", "tệp đích sai cú pháp")
    bang(k.chon(ma=[("K = 1\n", "K = 1\nif K:\n    pass\n")]), "DU", "câu mức mô-đun không gắn tên ở tệp đích")
    bang(k.chon(ma=[('import os\n', 'from __future__ import annotations\nimport os\n')]), "DU", "thêm __future__")
    bang(k.chon(ma=[("K = 1\nK2 = K + 1\n", "K2 = K + 1\nK = 1\n")]), "DU", "câu gán đổi thứ tự")
    bang(k.chon(bang_=[("m_z", "vang.py", "return 7", "", "ca1_a")]), "DU", "tệp đích không có trên cây")


@ca
def c08_tep_khong_phai_python(k):
    bang(k.chon(yml=[("a: 1", "a: 1\nb: 2")]), ["m_t"], "chạm tệp yml là chạy mọi mục của nó")
    (k.goc / "x.yml").write_bytes(b"a: 1\r\n")
    k.dat["x.yml"] = "a: 1\n"
    bang([k.m.TepDoi(k.goc, k.moc, t).doi for t in ("x.yml",)], [False], "khác mỗi kết thúc dòng")


@ca
def c09_neo_hong_thi_chay(k):
    bang(k.chon(ma=[("    return 3\n", "    return 3  # return 3\n")]), ["m_c", "m_gc", "tk_1"], "neo thành hai chỗ dù chỉ là chú thích")
    b = [("m_c", "ma.py", "return 3", "", "khong_co"), ("m_a", "ma.py", "return K2", "", "ca1_a")]
    bang(k.chon(bang_=b, bo=[('"""Bộ."""', '"""Bộ mới."""')]), ["m_c"], "tệp bộ đổi, không thấy hàm của ca đích")
    bang(k.chon(bang_=b), [], "tệp bộ không đổi thì ca đăng ký lúc chạy cũng không đổi")


@ca
def c10_tep_dich_moi_thi_du(k):
    (k.goc / "moi.py").write_text("def z():\n    return 7\n", encoding="utf-8")
    git(k.goc, "add", "-N", "moi.py")
    bang(k.chon(bang_=[("m_z", "moi.py", "return 7", "", "ca1_a")]), "DU", "tệp chưa có ở mốc")


@ca
def c11_dong_tong(k):
    m = k.m
    bang([m.dong_tong(3, 3, None), m.dong_tong(0, 0, 5)],
         ["DOT BIEN: 3/3 bi giet dung ly do", "DOT BIEN CHON: 0/0 bi giet dung ly do, bo qua 5 khong bi cham"], "hai dòng khác nhau")


DOT_BIEN = (   # (tên, neo ĐÚNG MỘT chỗ, thay, ca đích)
    ("bo_ten_thuoc_tinh", " | {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute)}", "", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_phuong_thuc", "for t in _ten(m):", "for t in _ten(m) if not hasattr(m, \"name\") else ():", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_lop", "getattr(n, \"body\", ()) if isinstance(n, ast.ClassDef) else ():", "():", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_vong_for", "                ten = dung | {(getattr", "                ten = set() and {(getattr", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("bo_gia_tri", "                self.gia |= ten - BANG\n", "                pass\n", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("bo_lan", "            thay |= cho\n            cho = ", "            thay |= cho\n            break\n            cho = ", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("bo_ten_bi_xoa", "for t in {*self.ban.in_, *self.cu.in_}", "for t in {*self.ban.in_}", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("bo_dung_gia_tri", " or _dung(n) & self.gia_tri for n in cho", " for n in cho", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("ham_goi_ham_cung_tinh", " - self.ban.ham if self.ban.toi", " if self.ban.toi", "c02_chi_cho_bi_sua"),
    ("bo_thuoc_tinh_lop", "for t in _ten(m):", "for t in _ten(m) if hasattr(m, \"name\") else ():", "c04_ca_dich_va_thu_no_voi_toi"),
    ("lop_sau_de_lop_truoc", "self.canh.setdefault(t, set()).add(n.name)", "self.canh[t] = {n.name}", "c04_ca_dich_va_thu_no_voi_toi"),
    ("chi_giu_lan_khai_cuoi", "self.in_.setdefault(t, []).append(ast.dump(n))", "self.in_[t] = [ast.dump(n)]", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bi_danh_lay_ten_goc", "{(a.asname or a.name)", "{(a.name)", "c04_ca_dich_va_thu_no_voi_toi"),
    ("gia_tri_thanh_ham_bo_qua", "for t in self.ban.gia | self.cu.gia | self.ten", "for t in self.ban.gia | self.ten", "c03_gia_tri_mo_dun_lan_bac_cau"),
    ("hang_khong_bac_cau", "bo.ban.toi(hang[ten][1]) & bo.ten", "hang[ten][1] & bo.ten", "c05_hang_khai_moi_hay_doi"),
    ("cau_sinh_khong_bac_cau", "bo.ban.toi(sinh[1]) & bo.ten", "sinh[1] & bo.ten", "c05_hang_khai_moi_hay_doi"),
    ("hang_trong_vong_lap", "                if isinstance(x, ast.BinOp):\n", "                if isinstance(x, (ast.Call, ast.GeneratorExp, ast.comprehension)):\n                    cho += list(ast.iter_child_nodes(x))\n                if isinstance(x, ast.BinOp):\n", "c05_hang_khai_moi_hay_doi"),
    ("bo_cau_ca", "        if bo.ban.ca != bo.cu.ca:\n", "        if False:\n", "c06_khung_doi_thi_du"),
    ("chi_xet_cau_vo_danh_con_lai", "if self.ban.vo_danh != self.cu.vo_danh:", "if not set(self.ban.vo_danh) <= set(self.cu.vo_danh):", "c06_khung_doi_thi_du"),
    ("future_la_ten", " and getattr(n, \"module\", \"\") != \"__future__\":", ":", "c07_khong_do_duoc_thi_du"),
    ("bo_thu_tu", "if [x for x in self.ban.cau if x in chung] != ", "if [] and [] != ", "c07_khong_do_duoc_thi_du"),
    ("cau_main_noi_canh", "                    continue   #", "                    pass   #", "c02_chi_cho_bi_sua"),
    ("bo_ham_trong_try", " for x in ast.walk(n) if isinstance(getattr(x, \"name\", None), str)}", " for x in ()}", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_decorator", "min([n.lineno, *(d.lineno for d in getattr(n, \"decorator_list\", ()))])", "n.lineno + 1", "c02_chi_cho_bi_sua"),
    ("neo_chi_dong_dau", "        cuoi = dau + neo.rstrip(\"\\n\").count(\"\\n\")\n", "        cuoi = dau\n", "c02_chi_cho_bi_sua"),
    ("neo_ngoai_don_vi_bo_qua", "return not cho or any(", "return any(", "c02_chi_cho_bi_sua"),
    ("cho_nao_cung_chon", "any(_ten(n) & self.ten or", "any(True or", "c02_chi_cho_bi_sua"),
    ("bo_cho_bi_sua", "any(_ten(n) & self.ten or", "any(", "c02_chi_cho_bi_sua"),
    ("loi_tinh_la_sua", " if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]", "]", "c01_khong_sua_gi_thi_khong_chon"),
    ("bo_ten_ca", "{t for t in bo.ban.ham if t == ca or t.split(\"_\")[0] == ca}", "{t for t in bo.ban.ham if t == ca}", "c01_khong_sua_gi_thi_khong_chon"),
    ("bo_ca", " or bo.ban.toi(ham) & bo.ten or", " or", "c04_ca_dich_va_thu_no_voi_toi"),
    ("chi_ca_dich", " or bo.ban.toi(ham) & bo.ten or", " or ham & bo.ten or", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_hang_doi", "(hang[ten] != hang_cu.get(ten) or ", "(", "c05_hang_khai_moi_hay_doi"),
    ("bo_ten_hang_dung", " or bo.ban.toi(hang[ten][1]) & bo.ten) if ten in hang", ") if ten in hang", "c05_hang_khai_moi_hay_doi"),
    ("muc_sinh_bo_qua", "if ten in hang else muc_sinh", "if ten in hang else False", "c05_hang_khai_moi_hay_doi"),
    ("muc_sinh_luon_chay", "if ten in hang else muc_sinh", "if ten in hang else True", "c01_khong_sua_gi_thi_khong_chon"),
    ("muc_sinh_bo_cau", "sinh[0] != sinh_cu[0] or ", "", "c05_hang_khai_moi_hay_doi"),
    ("muc_sinh_bo_ten", " or bool(bo.ban.toi(sinh[1]) & bo.ten)", "", "c05_hang_khai_moi_hay_doi"),
    ("khong_go_hang", "x.elts = [e for e in x.elts if e not in la]", "pass", "c05_hang_khai_moi_hay_doi"),
    ("bo_tu_kiem", "for ds in (bang, tu_kiem))", "for ds in (bang, ()))", "c05_hang_khai_moi_hay_doi"),
    ("khung_thieu_phan_hang", "\"phan_hang\", \"chay_con\", \"chay_ca\")   #", "\"chay_con\", \"chay_ca\")   #", "c06_khung_doi_thi_du"),
    ("khung_thieu_chay_con", "\"phan_hang\", \"chay_con\", \"chay_ca\")   #", "\"phan_hang\", \"chay_ca\")   #", "c06_khung_doi_thi_du"),
    ("khung_thieu_chay_ca", "\"phan_hang\", \"chay_con\", \"chay_ca\")   #", "\"phan_hang\", \"chay_con\")   #", "c06_khung_doi_thi_du"),
    ("khung_thieu_dot_bien", "KHUNG = (\"chay_dot_bien\", ", "KHUNG = (", "c06_khung_doi_thi_du"),
    ("khung_thieu_main", "{\"main\", *KHUNG}", "{*KHUNG}", "c06_khung_doi_thi_du"),
    ("khung_khong_bac_cau", "(bo.ban.toi(t for t in KHUNG if t in bo.ban.ham) | ", "(set() | ", "c06_khung_doi_thi_du"),
    ("main_cung_bac_cau", "bo.ban.toi(t for t in KHUNG if", "bo.ban.toi(t for t in (*KHUNG, \"main\") if", "c04_ca_dich_va_thu_no_voi_toi"),
    ("bo_kiem_moc", "        if not re.fullmatch(r\"[0-9a-f]{40}\", moc):\n", "        if not moc:\n            return [], len(bang), []\n        if False:\n", "c07_khong_do_duoc_thi_du"),
    ("cau_vo_danh_bo_qua", "            if self.ban.vo_danh != self.cu.vo_danh:\n", "            if False:\n", "c07_khong_do_duoc_thi_du"),
    ("git_loi_bo_qua", "    if r.returncode:\n        raise KhongDo(f\"git {a[0]} rc={r.returncode}\")\n", "", "c10_tep_dich_moi_thi_du"),
    ("chi_bat_khong_do", "except (KhongDo, OSError, UnicodeError, subprocess.SubprocessError) as e:\n        print(", "except (KhongDo, OSError) as e:\n        if isinstance(e, OSError):\n            return [], len(bang), []\n        print(", "c07_khong_do_duoc_thi_du"),
    ("yml_bo_qua", "            return self.doi\n", "            return False\n", "c08_tep_khong_phai_python"),
    ("ket_thuc_dong_la_sua", ".replace(\"\\r\\n\", \"\\n\")", "", "c08_tep_khong_phai_python"),
    ("neo_hai_cho_bo_qua", "        if self.chu.count(neo) != 1:\n            return True\n", "        if self.chu.count(neo) != 1:\n            return False\n", "c09_neo_hong_thi_chay"),
    ("ca_vang_bo_qua", "(not ham and bo.doi) or", "False or", "c09_neo_hong_thi_chay"),
    ("ca_vang_luon_chay", "(not ham and bo.doi) or", "not ham or", "c09_neo_hong_thi_chay"),
    ("giu_bien_trong_env", "env.pop(BIEN, \"\")", "env.get(BIEN, \"\")", "c01_khong_sua_gi_thi_khong_chon"),
    ("mot_dong_tong", "if bo_qua is None else f\"DOT BIEN CHON:", "if bo_qua is None else f\"DOT BIEN:", "c11_dong_tong"),
)


def nap(chu):
    m = types.ModuleType("chon_dot_bien_ban")
    exec(compile(chu, "chon_dot_bien_ban", "exec"), m.__dict__)
    return m


def chay(ten, m):
    """0 đạt · 3 chốt của ca đỏ · 4 lỗi vô can."""
    k = Kho(m)
    try:
        CA[ten](k)
    except TinHieuChotCa as e:
        return 3, str(e)
    except Exception as e:  # noqa: BLE001 — lỗi vô can không phải tín hiệu chốt
        return 4, f"{type(e).__name__}: {e}"
    finally:
        with contextlib.suppress(OSError):
            k.tam.cleanup()
    return 0, ""


def main():
    chu = NGUON.read_text(encoding="utf-8")
    kq = {t: chay(t, nap(chu)) for t in CA}
    for t, (rc, ly) in kq.items():
        if rc:
            print(f"[{t} rc={rc}] {ly}")
    giet = 0
    for ten, cu, moi, dich in DOT_BIEN:
        rc, ly = chay(dich, nap(chu.replace(cu, moi))) if chu.count(cu) == 1 and cu != moi else (9, f"neo {chu.count(cu)} chỗ")
        giet += rc == 3
        if rc != 3:
            print(f"[đột biến {ten} rc={rc}] {ly}")
    dat = sum(rc == 0 for rc, _ in kq.values())
    ok = dat == len(CA) and giet == len(DOT_BIEN)
    print(f"CA: {dat}/{len(CA)} dat\nDOT BIEN: {giet}/{len(DOT_BIEN)} bi giet dung ly do\nTONG: {'DAT' if ok else 'DO'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
