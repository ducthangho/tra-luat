"""Áp từng đột biến trong dot-bien.json lên bản sao tạm của supervisor.rs rồi chạy đúng ca đích.

python dot-bien.py <thư mục rust của skill> <thư mục làm việc> [-j 4] [--chi <một phần tên>] [--ghi <tệp kết quả>]

Một đột biến chỉ tính là bị bắt khi ca đích đỏ ở đúng phép so ghi trong `phep_so` (đầu dòng mã nơi ca hoảng loạn).
Không biên dịch được, mẫu không khớp đúng một chỗ, hay đỏ ở chỗ khác đều là KHÔNG ĐẠT. Dòng cuối: số đạt / tổng số.
"""
import argparse, json, os, queue, re, shutil, signal, subprocess, sys, tempfile, threading
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("rust", type=Path)
ap.add_argument("lam", type=Path)
ap.add_argument("-j", type=int, default=4)
ap.add_argument("--chi", default="")
ap.add_argument("--ghi", type=Path)
o = ap.parse_args()
TEP = "dkmt-hostd/src/supervisor.rs"
goc = (o.rust / TEP).read_text("utf-8")
cat = goc.index("#[cfg(test)]\nmod tests")
M = [m for m in json.loads(Path(__file__).with_suffix(".json").read_text("utf-8")) if o.chi in m["ten"]]
assert len({m["ten"] for m in M}) == len(M), "trùng tên đột biến"
viec, ket_qua, khoa = queue.Queue(), {}, threading.Lock()
for m in M:
    viec.put(m)


def chay(cay, dich, ca):
    # Ra tệp, không qua ống: ca bị đột biến có thể bỏ lại tiến trình con giữ ống. Xong thì tắt cả nhóm của lượt này.
    with tempfile.TemporaryFile() as f:
        p = subprocess.Popen(["cargo", "+1.83.0", "test", "--locked", "--offline", f"supervisor::tests::{ca}"], cwd=cay / "dkmt-hostd",
                             stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True,
                             env={**os.environ, "CARGO_TARGET_DIR": str(dich)})
        try:
            p.wait(300)
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
        f.seek(0)
        return p.returncode, f.read().decode("utf-8", "replace")


def cham(m, cay, dich):
    ma = goc[:cat]
    for i, (cu, moi) in enumerate(m["thay"]):
        if ma.count(cu) != 1 or cu == moi:
            return "MẪU SAI", f"{ma.count(cu)} chỗ khớp"
        ma = ma.replace(cu, moi, 1)
    ma += goc[cat:]
    (cay / TEP).write_text(ma, "utf-8")
    rc, ra = chay(cay, dich, m["ca"] + "_")
    if "could not compile" in ra:
        return "KHÔNG BIÊN DỊCH", " ".join(re.findall(r"^error.*", ra, re.M)[:2])
    dong = re.findall(rf"thread 'supervisor::tests::{m['ca']}_\w*'(?: \(\d+\))? panicked at src/supervisor\.rs:(\d+)", ra)
    if rc == 0 or not dong or not re.search(rf"^test supervisor::tests::{m['ca']}_\w* \.\.\. FAILED", ra, re.M):
        return "SỐNG", f"rc={rc}"
    # một nhóm có thể gồm nhiều ca chạy song song, thứ tự hoảng loạn không cố định
    cho = {d: ma.split("\n")[int(d) - 1].strip() for d in dong}
    dung = [f"{d}: {c[:160]}" for d, c in cho.items() if m["phep_so"] and c.startswith(m["phep_so"])]
    return ("GIẾT", dung[0]) if dung else ("SAI CHỖ", " / ".join(f"{d}: {c[:110]}" for d, c in cho.items()))


def tho(so):
    cay, dich = o.lam / f"cay{so}", o.lam / f"dich{so}"
    shutil.copytree(o.rust, cay, ignore=shutil.ignore_patterns("target"), dirs_exist_ok=True)
    while True:
        try:
            m = viec.get_nowait()
        except queue.Empty:
            return
        try:
            kq = cham(m, cay, dich)
        except Exception as e:
            kq = ("LỖI", repr(e))
        with khoa:
            ket_qua[m["ten"]] = kq
            print(len(ket_qua), kq[0], "|", m["ten"], "|", m["ca"], "|", kq[1], flush=True)


nen = o.lam / "cay0"
shutil.copytree(o.rust, nen, ignore=shutil.ignore_patterns("target"), dirs_exist_ok=True)
(nen / TEP).write_text(goc, "utf-8")  # copytree giữ giờ sửa cũ, cargo sẽ dùng lại bản dựng của đột biến lượt trước
rc, ra = chay(nen, o.lam / "dich0", "")
if rc or "0 failed" not in ra:
    sys.exit("NỀN ĐỎ, không đo đột biến:\n" + ra[-3000:])
luong = [threading.Thread(target=tho, args=(i,)) for i in range(o.j)]
[t.start() for t in luong]
[t.join() for t in luong]
dat = sum(k[0] == "GIẾT" for k in ket_qua.values())
dong = [f"{ket_qua[m['ten']][0]} | {m['ten']} | {m['ca']} | {ket_qua[m['ten']][1]}" for m in M] + [f"{dat}/{len(M)}"]
if o.ghi:
    o.ghi.write_text("\n".join(dong) + "\n", "utf-8")
print(dong[-1])
sys.exit(dat != len(M) or not M)
