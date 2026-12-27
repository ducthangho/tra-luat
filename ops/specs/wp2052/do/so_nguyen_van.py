"""wp2052: so NGUYÊN VĂN log của hai lượt do.sh trên cùng một máy, B (trước) và T (sau). Mã 0 khi mọi dòng là DAT.
Chỉ trả lời: B và T có như nhau và T có nhanh hơn không. KHÔNG phát hiện được hai lượt CÙNG chạy thiếu; xem GIOI_HAN.
  so_nguyen_van.py [--tu-kiem] <kho> <thư mục lượt B> <thư mục lượt T> <SHA B> <SHA T> [tiền tố ca mới, mặc định p2052-]
`--tu-kiem`: phép thử của chính công cụ này, không phải tiêu chí của cặp đo; làm hỏng bản sao trong bộ nhớ của chính cặp ấy theo từng cách ở HONG, đòi đúng tập dòng TRUOT đã khai; GIOI_HAN phải vẫn đạt."""
import json
import re
import subprocess
import sys

NHE = ["ops/nhanh_don_duoc_test.py", ".claude/hooks/pretooluse_guard_test.py", ".claude/hooks/subagent_ghi_detect_test.py", "ops/ci_provenance_test.py"]
CHE_DO_T = dict(zip(NHE, ["nhe", "nhe", "nhe", "day_du"]))   # chế độ khi PR chỉ đổi ci_dang_ky_test.py; mọi bộ khác là day_du
WP1460 = "wp1460-hop-dong-lenh-kiem-dot-bien"
MOI = "p2052-"
CA_MOI = """
vai-mot-minh vai-khong-co vai-di-kem nhan-tot nhan-rc-1 nhan-loi-ha-tang nhan-rong nhan-mat-dong-tong nhan-tong-lech nhan-tong-0 nhan-tong-khong-cuoi
nhan-hai-tong nhan-thieu-ca nhan-trung-ten nhan-co-lot N1-tuan-tu-tai-cho N1-phan-chung-do-van-chay-bo N1-bo-do N2-dat N2-bo-do N2-con-do-van-in-tron
N2-con-nem-la-do tien-kiem-do-bo-phan-chung-van-chay-bo N2-chay-chong-nhau long-nhau-het-gio-don-ca-chau dot-bien-nen dot-bien-dau-khong-noi
dot-bien-vai-nhan-di-kem dot-bien-vai-chi-xet-dau dot-bien-bo-rc dot-bien-bo-loi-ha-tang dot-bien-bo-so-tong dot-bien-nhan-tong-0
dot-bien-bo-tong-cuoi dot-bien-nhan-hai-tong dot-bien-bo-dem-ca dot-bien-bo-trung-ten dot-bien-bo-lot dot-bien-N2-tuan-tu dot-bien-N2-bo-qua-bo
dot-bien-N1-cat-som dot-bien-tien-kiem-do-khong-chay-bo cli-chay cli-help cli-viet-tat cli-gia-tri
""".split()   # DANH SÁCH ĐÓNG 46 ca mới, không kèm tiền tố: 25 ca, 4 ca CLI, 1 ca nền, 16 đột biến
CHE = [   # (bộ | None = mọi nơi, mẫu, thay): DANH SÁCH ĐỦ những gì được phép khác giữa hai lượt cùng mã trên cùng máy
    (None, r"/tmp/[\w./-]+|/home/runner/[\w./-]+", "<đường dẫn>"),
    (None, r"\bin \d+\.\d+s\b|\b\d+[.,]\d+ ?(?:s|giây|giay)\b", "<thời gian>"),
    (".claude/dev/launcher_agy_test.py", r"PID goc=\d+ PID con=\[\d+\]", "<PID>"),
    (".claude/hooks/subagent_ghi_detect_test.py", r"van_tay_index='[0-9a-f]{16}'", "<băm index>"),
]


def git(kho, *a):
    return subprocess.run(["git", "-C", kho, *a], capture_output=True, text=True, check=True).stdout.strip()


def ghim(ci_yml):   # bản mà ci.yml CỦA B cài; mỗi công cụ phải có đúng một bản trong cả tệp
    ban = {k: set(re.findall(m, ci_yml)) for k, m in (("PyYAML", r"PyYAML==([\w.]+)"), ("jsonschema", r"jsonschema==([\w.]+)"), ("ruff", r"ruff==([\w.]+)"), ("actionlint", r"AL_VER: ([\w.]+)"))}
    if any(len(x) != 1 for x in ban.values()):
        raise SystemExit(f"TRUOT không đọc được bản ghim duy nhất từ ci.yml: {ban}")
    p, j, r, a = (x.pop() for x in ban.values())
    return [f"PyYAML {p} jsonschema {j}\n", f"\nruff {r}\n", f"\n{a}\n"]   # actionlint in số trơn


def che(dong, bo=None):
    for b, mau, thay in CHE:
        if b in (None, bo):
            dong = re.sub(mau, thay, dong)
    return dong


def doc(chu):
    d = chu.split("\n")
    d = d[next(i for i, x in enumerate(d) if x.startswith("ĐĂNG KÝ: ")):max(i for i, x in enumerate(d) if x.startswith("TỔNG:")) + 1]
    kh = [i for i, x in enumerate(d) if x.startswith("CI_DANG_KY_KE_HOACH ")]
    tg = [i for i, x in enumerate(d) if x.startswith("CI_DANG_KY_THOI_GIAN ")]
    js, bo, doan = json.loads(d[tg[0]].split(" ", 1)[1]), [], []
    for x in d[kh[-1] + 1:tg[0]]:
        doan.append(x)
        m = re.match(r"CI_DANG_KY (\S+): ", x)
        if m:   # DANH SÁCH, không phải dict: một bộ chạy hai lần là hai phần tử
            bo.append((m[1], [che(y, m[1]) for y in doan]))
            doan = []
    pc = [che(x) for x in d[:kh[0]] + d[tg[0] + 1:-1] if x and not x.startswith("CI_DANG_KY_PHAN_CHUNG ")]   # B in phản chứng trước kế hoạch, T in sau JSON thời gian
    return dict(kh=[d[i] for i in kh], bo=bo, du=doan, N=js["N"], cd=[(x["duong_dan"], x["che_do"]) for x in js["bo"]], rc=[x["rc"] for x in js["bo"]], pc=pc, tong=d[-1], mot=len(tg) == 1)


def dung_ca(pc_b, pc_t, goc):
    """Tiền kiểm và phản chứng của B phải thành của T sau ĐÚNG các thay đổi này: B bỏ qua ca WP1460 với gốc là B, T chạy nó một lần; thêm đúng 46 ca ở CA_MOI; số tổng tăng tương ứng."""
    mau = r"ĐỘT BIẾN (.*): ĐỎ đúng"
    ten_b, ten_t = ([m[1] for m in (re.fullmatch(mau, x) for x in p) if m] for p in (pc_b, pc_t))
    moi = [x for x in ten_t if x.startswith(MOI)]
    bo_qua = [x for x in pc_b if x.startswith("BỎ QUA " + WP1460 + ": ")]
    b = [re.sub(r"^(ĐỘT BIẾN wp1460: .*) · bỏ qua 1$", r"\1", x) for x in pc_b if x not in bo_qua]
    t = [x for x in pc_t if not re.fullmatch(rf"ĐỘT BIẾN (?:{WP1460}|{MOI}.*): ĐỎ đúng", x)]
    dat = (sorted(moi) == sorted(MOI + x for x in CA_MOI) and len(set(ten_t)) == len(ten_t) and len(bo_qua) == 1 and bo_qua[0].endswith(" GỐC " + goc[:7]) and WP1460 not in ten_b and ten_t.count(WP1460) == 1
           and b[:-1] == t[:-1] and [b[-1], t[-1]] == [f"PHẢN CHỨNG: {n}/{n} đỏ đúng" for n in (len(ten_b), len(ten_t))] and len(ten_t) == len(ten_b) + len(moi) + 1)
    return bool(dat) and not any(re.search(r": LỌT\b", x) for x in pc_b + pc_t), len(ten_b), moi


def doc_dau(chu):
    m = re.search(r"^sha (\w+) tree (\w+) tep_la (\d+)$", chu, re.M)
    t = re.search(r"^thoi_gian real ([\d.]+) user ([\d.]+) sys ([\d.]+)$", chu, re.M)
    return dict(cay=m.groups(), may=chu[m.end():chu.index("\nbat_dau ")], giay=float(t[1]), cpu=float(t[2]) + float(t[3]), rc=re.findall(r"^rc (\d+)$", chu, re.M))


def cham(v, kho, sha_b, sha_t):
    db, dt = doc_dau(v["dau_b"]), doc_dau(v["dau_t"])
    B, T = doc(v["b"]), doc(v["t"])
    cay = tuple((s, git(kho, "rev-parse", s + "^{tree}"), "0") for s in (sha_b, sha_t))
    gh = ghim(git(kho, "show", sha_b + ":.github/workflows/ci.yml"))
    ca, nb, moi = dung_ca(B["pc"], T["pc"], sha_b)
    mot_lan = all([k for k, _ in x["bo"]] == [k for k, _ in x["cd"]] and len(dict(x["bo"])) == len(x["bo"]) and x["mot"] and not x["du"] for x in (B, T))
    return [
        ("cay", "đúng SHA và tree của B, T; không tệp lạ; mã thoát 0", (db["cay"], dt["cay"]) == cay and db["rc"] == dt["rc"] == ["0"]),
        ("cong_cu", "hai lượt cùng công cụ, cùng 4 nhân, và đúng bản ci.yml của B ghim: " + " · ".join(x.strip() for x in gh), db["may"] == dt["may"] and all(g in db["may"] for g in gh) and "nhan 4" in db["may"].split("\n")),
        ("dat", "hai lượt đều TỔNG: ĐẠT, mọi bộ mã 0", all(x["tong"] == "TỔNG: ĐẠT" and set(x["rc"]) == {0} for x in (B, T))),
        ("ke_hoach", "N = 2, cùng kế hoạch, cùng thứ tự; mỗi bộ chạy đúng một lần; chế độ đúng nhóm PR này",
         B["N"] == T["N"] == 2 and mot_lan and len(B["kh"]) == 4 and B["kh"] == T["kh"] and B["cd"] == T["cd"] and dict(T["cd"]) == {**{k: "day_du" for k, _ in T["cd"]}, **CHE_DO_T}),
        ("bo", f"{len(B['bo'])} bộ, {sum(len(x) for _, x in B['bo'])} dòng: B và T trùng nguyên văn", len(B["bo"]) > 1 and all(len(x) > 1 for _, x in B["bo"]) and dict(B["bo"]) == dict(T["bo"])),
        ("phan_chung", f"tiền kiểm và phản chứng: {nb} ca của B còn nguyên văn ở T; thêm ca WP1460 và đúng {len(CA_MOI)} ca {MOI}*", ca),
        ("thoi_gian", f"T bằng {dt['giay'] / db['giay']:.3f} thời gian của B (tối đa 0,90)", dt["giay"] <= 0.90 * db["giay"]),
    ], moi, f"CPU theo `time` của Bash, chỉ để tham khảo: B {db['cpu']:.0f} s, T {dt['cpu']:.0f} s"


def _tru(tien_to):   # giảm 1 số đầu tiên sau tiền tố: đúng hình dạng một bộ chạy thiếu mà vẫn tự báo đạt
    return lambda x: re.sub(rf"({tien_to})(\d+)", lambda m: m[1] + str(int(m[2]) - 1), x, count=1)


def _bo_dong(mau):
    return lambda x: re.sub(mau, "", x, count=1, flags=re.M)


def _lap_bo(x):   # chép lại khối log của bộ đầu tiên ngay sau nó
    i = x.rindex("CI_DANG_KY_KE_HOACH ")
    i = x.index("\n", i) + 1
    j = x.index("\n", re.compile(r"^CI_DANG_KY \S+: ", re.M).search(x, i).start()) + 1
    return x[:j] + x[i:j] + x[j:]


def _doi_ma(mau):   # đổi ký tự hex đầu tiên sau mẫu sang ký tự KHÁC nó, nên đổi thật với mọi mã băm
    return lambda x: re.sub(rf"({mau})([0-9a-f])", lambda m: m[1] + ("1" if m[2] == "0" else "0"), x, flags=re.M)


def _bot_ca_moi(x):
    x = re.sub(rf"^ĐỘT BIẾN {MOI}.*: ĐỎ đúng\n", "", x, count=1, flags=re.M)
    return re.sub(r"^PHẢN CHỨNG: (\d+)/\d+", lambda m: f"PHẢN CHỨNG: {int(m[1]) - 1}/{int(m[1]) - 1}", x, flags=re.M)


def _b_chay_1460(x):   # B chạy ca WP1460 thật: có dòng ca, tổng tăng 1, không còn khai bỏ qua
    x = re.sub(rf"^BỎ QUA {WP1460}: .*$", f"ĐỘT BIẾN {WP1460}: ĐỎ đúng", x, count=1, flags=re.M).replace(" · bỏ qua 1\n", "\n", 1)
    return re.sub(r"^PHẢN CHỨNG: (\d+)/\d+", lambda m: f"PHẢN CHỨNG: {int(m[1]) + 1}/{int(m[1]) + 1}", x, flags=re.M)


HONG = [  # (tên, khoá bị làm hỏng, cách làm hỏng, ĐÚNG tập dòng phải TRUOT)
    ("số đột biến của chon_reviewer_test.py thấp ở T", ("t",), _tru(r"SỐ LIỆU: ca=\d+; đột biến="), {"bo"}),
    ("một số TU KIEM PHAN HANG thấp ở T", ("t",), _tru(r"TU KIEM PHAN HANG: DAT \("), {"bo"}),
    ("T mất một dòng của một bộ", ("t",), _bo_dong(r"^TU KIEM PHAN HANG: .*\n"), {"bo"}),
    ("T chạy một bộ hai lần", ("t",), _lap_bo, {"ke_hoach"}),
    ("một bộ ở T có mã khác 0", ("t",), lambda x: re.sub(r'"rc": ?0\b', '"rc": 1', x, count=1), {"dat"}),
    ("bốn luồng ở cả hai", ("b", "t"), lambda x: re.sub(r'"N": ?2\b', '"N": 4', x), {"ke_hoach"}),
    ("T mất một ca phản chứng cũ", ("t",), _bo_dong(r"^ĐỘT BIẾN (?!p20\d\d-).*: ĐỎ đúng\n"), {"phan_chung"}),
    ("T thiếu một ca mới, tổng tự khớp", ("t",), _bot_ca_moi, {"phan_chung"}),
    ("T đổi tên một ca mới, cùng tiền tố", ("t",), lambda x: x.replace("ĐỘT BIẾN " + MOI, "ĐỘT BIẾN " + MOI + "la-", 1), {"phan_chung"}),
    ("T thêm một ca lạ", ("t",), lambda x: x.replace("ĐỘT BIẾN " + MOI, "ĐỘT BIẾN la-", 1), {"phan_chung"}),
    ("T có ca LỌT", ("t",), lambda x: x.replace(": ĐỎ đúng\n", ": LỌT\n", 1), {"phan_chung"}),
    ("B cũng chạy ca WP1460", ("b",), _b_chay_1460, {"phan_chung"}),
    ("B bỏ qua ca WP1460 với gốc khác", ("b",), _doi_ma(rf"^BỎ QUA {WP1460}: .* GỐC "), {"phan_chung"}),
    ("cả hai lượt cùng có một ca LỌT", ("b", "t"), lambda x: re.sub(r"^(ĐỘT BIẾN (?!p20).*): ĐỎ đúng$", r"\1: LỌT", x, count=1, flags=re.M), {"phan_chung"}),
    ("cả hai lượt cùng thiếu một dòng kế hoạch", ("b", "t"), _bo_dong(r"^CI_DANG_KY_KE_HOACH .*\n"), {"ke_hoach"}),
    ("checkout khác SHA", ("dau_b",), _doi_ma("^sha "), {"cay"}),
    ("đúng SHA, khác tree", ("dau_t",), _doi_ma(r"^sha \w+ tree "), {"cay"}),
    ("cây có tệp lạ", ("dau_t",), lambda x: x.replace(" tep_la 0", " tep_la 1", 1), {"cay"}),
    ("ruff sai bản ở cả hai lượt", ("dau_b", "dau_t"), lambda x: re.sub(r"^ruff \d[\w.]*$", "ruff 0.0.1", x, flags=re.M), {"cong_cu"}),
    ("máy 2 nhân ở cả hai lượt", ("dau_b", "dau_t"), lambda x: x.replace("\nnhan 4", "\nnhan 2"), {"cong_cu"}),
    ("máy 40 nhân ở cả hai lượt", ("dau_b", "dau_t"), lambda x: x.replace("\nnhan 4", "\nnhan 40"), {"cong_cu"}),
    ("node khác bản ở T", ("dau_t",), lambda x: re.sub(r"^v\d+", "v1", x, flags=re.M), {"cong_cu"}),
    ("một bộ khác chế độ ở B", ("b",), lambda x: re.sub(r'("duong_dan": "ops/ci_provenance_test\.py", [^{}]*"che_do": )"day_du"', r'\1"nhe"', x), {"ke_hoach"}),
    ("T không nhanh hơn", ("dau_t",), lambda x: re.sub(r"real [\d.]+", "real 99999", x), {"thoi_gian"}),
]
GIOI_HAN = [("cả hai lượt cùng chạy thiếu đột biến ở một bộ", ("b", "t"), _tru(r"SỐ LIỆU: ca=\d+; đột biến="))]   # chủ kho chấp nhận 27-12-2026: phép so này KHÔNG thấy


def main(a):
    global MOI
    tu_kiem = a[:1] == ["--tu-kiem"]
    kho, x, y, *sha = a[tu_kiem:]
    if len(sha) == 3:
        MOI = sha.pop()

    def tep(p):
        with open(p, encoding="utf-8", errors="replace") as f:
            return "\n".join(f.read().splitlines())
    v = dict(b=tep(x + "/chay.txt"), t=tep(y + "/chay.txt"), dau_b=tep(x + "/dau.txt"), dau_t=tep(y + "/dau.txt"))
    kq, moi, them = cham(v, kho, *sha)
    nen = {k for k, _, z in kq if not z}
    if not tu_kiem:
        for _, chu, z in kq:
            print("DAT" if z else "TRUOT", chu)
        print(them, "ca mới: " + " ".join(moi), sep="\n")
        return 1 if nen else 0
    ok = not nen
    print("DAT" if ok else "TRUOT", "nền: cặp chưa làm hỏng")
    for ten, khoa, sua, dich in HONG + [("GIỚI HẠN ĐÃ KHAI: " + a, b, c, set()) for a, b, c in GIOI_HAN]:
        w = {k: sua(z) if k in khoa else z for k, z in v.items()}
        do = {k for k, _, z in cham(w, kho, *sha)[0] if not z}
        dung = all(w[k] != v[k] for k in khoa) and do == dich
        ok = ok and dung
        print("DAT" if dung else "TRUOT", ten, "->", " ".join(sorted(do)) or "không dòng nào")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
