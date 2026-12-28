"""Lõi kiểm kê PATH chỉ đọc cho Doctor (wp2049 r3) — hàm thuần, chỉ stdlib."""
import unicodedata as _ud
from pathlib import PurePosixPath as _Posix, PureWindowsPath as _Win

__all__ = ["kiem_ke"]
_ACTIONLINT = "1.7.7"
_TRANG_THAI_B = frozenset(("ok", "update_available", "stale", "unpinned_explained", "policy_violation", "unexplained"))
_NULL_VERIFIED = frozenset(("unexplained", "policy_violation"))
_DU_CHUAN_TT = frozenset(("ok", "update_available"))
_BAT_BUOC_DM = frozenset(("key", "approved_version", "latest_released", "verified", "watch_stale", "status"))
_CHO_PHEP_DM = _BAT_BUOC_DM | frozenset(("catalog_pin", "lock_pin", "owner_source", "transitive_of", "rationale"))
_TRUONG_QS = frozenset(("path", "executable", "version", "managed"))

def _doi(dk, ly_do):
    if not dk: raise ValueError(ly_do)
def _la_bool(x): return type(x) is bool
def _chuan(s): return _ud.normalize("NFC", _ud.normalize("NFC", s).casefold())
def _ten_nen(nen, s): return _Posix(s) if nen == "linux" else _Win(s)
def _chuoi(s):
    _doi(type(s) is str and bool(s) and s == s.strip(), "chuoi")
    _doi(not any(ord(c) < 32 for c in s), "ky tu dieu khien")
    try: s.encode("utf-8", "strict")
    except UnicodeEncodeError as e: raise ValueError("utf8") from e
    return s

def _duong_dan(nen, s, la_tep):
    _chuoi(s)
    if nen == "linux":
        _doi(s.startswith("/") and not s.startswith("//"), "duong dan linux")
        phan, goc = s[1:].split("/"), _Posix
        if la_tep: _doi(bool(phan[-1]) and "\\" not in phan[-1] and ":" not in phan[-1], "ten tep linux")
    else:
        _doi(len(s) >= 3 and s[0].isascii() and s[0].isalpha() and s[1] == ":" and s[2] in ("\\", "/")
             and ":" not in s[2:], "duong dan windows")
        phan, goc = s[3:].replace("\\", "/").split("/"), _Win
        if la_tep: _doi(bool(phan[-1]), "ten tep windows")
    _doi("." not in phan and ".." not in phan, "thanh phan cam")
    return goc(s)

def _ten_chay(nen, s):
    _chuoi(s)
    _doi("/" not in s and "\\" not in s and ":" not in s and s not in (".", ".."), "ten chay")
    return _ten_nen(nen, s)

def _kiem_danh_muc(danh_muc):
    _doi(type(danh_muc) is list, "danh_muc")
    bang, da_co = {}, set()
    for h in danh_muc:
        _doi(type(h) is dict and _BAT_BUOC_DM <= h.keys() <= _CHO_PHEP_DM, "truong danh_muc")
        k, kc = _chuoi(h["key"]), _chuan(h["key"])
        _doi(kc not in da_co, "trung key danh_muc"); da_co.add(kc)
        for truong in ("approved_version", "latest_released"):
            if h[truong] is not None: _chuoi(h[truong])
        tt, v = h["status"], h["verified"]
        _doi(type(tt) is str and tt in _TRANG_THAI_B and _la_bool(h["watch_stale"]), "status/watch_stale")
        _doi(_la_bool(v) or (v is None and tt in _NULL_VERIFIED), "verified")
        bang[k] = h
    return bang

def _chuan_duyet(key, hang):
    if hang is None: return None
    duyet = hang["approved_version"]
    if duyet is None or hang["verified"] is not True or hang["watch_stale"] is not False: return None
    if hang["status"] not in _DU_CHUAN_TT: return None
    if _chuan(key) == "actionlint" and duyet != _ACTIONLINT: return None
    return duyet

def _muc(q, chuan_so):
    if q is None: return {"path": None, "version": None, "status": "missing"}
    if not q["executable"]: st = "not_executable"
    elif chuan_so is None or q["version"] is None: st = "unverified"
    elif q["version"] != chuan_so: st = "mismatch"
    else: st = "ok"
    return {"path": q["path"], "version": q["version"], "status": st}

def kiem_ke(nen, thu_muc, cong_cu, quan_sat, danh_muc):
    _doi(type(nen) is str and nen in ("linux", "windows"), "nen")
    _doi(type(thu_muc) is list and type(cong_cu) is dict and type(quan_sat) is list, "kieu")
    ds_tm = list(dict.fromkeys(_duong_dan(nen, d, False) for d in thu_muc))
    bang_cc, khoa_cc, ten_cc = {}, set(), set()
    for k, v in cong_cu.items():
        kc = _chuan(_chuoi(k))
        _doi(kc not in khoa_cc, "trung key cong_cu"); khoa_cc.add(kc)
        ten = _ten_chay(nen, v)
        _doi(ten not in ten_cc, "trung ten cong_cu"); ten_cc.add(ten)
        bang_cc[k] = ten
    duong_thay, theo_tm, quan_ly = set(), {}, {}
    for q in quan_sat:
        _doi(type(q) is dict and q.keys() == _TRUONG_QS, "truong quan_sat")
        p = _duong_dan(nen, q["path"], True)
        _doi(p not in duong_thay, "trung duong dan")
        duong_thay.add(p)
        _doi(_la_bool(q["executable"]) and _la_bool(q["managed"]), "bool quan_sat")
        if q["version"] is not None: _chuoi(q["version"])
        ten_p = _ten_nen(nen, p.name)
        if q["executable"]: theo_tm[(p.parent, ten_p)] = (p, q)
        if q["managed"]:
            _doi(ten_p not in quan_ly, "trung managed")
            quan_ly[ten_p] = (p, q)
    bang_dm = _kiem_danh_muc(danh_muc)
    if not bang_cc: return []
    ket_qua = []
    for k in sorted(bang_cc):
        ten = bang_cc[k]
        ung_vien = [theo_tm[(d, ten)] for d in ds_tm if (d, ten) in theo_tm]
        chon, bi_che, ql, hang = ung_vien[0][1] if ung_vien else None, ung_vien[1:], quan_ly.get(ten), bang_dm.get(k)
        chuan_so = _chuan_duyet(k, hang)
        ket_qua.append({
            "key": k, "approved_version": None if hang is None else hang["approved_version"],
            "latest_released": None if hang is None else hang["latest_released"],
            "selected": _muc(chon, chuan_so), "managed": _muc(None if ql is None else ql[1], chuan_so),
            "shadowed": [x[1]["path"] for x in bi_che],
            "managed_shadowed": ql is not None and any(x[0] == ql[0] for x in bi_che),
        })
    return ket_qua
