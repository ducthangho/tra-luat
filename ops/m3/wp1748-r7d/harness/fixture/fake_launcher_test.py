"""Ban gia launcher_test: --lap-ca TEN --lan 1, hanh vi theo tien to."""
import os, sys
NAMES = os.environ.get("FAKE_LT", "lt_ok,lt_fail,lt_skip,lt_bad").split(",")


def _f(n):
    def f():
        return None
    f.__name__ = n
    return f


CA = [_f(n) for n in NAMES]


def main():
    a = sys.argv[1:]
    if a[:1] != ["--lap-ca"]:
        return 2
    n = a[1]
    if n.startswith("lt_ok"):
        print(f"  lan 1/1: qua\n\nLAP {n}: 1/1 qua, 0 bo qua, 0 hong")
        return 0
    if n.startswith("lt_skip"):
        print(f"  BO QUA {n}: shell POSIX\n  lan 1/1: BO QUA\n\nLAP {n}: 0/1 qua, 1 bo qua, 0 hong")
        return 0
    if n.startswith("lt_fail"):
        print(f"  lan 1/1: HONG\n  HONG {n}: sai\n\nLAP {n}: 0/1 qua, 0 bo qua, 1 hong")
        return 1
    print("rac")
    return 0


if __name__ == "__main__":
    sys.exit(main())
