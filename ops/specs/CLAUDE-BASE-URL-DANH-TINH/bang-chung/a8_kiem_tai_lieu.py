"""A8 của CLAUDE-BASE-URL-DANH-TINH r1: đoạn tài liệu khớp NGUYÊN VĂN §7.3 của đặc tả, đo ngoài giàn.

Dùng: python a8_kiem_tai_lieu.py <đặc tả> <docs/GOI_AGENT_DA_NEN.md>. In kết quả từng vế và từng đột biến; rc 0 khi
vế chính đạt VÀ cả bốn đột biến cho đúng màu đặc tả đòi.
"""
import re
import sys


def doan_chuan(dac_ta: str) -> str:
    """Đoạn nguyên văn ở §7.3: các dòng bắt đầu bằng `   > ` liền nhau trong mục 7.3."""
    i = dac_ta.index("3. `docs/GOI_AGENT_DA_NEN.md`")
    dong = [d[len("   > "):] for d in dac_ta[i:].splitlines() if d.startswith("   > ")]
    return gop(" ".join(dong))


def gop(t: str) -> str:
    return " ".join(t.split())


def muc_agent(tai_lieu: str) -> str:
    dong = tai_lieu.splitlines()
    dau = next(k for k, d in enumerate(dong) if d.startswith("### `--agent`"))
    # Dòng bắt đầu bằng `#` TRONG rào mã là chú thích shell, không phải tiêu đề (lần chạy đầu cắt mục sai ở đó).
    trong_rao, cuoi = False, len(dong)
    for k in range(dau + 1, len(dong)):
        if dong[k].startswith("```"):
            trong_rao = not trong_rao
        elif not trong_rao and re.match(r"#{1,3} ", dong[k]):
            cuoi = k
            break
    return "\n".join(dong[dau:cuoi])


def kiem(tai_lieu: str, chuan: str) -> tuple[bool, str]:
    doan = [gop(x) for x in re.split(r"\n[ \t]*\n", muc_agent(tai_lieu))]
    so = sum(1 for x in doan if x == chuan)
    am = "--agent deepseek" not in tai_lieu
    return so == 1 and am, f"so doan khop={so}, khong co --agent deepseek={am}"


def main() -> int:
    chuan = doan_chuan(open(sys.argv[1], encoding="utf-8").read())
    goc = open(sys.argv[2], encoding="utf-8").read()
    ok, mo_ta = kiem(goc, chuan)
    print(f"VE CHINH: {'DAT' if ok else 'DO'} ({mo_ta})")
    tu = chuan.split()
    dau_doan = gop(tu[0] + " " + tu[1] + " " + tu[2])
    vi_tri = goc.index("Chốt danh tính `ANTHROPIC_BASE_URL`")
    cuoi = goc.index("\n\n", vi_tri)
    doan_goc = goc[vi_tri:cuoi]
    dot_bien = {
        "ngat_dong_lai_giu_chu (phai DAT)": (goc[:vi_tri] + doan_goc.replace(" ", "\n", 7).replace("\n", " ", 3)
                                           + goc[cuoi:], True),
        "doi_mot_tu (phai DO)": (goc.replace("bị chặn với mã 2", "bị cảnh báo với mã 2", 1), False),
        "tach_doan_lam_hai (phai DO)": (goc.replace(". Lối ra:", ".\n\nLối ra:", 1), False),
        "them_agent_deepseek (phai DO)": (goc + "\nDùng `--agent deepseek` để chạy DeepSeek.\n", False),
    }
    dung_mau = ok
    for ten, (van_ban, mong) in dot_bien.items():
        kq, mo_ta = kiem(van_ban, chuan)
        dung = kq == mong and van_ban != goc
        dung_mau = dung_mau and dung
        print(f"DOT BIEN {ten}: {'DAT' if kq else 'DO'} -> {'dung mau' if dung else 'SAI MAU'} ({mo_ta})")
    print(f"doan chuan (dau): {dau_doan} ... ({len(tu)} tu)")
    return 0 if dung_mau else 1


if __name__ == "__main__":
    sys.exit(main())
