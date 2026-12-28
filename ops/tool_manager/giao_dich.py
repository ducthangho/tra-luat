"""Giao dịch và phục hồi trong bộ nhớ cho trình quản lý công cụ (wp2087 r2)."""
import json as _js, unicodedata as _ud
if globals().get("__package__"):
    from . import ke_hoach as _kh
else:
    import ke_hoach as _kh

__all__ = ["KhoThu"]
_NEN = frozenset(("linux", "windows"))

def _doi(dk, ly_do):
    if not dk: raise ValueError(ly_do)
def _chuan(s): return _ud.normalize("NFC", _ud.normalize("NFC", s).casefold())
def _chuan_dich(nen, d): return d if nen == "linux" else _chuan(d)

class KhoThu:
    """Kho giả lập giao dịch đơn luồng với nhật ký chỉ nối thêm."""
    __slots__ = ("_nen", "_tt", "_ban_do", "_nhat_ky", "_da_dung")

    def __init__(self, nen):
        _doi(type(nen) is str and nen in _NEN, "nen")
        self._nen, self._tt = nen, "rong"
        self._ban_do, self._nhat_ky, self._da_dung = {}, [], set()

    def xem(self):
        return (self._tt, dict(self._ban_do), tuple(self._nhat_ky), frozenset(self._da_dung))

    def ap_dung(self, noi_dung, ma_xac_nhan, muc, tao_luc, ttl, bay_gio, *, ngat=None):
        _doi(self._tt != "dang_lam", "dang_lam")
        _doi(ngat is None or type(ngat) is int, "ngat")
        da_kiem = _kh.kiem_ke_hoach(noi_dung, ma_xac_nhan, self._nen, muc, tao_luc, ttl, bay_gio)
        _doi(ma_xac_nhan not in self._da_dung, "ma da dung")
        cac_muc = _js.loads(da_kiem.decode("utf-8"))["muc"]
        ds = [(_chuan_dich(self._nen, m["dich"]), m["approved_version"]) for m in cac_muc]
        buoc_cuoi = 2 * len(ds) + 1
        _doi(ngat is None or 0 <= ngat <= buoc_cuoi, "ngat bien")
        self._tt = "dang_lam"
        self._da_dung.add(ma_xac_nhan)
        self._nhat_ky.append(("mo", ma_xac_nhan))
        if ngat == 0:
            raise InterruptedError("ngat 0")
        for i, (d, moi) in enumerate(ds, 1):
            cu = self._ban_do.get(d)
            self._nhat_ky.append(("y_dinh", ma_xac_nhan, d, cu, moi))
            if ngat == 2 * i - 1:
                raise InterruptedError(f"ngat {ngat}")
            self._ban_do[d] = moi
            self._nhat_ky.append(("ghi", ma_xac_nhan, d))
            if ngat == 2 * i:
                raise InterruptedError(f"ngat {ngat}")
        self._nhat_ky.append(("chot", ma_xac_nhan))
        self._tt = "da_chot"
        if ngat == buoc_cuoi:
            raise InterruptedError(f"ngat {ngat}")

    def _hoan_tac(self):
        nhat_ky = self._nhat_ky
        moc = max(i for i, ev in enumerate(nhat_ky) if ev[0] == "mo")
        ma = nhat_ky[moc][1]
        for i in range(len(nhat_ky) - 1, moc, -1):
            ev = nhat_ky[i]
            if ev[0] == "y_dinh":
                d, cu = ev[2], ev[3]
                if cu is None:
                    self._ban_do.pop(d, None)
                else:
                    self._ban_do[d] = cu
                self._nhat_ky.append(("hoan", ma, d))
        self._nhat_ky.append(("lui", ma))
        self._tt = "da_lui"

    def phuc_hoi(self):
        if self._tt == "dang_lam":
            self._hoan_tac()

    def quay_lui(self):
        _doi(self._tt in ("da_chot", "da_lui"), "trang_thai")
        if self._tt == "da_chot":
            self._hoan_tac()
