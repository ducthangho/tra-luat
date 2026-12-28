"""N3 của wp2124: delta `doc-claims-check` giữa base và H, chỉ nhận khi CẢ HAI báo cáo đầy đủ rồi mới so nguyên byte.

Dùng: python3 -I kiem_dc.py <thư mục base> <thư mục H>   (mỗi thư mục có out.json, err.txt, rc.txt do lệnh đo ghi)
      python3 -I kiem_dc.py --tu-thu
Một báo cáo đầy đủ khi: rc là 0 hay 1 và khớp `ok` (0 ⇔ true); stderr rỗng; JSON đọc được; `schema` đúng
`doc_claims_check.v1`; `files_scanned` > 0; `layers` đúng bộ mười lớp; `layers_skipped` rỗng; `advisory_count` bằng số
phần tử `advisories` và `claims_flagged` bằng số `flags` cộng số `advisories`. Hai báo cáo đầy đủ thì N3 đạt khi hai `out.json` bằng nhau từng byte. In một dòng `N3 ĐẠT …` hay
`N3 KHÔNG ĐẠT <lý do>`; rc 0 khi đạt, 1 khi không.
"""
import json
import pathlib
import sys
import tempfile

LOP = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L12"]


def day_du(thu_muc):
    """Trả (bytes của out.json, None) khi đầy đủ, hay (None, lý do)."""
    t = pathlib.Path(thu_muc)
    try:
        rc = int((t / "rc.txt").read_text().strip())
        err = (t / "err.txt").read_bytes()
        raw = (t / "out.json").read_bytes()
    except (OSError, ValueError) as e:
        return None, f"{t.name}: không đọc được tệp đo ({type(e).__name__})"
    if rc not in (0, 1):
        return None, f"{t.name}: rc={rc}"
    if err:
        return None, f"{t.name}: stderr không rỗng ({len(err)} byte)"
    try:
        d = json.loads(raw.decode("utf-8"))
    except ValueError as e:
        return None, f"{t.name}: JSON hỏng ({type(e).__name__})"
    if not isinstance(d, dict) or d.get("schema") != "doc_claims_check.v1":
        return None, f"{t.name}: schema sai"
    if (rc == 0) is not (d.get("ok") is True):
        return None, f"{t.name}: rc={rc} không khớp ok={d.get('ok')!r}"
    fs = d.get("files_scanned")
    if not isinstance(fs, int) or fs <= 0:
        return None, f"{t.name}: files_scanned={fs!r}"
    if d.get("layers") != LOP:
        return None, f"{t.name}: layers={d.get('layers')!r}"
    if d.get("layers_skipped") != {}:
        return None, f"{t.name}: layers_skipped={d.get('layers_skipped')!r}"
    co, kn = d.get("flags"), d.get("advisories")
    if not isinstance(co, list) or not isinstance(kn, list) or d.get("advisory_count") != len(kn):
        return None, f"{t.name}: flags/advisories hỏng hay advisory_count lệch"
    if d.get("claims_flagged") != len(co) + len(kn):
        return None, f"{t.name}: claims_flagged không bằng số flags cộng số advisories"
    return raw, None


def kiem(base, h):
    a, ly_do = day_du(base)
    if a is None:
        return False, ly_do
    b, ly_do = day_du(h)
    if b is None:
        return False, ly_do
    if a != b:
        return False, f"hai báo cáo khác nhau ({len(a)} và {len(b)} byte)"
    return True, f"hai báo cáo đầy đủ, bằng nhau từng byte ({len(a)} byte)"


def _ghi(t, out, err=b"", rc=1):
    t.mkdir()
    (t / "out.json").write_bytes(out)
    (t / "err.txt").write_bytes(err)
    (t / "rc.txt").write_text(str(rc))


def tu_thu():
    mau = {"ok": False, "schema": "doc_claims_check.v1", "files_scanned": 3, "claims_flagged": 3, "advisory_count": 2, "layers": LOP,
           "layers_skipped": {}, "flags": [{"reason": "r1"}], "advisories": [{"reason": "a"}, {"reason": "a"}]}

    def j(**doi):
        d = dict(mau, **doi)
        return json.dumps(d, ensure_ascii=False, indent=2).encode("utf-8")

    goc = j()
    ca = [
        ("bang_nhau", goc, {}, True),
        ("doi_reason", j(flags=[{"reason": "r2"}]), {}, False),
        ("doi_so_lan_advisory", j(advisories=[{"reason": "b"}, {"reason": "a"}]), {}, False),
        ("cat_cut_hai_phia", goc[:40], {"cat_ca_hai": True}, False),
        ("stderr_mot_phia", goc, {"err": b"OSError"}, False),
        ("bo_lop_hai_phia", j(layers_skipped={"L8": "rong"}), {"ca_hai": True}, False),
        ("thieu_lop_hai_phia", j(layers=LOP[:-1]), {"ca_hai": True}, False),
        ("rc_lech_ok", goc, {"rc": 0}, False),
        ("rc_2", goc, {"rc": 2}, False),
        ("khong_quet_tep", j(files_scanned=0), {"ca_hai": True}, False),
        ("dem_co_lech", j(claims_flagged=2), {"ca_hai": True}, False),
        ("dem_advisory_lech", j(advisory_count=1), {"ca_hai": True}, False),
        ("schema_sai", j(schema="x"), {"ca_hai": True}, False),
    ]
    dat = 0
    for ten, h_out, tuy, can in ca:
        with tempfile.TemporaryDirectory() as tmp:
            tp = pathlib.Path(tmp)
            b_out = h_out if (tuy.get("ca_hai") or tuy.get("cat_ca_hai")) else goc
            _ghi(tp / "base", b_out)
            _ghi(tp / "h", h_out, tuy.get("err", b""), tuy.get("rc", 1))
            kq, mo_ta = kiem(tp / "base", tp / "h")
        dung = kq is can
        dat += dung
        print(f"{'DAT' if dung else 'KHONG DAT'}  {ten}: kiem={kq} can={can} ({mo_ta})")
    print(f"TONG: {dat}/{len(ca)}")
    return 0 if dat == len(ca) else 1


def main(a):
    if a == ["--tu-thu"]:
        return tu_thu()
    if len(a) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    kq, mo_ta = kiem(a[0], a[1])
    print(f"N3 {'ĐẠT' if kq else 'KHÔNG ĐẠT'} {mo_ta}")
    return 0 if kq else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
