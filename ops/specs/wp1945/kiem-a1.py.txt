#!/usr/bin/env python3
"""A1 của wp1945: cây của T phải đúng bằng cây dựng từ B cộng bản vá đã đóng băng.

Dùng, từ trong checkout: python3 -I kiem-a1.py <B> <T>   (OID commit đủ 40 ký tự)
Mã thoát: 0 = đạt · 1 = T sai nội dung · 2 = không đo được (không phải kết luận về T).
Mọi biến GIT_* của người gọi bị bỏ, phép đọc không dùng pathspec và không qua replace ref.
"""
import hashlib, os, pathlib, re, subprocess, sys, tempfile

VA = pathlib.Path(__file__).resolve().with_name("noi-dung.patch")
VA_SHA256 = "011bdd11e42ddaa57ef91b2b66e559d172e044637d08166af64c4ca472dd6988"
TEP = {  # đường dẫn: (blob ở B, blob ở T); mode là 100644 ở cả hai
    "docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md":
        ("de3fb16e64fdd288ef9faa79e26f7ae082d5627c", "ff98d71d796cc38055e95bbb673d7d20eddf47ef"),
    "ops/don_rac.py":
        ("d33606731bb91fcec93b75ae3a55c96edc055c96", "c0f3a3952c790909ae5fadfff800106139cf9e22"),
    "ops/don_rac_test.py":
        ("967d90888dfeb2b25578809bf69a34a589447255", "186bae44145a366ecd36fe0133f05bee59df7849"),
}


class KhongDo(Exception):
    pass


def git(*lenh, vao=b"", index=None, cwd=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    if index:
        env["GIT_INDEX_FILE"] = index
    r = subprocess.run(["git", "-c", "core.useReplaceRefs=false", *lenh], input=vao, capture_output=True, env=env, cwd=cwd)
    if r.returncode:
        raise KhongDo(f"git {lenh[0]} rc={r.returncode}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def muc(goc, commit):
    ra = {}
    for dong in git("ls-tree", "-r", "-z", commit, cwd=goc).split(b"\0")[:-1]:
        dau, ten = dong.split(b"\t", 1)
        ra[ten.decode("utf-8", "surrogateescape")] = dau.decode()
    return {t: ra.get(t) for t in TEP}


def kiem(b, t):
    if not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in (b, t)):
        raise KhongDo("B va T phai la OID du 40 ky tu")
    va = VA.read_bytes()
    if hashlib.sha256(va).hexdigest() != VA_SHA256:
        raise KhongDo("ban va sai sha256")
    goc = git("rev-parse", "--show-toplevel").decode("utf-8", "surrogateescape").rstrip("\r\n")
    for x in (b, t):
        if git("cat-file", "-t", x, cwd=goc).strip() != b"commit":
            raise KhongDo(f"{x} khong phai commit")
    if muc(goc, b) != {k: f"100644 blob {v[0]}" for k, v in TEP.items()}:
        raise KhongDo("ba tep o B khong dung blob nen")
    with tempfile.TemporaryDirectory() as tam:
        ix = os.path.join(tam, "index")
        git("read-tree", b, index=ix, cwd=goc)
        git("-c", "apply.ignoreWhitespace=no", "apply", "--cached", "--whitespace=nowarn", "-", vao=va, index=ix, cwd=goc)
        mong = git("write-tree", index=ix, cwd=goc).strip()
    co = git("rev-parse", "--verify", t + "^{tree}", cwd=goc).strip()
    loi = [f"{k}: {m}" for k, m in muc(goc, t).items() if m != f"100644 blob {TEP[k][1]}"]
    if co != mong:
        loi.insert(0, f"cay {co.decode()} khac cay mong doi {mong.decode()}")
    return loi, co.decode()


if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise KhongDo("can dung hai doi so: B T")
        loi, cay = kiem(sys.argv[1], sys.argv[2])
    except (KhongDo, OSError, ValueError) as e:
        print(ascii(f"A1 KHONG DO DUOC: {e}")[1:-1])
        sys.exit(2)
    print(ascii("A1 DO: " + "; ".join(loi))[1:-1] if loi else f"A1 DAT {cay}")
    sys.exit(1 if loi else 0)
