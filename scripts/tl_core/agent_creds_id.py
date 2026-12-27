# -*- coding: utf-8 -*-
"""Helper thuần B2/B9 đọc và kiểm định fileId gói Drive cho `tl_agent_creds.enc`."""
from __future__ import annotations

import ast
from pathlib import Path
import re
from urllib.parse import urlencode

BIEN_FILEID, BIEN_MASTER, TEN_HANG_MAC_DINH = "TL_AGENT_CREDS_FILEID", "TL_MASTER_KEY", "AGENT_CREDS_FILEID"
FILEID_MAU = r"[A-Za-z0-9_-]{10,128}"
_FILEID_RE = re.compile(FILEID_MAU)
URL_TAI_CO_DINH = "https://drive.usercontent.google.com/download"


class LoiCauHinhId(ValueError):
    """Lỗi cấu hình/định dạng fileId gói Drive (không mang giá trị thô)."""

    def __init__(self, thong_diep: str, *, loai: str = "cau_hinh") -> None:
        super().__init__(thong_diep)
        self.loai = loai


def hop_le_fileid(gia_tri: object) -> bool:
    """Chuỗi ASCII khớp toàn bộ `[A-Za-z0-9_-]{10,128}` (không cắt khoảng trắng)."""
    return type(gia_tri) is str and gia_tri.isascii() and bool(_FILEID_RE.fullmatch(gia_tri))


def co_master(env: object) -> bool:
    """True khi `TL_MASTER_KEY` có mặt và khác rỗng sau `.strip()`."""
    val = env.get(BIEN_MASTER)  # type: ignore[union-attr]
    return type(val) is str and bool(val.strip())


def doc_mac_dinh(tep: str | Path) -> str | None:
    """Đọc đúng một phép gán module `AGENT_CREDS_FILEID = "<literal>"` bằng `ast.parse` (không thực thi)."""
    try:
        cay = ast.parse(Path(tep).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as exc:
        raise LoiCauHinhId(f"khong doc/phan tich duoc tep mac dinh ({type(exc).__name__})", loai="loi_doc") from None
    co_ten = lambda n: any(isinstance(x, ast.Name) and x.id == TEN_HANG_MAC_DINH for x in ast.walk(n))  # noqa: E731
    khop = [s for s in cay.body if (isinstance(s, ast.Assign) and any(co_ten(t) for t in s.targets))
            or (isinstance(s, (ast.AnnAssign, ast.AugAssign)) and co_ten(s.target))]
    if not khop:
        return None
    if len(khop) > 1:
        raise LoiCauHinhId(f"co {len(khop)} phep gan {TEN_HANG_MAC_DINH}", loai="loi_doc")
    s = khop[0]
    if (not isinstance(s, ast.Assign) or len(s.targets) != 1 or not isinstance(s.targets[0], ast.Name)
            or s.targets[0].id != TEN_HANG_MAC_DINH or not isinstance(s.value, ast.Constant) or type(s.value.value) is not str):
        raise LoiCauHinhId(f"{TEN_HANG_MAC_DINH} khong phai phep gan literal chuoi don", loai="loi_doc")
    return s.value.value


def chon_fileid(env: object, mac_dinh: object) -> str:
    """Chọn và kiểm định fileId theo B2 (không `.strip()`, không fallback khi override sai)."""
    if BIEN_FILEID in env:  # type: ignore[operator]
        val = env[BIEN_FILEID]  # type: ignore[index]
        if not hop_le_fileid(val):
            raise LoiCauHinhId(f"cau hinh {BIEN_FILEID} khong hop le", loai="sai_override")
        return val
    if mac_dinh is None:
        raise LoiCauHinhId(f"thieu hang mac dinh {TEN_HANG_MAC_DINH}", loai="vang_mac_dinh")
    if not hop_le_fileid(mac_dinh):
        raise LoiCauHinhId(f"cau hinh {TEN_HANG_MAC_DINH} khong hop le", loai="sai_mac_dinh")
    return mac_dinh


def dung_url_tai(file_id: object) -> str:
    """Dựng URL tải Drive công khai cố định host/path bằng `urlencode` từ id đã kiểm."""
    if not hop_le_fileid(file_id):
        raise LoiCauHinhId("fileId khong hop le tai ranh gioi tai", loai="sai_override")
    return f"{URL_TAI_CO_DINH}?{urlencode({'id': file_id, 'export': 'download', 'confirm': 't'})}"
