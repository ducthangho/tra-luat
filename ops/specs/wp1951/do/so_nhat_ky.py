"""python so_nhat_ky.py <nhật ký B> <nhật ký T>: phép so A4 của đặc tả wp1951, đọc hai tệp do launcher_test.py --nhat-ky ghi."""
import re, sys
def doc(p):
    s = open(p, encoding="utf-8").read(); k = re.findall(r"^<<< ra +(\d+) (\S+) -> (.*)$", s, re.M)
    if "# XONG TRON VEN" not in s or not k or len(re.findall(r"^>>> vao", s, re.M)) != len(k): sys.exit(f"{p}: nhat ky khong tron ven")
    return [(i, c, "qua" if r == "qua" else r.split(":")[0], r) for i, c, r in k]
b, t = doc(sys.argv[1]), doc(sys.argv[2]); T56 = "t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con"
if [x[:2] for x in b] != [x[:2] for x in t]: sys.exit("hai tap ca khac nhau")
loi, do = [], []
for x, y in zip(b, t):
    if x[1] == T56:
        if y[2] != "qua" or not (x[2] == "qua" or x[3] == "HONG: TinHieuChotCa: con khong chay"): loi.append((x[1], x[3], y[3]))
    elif x[2] != y[2]: loi.append((x[1], x[3], y[3]))
    elif x[2] not in ("qua", "BO QUA"): do.append((x[1], x[3], y[3]))
print(f"SO_NHAT_KY {len(b)} ca, qua o T {sum(y[2] == 'qua' for y in t)}, lech={loi}, do o ca hai={do}"); sys.exit(1 if loi else 0)
