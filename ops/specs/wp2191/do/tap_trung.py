"""Bộ chạy tập trung r3 cho packet_loop_test.py (wp2191; dùng lại cho wp2192). Không đọc dòng in của `_legacy_main`.

Dùng (ở gốc một clone sạch, `git config core.abbrev 7`):
  python3 tap_trung.py --ghi-ky-vong TEP  <tệp test> --tin-dung P [P…] [--giu-mau P [P…]]
  python3 tap_trung.py --ky-vong TEP      <tệp test> --tin-dung P [P…] [--giu-mau P [P…]] [--tieu-chi C [C…]]

Hợp đồng:
1. Nạp tệp test làm module `m`. T = ca có tên bắt đầu bằng một tiền tố `--tin-dung`; G = ca theo `--giu-mau`, trừ T. Mỗi tiền tố
   phải khớp ít nhất một ca; ở `--ky-vong` T khác rỗng (`--ghi-ky-vong` cho phép T rỗng để đo nền khi nhóm mới chưa tồn tại). Đột biến nhóm `tin_dung` = tập đích khác rỗng và nằm trong T; nhóm `giu_mau` = tập đích
   khác rỗng và nằm trong G. Đột biến có đích giao T ∪ G mà không nằm trọn trong T hay trọn trong G là lỗi `LOI_NHOM`. Đột biến
   khác không thuộc phép đo này.
2. Mỗi đột biến áp bằng chính `m._cap_thay_the`, `m._phan_loai_dot_bien` như `_legacy_main`: thiếu mỏ neo là lỗi; đột biến sửa tệp
   test thì nạp module mới từ bản đã sửa và dùng `chay_suite`, `_doi_chung_khac_ho`, `_controls1187`, `_controls1174` của module đó.
   Mọi ID trong (đích ∪ đối chứng) phải có trong kết quả; mọi đối chứng phải `None`. Mọi giá trị được phân loại bằng
   `_phan_loai_giet` của CHÍNH module đã chạy đột biến ấy (`SONG`, `BO_QUA`, `TIN_DUNG_GIA`, `GIET`), không bằng lớp của module gốc.
   - `tin_dung`: mỗi đích phải xếp `GIET` VÀ có giá trị kiểu đúng `str` bắt đầu bằng `ChotWp2191: (` + repr(tên ca) + `,` (tức ném
     `ChotWp2191(tên ca, <chi tiết>…)` với ít nhất hai đối số). Còn lại là `KHONG_GIET`.
   - `giu_mau` ngoài `do_san`: mỗi đích phải xếp `GIET` hay `TIN_DUNG_GIA` (chỉ khẳng định đột biến cũ vẫn chết, không khẳng định chết
     đúng lý do); `SONG`, `BO_QUA` là `CU_SONG`.
   - `do_san`: mọi đích `SONG` là đúng chữ ký đã đo; mọi đích `GIET` thì in `HET_DO_SAN` (thông tin, không lỗi); kết cục khác (có
     `BO_QUA`, `TIN_DUNG_GIA`, hay trộn) là `DO_SAN_LECH`.
3. Lượt nền: `m.chay_suite(m.CANONICAL, …, chi_chay=T ∪ G ∪ mọi đối chứng)`. Mỗi ID phải có trong kết quả và có giá trị `None`.
4. Tệp kỳ vọng (JSON): `ca` (ID của lượt nền), `dot_bien` ({tên: {nhom, tim, thay, dich, doi_chung}}, `tim`/`thay` là sha256 UTF-8),
   `do_san` (tên), `thay_the` ({tên cũ: tên mới}), `bang_a` ({tên đột biến `tin_dung`: mã tiêu chí}). `--ky-vong`: đủ năm khoá, `ca` và `dot_bien` khác rỗng; tập `ca` bằng TUYỆT ĐỐI
   tập ID đo được; tập khoá `dot_bien` trừ khoá của `thay_the` bằng tuyệt đối tập đột biến đo được; mỗi giá trị của `thay_the` là
   một đột biến `tin_dung` có mặt; mọi trường của từng đột biến bằng nhau; mỗi tên `do_san` là đột biến `giu_mau` có mặt; tập khoá
   `bang_a` bằng tuyệt đối tập đột biến `tin_dung`, mỗi giá trị là chuỗi khác rỗng và khác `"?"`; với `--tieu-chi`, mỗi mã liệt kê là
   giá trị của ít nhất một khoá (`THIEU_TIEU_CHI`). `--ghi-ky-vong` ghi tệp từ lượt đo, `do_san` = đột biến `giu_mau` mà mọi đích
   `SONG`, `thay_the` rỗng, `bang_a` = mỗi đột biến `tin_dung` gán `"?"` (điền tay; tệp ấy là đối tượng review).
5. Mỗi lỗi in một dòng có nhãn (`LOI_TIEN_TO`, `LOI_KY_VONG`, `LECH_KY_VONG`, `THIEU_ID`, `NEN_DO`, `MAT_NEO`, `DOI_CHUNG_CHET`,
   `KHONG_GIET`, `CU_SONG`, `DO_SAN_LECH`, `LOI_NHOM`, `THIEU_TIEU_CHI`). Hai dòng cuối: giờ UTC, rồi
   `TAP_TRUNG: ca=<n> tin_dung=<a> giu_mau=<b> do_san=<d> loi=<t> rc=<0|1>`. Thiếu dòng cuối ⇒ KHÔNG ĐO ĐƯỢC.
Không sửa tệp nào ngoài tệp kỳ vọng ở chế độ ghi; bản đột biến nằm trong thư mục tạm. Mọi module (gốc và đột biến) được biên dịch
thẳng từ mã nguồn bằng `compile`, không đọc, không ghi `.pyc`: `.pyc` cũ cùng (mtime theo giây, kích thước) làm chạy mã của bản trước.
"""
import datetime
import hashlib
import json
import sys
import tempfile
import types
from pathlib import Path

sys.dont_write_bytecode = True


def nap(ten, duong):
    mod = types.ModuleType(ten)
    mod.__file__ = str(duong)
    sys.modules[ten] = mod
    exec(compile(duong.read_text(encoding="utf-8"), str(duong), "exec"), mod.__dict__)
    return mod


def chay(argv):
    che_do = argv[0] if argv[:1] in (["--ghi-ky-vong"], ["--ky-vong"]) else None
    if che_do is None or len(argv) < 5:
        print("dùng: --ghi-ky-vong|--ky-vong TEP <tệp test> --tin-dung P… [--giu-mau P…]")
        return 2
    tep_kv, duong, td, gm, tc, cur = Path(argv[1]), Path(argv[2]).resolve(), [], [], [], None
    for x in argv[3:]:
        if x in ("--tin-dung", "--giu-mau", "--tieu-chi"):
            cur = {"--tin-dung": td, "--giu-mau": gm, "--tieu-chi": tc}[x]
        elif cur is None:
            print("dùng: giá trị phải đứng sau --tin-dung, --giu-mau hoặc --tieu-chi")
            return 2
        else:
            cur.append(x)
    loi = []

    def bao(*x):
        loi.append(x)
        print(*x)

    sys.path.insert(0, str(duong.parent))
    m = nap("packet_loop_test", duong)
    sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
    ten_ca = [t for t, _ in m.CASES]
    for p in td + gm:
        if not any(t.startswith(p) for t in ten_ca):
            bao("LOI_TIEN_TO", p)
    T = {t for t in ten_ca if td and t.startswith(tuple(td))}
    G = {t for t in ten_ca if gm and t.startswith(tuple(gm))} - T
    if not T and che_do == "--ky-vong":
        bao("LOI_TIEN_TO", "tin_dung_rong")
    nhom = {}
    for ten, (tim, thay, dich) in m.MUTANTS.items():
        if dich and set(dich) <= T:
            nhom[ten] = "tin_dung"
        elif dich and set(dich) <= G:
            nhom[ten] = "giu_mau"
        elif dich and set(dich) & (T | G):
            bao("LOI_NHOM", ten)

    goc = m.CANONICAL.read_text(encoding="utf-8")
    goc_test = duong.read_text(encoding="utf-8")
    mo_ta, ket_mut = {}, {}
    with tempfile.TemporaryDirectory(prefix="tap_trung_") as tmp:
        tmp = Path(tmp)
        for ten in sorted(nhom):
            tim, thay, dich = m.MUTANTS[ten]
            mo_ta[ten] = {"nhom": nhom[ten], "tim": sha(tim), "thay": sha(thay), "dich": sorted(dich), "doi_chung": None}
            cap = m._cap_thay_the(tim, thay)
            than, dbt, thieu = m._phan_loai_dot_bien(ten, cap, goc, goc_test)
            if thieu:
                bao("MAT_NEO", ten)
                continue
            d = tmp / ("m_" + sha(ten)[:12])
            d.mkdir()
            for t, th in cap:
                than = than.replace(t, th, 1)
            (d / "packet_loop.py").write_text(goc if dbt else than, encoding="utf-8", newline="\n")
            lch = m.CANONICAL.parent / "launcher.py"
            if lch.exists():
                (d / "launcher.py").write_text(lch.read_text(encoding="utf-8"), encoding="utf-8")
            suite = m
            if dbt:
                (d / "packet_loop_test.py").write_text(than, encoding="utf-8", newline="\n")
                suite = nap("packet_loop_test_" + sha(ten)[:12], d / "packet_loop_test.py")
                suite.HERE, suite.ROOT = m.HERE, getattr(m, "ROOT", None)
            dc = sorted(set(suite._doi_chung_khac_ho(dich)) | set(suite._controls1187(ten, dich))
                        | set(suite._controls1174(ten, dich)))
            mo_ta[ten]["doi_chung"] = dc
            can = set(dich) | set(dc)
            ket = suite.chay_suite(d / "packet_loop.py", d, chi_chay=can)
            for t in sorted(can - set(ket)):
                bao("THIEU_ID", ten, t)
            ket_mut[ten] = (ket, suite)
            for t in dc:
                if t in ket and ket[t] is not None:
                    bao("DOI_CHUNG_CHET", ten, t)
        can_nen = T | G | {t for v in mo_ta.values() for t in (v["doi_chung"] or [])}
        nen = m.chay_suite(m.CANONICAL, tmp / "nen", chi_chay=can_nen)
        for t in sorted(can_nen):
            if t not in nen:
                bao("THIEU_ID", "nen", t)
            elif nen[t] is not None:
                bao("NEN_DO", t, type(nen[t]).__name__, str(nen[t])[:160])

    kv = None
    if che_do == "--ky-vong":
        try:
            kv = json.loads(tep_kv.read_text(encoding="utf-8"))
            if not (isinstance(kv, dict) and set(kv) >= {"ca", "dot_bien", "do_san", "thay_the", "bang_a"} and kv["ca"] and kv["dot_bien"]):
                raise ValueError("thiếu khoá hoặc rỗng")
        except Exception as ex:  # noqa: BLE001 — tệp kỳ vọng hỏng là lỗi đo, không phải sự cố
            bao("LOI_KY_VONG", type(ex).__name__, str(ex)[:80])
            kv = None
    if kv:
        do_san = set(kv["do_san"])
    elif che_do == "--ky-vong":
        do_san = set()
    else:
        do_san = {t for t in ket_mut if nhom[t] == "giu_mau"
                  and all(ket_mut[t][1]._phan_loai_giet(ket_mut[t][0].get(x)) == "SONG" for x in m.MUTANTS[t][2])}
    for ten in sorted(ket_mut):
        (ket, suite), dich = ket_mut[ten], m.MUTANTS[ten][2]
        loai = {t: suite._phan_loai_giet(ket.get(t)) for t in dich}
        if nhom[ten] == "tin_dung":
            for t in dich:
                v = ket.get(t)
                if not (loai[t] == "GIET" and type(v) is str and v.startswith("ChotWp2191: (" + repr(t) + ",")):
                    bao("KHONG_GIET", ten, t, loai[t], str(v)[:120])
        elif ten in do_san:
            if set(loai.values()) == {"GIET"}:
                print("HET_DO_SAN", ten)
            elif set(loai.values()) != {"SONG"}:
                bao("DO_SAN_LECH", ten, sorted(set(loai.values())))
        else:
            for t in dich:
                if loai[t] not in ("GIET", "TIN_DUNG_GIA"):
                    bao("CU_SONG", ten, t, loai[t])
    if kv:
        if set(kv["ca"]) != can_nen:
            bao("LECH_KY_VONG", "ca", sorted(set(kv["ca"]) ^ can_nen)[:20])
        cu = set(kv["thay_the"])
        if set(kv["dot_bien"]) - cu != set(mo_ta):
            bao("LECH_KY_VONG", "dot_bien", sorted((set(kv["dot_bien"]) - cu) ^ set(mo_ta))[:20])
        for moi in kv["thay_the"].values():
            if nhom.get(moi) != "tin_dung":
                bao("LECH_KY_VONG", "thay_the", moi)
        for ten in sorted(set(mo_ta) & set(kv["dot_bien"])):
            for k in ("nhom", "tim", "thay", "dich", "doi_chung"):
                if kv["dot_bien"][ten].get(k) != mo_ta[ten][k]:
                    bao("LECH_KY_VONG", ten, k)
        for ten in sorted(do_san):
            if nhom.get(ten) != "giu_mau":
                bao("DO_SAN_LECH", ten)
        ba, td_mut = kv["bang_a"], {t for t, v in nhom.items() if v == "tin_dung"}
        if not isinstance(ba, dict) or set(ba) != td_mut or not all(isinstance(v, str) and v and v != "?" for v in ba.values()):
            bao("LECH_KY_VONG", "bang_a", sorted(set(ba) ^ td_mut)[:20] if isinstance(ba, dict) else type(ba).__name__)
        for c in tc:
            if not (isinstance(ba, dict) and c in ba.values()):
                bao("THIEU_TIEU_CHI", c)
    elif che_do == "--ghi-ky-vong":
        tep_kv.write_text(json.dumps({"ca": sorted(can_nen), "dot_bien": mo_ta, "do_san": sorted(do_san), "thay_the": {},
                                      "bang_a": {t: "?" for t, v in sorted(nhom.items()) if v == "tin_dung"}},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    rc = 1 if loi else 0
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    print(f"TAP_TRUNG: ca={len(can_nen)} tin_dung={sum(v == 'tin_dung' for v in nhom.values())} "
          f"giu_mau={sum(v == 'giu_mau' for v in nhom.values())} do_san={len(do_san)} loi={len(loi)} rc={rc}")
    return rc


if __name__ == "__main__":
    sys.exit(chay(sys.argv[1:]))
