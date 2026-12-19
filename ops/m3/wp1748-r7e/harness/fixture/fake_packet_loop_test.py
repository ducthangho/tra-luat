"""Ban gia: hanh vi ca theo TIEN TO ten. Khong phai ma cua kho."""
import os, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
CANONICAL = HERE / "packet_loop.py"
ROOT = HERE.parents[1]


class BoQua(Exception):
    pass


class _TinDungGia(str):
    pass


def _mk(name):
    def f(c):
        if name.startswith("fail_"):
            raise AssertionError("do that")
        if name.startswith("skipos_"):
            raise BoQua("nen khong ho tro") from OSError("x")
        if name.startswith("skipno_"):
            raise BoQua("tha vo dieu kien")
        if name.startswith("na_"):
            raise AssertionError("WP1174 UNKNOWN: unsupported native operating system")
        if name.startswith("exit_"):
            raise SystemExit(3)
        if "crash_" in name:
            os._exit(9)
        if name.startswith("hang_"):
            import subprocess, sys
            subprocess.Popen([sys.executable, "-c", "import os,time;os.setsid();time.sleep(600)"])
            time.sleep(600)
    return f


BASE = ["fam_1", "fam_2"] + [f"ok_{i}" for i in range(40)] + ["target_a", "fail_a", "skipos_a", "skipno_a", "exit_a",
                                                            "na_x", "long_a"]
_EX = HERE / "fake_extra.txt"  # repo gia mang ca them qua TEP (bien moi truong bi runner loc bo)
NAMES = BASE + ([x for x in _EX.read_text().split(",") if x] if _EX.exists() else [])
CASES = [(n, _mk(n)) for n in NAMES]
MUTANTS = {"m_kill": ("ALIVE", "MUTATED", ["target_a"]), "m_weak": ("ALIVE", "STILLOK", ["ok_1"]),
           "m_anchor": ("NOT_THERE", "X", ["ok_1"])}


def chay_suite(script, tmp, chi_chay=None):
    ket = {}
    mut = "MUTATED" in Path(script).read_text(encoding="utf-8")
    for ten, fn in CASES:
        if chi_chay and ten not in chi_chay:
            continue
        try:
            if mut and ten == "target_a":
                raise AssertionError("killed: đòi rc=7")
            fn(None)
            ket[ten] = None
        except BoQua as ex:
            ket[ten] = ex if isinstance(ex.__cause__, OSError) else f"BỎ QUA không có OSError đo được: {ex}"
        except Exception as ex:  # noqa: BLE001
            ket[ten] = f"{type(ex).__name__}: {ex}"
    return ket


def main():
    if os.environ.get("FAKE_FILTER"):
        global CASES
        CASES = [c for c in CASES if c[0] != "na_x"]
    return chay_suite(CANONICAL, Path("."))


def _cap_thay_the(tim, thay):
    return [(tim, thay)]


def _phan_loai_dot_bien(ten, cap, goc, goc_test):
    return goc, False, [t for t, _ in cap if t not in goc]


def _doi_chung_khac_ho(p):
    return ("ok_2",)


def _controls1187(t, p):
    return ()


def _controls1174(t, p):
    return ()


def _phan_loai_giet(v):
    return "SONG" if v is None else "BO_QUA" if isinstance(v, BoQua) else "GIET"
