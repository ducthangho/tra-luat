#!/usr/bin/env python3
"""Kiểm danh mục chuẩn, một chủ sở hữu mỗi pin, khóa và hạn theo dõi nguồn 7 ngày (wp1872 r2) — CHỈ ĐỌC.

Dùng: python -B ops/tool_manager/danh_muc_khoa.py --catalog ops/cong_cu.yaml --lock LOCK.json
      --watch WATCH.json --now-utc YYYY-MM-DDTHH:MM:SSZ
Mã thoát: 2 có policy_violation/unexplained · 3 có stale (stdout có `rows`) hoặc đầu vào sai (stdout
có `error`) · 0 còn lại. Không mạng, không tiến trình con, không tự đổi bản đã duyệt."""
from __future__ import annotations

import importlib.util, json, re, sys, warnings
from datetime import datetime
from pathlib import Path

CHU = "ops/cong_cu.yaml"
CHU_CHO_PHEP = (CHU, "requirements.txt", "ci_workflow")
ACTIONLINT = "1.7.7"
MAX_AGE_SECONDS = 7 * 86400
MAU_UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")

def _nap_doi_chieu():
    """Nạp bản riêng của doi_chieu.py nằm cạnh tệp này, không đụng sys.path hay sys.modules."""
    duong = Path(__file__).resolve().with_name("doi_chieu.py")
    spec = importlib.util.spec_from_file_location("_tl_doi_chieu_isolated", duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def _doc_utc(dc, s):
    dc._doi(isinstance(s, str) and MAU_UTC.fullmatch(s), "thời điểm sai mẫu")
    luc = datetime.fromisoformat(s[:-1] + "+00:00")
    dc._doi(luc.isoformat() == s[:-1] + "+00:00", "thời điểm không chuẩn")  # 24:00:00: tùy bản Python
    return luc
def _qua_han(nay, luc):
    return (nay - luc).total_seconds() > MAX_AGE_SECONDS

def _doc_json(dc, duong, danh_sach, goc, bat_buoc, co_the_null):
    """Đọc lock/watch → (tài liệu, {khóa so sánh: mục}); trường `co_the_null` là chuỗi sạch hoặc null."""
    d = json.loads(dc._doc_anh(duong), object_pairs_hook=dc._cap_khong_trung, parse_constant=int)
    dc._kiem_mien_chuoi(d)
    dc._doi(isinstance(d, dict) and set(d) == {"schema_version", danh_sach, *goc}, "khóa gốc")
    dc._doi(type(d["schema_version"]) is int and d["schema_version"] == 1, "schema_version")
    dc._doi(isinstance(d[danh_sach], list), "danh sách")
    for m in d[danh_sach]:
        dc._doi(isinstance(m, dict) and set(m) == {"key", *bat_buoc, *co_the_null}, "khóa của mục")
        dc._doi(all(m[t] is None or dc._chuoi_sach(m[t]) for t in co_the_null), "chuỗi của mục")
    dc._lap_bang((m["key"], None) for m in d[danh_sach])  # tên sạch, không trùng sau chuẩn hóa
    return d, {dc._chuan(m["key"]): m for m in d[danh_sach]}

def _doc_khoa(dc, duong):
    """→ ({khóa: mục}, {khóa: khóa cha}); đồ thị `transitive_of` không được có chu trình."""
    _, khoa = _doc_json(dc, duong, "entries", (), ("owner_source", "verified"),
                        ("pin", "approved_version", "evidence_ref", "transitive_of", "rationale"))
    for m in khoa.values():
        dc._doi(m["owner_source"] in CHU_CHO_PHEP, "owner_source")
        dc._doi(type(m["verified"]) is bool, "verified")
        dc._doi(not m["verified"] or None not in (m["evidence_ref"], m["approved_version"]), "thiếu bằng chứng")
    cha = {k: dc._chuan(m["transitive_of"]) for k, m in khoa.items() if m["transitive_of"] is not None}
    xong = set()  # mỗi đỉnh có tối đa một cha: đi theo cha, gặp lại vết của chính lượt đi là chu trình
    for k in cha:
        vet = set()
        while k in cha and k not in xong:
            dc._doi(k not in vet, "chu trình transitive_of")
            vet.add(k)
            k = cha[k]
        xong |= vet
    return khoa, cha

def _doc_theo_doi(dc, duong, nay):
    """→ (mốc đóng gói, {khóa: mục}, {khóa: mốc của mục}); mốc mục <= mốc đóng gói <= nay."""
    d, nguon = _doc_json(dc, duong, "sources", ("checked_at_utc",), ("checked_at_utc",), ("latest_released",))
    moc = _doc_utc(dc, d["checked_at_utc"])
    dc._doi(moc <= nay, "mốc đóng gói ở tương lai")
    luc = {k: _doc_utc(dc, m["checked_at_utc"]) for k, m in nguon.items()}
    dc._doi(all(t <= moc for t in luc.values()), "mốc của mục sau mốc đóng gói")
    return moc, nguon, luc

def _trang_thai(k, ke, khoa, cha, nguon, cu):
    """Thứ tự ưu tiên 1–6 ở §3 của đặc tả; nhánh nào khớp trước thì thắng."""
    pin = ke[k][1] if k in ke else None
    muc = khoa.get(k)
    if k == "actionlint" and k in ke and pin != ACTIONLINT: return "policy_violation"
    if muc is None: return "unexplained"  # có trong bản kê, hoặc chỉ có trong theo dõi nguồn
    chu, ghim, duyet = muc["owner_source"], muc["pin"], muc["approved_version"]
    moi = nguon[k]["latest_released"] if k in nguon else None
    if (k == "actionlint" and (chu, ghim, duyet) != (CHU, ACTIONLINT, ACTIONLINT)
            or duyet is not None and not muc["verified"]
            or pin is not None and chu != CHU  # hai chiều của một chủ sở hữu: dòng này và dòng dưới
            or chu == CHU and (k not in ke or ghim != pin)
            or ghim is not None and duyet != ghim
            or k in cha and cha[k] not in ke.keys() | khoa.keys()):
        return "policy_violation"
    can_giai_trinh = (k not in ke or ghim is None or k in cha or chu != CHU
                      or None not in (moi, duyet) and moi != duyet)
    if can_giai_trinh and muc["rationale"] is None: return "unexplained"
    if cu or k in nguon and moi is None: return "stale"
    if duyet is not None and moi != duyet: return "update_available"
    return "unpinned_explained" if ghim is None else "ok"

def _danh_gia(nay_utc, nay, ke, khoa, cha, moc, nguon, luc):
    hang = []
    for k in sorted(ke.keys() | khoa.keys() | nguon.keys()):
        muc, theo_doi = khoa.get(k, {}), nguon.get(k, {})
        cu = k not in luc or _qua_han(nay, luc[k])
        hang.append({
            "key": ke[k][0] if k in ke else (muc or theo_doi)["key"], "catalog_pin": ke[k][1] if k in ke else None,
            "lock_pin": muc.get("pin"), "latest_released": theo_doi.get("latest_released"), "watch_stale": cu,
            "status": _trang_thai(k, ke, khoa, cha, nguon, cu),
            **{t: muc.get(t) for t in ("owner_source", "approved_version", "verified", "transitive_of", "rationale")}})
    co = {h["status"] for h in hang}
    ma = 2 if co & {"policy_violation", "unexplained"} else 3 if "stale" in co else 0
    return ma, {"schema_version": 1, "now_utc": nay_utc, "watch_file_stale": _qua_han(nay, moc), "rows": hang}

def main(argv=None):
    dc = _nap_doi_chieu()  # hai lần nạp mã kho đều NGOÀI vùng bắt lỗi: mã hỏng phải ồn ào
    loi = {"error": "invalid_input"}
    ap = dc._DoiSo(add_help=False, allow_abbrev=False)
    for ten in ("--catalog", "--lock", "--watch", "--now-utc"): ap.add_argument(ten, required=True)
    try:
        a = ap.parse_args(argv)
    except (Exception, SystemExit):
        return dc._xuat(3, loi)
    cong_cu = dc._nap_cong_cu()
    try:
        nay = _doc_utc(dc, a.now_utc)
        with warnings.catch_warnings():  # re.compile(regex bản kê) có thể cảnh báo ra stderr
            warnings.simplefilter("ignore")
            ke = dc._doc_ban_ke(a.catalog, cong_cu)
        khoa, cha = _doc_khoa(dc, a.lock)
        moc, nguon, luc = _doc_theo_doi(dc, a.watch, nay)
    except (Exception, SystemExit):
        return dc._xuat(3, loi)
    return dc._xuat(*_danh_gia(a.now_utc, nay, ke, khoa, cha, moc, nguon, luc))

if __name__ == "__main__":
    sys.exit(main())
