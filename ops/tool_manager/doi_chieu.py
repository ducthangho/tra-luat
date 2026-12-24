#!/usr/bin/env python3
"""Đối chiếu bản kê công cụ với một quan sát JSON ngoại tuyến (wp1815 r3) — CHỈ ĐỌC.

Dùng: python -B ops/tool_manager/doi_chieu.py --catalog ops/cong_cu.yaml --observed FILE
Mã thoát: 2 có drift · 3 có missing/unknown (stdout có `rows`) hoặc đầu vào sai (stdout có
`error`) · 0 còn lại. Không chạy probe, không dò PATH, không dùng mạng. Pin chỉ lấy từ bản kê."""
from __future__ import annotations

import argparse, importlib.util, io, json, os, stat, sys, unicodedata, warnings
from pathlib import Path

import yaml

_NAN = object()  # nan != nan nên set() không thấy khóa NaN trùng; quy về một mốc
CO_MO = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)

def _doi(dieu_kien, ly_do):
    if not dieu_kien: raise ValueError(ly_do)
class _DoiSo(argparse.ArgumentParser):
    def error(self, message):  # argparse mặc định in ra stderr rồi thoát 2
        raise ValueError(message)

class _BoNapChat(yaml.SafeLoader):
    """SafeLoader cấm anchor, alias, merge key và khóa trùng ở MỌI mapping, ngay lúc compose."""

    def compose_node(self, parent, index):
        _doi(getattr(self.peek_event(), "anchor", None) is None, "anchor hoặc alias")
        return super().compose_node(parent, index)
    def compose_mapping_node(self, anchor):
        nut = super().compose_mapping_node(anchor)
        _doi(all(k.tag != "tag:yaml.org,2002:merge" for k, _ in nut.value), "merge key")
        khoa = [self.construct_object(k, deep=True) for k, _ in nut.value]
        khoa = [_NAN if isinstance(x, float) and x != x else x for x in khoa]
        _doi(len(set(khoa)) == len(khoa), "khóa YAML trùng")
        return nut

def _nap_cong_cu():
    """Nạp bản riêng của ops/cong_cu.py, không đụng sys.path hay sys.modules."""
    duong = Path(__file__).resolve().parents[1] / "cong_cu.py"
    spec = importlib.util.spec_from_file_location("_tl_cong_cu_isolated", duong)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def _vet(s):
    return stat.S_IFMT(s.st_mode), s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns
def _doc_anh(duong):
    """Đọc ĐÚNG MỘT LẦN một tệp thường, trả văn bản UTF-8 không BOM."""
    truoc = os.lstat(duong)
    _doi(stat.S_ISREG(truoc.st_mode), "không phải tệp thường")
    fd = os.open(duong, CO_MO)
    try: f = os.fdopen(fd, "rb")
    except BaseException: os.close(fd); raise
    with f:
        dau = os.fstat(f.fileno())
        _doi(_vet(dau) == _vet(truoc), "tệp đổi trước khi đọc")  # chưa khớp thì KHÔNG đọc: có thể là FIFO
        du_lieu = f.read()
        cuoi = os.fstat(f.fileno())
    sau = os.lstat(duong)
    _doi(_vet(cuoi) == _vet(sau) == _vet(truoc), "tệp đổi trong lúc đọc")
    _doi(len(du_lieu) == truoc.st_size, "độ dài không khớp")
    _doi(not du_lieu.startswith(b"\xef\xbb\xbf"), "có BOM")
    return du_lieu.decode("utf-8", "strict")

def _kiem_mien_chuoi(tai_lieu):
    """Mọi `str` ở mọi tầng (khóa lẫn giá trị) phải encode được; surrogate còn sót thì ném."""
    cho = [tai_lieu]
    while cho:
        x = cho.pop()
        if isinstance(x, str): x.encode("utf-8", "strict")
        elif isinstance(x, dict): cho.extend((*x.keys(), *x.values()))
        elif isinstance(x, (list, tuple, set)): cho.extend(x)

def _chuoi_sach(s):
    return isinstance(s, str) and bool(s) and s == s.strip()
def _chuan(ten):
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", ten).casefold())

def _lap_bang(cap):
    """[(tên, phiên bản|None)] → {khóa so sánh: (tên, phiên bản)}; cấm va chạm nội bộ."""
    bang = {}
    for ten, ban in cap:
        _doi(_chuoi_sach(ten) and (ban is None or _chuoi_sach(ban)), "tên hoặc phiên bản sai")
        _doi(_chuan(ten) not in bang, "tên trùng sau chuẩn hóa")
        bang[_chuan(ten)] = (ten, ban)
    return bang

def _open_rieng(duong_ke, luong):
    """`open` cho namespace riêng của cong_cu: chỉ trả ảnh chụp của đúng bản kê."""
    def mo(duong, *vi_tri, **ten):
        if duong != duong_ke or vi_tri or ten != {"encoding": "utf-8"}:
            raise PermissionError("chỉ được đọc ảnh chụp bản kê")
        return luong
    return mo

def _doc_ban_ke(duong, cong_cu):
    van_ban = _doc_anh(duong)
    ke = yaml.load(van_ban, Loader=_BoNapChat)
    _kiem_mien_chuoi(ke)
    with io.StringIO(van_ban) as luong:
        cong_cu.open = _open_rieng(duong, luong)
        cong_cu.doc_ban_ke(duong)
    _doi(type(ke.get("schema_version")) is int and ke["schema_version"] == 1, "schema_version bản kê")
    return _lap_bang((ten, dn.get("ban_ghim")) for ten, dn in ke["cong_cu"].items())

def _cap_khong_trung(cap):
    d = dict(cap)
    _doi(len(d) == len(cap), "khóa JSON trùng")
    return d
def _doc_quan_sat(duong):
    # parse_constant=int: int("NaN") và int("Infinity") ném ValueError, tức cấm hằng ngoài JSON.
    qs = json.loads(_doc_anh(duong), object_pairs_hook=_cap_khong_trung, parse_constant=int)
    _kiem_mien_chuoi(qs)
    _doi(isinstance(qs, dict) and set(qs) == {"schema_version", "rows"}, "gốc quan sát")
    _doi(type(qs["schema_version"]) is int and qs["schema_version"] == 1, "schema_version quan sát")
    _doi(isinstance(qs["rows"], list) and all(isinstance(r, dict) and set(r) == {"key", "version"} for r in qs["rows"]),
         "rows")
    return _lap_bang((r["key"], r["version"]) for r in qs["rows"])

def _trang_thai(khoa, ke, qs):
    if khoa not in ke: return "outside"
    if khoa not in qs: return "missing"
    pin, thay = ke[khoa][1], qs[khoa][1]
    if thay is None: return "unknown"
    if pin is None: return "unpinned"
    return "match" if thay == pin else "drift"

def _doi_chieu(ke, qs):
    hang = [{"key": (ke.get(k) or qs[k])[0], "pin": ke.get(k, (k, None))[1],
             "observed": qs.get(k, (k, None))[1], "status": _trang_thai(k, ke, qs)}
            for k in sorted(ke.keys() | qs.keys())]
    co = {h["status"] for h in hang}
    ma = 2 if "drift" in co else 3 if co & {"missing", "unknown"} else 0
    return ma, {"schema_version": 1, "rows": hang}

def _xuat(ma, tai_lieu):
    # Dựng đủ byte TRƯỚC khi ghi; ghi thẳng buffer để Windows không đổi LF thành CRLF.
    ra = json.dumps(tai_lieu, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    sys.stdout.buffer.write(ra.encode("utf-8", "strict"))
    sys.stdout.buffer.flush()
    return ma

def main(argv=None):
    loi = {"error": "invalid_input"}
    ap = _DoiSo(add_help=False, allow_abbrev=False)
    for ten in ("--catalog", "--observed"): ap.add_argument(ten, required=True)
    try:
        a = ap.parse_args(argv)
    except (Exception, SystemExit):
        return _xuat(3, loi)
    cong_cu = _nap_cong_cu()  # NGOÀI vùng bắt lỗi: mã kho hỏng phải ồn ào
    try:
        with warnings.catch_warnings():  # re.compile(regex bản kê) có thể cảnh báo ra stderr
            warnings.simplefilter("ignore")
            ke, qs = _doc_ban_ke(a.catalog, cong_cu), _doc_quan_sat(a.observed)
    except (Exception, SystemExit):
        return _xuat(3, loi)
    return _xuat(*_doi_chieu(ke, qs))

if __name__ == "__main__":
    sys.exit(main())
