"""Bộ bọc cho `ops/don_rac.py may` khi chạy theo lịch trên Windows. TẠM dùng tới khi các lỗi được vá trong kho.

Giữ nguyên mọi luật giữ/xoá của ADR-0070 D8 trong công cụ; chỉ thay sáu chỗ và thêm hai lý do GIỮ (kho khác dùng chung; liên kết trỏ ra ngoài):
1. Tệp chỉ đọc trong .git và đường dẫn dài làm shutil.rmtree dừng giữa chừng. Nay đổi tên thư mục trước (đang có ai mở
   thì đổi tên thất bại, chưa mất gì), rồi mới xoá, gỡ cờ chỉ đọc khi gặp.
2. Một thư mục đọc lỗi làm dừng cả lượt. Nay ghi khong_do_duoc cho riêng thư mục ấy (tức GIỮ) rồi làm tiếp.
   Chỉ áp cho lượt đổi tên; ở lượt xoá thật (đủ 15 ngày) mọi lệnh dừng của công cụ được giữ nguyên.
3. `gh` hết phiên đăng nhập. Nay lời gọi GET lùi về REST ẩn danh (kho công khai); lời gọi ghi thì không.
4. Nhánh đổi trên máy chủ đúng lúc đang fetch làm gương lệch và huỷ cả lượt. Nay fetch lại tối đa ba lần.
5. Phép kiểm commit đã có trên máy chủ gọi git một lần cho mỗi ref, hàng nghìn lần mỗi clone. Nay hỏi theo lô.
6. Phép tìm tệp mới trong 24 giờ duyệt và sắp xếp cả cây kể cả .git. Nay bỏ .git và dừng ở tệp đầu tiên.
7. Kiểm bản sao lưu bằng cách bung lại cả kho (20.000 tệp) dù chỉ có vài tệp chưa theo dõi. Nay chỉ kiểm các tệp ấy.
"""
import importlib.util
import json
import os
import shutil
import stat
import sys
import tarfile
import types
import urllib.request
from pathlib import Path

DAU = ".dang-xoa-"


def dai(p):
    s = os.path.abspath(str(p))
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\") else s


def _go_chi_doc(ham, duong, _loi):
    os.chmod(duong, stat.S_IWRITE | stat.S_IREAD)
    ham(duong)


def xoa_cay(p):
    p = Path(p)
    if p.name.startswith(DAU):
        moi = p
    else:
        moi = p.with_name(DAU + p.name)
        os.rename(dai(p), dai(moi))
    khoa = "onexc" if sys.version_info >= (3, 12) else "onerror"
    shutil.rmtree(dai(moi), **{khoa: _go_chi_doc})


def nap(tep):
    spec = importlib.util.spec_from_file_location("don_rac_goc", tep)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for ten in ("xu_ly_git", "xu_ly_thuong", "gh", "dung_guong", "neo_may_chu", "con_moi", "sao_luu_git", "Dung", "lenh_may", "main", "chot_them", "kiem_moi_truong"):
        if not hasattr(m, ten):
            raise SystemExit(f"DỪNG: {tep} thiếu {ten}; bộ bọc không khớp công cụ, không xoá gì")
    m.shutil = types.SimpleNamespace(rmtree=xoa_cay)
    gh_goc = m.gh

    def gh(duong, phuong_thuc="GET", truong=None):
        try:
            return gh_goc(duong, phuong_thuc, truong)
        except m.Dung as e:
            if phuong_thuc != "GET":
                raise
            try:
                y = urllib.request.Request("https://api.github.com/" + duong, headers={
                    "Accept": "application/vnd.github+json", "User-Agent": "don-rac-may"})
                with urllib.request.urlopen(y, timeout=60) as r:
                    return json.loads(r.read().decode("utf-8"))
            except (OSError, ValueError) as ex:
                raise m.Dung(3, f"{e.ly_do}; REST ẩn danh cũng lỗi: {ex}") from None

    m.gh = gh
    guong_goc = m.dung_guong

    def dung_guong(a):
        for lan in range(3):
            try:
                return guong_goc(a)
            except m.Dung as e:
                if lan == 2 or "gương lệch" not in e.ly_do:
                    raise

    m.dung_guong = dung_guong

    def neo_may_chu(td, cay, la_worktree, nhanh_wt):
        """Cùng luật D8.neo của công cụ, hỏi git theo lô thay vì một tiến trình cho mỗi ref."""
        if la_worktree:
            shas = {m.git_ra(cay, "rev-parse", "HEAD").strip()}
            if nhanh_wt:
                shas.add(m.git_ra(cay, "rev-parse", f"refs/heads/{nhanh_wt}").strip())
        else:
            shas = set(m.git_ra(cay, "for-each-ref", "--format=%(objectname)", "refs").split())
            shas.add(m.git_ra(cay, "rev-parse", "HEAD").strip())

        def lo(kho, ds):
            rc, o, e = m.git(kho, "cat-file", "--batch-check=%(objectname) %(objecttype)",
                             nhap="".join(f"{x}^{{commit}}\n" for x in ds).encode())
            ra = o.decode("utf-8", "replace").splitlines()
            if rc != 0 or len(ra) != len(ds):
                raise m.Dung(3, f"cat-file theo lô rc={rc}: {e.decode('utf-8', 'replace')[:200]}")
            return ra
        ra = lo(cay, sorted(shas))
        if any(not x.endswith(" commit") for x in ra):
            rc, o, e = m.git(cay, "cat-file", "--batch-check=%(objecttype)",
                             nhap="".join(f"{s}\n" for s, x in zip(sorted(shas), ra) if not x.endswith(" commit")).encode())
            if rc == 0 and "tag" not in o.decode("utf-8", "replace").splitlines():
                return False   # tree, blob hay thiếu đối tượng: công cụ cũng trả False (giữ), nhưng hỏi từng ref, mất hàng chục phút
            return m.neo_goc(td, cay, la_worktree, nhanh_wt)   # tag không dẫn tới commit: để công cụ tự quyết giữ hay dừng
        goc = sorted({x.split(" ")[0] for x in ra})
        if any(not x.endswith(" commit") for x in lo(td.g, goc)):
            return False
        rc, o, e = m.git(td.g, "rev-list", "--count", "--stdin", "--not", "--all", nhap=("\n".join(goc) + "\n").encode())
        if rc != 0:
            raise m.Dung(3, f"rev-list theo lô rc={rc}: {e.decode('utf-8', 'replace')[:200]}")
        return o.decode().strip() == "0"

    def con_moi(goc):
        """Cùng câu hỏi với công cụ (có tệp nào ngoài .git đổi trong 24 giờ), dừng ở tệp đầu tiên và không đi vào .git."""
        nguong = m.datetime.now(m.timezone.utc).timestamp() - m.TUOI_GIU.total_seconds()

        def nem(e):
            raise e
        for thu, ds, ts in os.walk(dai(goc), onerror=nem):
            if thu == dai(goc):
                ds[:] = [x for x in ds if x != ".git"]
            lien_ket = [x for x in ds if os.path.islink(os.path.join(thu, x))]
            if any(os.lstat(os.path.join(thu, x)).st_mtime > nguong for x in ts + lien_ket if (thu, x) != (dai(goc), ".git")):
                return True
        return False

    sao_luu_goc = m.sao_luu_git

    def sao_luu_git(a, cay):
        """Không tệp theo dõi nào đổi so với HEAD thì chỉ gói tệp chưa theo dõi và đối chiếu chính các tệp ấy; HEAD đã có
        trên máy chủ. Có thay đổi thì dùng nguyên đường của công cụ (dựng lại cả cây rồi so)."""
        rc, diff, e = m.git(cay, "diff", "--binary", "HEAD")
        if rc != 0:
            raise OSError(f"git diff lỗi: {e!r}")
        if diff:
            return sao_luu_goc(a, cay)
        ds = m.chua_theo_doi(cay)
        goc, d = m.thu_muc_sao_luu(a, cay.name)
        (d / "status.txt").write_bytes(m.git(cay, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all", "--ignored")[1])
        (d / "HEAD.txt").write_text(m.git_ra(cay, "rev-parse", "HEAD"), encoding="utf-8")
        (d / "untracked.lst").write_text("\n".join(ds) + ("\n" if ds else ""), encoding="utf-8")
        with tarfile.open(d / "untracked.tar.gz", "w:gz") as t:
            for x in ds:
                t.add(cay / x, arcname=x, recursive=False)
        m.ghi_manifest(d)
        with tarfile.open(d / "untracked.tar.gz") as t:
            co = {i.name: i for i in t.getmembers()}
            if set(co) != {x.rstrip("/") for x in ds}:
                raise OSError("gói sao lưu lệch danh sách tệp chưa theo dõi")
            for x in ds:
                i, p = co[x.rstrip("/")], cay / x
                if p.is_symlink():
                    ok = i.issym() and i.linkname.replace("\\", "/") == os.readlink(p).replace("\\", "/")
                else:   # thư mục (kho con lồng nhau) không phải tệp thường ⇒ không đạt ⇒ giữ
                    ok = p.is_file() and i.isreg() and t.extractfile(i).read() == p.read_bytes()
                if not ok:
                    raise OSError(f"gói sao lưu lệch tệp {x}")
        return goc

    m.sao_luu_git = sao_luu_git
    m.moi_goc, m.con_moi = m.con_moi, con_moi
    m.neo_goc, m.neo_may_chu = m.neo_may_chu, neo_may_chu

    def nguon_chung(a):
        """Thư mục đang làm nguồn cho kho khác: đích của objects/info/alternates và kho chính của worktree liên kết."""
        kq = set()
        for goc in a.goc_clone or []:
            for q in Path(goc).iterdir():
                g = q / ".git"
                if not q.is_dir():
                    continue
                if g.is_file():
                    dong = g.read_text(encoding="utf-8", errors="replace").strip()
                    if dong.startswith("gitdir:"):
                        kq.add((q / dong[7:].strip()).resolve())
                for alt in (g / "objects/info/alternates", q / "objects/info/alternates"):
                    if alt.is_file():
                        kq |= {(alt.parent.parent / d.strip()).resolve()
                               for d in alt.read_text(encoding="utf-8", errors="replace").splitlines() if d.strip()}
        return kq

    def boc(ham):
        def chay(a, bn, td, p, *con):
            if not hasattr(a, "nguon"):
                a.nguon, a.goc_that = nguon_chung(a), {Path(x).resolve() for x in a.goc_clone or []}
            if con[0] != "worktree" and p.parent not in a.goc_that:
                bn.them("thu_muc", p, "giu", ma="may.lien_ket", ghi_chu="liên kết trỏ ra ngoài gốc clone")
                return
            if any(p in n.parents for n in a.nguon):
                bn.them("thu_muc", p, "giu", ma="may.nguon_chung", ghi_chu="kho khác đang dùng chung đối tượng")
                return
            if p.name.startswith(DAU):   # sót từ lượt trước: đã sao lưu rồi mới đổi tên
                if a.ap_dung:
                    try:
                        xoa_cay(p)
                        bn.them("thu_muc", p, "da_lam", ghi_chu="xoá nốt phần sót")
                    except OSError as ex:
                        bn.them("thu_muc", p, "loi", ghi_chu=str(ex)[:300])
                else:
                    bn.them("thu_muc", p, "se_lam", ghi_chu="phần sót")
                return
            n = len(bn.d["muc"])
            try:
                ham(a, bn, td, p, *con)
            except (m.Dung, OSError, UnicodeError) as ex:
                if len(con) > 5:   # có p_goc: lượt xoá thật (#2165, #2167). Công cụ đòi dừng thì dừng, không dọn tiếp mục sau
                    raise
                if len(bn.d["muc"]) == n:
                    bn.them("thu_muc", p, "khong_do_duoc", ma="may.doc_loi", ghi_chu=str(getattr(ex, "ly_do", ex))[:300])
        return chay

    m.xu_ly_git, m.xu_ly_thuong = boc(m.xu_ly_git), boc(m.xu_ly_thuong)
    return m


if __name__ == "__main__":
    if os.name == "nt":   # nhường máy cho việc khác
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
    sys.exit(nap(sys.argv[1]).main(sys.argv[2:]))
