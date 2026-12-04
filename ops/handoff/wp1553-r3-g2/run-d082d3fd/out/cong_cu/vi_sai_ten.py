"""Driver ngoài kho — VI SAI của hàm `_ten` giữa hai bản module trên thư mục NGẪU NHIÊN, KHÔNG ẩn số (không bơm): tệp, thư mục con, symlink (tới tệp, tới thư
mục, treo), hardlink trong cùng thư mục và sang thư mục con. So {tên: None | (loại mục, st_ino)} của hai bản. Mục đích: xác nhận phương án B chỉ đổi kết luận
khi CÓ ẩn số; cột không ẩn số phải giống bản cũ từng tên.
  vi_sai_ten.py <module cũ .py> <module mới .py> [số thư mục=300] [hạt giống=1553]"""
import importlib.util, os, random, stat, sys, tempfile
from pathlib import Path


def nap(p, ten):
    sp = importlib.util.spec_from_file_location(ten, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


sys.dont_write_bytecode = True
cu, moi = nap(sys.argv[1], "godc_vs_cu"), nap(sys.argv[2], "godc_vs_moi")
n, rng = int(sys.argv[3]) if len(sys.argv) > 3 else 300, random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1553)
khac = tong_ten = co_hardlink = co_none = 0
for i in range(n):
    with tempfile.TemporaryDirectory(prefix="godc_vst_") as t:
        t = Path(t); (t / "con").mkdir(); ten = []
        for j in range(rng.randint(0, 9)):
            x, kieu = f"m{j}" + rng.choice(["", ".txt", ".yaml", ".json"]), rng.choice(["tep", "tep", "thu muc", "lk tep", "lk thu muc", "lk treo", "hardlink", "hardlink con"])
            p = t / x
            if kieu == "tep" or (kieu.startswith("hardlink") and not [y for y in ten if (t / y).is_file() and not (t / y).is_symlink()]):
                p.write_text(str(j))
            elif kieu == "thu muc":
                p.mkdir()
            elif kieu == "lk tep":
                os.symlink(rng.choice(ten) if ten else "khong-co", p)
            elif kieu == "lk thu muc":
                os.symlink("con", p, target_is_directory=True)
            elif kieu == "lk treo":
                os.symlink("khong-co", p)
            elif kieu == "hardlink":
                os.link(t / rng.choice([y for y in ten if (t / y).is_file() and not (t / y).is_symlink()]), p); co_hardlink += 1
            else:
                (t / "con" / x).write_text(str(j)); os.link(t / "con" / x, p)   # hardlink SANG thư mục khác: trong `t` vẫn là tên duy nhất
            ten.append(x)
        a, b = ({k: None if v is None else (stat.S_IFMT(v.st_mode), v.st_ino) for k, v in m._ten(t).items()} for m in (cu, moi))
        tong_ten += len(b); co_none += sum(v is None for v in b.values())
        if a != b:
            khac += 1; print("KHAC", sorted(os.listdir(t)), a, b)
print(f"python {sys.version.split()[0]} | thu muc {n} | ten {tong_ten} | ten mang None o ban moi {co_none} | hardlink cung thu muc da tao {co_hardlink} | THU MUC KHAC NHAU: {khac}")
sys.exit(1 if khac else 0)
