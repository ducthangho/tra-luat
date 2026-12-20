"""Chỉ dùng trên bản sao sạch của deda408, ngoài kho làm việc."""
from pathlib import Path
import subprocess
import sys

B = Path(__file__).resolve().parent
CA = "r1806_dong_fd_khi_doc_kq_nem"
DOC = "docs/GOI_AGENT_DA_NEN.md"
SKILL = ".claude/skills/cross-review/SKILL.md"
TEST = ".claude/dev/launcher_test.py"


def chen(s, moc, them):
    assert s.count(moc) == 1, moc
    return s.replace(moc, them + moc)


def bang(goc):
    a = goc.index("        try:\n            ban_ghi.update(_doc_ket_qua(")
    cu = goc[a:goc.index('    ban_ghi["log_bam_luc_utc"]', a)]
    _, doc, _, neu, dong = cu.splitlines(True)
    cac_cap = {
        "bo_try_finally_doc_kq": doc[4:] + neu[4:] + dong[4:],
        "bo_dong_trong_finally": cu.replace(neu + dong, "            pass\n"),
        "finally_thanh_except": cu.replace("finally:", "except BaseException:") + "            raise\n",
        "dong_truoc_doc": neu[4:] + dong[4:] + doc[4:],
    }
    ra = "    # M07 (#1806)\n"
    for ten, moi in cac_cap.items():
        ra += (f'    ("r1806_{ten}",\n'
               f'     ({cu!r}, {moi!r}),\n'
               f'     ["{CA}"],\n'
               '     ("posix", "khong dir_fd thi dfd_kq luon None (#1806)")),\n')
    return ra


def dung(root):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    assert root == Path(git("rev-parse", "--show-toplevel")).resolve()
    assert git("rev-parse", "HEAD") == "deda408bd3a2056063ca2eacb62d7a9d11852971"
    assert not git("status", "--porcelain") and not B.is_relative_to(root)
    doc = chen((root / DOC).read_text(), "### Neo theo *kho*, không theo đường dẫn", (B / "muc_nhap.md").read_text() + "\n")
    skill = chen((root / SKILL).read_text(), "1. **Trong phép thử #518,", (B / "skill_nhap.md").read_text() + "\n")
    test = chen((root / TEST).read_text(), "\nimport errno\n", "\nimport gc")
    test = chen(test, "def _r1695_trong(", (B / "ca_nhap.py").read_text() + "\n")
    test = chen(test, '\n    ("r1695_bo_danh_tinh",', '\n' + bang((root / ".claude/dev/launcher.py").read_text()).rstrip())
    for tep, noi_dung in [(DOC, doc), (SKILL, skill), (TEST, test)]:
        (root / tep).write_text(noi_dung, encoding="utf-8")


if __name__ == "__main__":
    dung(Path(sys.argv[1]).resolve())
