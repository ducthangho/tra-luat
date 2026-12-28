"""Kiểm output một lượt đo của wp2046 theo mục 6 đặc tả: so chuỗi nguyên văn, không dùng biểu thức chính quy.

Dùng: python3 kiem_out.py OUT RC_THUC RC_KY_VONG [--co X] [--khong X] [--dau P K] [--mau A B K]
  --co X      : L.count(X) == 1
  --co2 X     : L.count(X) == 2
  --khong X   : L.count(X) == 0
  --dau P K   : sum(l.startswith(P) for l in L) == K
  --mau A B K : số dòng l có l.startswith(A) and l.endswith(B) and len(l) > len(A)+len(B) bằng K
  --chi-lf    : toàn bộ tệp đúng một ký tự LF (output đạt của `--mot-ca`)
  --mot-dong A B : toàn bộ tệp là đúng MỘT dòng kết thúc bằng một LF: T kết thúc '\n', T[:-1] không chứa '\n' hay '\r',
                   và T[:-1] khớp mẫu A…B (output đỏ của `--mot-ca`)
In từng phép, dòng cuối `KIEM: DAT` hay `KIEM: KHONG DAT`; rc 0 hay 1. Sai cú pháp: rc 2.
"""
import sys


def main(a):
    if len(a) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        T = open(a[0], encoding="utf-8", newline="").read()
        L = T.split("\n")
        ok = [("rc", int(a[1]) == int(a[2]), f"thuc={a[1]} ky_vong={a[2]}")]
    except (OSError, ValueError) as e:
        print(f"loi doc: {e}", file=sys.stderr)
        return 2
    i = 3
    while i < len(a):
        c = a[i]
        try:
            if c == "--chi-lf":
                i += 1
                ok.append((c, T == "\n", f"do_dai={len(T)} noi_dung={T[:40]!r}"))
            elif c == "--mot-dong":
                A, B, i = a[i + 1], a[i + 2], i + 3
                d = T[:-1]
                dat = (T.endswith("\n") and "\n" not in d and "\r" not in d
                       and d.startswith(A) and d.endswith(B) and len(d) > len(A) + len(B))
                ok.append((c, dat, f"{A!r}…{B!r} do_dai={len(T)}"))
            elif c in ("--co", "--co2", "--khong"):
                x, i = a[i + 1], i + 2
                n = {"--co": 1, "--co2": 2, "--khong": 0}[c]
                ok.append((c, L.count(x) == n, f"{x!r} dem={L.count(x)} can={n}"))
            elif c == "--dau":
                p, k, i = a[i + 1], int(a[i + 2]), i + 3
                d = sum(l.startswith(p) for l in L)
                ok.append((c, d == k, f"{p!r} dem={d} can={k}"))
            elif c == "--mau":
                A, B, k, i = a[i + 1], a[i + 2], int(a[i + 3]), i + 4
                d = sum(l.startswith(A) and l.endswith(B) and len(l) > len(A) + len(B) for l in L)
                ok.append((c, d == k, f"{A!r}…{B!r} dem={d} can={k}"))
            else:
                print(f"co la: {c}", file=sys.stderr)
                return 2
        except (IndexError, ValueError):
            print(f"thieu doi so cho {c}", file=sys.stderr)
            return 2
    for ten, dat, mo_ta in ok:
        print(f"{'DAT' if dat else 'KHONG DAT'}  {ten} {mo_ta}")
    tong = all(d for _, d, _ in ok)
    print("KIEM: DAT" if tong else "KIEM: KHONG DAT")
    return 0 if tong else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
