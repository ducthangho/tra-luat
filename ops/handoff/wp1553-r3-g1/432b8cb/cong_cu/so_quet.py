"""Driver ngoài kho — so kết quả bộ quét ghim (quet_dot_bien.py do) giữa base và head (đặc tả wp1553 r3 mục 6 bước 7).
ID của manifest AST mang số dòng nên trôi giữa hai bản; khoá nối ở đây là NỘI DUNG: (op, tên def bao ngoài, các dòng bị bỏ, các dòng thêm vào) rút từ
diff giữa mã gốc ở dạng chuẩn `ast.unparse` (dạng bộ quét lưu) và mã đột biến. Cặp `kho:*` nối theo id. In: bảng đếm hạng mỗi bên · mọi đột biến GIET ở base mà khác GIET ở head · đột biến base
không còn đối ứng ở head (mã đã viết lại) · đột biến chỉ có ở head, theo hạng.
  so_quet.py <thư mục ra base> <module base> <thư mục ra head> <module head>"""
import ast, collections, difflib, json, re, sys
from pathlib import Path


def nap(thu_muc, module):
    goc = ast.unparse(ast.parse(Path(module).read_text(encoding="utf-8"))).splitlines()  # bộ quét lưu mã ở DẠNG CHUẨN (ast.unparse)
    kq = {}
    for l in open(Path(thu_muc) / "kq.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if "id" in d:
            kq[d["id"]] = d
    ra = {}
    for l in open(Path(thu_muc) / "tat_ca.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if d["id"] not in kq:
            continue
        moi = d["src"].splitlines()
        bo, them, dau = [], [], None
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, goc, moi, autojunk=False).get_opcodes():
            if tag != "equal":
                dau = i1 if dau is None else dau
                bo += goc[i1:i2]
                them += moi[j1:j2]
        ham = "<module>"
        for k in range(dau or 0, -1, -1):
            m = re.match(r"(?:def|class) (\w+)", goc[k]) if k < len(goc) else None
            if m:
                ham = m.group(1)
                break
        khoa = d["id"] if d["id"].startswith("kho:") or d.get("op") == "kho" else json.dumps([d.get("op"), ham, bo, them], ensure_ascii=False)
        ra.setdefault(khoa, []).append((d["id"], kq[d["id"]]["phan_hang"], kq[d["id"]].get("giet", [])))
    return ra, kq


a, ka = nap(sys.argv[1], sys.argv[2])
b, kb = nap(sys.argv[3], sys.argv[4])
for ten, k in (("base", ka), ("head", kb)):
    print(f"# {ten}: {len(k)} đột biến · {dict(collections.Counter(v['phan_hang'] for v in k.values()))}")
print(f"# khoá nội dung: base {len(a)} (trùng khoá {sum(len(v) > 1 for v in a.values())}) · head {len(b)} (trùng khoá {sum(len(v) > 1 for v in b.values())})")
chung = set(a) & set(b)
doi = collections.Counter()
for k in sorted(chung):
    ha, hb = sorted(x[1] for x in a[k]), sorted(x[1] for x in b[k])
    if len(ha) != len(hb):
        print(f"SO_LUONG_LECH\t{k[:160]}\tbase {ha}\thead {hb}")
        continue
    for x, y in zip(ha, hb):
        doi[(x, y)] += 1
        if x != y:
            print(f"DOI_HANG\t{x} -> {y}\t{[i[0] for i in a[k]]} -> {[i[0] for i in b[k]]}\t{k[:200]}")
print(f"# nối được {len(chung)} khoá: {dict(doi)}")
for ten, x, y in (("CHI_BASE (không còn đối ứng ở head)", a, b), ("CHI_HEAD (mã mới hoặc viết lại)", b, a)):
    rieng = [v for k in x if k not in y for v in x[k]]
    print(f"# {ten}: {len(rieng)} · {dict(collections.Counter(v[1] for v in rieng))}")
    for k in sorted(k for k in x if k not in y):
        for i, h, g in x[k]:
            if ten.startswith("CHI_BASE") or h != "GIET":
                print(f"{ten.split()[0]}\t{h}\t{i}\t{k[:230]}\tgiet={g[:4]}")

# SỔ CÁI cho đột biến chỉ có ở base (dòng mã đã viết lại): đối ứng = đột biến CHỈ CÓ Ở HEAD, cùng toán tử, cùng hàm. Cặp `kho:*` không có hàm ⇒ ghi tay ở handoff.
def ham_op(k):
    return (None, None) if k.startswith("kho:") else tuple(json.loads(k)[:2])
head_rieng = collections.defaultdict(list)
for k in b:
    if k not in a and not k.startswith("kho:"):
        head_rieng[ham_op(k)] += [f"{i}={h}" for i, h, _ in b[k]]
mo_coi = 0
for k in sorted(k for k in a if k not in b):
    op, ham = ham_op(k)
    du = head_rieng.get((op, ham), [])
    mo_coi += not du and op is not None
    for i, h, g in a[k]:
        print(f"SO_CAI\t{i}\t{h}\tham={ham}\top={op}\tdoi_ung_head={' '.join(sorted(du)) or ('GHI_TAY' if op is None else 'KHONG_CO_CUNG_OP_CUNG_HAM')}")
print(f"# sổ cái: {sum(len(a[k]) for k in a if k not in b)} đột biến chỉ có ở base · {mo_coi} khoá không có đối ứng cùng toán tử cùng hàm ở head")
