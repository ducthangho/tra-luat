"""Tep mau cho skip_gen.launcher (khong chay)."""
LA_WINDOWS = False


def ca(f):
    return f


@ca
def a_win():
    if LA_WINDOWS:
        return "BO QUA shell POSIX"


@ca
def b_posix():
    if not LA_WINDOWS:
        return "chi Windows"


@ca
def c_linux():
    if platform.system() != "Linux":  # noqa: F821
        return "can /proc"


@ca
def d_khong_skip():
    if LA_WINDOWS:
        x = 1
    return None
