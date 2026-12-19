import difflib
s = open(r"C:\tl-win\s1748m3b4.py", encoding="utf-8").read()
for a, b in [("suat -4 (r35, MCR-1642-36)", "suat -5 (r36, MCR-1642-37)"), ("run4-B", "run5-B"), (r'R + r"\run4"', r'R + r"\run5"'),
             (r'R + r"\run4-ghep"', r'R + r"\run5-ghep"'), ("clock_start_m3_4", "clock_start_m3_5"), ("token4.txt", "token5.txt"),
             ("WP1748_M3B4_NHOM", "WP1748_M3B5_NHOM"), ("M3 suat -4 bu B-posix", "M3 suat -5 bu B-posix"), ("M3 wp1748 suat -4", "M3 wp1748 suat -5"),
             ("gh1642-wp1748-r7e-m3-02", "gh1642-wp1748-r7e-m3-03"), ("run4 SUMS", "run5 SUMS"), ("run4-ghep SUMS", "run5-ghep SUMS"),
             ('"run4", s4', '"run5", s4')]:
    if a not in s:
        raise SystemExit("KHONG THAY " + a)
    s2 = s.replace(a, b)
    s = s2
open(r"C:\tl-win\s1748m3b5.py", "w", encoding="utf-8", newline="\n").write(s)
o = open(r"C:\tl-win\s1748m3b4.py", encoding="utf-8").read().splitlines()
print("\n".join(l for l in difflib.unified_diff(o, s.splitlines(), lineterm="", n=0) if l[:1] in "+-"))
import re
print("con run4:", [l for l in s.splitlines() if "run4" in l or "m3_4" in l or "token4" in l])
