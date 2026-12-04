"""Driver ngoài kho — rà các câu lệnh MỨC MODULE (chạy lúc import) có thể sửa trạng thái toàn cục của tiến trình: gán thuộc tính/chỉ mục lên đối tượng
ngoài module (`tempfile.tempdir = …`, `os.environ[…] = …`, `sys.path…`), lời gọi trần (`os.chdir(…)`, `sys.path.insert(…)`, `atexit.register(…)`,
`x.reconfigure(…)`), kể cả trong `for`/`if`/`with`/`try` mức module. Không đi vào thân def/class.
  ra_trang_thai_luc_nap.py <tệp .py>…"""
import ast, sys
from pathlib import Path


def duyet(nut, ra):
    for n in nut:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            dich = n.targets if isinstance(n, ast.Assign) else [n.target]
            for d in dich:
                for x in ast.walk(d):
                    if isinstance(x, (ast.Attribute, ast.Subscript)):
                        ra.append((n.lineno, "GAN", ast.unparse(n)[:150])); break
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            ra.append((n.lineno, "GOI", ast.unparse(n)[:150]))
        for truong in ("body", "orelse", "finalbody", "handlers"):
            con = getattr(n, truong, None)
            if con:
                duyet([c for h in con for c in (h.body if isinstance(h, ast.ExceptHandler) else [h])], ra)


for tep in sys.argv[1:]:
    ra = []; duyet(ast.parse(Path(tep).read_text(encoding="utf-8")).body, ra)
    print(f"== {tep}: {len(ra)} câu lệnh mức module có thể đụng trạng thái ngoài module")
    for dong, loai, ma in ra:
        print(f"  {dong}\t{loai}\t{ma}")
