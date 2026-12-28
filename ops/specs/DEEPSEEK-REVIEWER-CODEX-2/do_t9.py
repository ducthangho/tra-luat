#!/usr/bin/env python3
"""T9 của DEEPSEEK-REVIEWER-CODEX-2: không đột biến nào trong bảng §6 được tính GIẾT nhờ chương trình sập.

do_t9.py KHO [i/N]        đo 46 đột biến ds_* và r812_bo_h_check
do_t9.py KHO --tu-kiem    phép đo có răng không; thêm --tat-chot thì tự kiểm phải ĐỎ

Mọi thứ được đo (đột biến, ca đích, đầu vào, bộ phân hạng) nạp từ packet_loop_test.py của chính KHO. Công cụ chỉ QUAN SÁT: ghi mọi
lần chạy packet_loop.py của từng ca, rồi bác một GIẾT khi ca ấy có dấu sập mà nền không có. Dấu sập: mã thoát ngoài bảng, traceback,
KHÔNG_XÁC_ĐỊNH, tên ngoại lệ ngoài họ ValueError, hay ca chết không phải vì AssertionError. Thoát 0 chỉ khi mọi đột biến đạt.
"""
import builtins, hashlib, os, re, subprocess, sys, tempfile
from pathlib import Path
kho, *co = sys.argv[1:]
kho = str(Path(kho).resolve())
os.chdir(kho); sys.path.insert(0, kho + "/.claude/dev"); sys.argv = ["packet_loop_test.py"]
import packet_loop_test as T
TAT = "--tat-chot" in co
MA = {0, *range(2, 13)}
HO_VE = {k for k, v in vars(builtins).items() if isinstance(v, type) and issubclass(v, ValueError)} | {"JSONDecodeError", "AssertionError"}
TEN = {k for k, v in vars(builtins).items() if isinstance(v, type) and issubclass(v, Exception) and not issubclass(v, Warning)} - HO_VE
RE = re.compile(r"\b(?:" + "|".join(sorted(TEN)) + r"|[A-Z]\w*(?:Error|Exception|Expired))\b")
CO_Y = {("ds_nc_bam_ho", "TypeError")}   # ca nc_ho đòi `_nc_hop_le(["gemini"])` trả False; ném TypeError chính là hành vi sai cần bắt
nhat_ky, that = [], subprocess.run


def dau(chu):
    return {x for x in RE.findall(chu) if x not in HO_VE} | {x for x in ("KHÔNG_XÁC_ĐỊNH", "Traceback") if x in chu}


def chay(cmd, *a, **k):
    p = that(cmd, *a, **k)
    if isinstance(cmd, (list, tuple)) and any(str(x).endswith("packet_loop.py") for x in cmd[:3]):
        chu = "".join(x.decode("utf-8", "replace") if isinstance(x, bytes) else x or "" for x in (p.stdout, p.stderr))
        nhat_ky.append(({f"rc={p.returncode}"} if p.returncode not in MA else set()) | dau(chu))
    return p


subprocess.run = chay
goc, gt = T.CANONICAL.read_text(encoding="utf-8"), Path(T.__file__).read_text(encoding="utf-8")


def mot_ca(than, md, ca):
    md.mkdir()
    (md / "packet_loop.py").write_text(than, encoding="utf-8", newline="\n")
    (md / "launcher.py").write_bytes((T.HERE / "launcher.py").read_bytes())
    nhat_ky.clear()
    v = T.chay_suite(md / "packet_loop.py", md, chi_chay={ca})[ca]
    return T._phan_loai_giet(v), str(v), set().union(*nhat_ky), len(nhat_ky)


nen = {}


def do(ten, than, dich, d):
    """Trả danh sách lý do KHÔNG đạt; rỗng = mọi ca đích giết bằng hành vi."""
    xau = []
    for i, ca in enumerate(dich):
        if ca not in nen:
            nen[ca] = mot_ca(goc, d / f"nen-{ca}", ca)
            if nen[ca][0] != "SONG":
                raise SystemExit(f"nền đỏ ở {ca}: {nen[ca][1][:300]}")
        loai, v, sap, _ = mot_ca(than, d / f"{ten}-{i}", ca)
        sap = (sap | dau(v)) - nen[ca][2] - {x for t, x in CO_Y if t == ten}
        if loai != "GIET":
            xau.append(f"{ca}: {loai}")
        elif not TAT and (sap or not v.startswith("AssertionError")):
            xau.append(f"{ca}: GIẾT nhờ sập {sorted(sap)}: {v[:160]}")
    return xau


def bien(ten, tim, thay):
    than = goc
    for a, b in T._cap_thay_the(tim, thay):
        if than.count(a) != 1:
            raise SystemExit(f"{ten}: mỏ neo khớp {than.count(a)} chỗ")
        than = than.replace(a, b, 1)
    return than


with tempfile.TemporaryDirectory(prefix="t9_") as d:
    d = Path(d)
    if "--tu-kiem" in co:
        bd = "def _bieu_dien_duong(p: str, root: Path) -> set[str]:\n"
        mau = [("cu_r1", T._DS_VAI, 'if a.reviewer == "deepseek":', "ds1899_init", True),
               *((f"nem_{i}", bd, bd + f"    raise {x}\n", "ds1899_begin", True) for i, x in enumerate((
                   "KeyError('x')", "Exception('x')", "__import__('decimal').InvalidOperation('x')", "__import__('subprocess').CalledProcessError(9, 'x')"))),
               ("ngu_nghia", *T.MUTANTS["ds_init_bo_reviewer_ag"][:2], "ds1899_init", False)]
        hong = 0
        for ten, tim, thay, ca, bac in mau:
            kq = do(ten, bien(ten, tim, thay), [ca], d)
            hong += bool(kq) is not bac
            print("ok" if bool(kq) is bac else "SAI", ten, "phải bác" if bac else "phải nhận", kq, flush=True)
        print(f"tự kiểm: {len(mau) - hong}/{len(mau)}")
        sys.exit(bool(hong))
    ten = [m for m in T.MUTANTS if m.startswith("ds_") or m == "r812_bo_h_check"]
    print(f"test sha256={hashlib.sha256(gt.encode()).hexdigest()} tập={len(ten)}")
    i, n = map(int, (co[0] if co else "0/1").split("/"))
    ten, hong = ten[i::n], 0
    for m in ten:
        tim, thay, dich = T.MUTANTS[m]
        kq = do(m, bien(m, tim, thay), [x for x in dich if x.startswith("ds1899_")], d)
        hong += bool(kq)
        print("ok" if not kq else "BÁC", m, kq, flush=True)
    print(f"T9: {len(ten) - hong}/{len(ten)}")
    sys.exit(bool(hong))
