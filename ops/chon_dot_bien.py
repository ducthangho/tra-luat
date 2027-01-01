"""Chọn đột biến phải chạy lại khi PR chỉ sửa một phần của bộ. Chủ kho 31-12-2026: "động vào cái gì thì ta sửa cái đấy", trong từng bộ cũng vậy.

So bản ở SHA gốc với bản trên cây bằng CÂY CÚ PHÁP, theo từng tên mức mô-đun; chú thích và dòng trống không tính là sửa. `loc(...)` trả `(mục phải
chạy, số mục bỏ qua, mục tự kiểm phải chạy)`; số bỏ qua là `None` khi chạy ĐỦ. Một mục phải chạy khi: hàm hay câu chứa neo bị sửa, hoặc dùng thẳng một
giá trị mức mô-đun bị ảnh hưởng; ca đích, hay thứ ca ấy với tới, bị sửa; hàng khai mục ấy mới hay vừa đổi; neo không còn đúng một chỗ. Chạy đủ khi:
không có `TL_CHON_DOT_BIEN` (lượt tuần, chạy tay), git lỗi, tệp mới hay không phân tích được, khung chạy đột biến hay thứ nó với tới đổi, câu khai `CA`
đổi, câu mức mô-đun không gắn tên đổi, các câu gán đổi thứ tự. Đột biến của hàm KHÔNG sửa có thể đổi kết quả vì hàm khác đổi: lượt đủ hằng tuần bắt chỗ đó.
"""
import ast
import os
import re
import subprocess
from pathlib import Path

BIEN = "TL_CHON_DOT_BIEN"   # SHA gốc, do `ci_dang_ky_test.py` đặt
KHUNG = ("chay_dot_bien", "phan_hang", "chay_con", "chay_ca")   # xét cả thứ chúng với tới; `main` chỉ xét chính nó
BANG = frozenset({"CA", "DB", "DOT_BIEN", "TU_KIEM"})   # bảng khai: so từng hàng, không đi xuyên qua


class KhongDo(Exception):
    """Không đo được phần sửa ⇒ chạy đủ."""


def _git(goc, *a):
    r = subprocess.run(["git", "-C", str(goc), *a], capture_output=True, timeout=120)
    if r.returncode:
        raise KhongDo(f"git {a[0]} rc={r.returncode}")
    return r.stdout


def _chu(b):
    return b.decode("utf-8").replace("\r\n", "\n")


def _dung(n):
    return {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | {x.attr for x in ast.walk(n) if isinstance(x, ast.Attribute)}


def _ten(n):
    """Tên mà câu mức mô-đun `n` khai; rỗng khi câu không khai tên nào."""
    if hasattr(n, "name"):
        return {n.name}
    if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        return {x.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in ast.walk(t) if isinstance(x, ast.Name)}
    if isinstance(n, (ast.Import, ast.ImportFrom)) and getattr(n, "module", "") != "__future__":
        return {(a.asname or a.name).split(".")[0] for a in n.names} - {"*"}
    return set()


class Ban:
    """Một bản của tệp Python. `in_` là hình dạng của từng tên, `canh` là tên mà nó dùng, `vo_danh` là các câu không khai tên, `cau` là mọi câu không phải
    hàm hay lớp theo thứ tự, `ca` là các câu khai hay ghi vào `CA`."""

    def __init__(self, chu):
        try:
            self.muc = [n for n in ast.parse(chu).body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
        except (SyntaxError, ValueError) as e:
            raise KhongDo(f"không phân tích được: {type(e).__name__}") from e
        self.in_, self.canh, self.vo_danh, self.ham, self.gia = {}, {}, [], set(), set()
        self.cau, self.ca = [ast.dump(n) for n in self.muc if not hasattr(n, "name")], [ast.dump(n) for n in self.muc if "CA" in _ten(n)]
        for n in self.muc:
            ten, dung = _ten(n), _dung(n)
            if not ten:
                self.vo_danh.append(ast.dump(n))
                if isinstance(n, ast.If) and "__name__" in _dung(n.test):
                    continue   # `if __name__ == "__main__"`: chỉ chạy khi gọi thẳng tệp, không dựng giá trị nào
                # `for`, `if`, `try`, `X.append(...)`: tên nào trong câu cũng có thể vừa bị ghi, kể cả hàm và tên nhập khai bên trong
                ten = dung | {(getattr(x, "asname", None) or x.name).split(".")[0] for x in ast.walk(n) if isinstance(getattr(x, "name", None), str)}
            else:
                for t in ten - BANG:
                    self.in_.setdefault(t, []).append(ast.dump(n))
            for t in ten - BANG:
                self.canh.setdefault(t, set()).update(dung)
            if hasattr(n, "name"):
                self.ham |= ten
                for m in getattr(n, "body", ()) if isinstance(n, ast.ClassDef) else ():
                    for t in _ten(m):   # dùng `x.phuong_thuc()`, `x.THUOC_TINH` thì với tới lớp khai nó
                        self.canh.setdefault(t, set()).add(n.name)
            else:
                self.gia |= ten - BANG

    def toi(self, ten):
        """`ten` và mọi tên nó với tới, bắc cầu, không đi xuyên bảng khai."""
        thay, cho = set(), set(ten) - BANG
        while cho:
            thay |= cho
            cho = {y for x in cho for y in self.canh.get(x, ())} - thay - BANG
        return thay

    def hang(self, ten_muc):
        """Bảng khai: {tên mục: (hình dạng, tên dùng trong hàng)} và phần còn lại (câu sinh mục) cùng tên nó dùng."""
        hang, con_lai, dung = {}, [], set()
        for n in self.muc:
            if not _ten(n) & (BANG - {"CA"}):
                continue
            n = ast.parse(ast.unparse(n)).body[0]   # bản sao, để gỡ hàng mà không đụng cây gốc
            cho = [n.value]
            while cho:   # chỉ phần tử TRỰC TIẾP của bảng (hay của các vế `+`) là hàng; thứ nằm trong vòng lặp thuộc câu sinh
                x = cho.pop()
                if isinstance(x, ast.BinOp):
                    cho += [x.left, x.right]
                if isinstance(x, (ast.Tuple, ast.List)):
                    la = [e for e in x.elts if isinstance(e, (ast.Tuple, ast.List)) and e.elts and isinstance(e.elts[0], ast.Constant) and e.elts[0].value in ten_muc]
                    for e in la:
                        cu = hang.get(e.elts[0].value, ("", set()))
                        hang[e.elts[0].value] = (cu[0] + ast.dump(e), cu[1] | _dung(e))
                    x.elts = [e for e in x.elts if e not in la]
            con_lai.append(ast.dump(n))
            dung |= _dung(n)
        return hang, (con_lai, dung)


class TepDoi:
    """Phần sửa của một tệp so với `moc`. `ban` là None với tệp không phải Python (chạm là tính cả tệp)."""

    def __init__(self, goc, moc, tep):
        self.chu, cu = _chu((Path(goc) / tep).read_bytes()), _chu(_git(goc, "show", f"{moc}:{tep}"))
        self.ban = self.cu = None
        self.ten, self.gia_tri, self.doi = set(), set(), self.chu != cu
        if tep.endswith(".py"):
            self.ban = Ban(self.chu)
            self.cu = Ban(cu) if self.doi else self.ban
            if self.ban.vo_danh != self.cu.vo_danh:
                raise KhongDo(f"câu mức mô-đun không gắn tên đổi ở {tep}")
            chung = set(self.ban.cau) & set(self.cu.cau)
            if [x for x in self.ban.cau if x in chung] != [x for x in self.cu.cau if x in chung]:
                raise KhongDo(f"câu gán đổi thứ tự ở {tep}")
            self.ten = {t for t in {*self.ban.in_, *self.cu.in_} if self.ban.in_.get(t) != self.cu.in_.get(t)}
            # Giá trị mức mô-đun bị ảnh hưởng: chính nó đổi (cả khi bị xoá), hay nó dựng từ một thứ vừa đổi.
            self.gia_tri = {t for t in self.ban.gia | self.cu.gia | self.ten - self.ban.ham if self.ban.toi({t}) & self.ten} if self.ten else set()

    def neo_doi(self, neo):
        """Chỗ chứa `neo` có bị sửa không. Neo không đúng một chỗ ⇒ True, để bộ tự báo HỎNG."""
        if self.chu.count(neo) != 1:
            return True
        if not self.doi or self.ban is None:
            return self.doi
        dau = self.chu.count("\n", 0, self.chu.index(neo)) + 1
        cuoi = dau + neo.rstrip("\n").count("\n")
        cho = [n for n in self.ban.muc if min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", ()))]) <= cuoi and dau <= n.end_lineno]
        return not cho or any(_ten(n) & self.ten or _dung(n) & self.gia_tri for n in cho)


def loc(goc, tep_bo, bang, lay, tu_kiem=(), env=os.environ):
    """Gọi TRƯỚC khi chạy ca nào. `lay(mục)` → (tên, tệp đích, neo, ca đích hay tiền tố của nó trước dấu `_`), dùng chung cho `bang` và `tu_kiem`."""
    bang, tu_kiem, moc = list(bang), list(tu_kiem), env.pop(BIEN, "")   # gỡ khỏi env: ca và tiến trình con của bộ không thấy, `main` lồng nhau chạy đủ
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", moc):
            raise KhongDo(f"không có {BIEN}" if not moc else f"{BIEN} không phải SHA")
        bo, tep = TepDoi(goc, moc, tep_bo), {}
        if bo.ban.ca != bo.cu.ca:
            raise KhongDo("câu khai `CA` đổi: có thể bỏ hay thêm ca mà không sửa hàm nào")
        khung = (bo.ban.toi(t for t in KHUNG if t in bo.ban.ham) | {"main", *KHUNG}) & bo.ten
        if khung:
            raise KhongDo("khung chạy đột biến đổi: " + ", ".join(sorted(khung)))
        ten_muc = {lay(muc)[0] for muc in bang + tu_kiem}
        (hang, sinh), (hang_cu, sinh_cu) = (b.hang(ten_muc) for b in (bo.ban, bo.cu))
        muc_sinh = sinh[0] != sinh_cu[0] or bool(bo.ban.toi(sinh[1]) & bo.ten)

        def phai_chay(muc):
            ten, dich, neo, ca = lay(muc)
            if dich not in tep:
                tep[dich] = bo if dich == tep_bo else TepDoi(goc, moc, dich)
            khai = (hang[ten] != hang_cu.get(ten) or bo.ban.toi(hang[ten][1]) & bo.ten) if ten in hang else muc_sinh
            ham = {t for t in bo.ban.ham if t == ca or t.split("_")[0] == ca}
            # Ca đăng ký lúc chạy không có `def` để soi: chỉ bỏ qua được khi cả tệp bộ không đổi.
            return khai or (not ham and bo.doi) or bo.ban.toi(ham) & bo.ten or tep[dich].neo_doi(neo)

        ra, tk = ([m for m in ds if phai_chay(m)] for ds in (bang, tu_kiem))
    except (KhongDo, OSError, UnicodeError, subprocess.SubprocessError) as e:
        print(f"CHON DOT BIEN: chay du ({e})")
        return bang, None, tu_kiem
    return ra, len(bang) - len(ra), tk


def dong_tong(giet, chay, bo_qua):
    """Dòng tổng của bộ. Lượt chọn in dòng KHÁC hẳn, để không ai đọc nó thành lượt đủ."""
    return f"DOT BIEN: {giet}/{chay} bi giet dung ly do" if bo_qua is None else f"DOT BIEN CHON: {giet}/{chay} bi giet dung ly do, bo qua {bo_qua} khong bi cham"
