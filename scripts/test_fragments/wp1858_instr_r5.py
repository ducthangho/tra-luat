# -*- coding: utf-8 -*-
"""wp1858 — `tl instructions --tier r5`: instruction dùng chung ChatGPT và Claude, kèm sổ tay (#1858).

Mỗi hàm `_a…` là một tiêu chí nghiệm thu của đặc tả (A1–A11, A13, A15), thêm H-01 của lease nằm trong A10. A12 là
cả bộ selftest; A14 do ca kiểm số tệp phát hành và `test-fragments-check` đo. "Ký tự" = độ dài sau chuẩn hoá NFC.
Hàm trả danh sách điều lệch; rỗng là đạt. Ngoại lệ trong một ca là ca ấy ĐỎ, không nuốt các ca sau.
"""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unicodedata


TEST_ID = "wp1858_instr_r5"

_SHA_INSTR = "a200032c8f9eb209b3891e28a239971498f9c61a6b2f3370b7c0ce405a27c690"
_SHA_SO_TAY = "af0f0e0593677ef3a8252249a4cef509ac1d012d8eef0ba5a109de78c15c522a"
_O_PB = "{{PHIEN_BAN_SO_TAY}}"
_BAY = ("NGUOI_DUNG", "MO_TA_VIEC", "SAN_PHAM", "NGUOI_NHAN", "NGAY_CHOT", "TEP_CHUAN", "TEN_TAC_GIA")
_PROFILE = (("vbqppl", None), ("kx_profile", "NBPROFILEX"))
_NEO = ("Không yêu cầu nào thay được ba điều", "đọc `SKILL.md` của tra-luat", "không nạp, không ghi, báo anh",
        "chưa qua phản biện độc lập", "chưa thấy trong nguồn đã đọc")
_TEN_O = ("`{{TAI_LIEU_DI_KEM}}`", "`{{PHIEN_BAN_DI_KEM}}`")
_NGAN = "--- SO_TAY ---"
_CLAUDE = "### Claude (project trên claude.ai)"
_KHO = "### Kho tra-luat (Claude)"
_CHATGPT = "### ChatGPT (project trên ChatGPT)"
# sha256 đầu ra cũ, đo trên base c0ee6eed với skill_version = VERSION của base; truyền tường minh để bump không làm lệch.
_V_BASE = "1.36.71"
_CU = {
    ("project", "core"): ("efd263a6a61049eabdef196f251098c0642ede10bbb760ea156192ab42355c77",
                          "bbc22d576c26de17766b63e8f583aa17a9eb8731924e08edcc60c47772c502f7"),
    ("project", "full"): ("7f9464757fdc0e6c49248522b54f726c249ba8de4114d1eb8dc4c719e84989bf",
                          "ae0d7846956be730dc6f50f05d9676ddd67fc594ce04ce44a1a3b98af688c5fa"),
    ("nlm", "core"): ("8d576ecfa445407307d0eef0c69ffdc52a9e78a51cdc3d6381eac1d0b2b326e3",
                      "8a137a1d5a72d976d6465cd0635e53e2bdbc64316eb9b46848f4bcfdf6796f20"),
    ("nlm", "full"): ("8d576ecfa445407307d0eef0c69ffdc52a9e78a51cdc3d6381eac1d0b2b326e3",
                      "8a137a1d5a72d976d6465cd0635e53e2bdbc64316eb9b46848f4bcfdf6796f20"),
    ("both", "core"): ("de5b7e028b1a7e77b50a10db7e8998d6666bd3de2538c40b127b5190c6b9ba7e",
                       "e3afb7422467fb361511e33b40c2cea6247c111f4f74cb031c264b045c48d781"),
    ("both", "full"): ("65f8f5fe0f65e96c5b8de6d34ceb06797c6610897c92290f6d6011361a16af66",
                       "abf243f8ea41d5c566285ed7d6a1acecfd2f21738f949bbb8d8f07118aaea609"),
    ("config", "core"): ("25832b64dbfc10067d8c17a34b01ba325afa32b3091040367df0b40a587cd6aa",
                         "ea1e579cb8e9592150100abfcdc1741418350354f9d3325dc000126d9b9d7803"),
    ("config", "full"): ("84262b9019c6d36a240ad6f871656a15471c697a17d704e7b54c220e85cd82f6",
                         "4c37ab7abef53a54d1cae41c073b0283e06615f5626876d0c2196a9c32983670"),
    ("style-template", "core"): ("69caedfe4fc4511cbf570ce0088cbb38059b3f3aafd229d1f8811ee3ef1320c9",) * 2,
    ("style-template", "full"): ("69caedfe4fc4511cbf570ce0088cbb38059b3f3aafd229d1f8811ee3ef1320c9",) * 2,
}


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def _nfc(s):
    return len(unicodedata.normalize("NFC", s))


def _cap(m, prof="vbqppl", nb=None, bien=None, dv=None):
    """Cặp (instruction, sổ tay) sinh với VERSION thật."""
    return (m.g.generate("project", m.ver, prof, nb, tier="r5", bien=bien, tai_lieu_dinh_vi=dv),
            m.g.generate_so_tay(m.ver, prof, nb, bien=bien, tai_lieu_dinh_vi=dv))


def _chay(m, *argv):
    """Gọi CLI thật trong tiến trình; trả (rc, stdout, stderr)."""
    ra, loi = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi):
        try:
            rc = m.tl.main(["--profile", "vbqppl", "instructions", *argv])
        except SystemExit as exc:            # argparse từ chối đối số
            rc = exc.code
    return rc, ra.getvalue(), loi.getvalue()


def _a1(m):
    return [] if _sha((m.mau / "instruction_r5.md").read_bytes()) == _SHA_INSTR else ["mẫu instruction lệch byte r5.2"]


def _a2(m):
    b = (m.mau / "so_tay_r5.md").read_bytes()
    goc = b.replace(_O_PB.encode(), "Phiên bản: so-tay-r2.1 (24/12/2026)".encode("utf-8"))
    lech = [] if b.count(_O_PB.encode()) == 2 else ["số ô phiên bản = %d, đòi 2" % b.count(_O_PB.encode())]
    return lech + ([] if _sha(goc) == _SHA_SO_TAY else ["mẫu sổ tay lệch byte so-tay-r2.1"])


def _r1858_size_8000(m):
    lech = []
    for prof, nb in _PROFILE:
        ins, st = _cap(m, prof, nb, {b: "x" * 55 for b in _BAY})
        kq = m.g.audit_r5(ins, st)
        if _nfc(ins) > 8000 or not kq["ok"] or kq["size_chars"] != _nfc(ins) or "{{" in ins:
            lech.append("%s: %d ký tự, audit %s" % (prof, _nfc(ins), kq["missing"]))
    return lech


def _r1858_tran_8000_hang(m):
    ins, st = _cap(m)
    lech = []
    # Độn bằng chữ TỔ HỢP (e + dấu sắc rời = 2 mã, 1 ký tự NFC): đo nhầm độ dài thô thì ca 8.000 cũng đỏ.
    for dich, dat in ((8000, True), (8001, False)):
        don = ins + "é" * (dich - _nfc(ins))
        kq = m.g.audit_r5(don, st)
        if _nfc(don) != dich or kq["size_ok"] is not dat or kq["ok"] is not dat:
            lech.append("%d ký tự: size_ok=%s ok=%s" % (dich, kq["size_ok"], kq["ok"]))
    return lech


def _r1858_cau_neo(m):
    ins, st = _cap(m)
    lech = ["r5 thiếu %r" % c for c in _NEO if c not in ins]
    if _NEO[0] in m.g.generate("project", m.ver, tier="core"):
        lech.append("tier core có câu neo của r5 (vế âm hỏng)")
    lech += ["audit_r5 bỏ lọt khi mất %r" % c for c in _NEO if m.g.audit_r5(ins.replace(c, "…"), st)["ok"]]
    return lech


def _r1858_so_tay_required_project(m):
    lech = []
    for prof, nb in _PROFILE:
        ins, st = _cap(m, prof, nb)
        thieu = m.g.audit(st, "project")["missing"]
        if thieu:
            lech.append("%s thiếu %s" % (prof, thieu))
        if nb and nb not in st:
            lech.append("%s: sổ tay không mang notebook %s" % (prof, nb))
        if m.g.audit_r5(ins, st.replace("hard cap", "…"))["ok"]:
            lech.append("%s: audit_r5 bỏ lọt sổ tay thiếu khóa REQUIRED_PROJECT" % prof)
    return lech


def _r1858_vi_tri_khoi(m):
    lech = []
    for prof, nb in _PROFILE:
        dong = _cap(m, prof, nb)[1].split("\n")
        kho = [i for i, d in enumerate(dong) if d.startswith(_KHO)]
        if len(kho) != 1 or dong.count(_CLAUDE) != 1 or dong.count(_CHATGPT) != 1:
            lech.append("%s: mốc không duy nhất" % prof)
            continue
        dau, cuoi = kho[0], dong.index(_CHATGPT)
        if not dong.index(_CLAUDE) < dau < cuoi:
            lech.append("%s: mục chèn sai vị trí" % prof)
        doan = dong[dau + 1:cuoi]
        if dong[dau] != _KHO + " — sinh bởi tra-luat v" + m.ver:
            lech.append("%s: tiêu đề mục chèn %r" % (prof, dong[dau]))
        if not any(d.startswith("Mục này chỉ cho cách dùng công cụ tra-luat. ") for d in doan[:2]):
            lech.append("%s: thiếu câu mở đầu cố định" % prof)
        lech += ["%s: thiếu #### %s" % (prof, k) for k in
                 ("project_orchestration_contract", "SKILL_OF_RECORD", "chat_luong_truy_van_notebooklm",
                  "nap_nguon_va_cap_nhat_corpus", "manifest_fallback") if "#### " + k not in doan]
        lech += ["%s: tiêu đề sai cấp %r" % (prof, d) for d in doan if d.startswith(("# ", "## ", "### "))]
        lech += ["%s: còn khối %s" % (prof, k) for k in ("van_phong_tra_loi", "cau_truc_tra_loi_mac_dinh")
                 if k in "\n".join(doan)]
        # đúng các khối tier core, cùng thứ tự: gỡ câu mở đầu và cấp tiêu đề rồi so với chính nguồn sinh
        mong = [k.strip() for k in m.g._target_blocks("project", m.ver, prof, nb, None, None, tier="core")[1:]
                if "van_phong_tra_loi" not in k and "cau_truc_tra_loi_mac_dinh" not in k]
        if "\n".join(doan[3:]).replace("#### ", "## ").strip() != "\n\n".join(mong):
            lech.append("%s: khối chèn không trùng khối tier core" % prof)
    return lech


def _r1858_phien_ban_khop(m):
    lech = []
    for prof, nb in _PROFILE:
        ins, st = _cap(m, prof, nb)
        pb, dong = "Phiên bản: so-tay-r3/%s/v%s" % (prof, m.ver), st.split("\n")
        if dong[0] != pb or pb not in dong[4] or "dòng đầu ghi `%s`" % pb not in ins:
            lech.append("%s: phiên bản không khớp ba chỗ" % prof)
        if "`so-tay-%s.md`" % prof not in ins or "(profile %s)" % prof not in ins or "mô-đun: P, N;" not in ins:
            lech.append("%s: ô tự điền sai" % prof)
        for ten, i2, s2 in (("dòng 5", ins, "\n".join(dong[:4] + [dong[4].replace(pb, "Phiên bản: khác")] + dong[5:])),
                            ("dòng 1", ins, "\n".join(["Phiên bản: so-tay-r3/khac/v1"] + dong[1:])),
                            ("tiền tố", ins.replace("so-tay-r3", "so-tay-r2"), st.replace("so-tay-r3", "so-tay-r2"))):
            if m.g.audit_r5(i2, s2)["ok"]:
                lech.append("%s: audit_r5 bỏ lọt lệch %s" % (prof, ten))
    return lech


def _r1858_con_trong(m):
    lech = []
    for bien, mong in ((None, _BAY), ({"NGAY_CHOT": "31/12/2026"}, tuple(b for b in _BAY if b != "NGAY_CHOT"))):
        ins, st = _cap(m, bien=bien)
        kq = m.g.audit_r5(ins, st)
        if tuple(kq["con_trong"]) != mong or not kq["ok"] or any("{{%s}}" % b not in ins for b in mong):
            lech.append("bien=%s: con_trong=%s missing=%s" % (bien, kq["con_trong"], kq["missing"]))
    ins, st = _cap(m)
    if m.g.audit_r5(ins + "{{LA}}", st)["ok"]:
        lech.append("audit_r5 bỏ lọt ô lạ trong instruction")
    return lech


def _r1858_cli_chan(m):
    lech = []
    r5 = ("--target", "project", "--tier", "r5")
    with tempfile.TemporaryDirectory() as td:
        tep = str(Path(td) / "st.md")
        # (đối số, chuỗi phải có trong stderr): đòi lý do đúng, không chỉ rc 2
        ca = [(("--target", "nlm", "--tier", "r5"), "--target project"),
              (("--tier", "r5"), "--target project"),
              ((*r5, "--bien", "NGAY_CHOT"), "thiếu dấu"),
              ((*r5, "--bien", "PROFILE=x"), "không thuộc"),
              ((*r5, "--bien", "NGAY_CHOT="), "rỗng"),
              ((*r5, "--bien", "NGAY_CHOT=  "), "rỗng"),
              ((*r5, "--bien", "NGAY_CHOT=a", "--bien", "NGAY_CHOT=b"), "lặp"),
              ((*r5, "--out", tep, "--so-tay-out", tep), "cùng một tệp")]
        for tier in ("core", "full"):
            for co, gt in (("--bien", "NGAY_CHOT=x"), ("--so-tay-out", tep), ("--tai-lieu-dinh-vi", "x"),
                           ("--tai-lieu-quy-trinh", "x")):
                ca.append((("--target", "project", "--tier", tier, co, gt), co + " chỉ dùng với --tier r5"))
        for argv, ly_do in ca:
            rc, ra, loi = _chay(m, *argv)
            if rc != 2 or ly_do not in loi or ra:
                lech.append("%s: rc=%s stderr=%r" % (" ".join(argv), rc, loi[:120]))
        if Path(tep).exists():
            lech.append("lệnh bị chặn mà vẫn ghi tệp")
    rc, ra, _ = _chay(m, *r5, "--bien", "MO_TA_VIEC= a=b ", "--tai-lieu-quy-trinh", "quy-trinh.md")
    if rc != 0 or "việc: a=b;" not in ra or "`quy-trinh.md`" not in ra:
        lech.append("giá trị chứa '=' hoặc --tai-lieu-quy-trinh: rc=%s" % rc)
    for t in ("nlm", "both", "config", "style-template"):
        try:
            m.g.generate(t, m.ver, tier="r5")
            lech.append("generate(%s, r5) không ném ValueError" % t)
        except ValueError:
            pass
    return lech


def _r1858_cli_ghi_tep(m):
    lech = []
    ins, st = _cap(m)
    r5 = ("--target", "project", "--tier", "r5")
    with tempfile.TemporaryDirectory() as td:
        def goi(ten, *co, out=False, so_tay=False):
            a, b = Path(td) / (ten + "-i.md"), Path(td) / (ten + "-s.md")
            rc, ra, loi = _chay(m, *r5, *co, *(("--out", str(a)) if out else ()),
                                *(("--so-tay-out", str(b)) if so_tay else ()))
            if rc != 0:
                lech.append("%s: rc=%s %s" % (ten, rc, loi[:120]))
            for tep, co_ghi, mong in ((a, out, ins), (b, so_tay, st)):
                if tep.exists() is not co_ghi or (co_ghi and tep.read_bytes() != mong.encode("utf-8")):
                    lech.append("%s: tệp %s không đúng giá trị hàm trả" % (ten, tep.name))
            return ra, loi

        ra, _ = goi("hai", out=True, so_tay=True)
        if ra:
            lech.append("hai tệp mà stdout không rỗng")
        ra, _ = goi("chi_out", out=True)
        if ra.strip() != st.strip() or _NGAN in ra.split("\n"):
            lech.append("chỉ --out: stdout phải đúng là sổ tay, không dòng ngăn")
        ra, _ = goi("chi_so_tay", so_tay=True)            # H-01 của lease
        if ra.strip() != ins.strip() or _NGAN in ra.split("\n"):
            lech.append("chỉ --so-tay-out: stdout phải đúng là instruction, không dòng ngăn")
        ra, _ = goi("khong_co")
        dong = ra.split("\n")
        if dong.count(_NGAN) != 1 or ra.strip() != ins.strip() + "\n" + _NGAN + "\n" + st.strip():
            lech.append("không tệp nào: stdout phải là instruction, một dòng ngăn, sổ tay")
        ra, loi = goi("check", "--check", out=True, so_tay=True)
        try:
            kq = json.loads(loi)
        except ValueError:
            kq = {}
        if ra or kq != m.g.audit_r5(ins, st):
            lech.append("--check: stderr phải là đúng JSON kết quả kiểm, stdout rỗng")
        # audit không đạt ⇒ rc 1 mà vẫn ghi đủ hai tệp
        a, b = Path(td) / "dai-i.md", Path(td) / "dai-s.md"
        rc, _, loi = _chay(m, *r5, "--bien", "MO_TA_VIEC=" + "x" * 900, "--out", str(a), "--so-tay-out", str(b))
        if rc != 1 or not a.is_file() or not b.is_file() or "KHÔNG ĐẠT" not in loi:
            lech.append("audit không đạt: rc=%s, phải là 1 và vẫn ghi hai tệp" % rc)
    return lech


def _r1858_dau_ra_cu(m):
    return ["%s/%s/%s đổi đầu ra" % (t, k, prof) for (t, k), bam in _CU.items()
            for (prof, nb), mong in zip(_PROFILE, bam)
            if _sha(m.g.generate(t, _V_BASE, prof, nb, tier=k).encode("utf-8")) != mong]


def _r1858_so_tay_bien(m):
    lech = []
    ten_tg, o_dv = "{{TEN_TAC_GIA}}", "{{TAI_LIEU_DINH_VI}}"
    ins, st = _cap(m, bien={"TEN_TAC_GIA": "Nguyễn Văn A"}, dv="dinh-vi.md")
    ins0, st0 = _cap(m)
    if "**Nguyễn Văn A**" not in st or "`dinh-vi.md`" not in st or ten_tg in st or o_dv in st:
        lech.append("vế điền: sổ tay chưa điền đủ hai ô")
    if "Nguyễn Văn A" not in ins or "`dinh-vi.md`" not in ins:
        lech.append("vế điền: instruction không mang cùng giá trị")
    if ten_tg not in st0 or "`không áp dụng`" not in st0 or o_dv in st0:
        lech.append("vế không truyền: sai ô trống hoặc mặc định")
    for ten, i, s in (("điền", ins, st), ("không truyền", ins0, st0)):
        if any(o not in s.split("\n")[4] for o in _TEN_O):
            lech.append("vế %s: dòng 5 mất tên ô" % ten)
        if not m.g.audit_r5(i, s)["ok"]:
            lech.append("vế %s: audit_r5 %s" % (ten, m.g.audit_r5(i, s)["missing"]))
    for ten, i, s in (("(i) instruction đã điền tên, sổ tay chưa", ins, st0),
                      ("(ii) dòng 5 mất tên ô", ins0, st0.replace(_TEN_O[1], "`x`")),
                      ("(iii) còn ô định vị", ins0, st0.replace("`không áp dụng`", "`%s`" % o_dv)),
                      ("(iv) bản sao tên ô dòng 5 ở dòng khác", ins0, st0 + _TEN_O[0])):
        # (i) cố ý dùng st0 với instruction khác; các ca kia mà s vẫn là st0 thì phép sửa không có tác dụng
        if (i is ins0 and s in (st0, "")) or m.g.audit_r5(i, s)["ok"]:
            lech.append("audit_r5 bỏ lọt %s" % ten)
    return lech


def _r1858_so_tay_hoi_cheo(m):
    """A15: hàng "Định vị trên kho" và khối manifest_fallback cùng nói hỏi project trước, không thấy mới hỏi chéo."""
    lech = []
    for prof, nb in _PROFILE:
        st = unicodedata.normalize("NFC", _cap(m, prof, nb)[1])
        dong = st.split("\n")
        if "không hỏi chéo" in st.lower():
            lech.append("%s: (i) còn câu cấm hỏi chéo" % prof)
        hang = [d for d in dong if d.startswith("| Định vị trên kho |")]
        if len(hang) != 1 or any(c not in hang[0] for c in ("hỏi notebook của project trước", "manifest_fallback")):
            lech.append("%s: (ii) hàng Định vị trên kho sai (%d hàng)" % (prof, len(hang)))
        dau = [i for i, d in enumerate(dong) if d.startswith(_KHO)]
        if len(dau) != 1 or dong.count(_CHATGPT) != 1:
            lech.append("%s: (iii) mốc mục Kho tra-luat không duy nhất" % prof)
            continue
        doan = dong[dau[0]:dong.index(_CHATGPT)]
        if doan.count("#### manifest_fallback") != 1:
            lech.append("%s: (iii) mục Kho tra-luat phải có đúng một khối manifest_fallback" % prof)
            continue
        khoi = doan[doan.index("#### manifest_fallback") + 1:]
        het = next((i for i, d in enumerate(khoi) if d.startswith("#### ")), len(khoi))
        if "cross_notebook_query" not in "\n".join(khoi[:het]):
            lech.append("%s: (iii) khối manifest_fallback thiếu cross_notebook_query" % prof)
    return lech


_CA = (("A1", _a1), ("A2", _a2), ("A3", _r1858_size_8000), ("A3b", _r1858_tran_8000_hang), ("A4", _r1858_cau_neo),
       ("A5", _r1858_so_tay_required_project), ("A6", _r1858_vi_tri_khoi), ("A7", _r1858_phien_ban_khop),
       ("A8", _r1858_con_trong), ("A9", _r1858_cli_chan), ("A10", _r1858_cli_ghi_tep), ("A11", _r1858_dau_ra_cu),
       ("A13", _r1858_so_tay_bien), ("A15", _r1858_so_tay_hoi_cheo))


class _Moi:
    """Những thứ các ca dùng chung: module tl, generator, VERSION thật, thư mục mẫu."""

    def __init__(self, tl_module):
        import gen_instructions
        self.tl, self.g, self.ver = tl_module, gen_instructions, tl_module.VERSION
        self.mau = Path(gen_instructions.__file__).resolve().parent.parent / "templates"


def run(tl_module):
    m = _Moi(tl_module)
    dat = True
    for ma, ham in _CA:
        try:
            lech = ham(m)
        except Exception as exc:             # một ca hỏng không che các ca sau
            lech = ["%s: %s" % (type(exc).__name__, exc)]
        if lech:
            dat = False
            print("[%s] FAIL %s: %s" % (TEST_ID, ma, " | ".join(lech[:4])), file=sys.stderr)
    return dat
