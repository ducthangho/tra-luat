"""T5: chấm từng thư mục trong biên nhận `may` chạy khô. do_t5.py BIEN_NHAN.json BAN_SAO_MOI
BAN_SAO_MOI: `git clone --mirror URL` vừa tạo, không dùng gương của công cụ. Không gọi mã của don_rac.py; đo bằng thuật toán khác
(tập MỌI đối tượng commit tới được từ heads và tags, rồi hỏi thành viên). Thoát 0: đạt · 3: có kết cục sai · 4: chưa đủ để coi là đã đo · mã khác: lỗi đo, không kết luận."""
import json, os, subprocess, sys
from pathlib import Path

ENV = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")} | {"GIT_NO_REPLACE_OBJECTS": "1"}
TRUOC = {"D8.symlink", "D8.app", "D8.giu", "D8.worktree", "D8.nhieu_packet"}    # đứng trước D8.neo: không chấm
SAU = {"D8.tuoi", "D8.lon"}                                                      # đứng sau: đã qua neo


def git(d, *a):
    """Ghim đúng thư mục git `d`: không tự tìm, không leo lên kho cha."""
    return subprocess.run(["git", f"--git-dir={d}", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)


def ra(d, *a):
    r = git(d, *a)
    if r.returncode:
        raise RuntimeError(f"{d}: git {a[0]}: {r.stderr.strip()[:200]}")
    return r.stdout.split()


def thu_muc_git(p):
    """(thư mục git, có phải worktree liên kết không), tự đọc `.git`, không hỏi git."""
    d = Path(p) / ".git"
    if d.is_file():
        d = Path(p, d.read_text(encoding="utf-8").strip().removeprefix("gitdir: "))
    return d, (d / "commondir").is_file()


def do_rieng(p, may_chu):
    """None: không đọc được HEAD. Còn lại: tập đối tượng đang được trỏ tới mà máy chủ không giữ."""
    d, wt = thu_muc_git(p)
    h = git(d, "rev-parse", "--verify", "HEAD")
    if h.returncode:
        return None
    ds = ["refs/worktree", "refs/bisect", "refs/rewritten"] if wt else ["refs"]
    return {h.stdout.strip(), *ra(d, "for-each-ref", "--format=%(objectname)", *ds)} - may_chu


def cham(m, may_chu):
    tt, ma = m["trang_thai"], m["ma"]
    if ma in TRUOC and tt in ("giu", "khong_do_duoc") or not (Path(m["dich"]) / ".git").exists():
        return "khong_cham", None
    rieng = do_rieng(m["dich"], may_chu)
    if tt == "khong_do_duoc" and ma == "D8.neo":
        return ("dung" if rieng is None else "sai"), rieng
    if rieng is None:
        return "sai", rieng                                  # không đọc được mà công cụ vẫn kết luận
    if (tt, ma) == ("giu", "D8.neo"):
        return ("dung" if rieng else "sai"), rieng
    if (tt, ma) == ("se_lam", None) or tt == "giu" and ma in SAU:
        return ("sai" if rieng else "dung"), rieng
    raise RuntimeError(f"kết cục không có trong bảng: {m}")


def main():
    bn, moi = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    if bn["che_do"] != "chay_kho":
        raise RuntimeError("chỉ chấm lượt chạy khô")
    may_chu = {*ra(moi, "for-each-ref", "--format=%(objectname)", "refs/heads", "refs/tags"), *ra(moi, "rev-list", "--branches", "--tags")}
    dem = {"co_rieng": 0, "khong_rieng": 0, "sai": 0}
    for m in bn["muc"]:
        if m["loai"] == "thu_muc":
            kq, rieng = cham(m, may_chu)
            print(kq, m["dich"], m["trang_thai"], m["ma"], "" if rieng is None else f"rieng={len(rieng)}")
            dem["sai"] += kq == "sai"
            if kq == "dung" and rieng is not None:
                dem["co_rieng" if rieng else "khong_rieng"] += 1
    print(json.dumps(dem))
    return 3 if dem["sai"] else 0 if dem["co_rieng"] and dem["khong_rieng"] else 4


if __name__ == "__main__":
    sys.exit(main())
