#!/usr/bin/env python3
"""skip_c.py - nhom C cua dac ta r7 muc 5.1: danh sach skip sinh tu ly do DO DUOC o r6, doi chieu nguoc ve dong ma cua SHA.

dung: skip_c.py --repo R --r6 r6_table.tsv --key B|T --out F
Lay moi dong `lt` co nhan `skipped` tren Windows cua key trong bang r6 (ban niem phong), BO cac ly do moi truong (nhom A, D) va
moi ID da co trong danh sach AST (skip_gen.py). Voi moi ID con lai: tim trong launcher_test.py cua SHA cac lenh `return <hang chuoi>`
co gia tri DUNG BANG ly do do duoc; ID chi vao danh sach khi lenh ay nam trong chinh ham @ca cua ID, hoac trong mot ham ma ham @ca
ay GOI TRUC TIEP. Ghi dieu kien `if` bao quanh (hoac "sau vong lap" neu khong co). Khong truy duoc => khong vao danh sach (in ra)."""
import ast, json, os, subprocess, sys

MOI_TRUONG = {"KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)", "BO QUA nua jsonschema (chua cai); nua stdlib da do"}


def returns(fn):
    """[(dong, gia tri, dieu kien bao quanh gan nhat)] cua moi `return "<chuoi>"` trong ham."""
    out = []

    def walk(node, conds):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            c2 = conds
            if isinstance(ch, ast.If):
                for b in ch.body:
                    walk_one(b, conds + [ast.unparse(ch.test)])
                for b in ch.orelse:
                    walk_one(b, conds + ["not (" + ast.unparse(ch.test) + ")"])
                continue
            walk_one(ch, c2)

    def walk_one(node, conds):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            out.append((node.lineno, node.value.value, " and ".join(conds) or "(khong co if bao quanh)"))
        elif not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            walk(node, conds)
    walk(fn, [])
    return out


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(d) != {"--repo", "--r6", "--key", "--out", "--ast"}:
        raise SystemExit(2)
    repo = os.path.abspath(d["--repo"])
    sha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    src = open(os.path.join(repo, ".claude", "dev", "launcher_test.py"), encoding="utf-8").read()
    funcs = {f.name: f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef)}
    ast_ids = {(r["kind"], r["id"], r["platform"]) for r in json.load(open(d["--ast"]))["rows"]}
    rows, khong = [], []
    for line in open(d["--r6"], encoding="utf-8").read().splitlines()[1:]:
        f = line.split("\t")
        s_, key, nen, kind, i, lab, raw = f[:7]
        why = f[8].replace("\\n", "\n").replace("\\t", "\t").replace("\\\\", "\\")
        if key != d["--key"] or nen != "windows" or kind != "lt" or lab != "skipped" or (kind, i, nen) in ast_ids or why in MOI_TRUONG:
            continue
        if s_ != sha:
            raise SystemExit(f"skip_c: bang r6 cua {key} la SHA {s_}, checkout la {sha}")
        fn = funcs.get(i)
        cands = []
        if fn is not None:
            goi = {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            for ten in [i] + sorted(goi & set(funcs)):
                for ln, val, cond in returns(funcs[ten]):
                    if val == why:
                        cands.append((ten, ln, cond))
        if not cands:
            khong.append(dict(id=i, reason=why))
            continue
        ten, ln, cond = cands[0]
        rows.append(dict(kind="lt", id=i, platform="windows", file=".claude/dev/launcher_test.py", line=ln, cond=cond,
                         ham=ten, reason=why, cause=None, nguon="do_r6"))
    doc = dict(schema="wp1748_m3_skiplist_c.v1", sha=sha, rows=sorted(rows, key=lambda r: r["id"]), khong_truy_duoc=khong)
    with open(d["--out"], "wb") as f:
        f.write((json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8"))
    print(f"{d['--key']}: {len(rows)} vao danh sach; khong truy duoc {len(khong)}: {[k['id'] for k in khong]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
