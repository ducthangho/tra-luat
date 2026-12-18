import sys
from pathlib import Path
N_TOI_DA, NHOM_DINH = 16, ("fam_",)
CA_DAI = ("long_a",)


def nap(thu_muc=Path(__file__).resolve().parent):
    sys.path.insert(0, str(thu_muc))
    import packet_loop_test
    return packet_loop_test


def ca_dang_ky(T):
    goc, ten = T.chay_suite, []

    def chi_ghi(script, tmp, chi_chay=None):
        ten.extend(dict.fromkeys(t for t, _ in T.CASES))
        raise KeyboardInterrupt("x")
    T.chay_suite = chi_ghi
    try:
        T.main()
    except KeyboardInterrupt:
        pass
    finally:
        T.chay_suite = goc
    return ten


def chia(ten, n):
    ten = [t for t in ten if t not in CA_DAI]
    manh = [[t for t in ten if t.startswith(NHOM_DINH)]] + [[] for _ in range(n - 1)]
    for k, t in enumerate(t for t in ten if not t.startswith(NHOM_DINH)):
        manh[1 + k % (n - 1)].append(t)
    return manh
