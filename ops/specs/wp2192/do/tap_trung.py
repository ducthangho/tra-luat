"""Chạy tập trung packet_loop_test.py (wp2191, wp2192; kế nhiệm bộ chạy r3 của wp2182).

Dùng:
  python3 tap_trung.py --ghi-ky-vong TEP <packet_loop_test.py> <tiền tố> [...]   # trên base: ghi kỳ vọng rồi chạy
  python3 tap_trung.py --ky-vong TEP <packet_loop_test.py> <tiền tố> [...]       # trên H: đối chiếu kỳ vọng

1. Nạp tệp test làm module. Ca ĐÍCH = ca có tên bắt đầu bằng một tiền tố. Đột biến chọn = mọi đột biến mà mọi ca đích của nó nằm trong
   tập ca đích. Ca ĐỐI CHỨNG = hợp `_doi_chung_khac_ho`, `_controls1187`, `_controls1174` của từng đột biến chọn. Sổ chạy = đích ∪
   đối chứng. Tắt chốt toàn sổ AC 18/19.
2. Tệp kỳ vọng (JSON): `ca` (danh sách ID), `dot_bien` ({tên: {"tim": sha256, "thay": sha256, "dich": [ID…], "doi_chung": [ID…]}}),
   `do_san` (tên đột biến được phép KHÔNG in `ok`, ví dụ đỏ sẵn của nền), `thay_the` ({tên cũ: tên mới}). `--ghi-ky-vong` ghi `ca`,
   `dot_bien` của lượt này, `do_san` = các đột biến không in `ok` ở lượt này, `thay_the` rỗng.
3. `--ky-vong`: mỗi ID của `ca` phải có trong sổ chạy; mỗi đột biến của `dot_bien` (trừ khoá của `thay_the`) phải có mặt với đúng
   `tim`, `thay`, `dich`, `doi_chung`; khoá đột biến tên mới trong `thay_the` phải có mặt. Lệch thì in `LECH_KY_VONG <tên> <trường>`.
4. Bọc `chay_suite`: lời gọi nào không trả đủ ID được đòi thì in `THIEU_ID`; lượt nền có ca `BoQua` thì in `BO_QUA <ID>`.
5. Đọc chính dòng in của `_legacy_main` (bắt stdout): mỗi đột biến chọn không thuộc `do_san` phải có đúng dòng `  ok  <tên> → giết`;
   thiếu thì in `KHONG_OK <tên>`. Mọi dòng `  BỎ QUA  đột biến` làm lượt hỏng (`BO_QUA_DOT_BIEN <tên>`). Đột biến thuộc `do_san` mà
   in `ok` thì in `HET_DO_SAN <tên>` (thông tin, không làm hỏng).
6. Dòng cuối: `TAP_TRUNG: ca_dich=<a> doi_chung=<b> dot_bien=<m> ok=<k> do_san=<d> loi=<t> rc_goc=<r0> rc=<rc>`. `rc_goc` là mã của
   `_legacy_main`; `rc` = 0 khi và chỉ khi `loi` = 0 và mọi dòng `  ĐỎ  ` của `_legacy_main` đều nhắc một đột biến thuộc `do_san`.
Không sửa tệp nào. Đột biến sửa chính tệp test nạp module mới nên lời gọi của nó không qua bộ bọc ở bước 4; bước 5 vẫn đọc dòng in.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import re
import sys
from pathlib import Path

av = sys.argv[1:]
che_do, tep_kv = (av[0], Path(av[1])) if av[:1] in (["--ghi-ky-vong"], ["--ky-vong"]) else (None, None)
if che_do is None:
    sys.exit("thiếu --ghi-ky-vong hoặc --ky-vong")
av = av[2:]
duong, tien_to = Path(av[0]).resolve(), tuple(av[1:])
if not tien_to:
    sys.exit("thiếu tiền tố")
sys.path.insert(0, str(duong.parent))
spec = importlib.util.spec_from_file_location("packet_loop_test", duong)
m = importlib.util.module_from_spec(spec)
sys.modules["packet_loop_test"] = m
spec.loader.exec_module(m)

sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
dich = {t for t, _ in m.CASES if t.startswith(tien_to)}
m.MUTANTS = {t: v for t, v in m.MUTANTS.items() if v[2] and set(v[2]) <= dich}
mo_ta, doi_chung = {}, set()
for ten, (tim, thay, phai_chet) in m.MUTANTS.items():
    dc = set(m._doi_chung_khac_ho(phai_chet)) | set(m._controls1187(ten, phai_chet)) | set(m._controls1174(ten, phai_chet))
    doi_chung |= dc
    mo_ta[ten] = {"tim": sha(tim), "thay": sha(thay), "dich": sorted(phai_chet), "doi_chung": sorted(dc)}
can = dich | doi_chung
loi = []


def bao(nhan, *x):
    loi.append((nhan, *x))
    print(nhan, *x)


for t in sorted(can - {t for t, _ in m.CASES}):
    bao("THIEU_ID", "so_ca", t)
m.CASES = [(t, f) for t, f in m.CASES if t in can]
m.LOP_LACH, m.ANH_XA_LOP_BAT_OAN = [], {}

kv = json.loads(tep_kv.read_text(encoding="utf-8")) if che_do == "--ky-vong" else None
if kv:
    for t in sorted(set(kv["ca"]) - can):
        bao("LECH_KY_VONG", t, "ca")
    for ten, gt in sorted(kv["dot_bien"].items()):
        if ten in kv.get("thay_the", {}):
            continue
        if ten not in mo_ta:
            bao("LECH_KY_VONG", ten, "vang")
            continue
        for k in ("tim", "thay", "dich", "doi_chung"):
            if mo_ta[ten][k] != gt[k]:
                bao("LECH_KY_VONG", ten, k)
    for moi in sorted(kv.get("thay_the", {}).values()):
        if moi not in mo_ta:
            bao("LECH_KY_VONG", moi, "thay_the_vang")

goc_chay, so_goi = m.chay_suite, [0]


def chay_suite_boc(script, tmp, chi_chay=None):
    ket = goc_chay(script, tmp, chi_chay=chi_chay)
    so_goi[0] += 1
    for t in sorted((set(chi_chay) if chi_chay else {t for t, _ in m.CASES}) - set(ket)):
        bao("THIEU_ID", f"loi_goi_{so_goi[0]}", t)
    if so_goi[0] == 1:
        for t in sorted(t for t, v in ket.items() if isinstance(v, m.BoQua)):
            bao("BO_QUA", t)
    return ket


m.chay_suite = chay_suite_boc
dem = io.StringIO()


class Tee(io.TextIOBase):
    def write(self, s):
        sys.__stdout__.write(s)
        dem.write(s)
        return len(s)


with contextlib.redirect_stdout(Tee()):
    rc_goc = m._legacy_main()
ra = dem.getvalue().splitlines()
ok = {x.group(1) for x in (re.match(r"  ok  (\S+) → giết", d) for d in ra) if x}
do_dong = [d for d in ra if d.startswith("  ĐỎ  ")]
do_san = set(kv.get("do_san", [])) if kv else {t for t in m.MUTANTS if t not in ok}
for d in ra:
    x = re.match(r"  BỎ QUA  đột biến (\S+):", d)
    if x:
        bao("BO_QUA_DOT_BIEN", x.group(1))
for ten in sorted(m.MUTANTS):
    if ten not in ok and ten not in do_san:
        bao("KHONG_OK", ten)
    if ten in ok and ten in do_san:
        print("HET_DO_SAN", ten)
do_la = [d for d in do_dong if not any(f"đột biến {t}:" in d for t in do_san)]
for d in do_la:
    bao("DO_LA", d.strip()[:160])
if che_do == "--ghi-ky-vong":
    tep_kv.write_text(json.dumps({"ca": sorted(can), "dot_bien": mo_ta, "do_san": sorted(do_san), "thay_the": {}},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
rc = 0 if not loi else 1
print(f"TAP_TRUNG: ca_dich={len(dich)} doi_chung={len(doi_chung - dich)} dot_bien={len(m.MUTANTS)} ok={len(ok)} "
      f"do_san={len(do_san)} loi={len(loi)} rc_goc={rc_goc} rc={rc}")
sys.exit(rc)
