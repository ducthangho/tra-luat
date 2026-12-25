"""Chạy trọn bộ ca trên một máy Windows cho #1902 §6.7 và chấm ngay từng lượt. Không có danh sách miễn.

python chay.py <thư mục CHƯA có> <số lượt> <dkmt-hostd test.exe> <sha256> <dkmt-router test.exe> <sha256>
python chay.py --tu-kiem

`KET-QUA.txt` luôn mang câu đúng ở thời điểm ấy: CHƯA ĐO từ đầu, KHÔNG ĐẠT ngay khi thấy một ca đỏ hay một lượt
sai, ĐẠT chỉ khi mọi lượt đã xong và sạch. Chương trình này bị tắt giữa chừng thì câu trong tệp vẫn đúng.
"""
import hashlib, re, subprocess, sys, tempfile, time
from pathlib import Path

TONG = r"test result: ok\. (\d+) passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in [\d.]+s"


def chay(ra, luot, crate, in_ra=print):
    """`crate`: {tên: lệnh}. Trả câu cuối cùng."""
    ra.mkdir(parents=True)
    kq, loi = ra / "KET-QUA.txt", []

    def ghi(cau):
        kq.write_text("\n".join([cau, *loi]) + "\n", "utf-8")
        return cau

    def hong(vi_sao):
        loi.append(vi_sao)
        in_ra(ghi("KHÔNG ĐẠT"), vi_sao, flush=True)

    ghi("CHƯA ĐO")
    if luot < 1:
        hong(f"số lượt {luot}")
    so_ca = {}
    for ten, lenh in crate.items():
        r = subprocess.run([*lenh, "--list"], stdin=subprocess.DEVNULL, capture_output=True)
        (ra / f"{ten}.list").write_bytes(r.stdout)
        so_ca[ten] = sorted(x.decode() for x in re.findall(rb"(?m)^(\S+): test\r?$", r.stdout))
        if r.returncode or not so_ca[ten]:
            hong(f"{ten} --list: rc={r.returncode}, {len(so_ca[ten])} ca")
    if loi:
        return "KHÔNG ĐẠT"
    for i in range(1, luot + 1):
        for ten, lenh in crate.items():
            la = f"{ten}-{i:02d}"
            with open(ra / f"{la}.log", "wb") as log, open(ra / f"{la}.err", "wb") as err:
                p = subprocess.Popen(lenh, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err)
                cuoi, tong, xanh = "", 0, []
                for dong in p.stdout:
                    log.write(dong)
                    log.flush()
                    chu = dong.decode("utf-8", "replace").strip()
                    cuoi = chu or cuoi
                    tong += chu.startswith("test result:")
                    xanh += re.findall(r"^test (\S+)(?: - should panic)? \.\.\. ok$", chu)
                    if chu.startswith("test ") and chu.endswith("FAILED"):
                        hong(f"{la}: {chu}")
                rc = p.wait()
            dat = re.fullmatch(TONG, cuoi)
            if rc or not dat or int(dat[1]) != len(so_ca[ten]) or tong != 1 or sorted(xanh) != so_ca[ten]:
                hong(f"{la}: rc={rc}, {len(xanh)}/{len(so_ca[ten])} ca xanh, {tong} dòng tổng, dòng cuối: {cuoi}")
            in_ra(time.strftime("%H:%M:%SZ", time.gmtime()), la, "rc", rc, cuoi, flush=True)
    return ghi("KHÔNG ĐẠT" if loi else "ĐẠT")


GIA = '''import os, sys, time
from pathlib import Path
kieu, dem = sys.argv[1], Path(__file__).with_suffix(".dem")
if "--list" in sys.argv:
    print("" if kieu == "rong" else "a::x: test\\nb::y: test\\n"); sys.exit(101 if kieu == "list_hong" else 0)
n = int(dem.read_text()) + 1 if dem.exists() else 1; dem.write_text(str(n))
tong = lambda k=2, f=0, i=0, m=0, l=0: print(f"test result: {'FAILED' if f else 'ok'}. {k} passed; {f} failed; {i} ignored; {m} measured; {l} filtered out; finished in 0.10s", flush=True)
print("running 2 tests"); print("test a::x ... ok", flush=True)
print("thread 'ben-canh' panicked at src/bridge.rs", file=sys.stderr)
if n != 2 or kieu in ("sach", "rong", "list_hong"): print("test b::y ... ok"); tong(0 if kieu == "rong" else 2); sys.exit(0)
if kieu == "do": print("test b::y ... FAILED"); tong(1, 1); sys.exit(101)
if kieu == "do_roi_treo": print("test b::y ... FAILED", flush=True); time.sleep(60)
if kieu == "treo": time.sleep(60)
if kieu == "do_roi_ok": print("test b::y ... FAILED"); print("test b::y ... ok"); tong(); sys.exit(0)
if kieu == "rc": print("test b::y ... ok"); tong(); sys.exit(3)
if kieu == "chet": sys.stdout.flush(); os._exit(7)
if kieu == "khong_tong": print("test b::y ... ok"); sys.exit(0)
if kieu == "khong_ca": tong(0); sys.exit(0)
if kieu == "hai_tong": print("test b::y ... ok"); tong(1, 1); tong(); sys.exit(0)
if kieu == "trung_ten": print("test a::x ... ok"); tong(); sys.exit(0)
if kieu == "loc": tong(1, l=1); sys.exit(0)
if kieu == "bo_qua": tong(1, i=1); sys.exit(0)
if kieu == "do_toc": tong(2, m=1); sys.exit(0)
'''


def tu_kiem():
    muon = {"sach": "ĐẠT", "treo": "CHƯA ĐO"}
    kieu = "sach rong list_hong do do_roi_treo treo do_roi_ok rc chet khong_tong khong_ca loc bo_qua do_toc hai_tong trung_ten khong_luot".split()
    sai = []
    for k in kieu:
        for cho in ("dkmt-hostd", "dkmt-router"):
            goc = Path(tempfile.mkdtemp())
            lenh = {}
            for c in ("dkmt-hostd", "dkmt-router"):
                (goc / f"{c}.py").write_text(GIA, "utf-8")
                lenh[c] = [sys.executable, str(goc / f"{c}.py"), k if c == cho else "sach"]
            if "treo" in k:  # chính chương trình chạy bị tắt giữa chừng
                ma = f"import sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); import chay, pathlib; chay.chay(pathlib.Path({str(goc / 'ra')!r}), 3, {lenh!r})"
                p = subprocess.Popen([sys.executable, "-B", "-c", ma], stdout=subprocess.DEVNULL)
                time.sleep(4)
                p.kill()
                p.wait()
            else:
                chay(goc / "ra", 0 if k == "khong_luot" else 3, lenh, lambda *a, **b: None)
            co = (goc / "ra" / "KET-QUA.txt").read_text("utf-8").splitlines()[0]
            if co != muon.get(k, "KHÔNG ĐẠT"):
                sai.append(f"{cho} {k}: {co}")
    print(f"tự kiểm {2 * len(kieu) - len(sai)}/{2 * len(kieu)}", *sai, sep="\n  ")
    return bool(sai)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--tu-kiem"]:
        sys.exit(tu_kiem())
    ra, luot, hostd, bam_h, router, bam_r = sys.argv[1:]
    for tep, bam in ((hostd, bam_h), (router, bam_r)):
        if hashlib.sha256(Path(tep).read_bytes()).hexdigest() != bam.lower():
            sys.exit(f"băm lệch: {tep}")
    sys.exit(chay(Path(ra), int(luot), {"dkmt-hostd": [hostd], "dkmt-router": [router]}) != "ĐẠT")
