"""Kiểm tiêu chí A1 của wp2072: ứng viên T = nền B + văn bản đã duyệt, chỉ khác ba chỗ trống ở dòng trạng thái của ADR-0072.

Dùng: python3 -B kiem.py <kho> <B> <T> <OID commit đặc tả> <spec_hash ghi trong lease> <comment.json>
  comment.json: nguyên văn `gh api repos/ducthangho/tra-luat/issues/comments/<id>` của comment ghi lời duyệt băm.
Mọi giá trị mong đợi lấy từ ngoài T: patch và đặc tả đọc từ OID đặc tả, băm từ lease, ngày và link từ comment.
Mã 0 khi mọi dòng ĐẠT; 1 khi có dòng TRƯỢT; 2 khi không đo được. Không đổi nhánh, chỉ mục hay cây làm việc; chỉ ghi vài object git tạm.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta

DAC_TA, PATCH = "ops/specs/wp2072-r3.md", "ops/specs/wp2072/van-ban.patch"
ADR = "docs/adr/0072-review-truoc-selftest-va-do-ma-nen-cho-ca-do.md"
TEP = {ADR, "docs/PROTOCOL_DA_PHIEN.md", "docs/THE_VONG_VA_REVIEW.md", "CLAUDE.md",
       ".claude/commands/gate-targeted.md", ".claude/skills/soan-spec/SKILL.md"}
KHO = "https://api.github.com/repos/ducthangho/tra-luat/issues/2072"


def git(kho, *a, vao=None, chi_muc=None):
    env = dict(os.environ, **({"GIT_INDEX_FILE": chi_muc} if chi_muc else {}))
    r = subprocess.run(["git", "-C", kho, *a], input=vao, capture_output=True, env=env)
    if r.returncode:
        raise RuntimeError(f"git {a[0]} rc={r.returncode}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main(kho, b, t, goc, bam, tep_comment):
    b, t, goc = (git(kho, "rev-parse", "--verify", x + "^{commit}").decode().strip() for x in (b, t, goc))
    dac_ta, va = (git(kho, "cat-file", "blob", f"{goc}:{x}") for x in (DAC_TA, PATCH))
    with open(tep_comment, encoding="utf-8") as f:
        c = json.load(f)
    ngay = (datetime.strptime(c["created_at"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=7)).strftime("%Y-%m-%d")
    link = f"https://github.com/ducthangho/tra-luat/issues/2072#issuecomment-{c['id']}"
    dong = [("đặc tả ở OID đã cho có đúng spec_hash của lease", sha(dac_ta) == bam, sha(dac_ta)),
            ("patch có đúng băm ghi trong đặc tả",
             dac_ta.decode("utf-8").count(f"`{PATCH}` (SHA-256 `{sha(va)}`)") == 1, sha(va)),
            ("comment duyệt: tài khoản chủ kho, đúng Issue, chưa sửa, có dòng duyệt đúng băm",
             c["user"]["login"] == "ducthangho" and c["issue_url"] == KHO and c["html_url"] == link
             and c["updated_at"] == c["created_at"]
             and re.split(r"\r?\n", c["body"]).count(f"duyet_spec_hash: wp2072 r3 {bam}") == 1, c.get("html_url"))]
    doi = {x for x in git(kho, "diff", "--no-renames", "--name-only", "-z", b, t).decode().split("\0") if x}
    dong.append(("đúng sáu tệp", doi == TEP, sorted(doi ^ TEP)))
    with tempfile.TemporaryDirectory(prefix="wp2072_") as tam:
        cm = os.path.join(tam, "chi-muc")
        git(kho, "read-tree", b, chi_muc=cm)
        git(kho, "apply", "--cached", "-", vao=va, chi_muc=cm)
        vb = git(kho, "cat-file", "blob", f":{ADR}", chi_muc=cm).decode("utf-8")
        for cho, gia in (("@NGAY@", ngay), ("@SPEC_HASH@", bam), ("@URL@", link)):
            if vb.count(cho) != 1:
                raise RuntimeError(f"patch phải có đúng một {cho}")
            vb = vb.replace(cho, gia)
        o = git(kho, "hash-object", "-w", "--stdin", vao=vb.encode("utf-8")).decode().strip()
        git(kho, "update-index", "--cacheinfo", f"100644,{o},{ADR}", chi_muc=cm)
        cay = git(kho, "write-tree", chi_muc=cm).decode().strip()
    that = git(kho, "rev-parse", t + "^{tree}").decode().strip()
    co = git(kho, "show", f"{t}:{ADR}").decode("utf-8") if ADR in doi else ""
    trang_thai = [x for x in re.split("\n", co) if x.startswith("- **Trạng thái:**")]
    dong.append(("cây của T bằng nền B cộng văn bản đã duyệt, đúng ngày, băm và link", cay == that, f"{cay} {that} {trang_thai}"))
    for ten, dat, them in dong:
        print(f"{'ĐẠT  ' if dat else 'TRƯỢT'} {ten}" + ("" if dat else f": {them}"))
    print(f"KET QUA: {'DAT' if all(x[1] for x in dong) else 'TRUOT'} B={b} T={t} tree={that}")
    return 0 if all(x[1] for x in dong) else 1


if __name__ == "__main__":
    if len(sys.argv) != 7:
        print(__doc__)
        raise SystemExit(2)
    try:
        raise SystemExit(main(*sys.argv[1:]))
    except (RuntimeError, OSError, ValueError, KeyError, TypeError) as e:
        print(f"KHÔNG ĐO ĐƯỢC: {type(e).__name__}: {e}")
        raise SystemExit(2)
