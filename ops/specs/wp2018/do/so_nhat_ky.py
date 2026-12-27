"""python so_nhat_ky.py <nhật ký B> <nhật ký T>: phép so trọn bộ ở A2 của đặc tả wp2018, đọc hai tệp do launcher_test.py --nhat-ky ghi. rc 0 khi hai nhật ký trọn vẹn, từng ca cùng kết quả nguyên văn, và T không có ca đỏ."""
import re, sys
def doc(p):
    s = open(p, encoding="utf-8").read(); k = re.findall(r"^<<< ra +(\d+) (\S+) -> (.*)$", s, re.M)
    if "# XONG TRON VEN" not in s or not k or len(re.findall(r"^>>> vao", s, re.M)) != len(k): sys.exit(f"{p}: nhat ky khong tron ven")
    return [(i, c, "qua" if r == "qua" else r.split(":")[0], r) for i, c, r in k]
b, t = doc(sys.argv[1]), doc(sys.argv[2])
if [x[:2] for x in b] != [x[:2] for x in t]: sys.exit("hai tap ca khac nhau")
lech = [(x[1], x[3], y[3]) for x, y in zip(b, t) if x[3] != y[3]]; do = [y[1:] for y in t if y[2] not in ("qua", "BO QUA")]
print(f"SO_NHAT_KY {len(t)} ca, qua {sum(y[2] == 'qua' for y in t)}, bo qua {[y[1] for y in t if y[2] == 'BO QUA']}, lech={lech}, do o T={do}"); sys.exit(1 if lech or do else 0)
