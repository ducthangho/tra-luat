"""Rào nhắc trước push (INV-24): mỗi nhánh khác master chỉ được đẩy khi phiên đã ghi, cho đúng SHA, vì sao nó được đẩy.

  ghi --run-dir <thư mục>   lượt review của launcher trên đúng SHA, kết thúc bằng approve
  ghi --ly-do '<lý do>'     mọi trường hợp khác: người review, chủ kho miễn, nhánh sổ sách...; chép nguyên văn, KHÔNG kiểm
  kiem <sha>                pre-push gọi; không có hồ sơ hợp lệ => rc 1
  bat                       đặt core.hooksPath=.githooks khi chưa có giá trị

Rào chống QUÊN, không chống cố ý. Hồ sơ là ghi chú tại máy, không phải bằng chứng cho K4, không cấp quyền và không miễn luật nào.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

SCHEMA = "truoc_push.v1"
HO = ("anthropic_claude", "openai_codex", "google_antigravity")


class Chan(Exception):
    """Một điều kiện không đạt hoặc không đo được."""


def git(*a):
    r = subprocess.run(["git", *a], capture_output=True)
    if r.returncode:
        raise Chan(f"KHONG DO DUOC: git {a[0]} rc={r.returncode}: {r.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    return r.stdout.decode("utf-8", "surrogateescape").strip()


def tep_ho_so(sha):
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "tra-luat" / "truoc-push" / f"{sha}.json"


def kiem(sha):
    tep = tep_ho_so(sha)
    if not tep.exists():
        lenh = f"python .githooks/duyet_truoc_push.py ghi --sha {sha}"
        raise Chan(f"thieu ho so cho SHA {sha}. Review offline approve xong moi push (ADR-0060 M12).\n"
                   f"  da approve : {lenh} --run-dir <thu muc luot launcher>\n  truong hop khac: {lenh} --ly-do '<vi sao duoc day>'")
    d = json.loads(tep.read_text(encoding="utf-8"))
    if (d["schema"], d["sha"]) != (SCHEMA, sha):
        raise Chan("ho so khong khop schema/SHA")
    if d["nguon"] not in ("review", "ly_do") or not d["chi_tiet"].strip():
        raise Chan("ho so khong co nguon hop le")
    return f"{d['nguon']}: {d['chi_tiet']}"


def doc_review(thu_muc, sha):
    r = json.loads((thu_muc / "run.json").read_text(encoding="utf-8"))
    if r["head"] != sha:
        raise Chan(f"luot review tren SHA khac: {r['head']}")
    if r["trang_thai"] != "xong" or type(r["ma_thoat"]) is not int or r["ma_thoat"] != 0:
        raise Chan("luot review chua xong hoac rc khac 0")
    if r["provider"] not in HO:
        raise Chan(f"provider {r['provider']!r} khong phai reviewer may")
    b = (thu_muc / "stdout.log").read_bytes()
    if hashlib.sha256(b).hexdigest() != r["stdout_sha256"]:
        raise Chan("stdout.log khong khop bam trong run.json")
    if [x for x in b.decode("utf-8").splitlines() if x.strip()][-1:] != ["KET_LUAN: approve"]:
        raise Chan("dong cuoi cua review khong phai KET_LUAN: approve")
    return f"{r['provider']} run {r['run_id']} stdout {r['stdout_sha256']}"


def ghi(sha, run_dir, ly_do):
    sha = git("rev-parse", "--verify", sha + "^{commit}")
    chi_tiet = doc_review(Path(run_dir), sha) if run_dir else ly_do
    if not chi_tiet.strip():
        raise Chan("--ly-do rong")
    tep = tep_ho_so(sha)
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_suffix(f".{os.getpid()}.tmp")
    tam.write_text(json.dumps({"schema": SCHEMA, "sha": sha, "nguon": "review" if run_dir else "ly_do", "chi_tiet": chi_tiet}, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tam, tep)
    return f"da ghi {tep}"


def bat():
    r = subprocess.run(["git", "config", "-z", "--get", "core.hooksPath"], capture_output=True)
    if r.returncode not in (0, 1):   # 1 = chưa có khoá; mã khác = không đọc được, KHÔNG phải chưa đặt
        raise Chan(f"KHONG DO DUOC core.hooksPath: git config rc={r.returncode}: {r.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    co = r.stdout.decode("utf-8", "surrogateescape").removesuffix("\0")   # nguyên văn: khoảng trắng là một phần của đường dẫn
    if co:
        return "da bat" if co == ".githooks" else f"CANH BAO: core.hooksPath={co!r}, giu nguyen"
    git("config", "--local", "core.hooksPath", ".githooks")
    return "vua bat core.hooksPath=.githooks"


def main(argv=None):
    p = argparse.ArgumentParser(description="Rao nhac truoc push (INV-24)")
    s = p.add_subparsers(dest="viec", required=True)
    s.add_parser("bat")
    s.add_parser("kiem").add_argument("sha")
    g = s.add_parser("ghi")
    g.add_argument("--sha", default="HEAD")
    n = g.add_mutually_exclusive_group(required=True)
    n.add_argument("--run-dir", help="thu muc luot review cua launcher (co run.json, stdout.log), dong cuoi KET_LUAN: approve")
    n.add_argument("--ly-do", help="vi sao SHA nay duoc day khi khong co luot review ay; chep nguyen van, khong kiem")
    a = p.parse_args(argv)
    try:
        print("truoc-push: " + (bat() if a.viec == "bat" else kiem(a.sha) if a.viec == "kiem" else ghi(a.sha, a.run_dir, a.ly_do)))
        return 0
    except Exception as e:   # mọi lỗi đều chặn; không để traceback thay cho lý do
        print(f"truoc-push CHAN: {e if isinstance(e, Chan) else f'KHONG DO DUOC ({type(e).__name__}: {e})'}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for _l in (sys.stdout, sys.stderr):
        _l.reconfigure(encoding="utf-8", errors="backslashreplace")
    raise SystemExit(main())
