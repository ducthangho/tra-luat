#!/usr/bin/env python3
"""Phép đo của tiêu chí N14 (wp1610 r2): `packet_loop.py` tại H chỉ khác nền ở đúng những chỗ đặc tả cho phép.

Dùng: kiem_n14.py --nen <packet_loop.py tại nền> --h <packet_loop.py tại H>
In mỗi vi phạm một dòng `N14 …`; không vi phạm thì in `N14: ĐẠT …`. Thoát 0 đạt · 1 có vi phạm · 2 không đọc được.

(a) Mỗi tên được gắn ở mức module của nền được gắn ĐÚNG số lần ấy tại H (chặn một định nghĩa thứ hai đè lên định nghĩa cũ).
(b) Mọi nút mức module của nền, trừ năm hàm ở (c) và (d), có mặt tại H với `ast.dump` không đổi và theo đúng thứ tự cũ.
(c) `_dk`, `cmd_kiem_merge`, `cmd_kiem_dong_wp`, `_d2b`: sau khi GỠ PHẦN SỔ (bỏ các câu lệnh `thieu.xet(…)` và `thieu.dong()`,
    bỏ nhánh `else` và khối `if ten:` chỉ còn rỗng sau khi bỏ, đổi `_SoChot("…")` thành `[]`) thì `ast.dump` bằng nền.
(d) `build_parser`: sau khi đổi literal help của `kiem-merge` về chuỗi của nền, mọi câu lệnh của nền còn nguyên và đúng thứ tự;
    các câu lệnh thêm chỉ là khối của đúng một `add_parser("chot-khop-ma", …)` (phép gán ấy, rồi `add_argument`/`set_defaults`
    trên chính biến ấy).
(e) Tên mới ở mức module chỉ gồm `CHOT_CONG`, `_SoChot`, `cmd_chot_khop_ma` và các tên mở bằng `_ckm_` hoặc `CKM_`.
"""
import argparse
import ast
import collections
import sys
from pathlib import Path

HAM_SO = ("_dk", "cmd_kiem_merge", "cmd_kiem_dong_wp", "_d2b")
PARSER = "build_parser"
HELP_NEN, HELP_H = "(K0–K7, không state)", "(K0–K7 và K2b, không state)"
TEN_MOI = {"CHOT_CONG", "_SoChot", "cmd_chot_khop_ma"}


def ten_gan(n):
    """Các tên mà một câu lệnh mức module gắn."""
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [n.name]
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        return [(a.asname or a.name).split(".")[0] for a in n.names]
    dich = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, (ast.AnnAssign, ast.AugAssign)) else []
    return [x.id for d in dich for x in ast.walk(d) if isinstance(x, ast.Name)]


def la_so(c):
    return (isinstance(c, ast.Expr) and isinstance(c.value, ast.Call) and isinstance(c.value.func, ast.Attribute)
            and isinstance(c.value.func.value, ast.Name) and c.value.func.value.id == "thieu" and c.value.func.attr in ("xet", "dong"))


class GoSo(ast.NodeTransformer):
    def _than(self, ds):
        return [x for x in (self.visit(c) for c in ds if not la_so(c)) if x is not None]

    def generic_visit(self, n):
        for truong in ("body", "orelse", "finalbody"):
            if isinstance(getattr(n, truong, None), list):
                setattr(n, truong, self._than(getattr(n, truong)))
        for truong, gt in ast.iter_fields(n):
            if truong in ("body", "orelse", "finalbody"):
                continue
            if isinstance(gt, list):
                setattr(n, truong, [self.visit(x) if isinstance(x, ast.AST) else x for x in gt])
            elif isinstance(gt, ast.AST):
                setattr(n, truong, self.visit(gt))
        if isinstance(n, ast.If) and not n.body and not n.orelse:
            return None
        return n

    def visit_Call(self, n):
        self.generic_visit(n)
        if isinstance(n.func, ast.Name) and n.func.id == "_SoChot":
            return ast.List(elts=[], ctx=ast.Load())
        return n


def dump(n):
    return ast.dump(n, include_attributes=False)


def kiem(nen: str, h: str):
    loi = []
    cn, ch = ast.parse(nen), ast.parse(h)
    dn, dh = collections.Counter(t for n in cn.body for t in ten_gan(n)), collections.Counter(t for n in ch.body for t in ten_gan(n))
    loi += [f"N14(a) tên `{t}` được gắn {dh[t]} lần tại H, {dn[t]} lần tại nền" for t in sorted(dn) if dh[t] != dn[t]]
    loi += [f"N14(e) tên mới ngoài danh sách cho phép: `{t}`" for t in sorted(set(dh) - set(dn)) if t not in TEN_MOI and not t.startswith(("_ckm_", "CKM_"))]
    dac_biet = set(HAM_SO) | {PARSER}
    thuong = lambda c: [dump(n) for n in c.body if not (isinstance(n, ast.FunctionDef) and n.name in dac_biet)]  # noqa: E731
    con, vi_tri = thuong(ch), 0
    for i, d in enumerate(thuong(cn)):
        try:
            vi_tri = con.index(d, vi_tri) + 1
        except ValueError:
            loi.append(f"N14(b) nút mức module thứ {i} của nền không còn nguyên tại H (hoặc sai thứ tự)")
    ham = lambda c: {n.name: n for n in c.body if isinstance(n, ast.FunctionDef)}  # noqa: E731
    hn, hh = ham(cn), ham(ch)
    for t in HAM_SO:
        if t in hn and t in hh and dump(GoSo().visit(ast.parse(ast.unparse(hh[t])).body[0])) != dump(ast.parse(ast.unparse(hn[t])).body[0]):
            loi.append(f"N14(c) `{t}` khác nền ở chỗ ngoài phần sổ")
    if PARSER in hn and PARSER in hh:
        ph = ast.parse(ast.unparse(hh[PARSER]).replace(HELP_H, HELP_NEN)).body[0]
        con, vi_tri, giu = [dump(c) for c in ph.body], 0, set()
        for i, d in enumerate(dump(c) for c in ast.parse(ast.unparse(hn[PARSER])).body[0].body):
            try:
                vi_tri = con.index(d, vi_tri) + 1
                giu.add(vi_tri - 1)
            except ValueError:
                loi.append(f"N14(d) câu lệnh thứ {i} của `{PARSER}` tại nền không còn nguyên tại H")
        them, bien, so_ap = [c for i, c in enumerate(ph.body) if i not in giu], None, 0
        for c in them:
            goi = c.value if isinstance(c, (ast.Assign, ast.Expr)) and isinstance(c.value, ast.Call) and isinstance(c.value.func, ast.Attribute) else None
            if (isinstance(c, ast.Assign) and goi is not None and goi.func.attr == "add_parser" and goi.args and isinstance(goi.args[0], ast.Constant)
                    and goi.args[0].value == "chot-khop-ma" and len(c.targets) == 1 and isinstance(c.targets[0], ast.Name)):
                bien, so_ap = c.targets[0].id, so_ap + 1
            elif not (isinstance(c, ast.Expr) and goi is not None and goi.func.attr in ("add_argument", "set_defaults") and isinstance(goi.func.value, ast.Name) and goi.func.value.id == bien):
                loi.append(f"N14(d) câu lệnh thêm trong `{PARSER}` không thuộc khối của `chot-khop-ma`: {ast.unparse(c)[:80]}")
        if so_ap != 1:
            loi.append(f"N14(d) `{PARSER}` phải thêm đúng một add_parser(\"chot-khop-ma\"), thấy {so_ap}")
    return loi


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--nen", required=True)
    ap.add_argument("--h", required=True)
    a = ap.parse_args()
    try:
        loi = kiem(Path(a.nen).read_bytes().decode("utf-8"), Path(a.h).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as ex:
        print(f"N14: KHÔNG ĐO ĐƯỢC: {type(ex).__name__}: {ex}", file=sys.stderr)
        return 2
    for x in loi:
        print(x)
    if not loi:
        print("N14: ĐẠT — tên cũ gắn đúng số lần, nút cũ nguyên vẹn, bốn hàm cổng chỉ khác phần sổ, build_parser chỉ thêm khối chot-khop-ma")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
