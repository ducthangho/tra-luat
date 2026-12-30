"""Phép đo tập trung của wp2176: chạy một nhóm ca và một nhóm đột biến của `packet_loop_test.py` trong cây <gốc>.

do.py <gốc cây> <ca,…> [<đột biến,…>] [j/m]
  <ca,…> và <đột biến,…>: mỗi mục là tên hay tiền tố, phải khớp ít nhất một tên. `-` là không chạy ca nào.
  `@nham` là mọi đột biến sửa chính tệp kiểm thử. `j/m` chỉ chạy các đột biến thứ k có k % m == j trong nhóm.

rc 0: mọi ca được chọn đạt và mọi đột biến được chọn có đúng một dòng `ok`. rc 1: có đỏ. rc 3: không đỏ nhưng có ca hay đột biến
bị bỏ qua, tức chưa đo. rc 2: không đo được. Chỉ đọc cây; không phải mã sản phẩm, không vào write set."""
import contextlib
import io
import re
import sys

# Bộ chia mảnh chỉ đếm lượt của đột biến sản phẩm, nên nhóm toàn đột biến nhắm tệp kiểm thử cần kèm một đột biến sản phẩm có sẵn.
KEM = "bien_nhan_root_xuong_dong_tach_tu_trai"


class Hai(io.StringIO):
    def write(self, s):
        sys.__stdout__.write(s)
        return super().write(s)


def chon(muc, ten, nhan):
    ra = [t for t in ten if any(t.startswith(m) for m in muc)]
    hut = [m for m in muc if not any(t.startswith(m) for t in ten)]
    if hut or not muc:
        sys.exit(print(f"KHÔNG ĐO ĐƯỢC: không {nhan} nào khớp {hut or muc}") or 2)
    return ra


def main(goc, ca, dot_bien="", phan="0/1"):
    sys.dont_write_bytecode = True
    sys.path.insert(0, goc + "/.claude/dev")
    try:
        import packet_loop_test_manh as M
        T = M.nap()
    except Exception as ex:
        sys.exit(print(f"KHÔNG ĐO ĐƯỢC: không nạp được bộ ca ở {goc}: {ex!r}") or 2)
    ca = [] if ca == "-" else chon(ca.split(","), M.ca_dang_ky(T), "ca")
    db = [t for t in T.MUTANTS if t in T.MUTANTS_NHAM_TEST] if dot_bien == "@nham" else chon(dot_bien.split(","), list(T.MUTANTS), "đột biến") if dot_bien else []
    j, m = map(int, phan.split("/"))
    db = db[j::m]
    if not ca and not db:
        sys.exit(print("KHÔNG ĐO ĐƯỢC: nhóm rỗng") or 2)
    chay = {*db, KEM} if db else set()
    with contextlib.redirect_stdout(Hai()) as ra:
        rc = M.chay(T, ca, (lambda _: chay) if chay else None)[0]
    van = ra.getvalue()
    ok = {t: van.count(f"\n  ok  {t} → ") for t in chay}
    qua = [t for t in chay if f"\n  BỎ QUA  đột biến {t}: " in van]
    hong = sorted(t for t in chay if ok[t] != (t not in qua))
    nen = re.findall(r"^nền: (\d+)/(\d+) đạt · BỎ QUA: (\d+)$", van, re.M)
    print(f"ĐO: {len(ca)} ca, nền {nen} · {sum(ok.values())}/{len(chay)} đột biến ok · bỏ qua {qua} · không ok {hong} · rc bộ ca {rc}")
    if len(nen) != 1:
        return 2
    dat, tong, bo_qua = map(int, nen[0])
    if rc or hong or dat != tong or dat + bo_qua != len(ca):
        return 1
    return 3 if bo_qua or qua else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if not 3 <= len(sys.argv) <= 5:
        sys.exit(print(__doc__) or 2)
    sys.exit(main(*sys.argv[1:]))
