"""Lập và kiểm kế hoạch có hạn cho công cụ được quản lý (wp2075 r2) — hàm thuần, chỉ stdlib."""
import hashlib as _hl, json as _js, unicodedata as _ud

__all__ = ["lap_ke_hoach", "kiem_ke_hoach"]
_SCHEMA, _ACTIONLINT, _MAX_INT64, _MAX_TTL = "ke_hoach.v1", "1.7.7", (1 << 63) - 1, 3600
_NEN, _TRANG_THAI, _HEX = frozenset(("linux", "windows")), frozenset(("ok", "update_available")), frozenset("0123456789abcdef")
_THAO_TAC = frozenset(("register", "update", "repair", "reinstall"))
_TRUONG = frozenset(("key", "thao_tac", "dich", "approved_version", "latest_released", "status", "verified", "watch_stale", "kiem_ke_sha256", "nguon_sha256", "goi_sha256"))

def _doi(dk, ly_do):
    if not dk: raise ValueError(ly_do)
def _chuan(s): return _ud.normalize("NFC", _ud.normalize("NFC", s).casefold())
def _bam(s): _doi(type(s) is str and len(s) == 64 and all(c in _HEX for c in s), "sha256"); return s
def _int_mien(x, nho, lon, nhan): _doi(type(x) is int and nho <= x <= lon, nhan); return x
def _chuan_byte(x): return _js.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")

def _chuoi(s):
    _doi(type(s) is str and bool(s) and s == s.strip(), "chuoi")
    _doi(not any(ord(c) < 32 for c in s), "ky tu dieu khien")
    try: s.encode("utf-8", "strict")
    except UnicodeEncodeError as e: raise ValueError("utf8") from e
    return s

def _kiem_muc(nen, muc):
    _doi(type(muc) is list and bool(muc), "muc")
    sach, khoa_co, dich_co = [], set(), set()
    for m in muc:
        _doi(type(m) is dict and all(type(k) is str for k in m) and m.keys() == _TRUONG, "truong muc")
        k = _chuoi(m["key"]); kc = _chuan(k)
        _doi(kc not in khoa_co, "trung key"); khoa_co.add(kc)
        tt = _chuoi(m["thao_tac"]); _doi(tt in _THAO_TAC, "thao_tac")
        d = _chuoi(m["dich"]); dc = d if nen == "linux" else _chuan(d)
        _doi(dc not in dich_co, "trung dich"); dich_co.add(dc)
        av, lr, st = _chuoi(m["approved_version"]), _chuoi(m["latest_released"]), _chuoi(m["status"])
        _doi(st in _TRANG_THAI, "status")
        ver, ws = m["verified"], m["watch_stale"]
        _doi(ver is True, "verified")
        _doi(ws is False, "watch_stale")
        _doi(st == ("ok" if av == lr else "update_available"), "tuong quan status")
        if kc == "actionlint": _doi(av == _ACTIONLINT, "actionlint")
        kk, ng, goi = _bam(m["kiem_ke_sha256"]), _bam(m["nguon_sha256"]), _bam(m["goi_sha256"])
        sach.append({"key": k, "thao_tac": tt, "dich": d, "approved_version": av, "latest_released": lr,
                     "status": st, "verified": ver, "watch_stale": ws,
                     "kiem_ke_sha256": kk, "nguon_sha256": ng, "goi_sha256": goi})
    return sach

def lap_ke_hoach(nen, muc, tao_luc, ttl):
    _doi(type(nen) is str and nen in _NEN, "nen")
    _int_mien(tao_luc, 0, _MAX_INT64, "tao_luc")
    _doi(type(ttl) is int and 1 <= ttl, "ttl_min")
    _doi(ttl <= _MAX_TTL, "ttl_max")
    het_han = tao_luc + ttl
    _doi(het_han <= _MAX_INT64, "tran het_han")
    sach = _kiem_muc(nen, muc)
    goc = {"schema": _SCHEMA, "nen": nen, "muc": sach, "tao_luc": tao_luc, "het_han": het_han}
    noi_dung = _chuan_byte(goc)
    ma = _hl.sha256(noi_dung).hexdigest()
    return (noi_dung, ma)

def kiem_ke_hoach(noi_dung, ma_xac_nhan, nen, muc, tao_luc, ttl, bay_gio):
    _doi(type(noi_dung) is bytes, "noi_dung")
    _bam(ma_xac_nhan)
    _int_mien(bay_gio, 0, _MAX_INT64, "bay_gio")
    du_kien, ma_du_kien = lap_ke_hoach(nen, muc, tao_luc, ttl)
    _doi(tao_luc <= bay_gio, "truoc tao_luc")
    _doi(bay_gio < tao_luc + ttl, "het han")
    _doi(noi_dung == du_kien, "noi_dung lech")
    _doi(ma_xac_nhan == ma_du_kien, "ma lech")
    return noi_dung
