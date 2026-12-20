"""Đổi riêng từng cấu trúc của bản nháp. Không ghi vào cây đo."""
import runpy
from pathlib import Path
import sys
import textwrap

k = runpy.run_path(str(Path(__file__).with_name("kiem_tai_lieu.py")))
root = Path(sys.argv[1])
doc, skill = [(root / k[p]).read_text(encoding="utf-8") for p in ("DOC", "SKILL")]
a = doc.index(k["TIEU_DE"])
b = doc.index("### Neo theo", a)
m = doc[a:b]
p = skill.index("Khi review mã,", skill.index(k["MOC"]))
q = skill.index("\n\n", p)
phan = skill[p:q]
ds = []


def thu(ten, moi, xanh=False, la_skill=False):
    cu, ham = (phan, "s1") if la_skill else (m, "d1")
    if cu == moi:
        raise ValueError(ten)
    s = skill[:p]+moi+skill[q:] if la_skill else doc[:a]+moi+doc[b:]
    dat = k[ham](s)
    ds.append(dat == xanh)
    print("OK" if ds[-1] else "SAI", ten, "DAT" if dat else "DO")


if not k["d1"](doc) or not k["s1"](skill):
    sys.exit("Cần cây đã áp bản nháp")
thu("sai tiêu đề", m.replace("có băm", "có băm khác", 1))
thu("sai vị trí", "## Chen\n\n"+m)
thu("lặp tiêu đề", m+m)
thu("tiêu đề trong mã", "````\n"+m+"````\n")
thu("hết mục", m.replace("Lệnh có", "## Khác\n\nLệnh có", 1))
for t in k["TT"]:
    thu("thiếu "+t, "".join(d for d in m.splitlines(True) if not d.startswith("- `"+t+"`")))
thu("trùng", m.replace("- `vang`", "- `co`"))
thu("thừa", m+"- `co`: lặp\n")
thu("sai hậu tố", m.replace("- `co`", "- `co_khac`"))
thu("nhãn không ở đầu", m.replace("- `co`", "- nếu `co`"))
for t in k["KHOA"]:
    thu(t, m.replace(t, t+"_khac"))
for t in k["CO"]:
    thu(t, m.replace(t+" <", t+"-khac <"))
thu("hai khối", m.replace(" --offline-ket-qua <", "\n```\n\n```\n--offline-ket-qua <"))
thu("bỏ rào", m.replace("```", ""))
thu("từ đệm", m.replace("dẫn này", "dẫn"), True)
thu("ngắt dòng", m.replace(", ", ",\n  ").replace("lượt,\n  có băm", "lượt, có băm"), True)
thu("chú thích", m.replace("```\npython", "```\n# ví dụ\n\n### Ghi chú\n- `co`\npython"), True)
for t in k["TEN"]:
    thu("skill "+t, phan.replace(t, t+"-khac"), la_skill=True)
thu("chen đoạn", "Chen.\n\n"+phan, la_skill=True)
thu("tách đoạn", phan.replace("Đưa", "\nĐưa"), la_skill=True)
thu("mã thay đoạn", "```\n"+phan+"\n```", la_skill=True)
thu("skill ngắt dòng", textwrap.fill(" ".join(phan.split()), 48, break_on_hyphens=False, break_long_words=False), True, True)
thu("skill từ đệm", "Ở đây, "+phan, True, True)
print(sum(ds), "/", len(ds))
sys.exit(int(not all(ds)))
