#!/usr/bin/env python3
"""Test `scripts/tl_core/llm_route.py` — chỉ thư viện chuẩn, không gọi mạng, không cần SDK `anthropic`.
Không vào gói phát hành: tên tệp nằm trong `_RELEASE_EXCLUDE_NAMES_ANYWHERE` (`tl_core/release.py`).

Mỗi chốt có MỘT đột biến riêng chạy trên BẢN SAO TẠM (không bao giờ sửa tệp thật —
CLAUDE.md §"Đột biến ghi vào tệp THẬT"). Đột biến chỉ được tính GIẾT khi CHÍNH ca đích
đỏ bằng `TinHieuChotCa` (assertion của ca), không phải vì lỗi vô can — CLAUDE.md
§"ĐỘT BIẾN BỊ GIẾT KHÔNG PHẢI ĐỘT BIẾN BỊ GIẾT ĐÚNG LÝ DO".

Dòng tổng (sổ đăng ký CI): `llm_route tests: N/N ca QUA · M/M dot bien GIET`.
"""
from __future__ import annotations

import contextlib
import os
import importlib.util
import json
import re
import subprocess
import unicodedata
import sys
import tempfile
import types
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

HERE = Path(__file__).resolve().parent
NGUON = HERE / "llm_route.py"
KEY_GIA = "sk-ant-GIA-KHONG-DUOC-IN-RA-0123456789"
VAN_BAN = ("Điều 3. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\n"
           "Trí tuệ nhân tạo là việc thực hiện bằng điện tử các năng lực trí tuệ.\n"
           "Người sử dụng là tổ chức, cá nhân trực tiếp tương tác với hệ thống.")
DUNG = {"khai_niem": [
    {"stt": 1, "thuat_ngu": "Trí tuệ nhân tạo",
     "dinh_nghia": "việc thực hiện bằng điện tử các năng lực trí tuệ."},
    {"stt": 2, "thuat_ngu": "Người sử dụng",
     "dinh_nghia": "tổ chức, cá nhân trực tiếp tương tác với hệ thống."}]}


class TinHieuChotCa(AssertionError):
    """Chỉ assertion của ca mới ném lớp này; mã triển khai không giả được nó."""


def bang(dk, thong_bao):
    if not dk:
        raise TinHieuChotCa(thong_bao)


def nap(tep=NGUON, ten="llm_route_thu"):
    spec = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------- đồ giả

class LoiGia(Exception):
    def __init__(self, status_code=None, type_=None, message="", ten=None):
        super().__init__(message)
        self.status_code, self.type, self.message = status_code, type_, message
        if ten:
            self.__class__ = type(ten, (LoiGia,), {})


def client_gia(data=None, loi=None, stop="end_turn", model="claude-haiku-5-5", nhat_ky=None):
    def create(**k):
        if nhat_ky is not None:
            nhat_ky.append(k)
        if loi:
            raise loi
        return types.SimpleNamespace(
            stop_reason=stop, stop_details=None, model=model,
            content=[types.SimpleNamespace(type="text", text=json.dumps(data or DUNG, ensure_ascii=False))],
            usage=types.SimpleNamespace(input_tokens=100, output_tokens=50,
                                        cache_read_input_tokens=0, cache_creation_input_tokens=0))
    return lambda key: types.SimpleNamespace(messages=types.SimpleNamespace(create=create))


_VANG = object()


# wp1514 §4.6 (lượt 2 A4): Điều 3 Luật 134/2025/QH15 THẬT (8 khoản, nguồn mất số) + ba kết quả đã lưu (tl/sub/api) của PR #1503.
DIEU3_THAT = 'Điều 3. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\nTrí tuệ nhân tạo là việc thực hiện bằng điện tử các năng lực trí tuệ của con người, bao gồm học tập, suy luận, nhận thức, phán đoán và hiểu ngôn ngữ tự nhiên.\nHệ thống trí tuệ nhân tạo là hệ thống dựa trên máy, được thiết kế để thực hiện các năng lực trí tuệ nhân tạo với các mức độ tự chủ khác nhau, có khả năng tự thích nghi sau khi được triển khai; căn cứ vào các mục tiêu được xác định rõ ràng hoặc được hình thành một cách ngầm định, hệ thống suy luận từ dữ liệu đầu vào để tạo ra các đầu ra như dự đoán, nội dung, khuyến nghị hoặc quyết định có thể gây ảnh hưởng tới môi trường vật lý hoặc môi trường số.\nNhà phát triển là tổ chức, cá nhân thực hiện việc thiết kế, xây dựng, huấn luyện, kiểm thử hoặc tinh chỉnh toàn bộ hoặc một phần mô hình, thuật toán hoặc hệ thống trí tuệ nhân tạo và có quyền kiểm soát trực tiếp đối với phương pháp kỹ thuật, dữ liệu huấn luyện hoặc tham số mô hình.\nNhà cung cấp là tổ chức, cá nhân đưa hệ thống trí tuệ nhân tạo ra thị trường hoặc đưa vào sử dụng dưới tên, thương hiệu hoặc nhãn hiệu của mình, không phụ thuộc hệ thống đó do họ tự phát triển hay được phát triển bởi bên thứ ba.\nBên triển khai là tổ chức, cá nhân sử dụng hệ thống trí tuệ nhân tạo thuộc phạm vi kiểm soát của mình trong hoạt động nghề nghiệp, thương mại hoặc cung cấp dịch vụ; không bao gồm trường hợp sử dụng cho mục đích cá nhân, phi thương mại.\nNgười sử dụng là tổ chức, cá nhân trực tiếp tương tác với hệ thống trí tuệ nhân tạo hoặc sử dụng kết quả đầu ra của hệ thống đó.\nNgười bị ảnh hưởng là tổ chức, cá nhân bị tác động trực tiếp hoặc gián tiếp đến quyền, lợi ích hợp pháp, tính mạng, sức khỏe, tài sản, uy tín hoặc cơ hội tiếp cận dịch vụ do việc triển khai hoặc do kết quả đầu ra của hệ thống trí tuệ nhân tạo.\nSự cố nghiêm trọng là sự kiện xảy ra trong hoạt động của hệ thống trí tuệ nhân tạo, gây ra hoặc có nguy cơ gây ra thiệt hại đáng kể đến tính mạng, sức khỏe, quyền con người, tài sản, an ninh mạng, trật tự công cộng, môi trường hoặc làm gián đoạn hoạt động của hệ thống thông tin quan trọng về an ninh quốc gia.\n'
KN_DIEU3_THAT = {
"kn_tl": [
{
"stt": 1,
"thuat_ngu": "Trí tuệ nhân tạo",
"dinh_nghia": "việc thực hiện bằng điện tử các năng lực trí tuệ của con người, bao gồm học tập, suy luận, nhận thức, phán đoán và hiểu ngôn ngữ tự nhiên."
},
{
"stt": 2,
"thuat_ngu": "Hệ thống trí tuệ nhân tạo",
"dinh_nghia": "hệ thống dựa trên máy, được thiết kế để thực hiện các năng lực trí tuệ nhân tạo với các mức độ tự chủ khác nhau, có khả năng tự thích nghi sau khi được triển khai; căn cứ vào các mục tiêu được xác định rõ ràng hoặc được hình thành một cách ngầm định, hệ thống suy luận từ dữ liệu đầu vào để tạo ra các đầu ra như dự đoán, nội dung, khuyến nghị hoặc quyết định có thể gây ảnh hưởng tới môi trường vật lý hoặc môi trường số."
},
{
"stt": 3,
"thuat_ngu": "Nhà phát triển",
"dinh_nghia": "tổ chức, cá nhân thực hiện việc thiết kế, xây dựng, huấn luyện, kiểm thử hoặc tinh chỉnh toàn bộ hoặc một phần mô hình, thuật toán hoặc hệ thống trí tuệ nhân tạo và có quyền kiểm soát trực tiếp đối với phương pháp kỹ thuật, dữ liệu huấn luyện hoặc tham số mô hình."
},
{
"stt": 4,
"thuat_ngu": "Nhà cung cấp",
"dinh_nghia": "tổ chức, cá nhân đưa hệ thống trí tuệ nhân tạo ra thị trường hoặc đưa vào sử dụng dưới tên, thương hiệu hoặc nhãn hiệu của mình, không phụ thuộc hệ thống đó do họ tự phát triển hay được phát triển bởi bên thứ ba."
},
{
"stt": 5,
"thuat_ngu": "Bên triển khai",
"dinh_nghia": "tổ chức, cá nhân sử dụng hệ thống trí tuệ nhân tạo thuộc phạm vi kiểm soát của mình trong hoạt động nghề nghiệp, thương mại hoặc cung cấp dịch vụ; không bao gồm trường hợp sử dụng cho mục đích cá nhân, phi thương mại."
},
{
"stt": 6,
"thuat_ngu": "Người sử dụng",
"dinh_nghia": "tổ chức, cá nhân trực tiếp tương tác với hệ thống trí tuệ nhân tạo hoặc sử dụng kết quả đầu ra của hệ thống đó."
},
{
"stt": 7,
"thuat_ngu": "Người bị ảnh hưởng",
"dinh_nghia": "tổ chức, cá nhân bị tác động trực tiếp hoặc gián tiếp đến quyền, lợi ích hợp pháp, tính mạng, sức khỏe, tài sản, uy tín hoặc cơ hội tiếp cận dịch vụ do việc triển khai hoặc do kết quả đầu ra của hệ thống trí tuệ nhân tạo."
},
{
"stt": 8,
"thuat_ngu": "Sự cố nghiêm trọng",
"dinh_nghia": "sự kiện xảy ra trong hoạt động của hệ thống trí tuệ nhân tạo, gây ra hoặc có nguy cơ gây ra thiệt hại đáng kể đến tính mạng, sức khỏe, quyền con người, tài sản, an ninh mạng, trật tự công cộng, môi trường hoặc làm gián đoạn hoạt động của hệ thống thông tin quan trọng về an ninh quốc gia."
}
],
"kn_sub": [
{
"stt": 1,
"thuat_ngu": "Trí tuệ nhân tạo",
"dinh_nghia": "là việc thực hiện bằng điện tử các năng lực trí tuệ của con người, bao gồm học tập, suy luận, nhận thức, phán đoán và hiểu ngôn ngữ tự nhiên."
},
{
"stt": 2,
"thuat_ngu": "Hệ thống trí tuệ nhân tạo",
"dinh_nghia": "là hệ thống dựa trên máy, được thiết kế để thực hiện các năng lực trí tuệ nhân tạo với các mức độ tự chủ khác nhau, có khả năng tự thích nghi sau khi được triển khai; căn cứ vào các mục tiêu được xác định rõ ràng hoặc được hình thành một cách ngầm định, hệ thống suy luận từ dữ liệu đầu vào để tạo ra các đầu ra như dự đoán, nội dung, khuyến nghị hoặc quyết định có thể gây ảnh hưởng tới môi trường vật lý hoặc môi trường số."
},
{
"stt": 3,
"thuat_ngu": "Nhà phát triển",
"dinh_nghia": "là tổ chức, cá nhân thực hiện việc thiết kế, xây dựng, huấn luyện, kiểm thử hoặc tinh chỉnh toàn bộ hoặc một phần mô hình, thuật toán hoặc hệ thống trí tuệ nhân tạo và có quyền kiểm soát trực tiếp đối với phương pháp kỹ thuật, dữ liệu huấn luyện hoặc tham số mô hình."
},
{
"stt": 4,
"thuat_ngu": "Nhà cung cấp",
"dinh_nghia": "là tổ chức, cá nhân đưa hệ thống trí tuệ nhân tạo ra thị trường hoặc đưa vào sử dụng dưới tên, thương hiệu hoặc nhãn hiệu của mình, không phụ thuộc hệ thống đó do họ tự phát triển hay được phát triển bởi bên thứ ba."
},
{
"stt": 5,
"thuat_ngu": "Bên triển khai",
"dinh_nghia": "là tổ chức, cá nhân sử dụng hệ thống trí tuệ nhân tạo thuộc phạm vi kiểm soát của mình trong hoạt động nghề nghiệp, thương mại hoặc cung cấp dịch vụ; không bao gồm trường hợp sử dụng cho mục đích cá nhân, phi thương mại."
},
{
"stt": 6,
"thuat_ngu": "Người sử dụng",
"dinh_nghia": "là tổ chức, cá nhân trực tiếp tương tác với hệ thống trí tuệ nhân tạo hoặc sử dụng kết quả đầu ra của hệ thống đó."
},
{
"stt": 7,
"thuat_ngu": "Người bị ảnh hưởng",
"dinh_nghia": "là tổ chức, cá nhân bị tác động trực tiếp hoặc gián tiếp đến quyền, lợi ích hợp pháp, tính mạng, sức khỏe, tài sản, uy tín hoặc cơ hội tiếp cận dịch vụ do việc triển khai hoặc do kết quả đầu ra của hệ thống trí tuệ nhân tạo."
},
{
"stt": 8,
"thuat_ngu": "Sự cố nghiêm trọng",
"dinh_nghia": "là sự kiện xảy ra trong hoạt động của hệ thống trí tuệ nhân tạo, gây ra hoặc có nguy cơ gây ra thiệt hại đáng kể đến tính mạng, sức khỏe, quyền con người, tài sản, an ninh mạng, trật tự công cộng, môi trường hoặc làm gián đoạn hoạt động của hệ thống thông tin quan trọng về an ninh quốc gia."
}
],
"kn_api": [
{
"stt": 1,
"thuat_ngu": "Trí tuệ nhân tạo",
"dinh_nghia": "việc thực hiện bằng điện tử các năng lực trí tuệ của con người, bao gồm học tập, suy luận, nhận thức, phán đoán và hiểu ngôn ngữ tự nhiên."
},
{
"stt": 2,
"thuat_ngu": "Hệ thống trí tuệ nhân tạo",
"dinh_nghia": "hệ thống dựa trên máy, được thiết kế để thực hiện các năng lực trí tuệ nhân tạo với các mức độ tự chủ khác nhau, có khả năng tự thích nghi sau khi được triển khai; căn cứ vào các mục tiêu được xác định rõ ràng hoặc được hình thành một cách ngầm định, hệ thống suy luận từ dữ liệu đầu vào để tạo ra các đầu ra như dự đoán, nội dung, khuyến nghị hoặc quyết định có thể gây ảnh hưởng tới môi trường vật lý hoặc môi trường số."
},
{
"stt": 3,
"thuat_ngu": "Nhà phát triển",
"dinh_nghia": "tổ chức, cá nhân thực hiện việc thiết kế, xây dựng, huấn luyện, kiểm thử hoặc tinh chỉnh toàn bộ hoặc một phần mô hình, thuật toán hoặc hệ thống trí tuệ nhân tạo và có quyền kiểm soát trực tiếp đối với phương pháp kỹ thuật, dữ liệu huấn luyện hoặc tham số mô hình."
},
{
"stt": 4,
"thuat_ngu": "Nhà cung cấp",
"dinh_nghia": "tổ chức, cá nhân đưa hệ thống trí tuệ nhân tạo ra thị trường hoặc đưa vào sử dụng dưới tên, thương hiệu hoặc nhãn hiệu của mình, không phụ thuộc hệ thống đó do họ tự phát triển hay được phát triển bởi bên thứ ba."
},
{
"stt": 5,
"thuat_ngu": "Bên triển khai",
"dinh_nghia": "tổ chức, cá nhân sử dụng hệ thống trí tuệ nhân tạo thuộc phạm vi kiểm soát của mình trong hoạt động nghề nghiệp, thương mại hoặc cung cấp dịch vụ; không bao gồm trường hợp sử dụng cho mục đích cá nhân, phi thương mại."
},
{
"stt": 6,
"thuat_ngu": "Người sử dụng",
"dinh_nghia": "tổ chức, cá nhân trực tiếp tương tác với hệ thống trí tuệ nhân tạo hoặc sử dụng kết quả đầu ra của hệ thống đó."
},
{
"stt": 7,
"thuat_ngu": "Người bị ảnh hưởng",
"dinh_nghia": "tổ chức, cá nhân bị tác động trực tiếp hoặc gián tiếp đến quyền, lợi ích hợp pháp, tính mạng, sức khỏe, tài sản, uy tín hoặc cơ hội tiếp cận dịch vụ do việc triển khai hoặc do kết quả đầu ra của hệ thống trí tuệ nhân tạo."
},
{
"stt": 8,
"thuat_ngu": "Sự cố nghiêm trọng",
"dinh_nghia": "sự kiện xảy ra trong hoạt động của hệ thống trí tuệ nhân tạo, gây ra hoặc có nguy cơ gây ra thiệt hại đáng kể đến tính mạng, sức khỏe, quyền con người, tài sản, an ninh mạng, trật tự công cộng, môi trường hoặc làm gián đoạn hoạt động của hệ thống thông tin quan trọng về an ninh quốc gia."
}
]
}


AUTH_SUB = {"loggedIn": True, "authMethod": "claude.ai", "apiProvider": "firstParty"}
_VANG_USAGE = object()


def run_sub_gia(data=None, rc=0, is_error=False, model="claude-haiku-5-5", nhat_ky=None, result="ok",
                subtype="success", auth=AUTH_SUB, auth_rc=0, usage=_VANG_USAGE, stop_reason=None):
    def chay(cmd, **k):
        if nhat_ky is not None:
            nhat_ky.append((cmd, k))
        if "auth" in cmd and "status" in cmd:
            return subprocess.CompletedProcess(cmd, auth_rc, json.dumps(auth), "")
        mu = ({model: {"inputTokens": 2, "outputTokens": 55, "cacheReadInputTokens": 0,
                       "cacheCreationInputTokens": 1911, "canonicalModel": model}}
              if usage is _VANG_USAGE else usage)
        # `usage={}` = lượt CHƯA tới model: CLI vẫn gửi số đo ĐẦY ĐỦ bằng 0 (lượt 4 Q2: thiếu số đo ⇒ không biết ⇒ DỪNG).
        chua_chay = mu == {}
        kq = {"subtype": subtype, "is_error": is_error, "result": result, "structured_output": data or DUNG,
              "total_cost_usd": 0 if chua_chay else 0.0004, "modelUsage": mu,
              "usage": {"input_tokens": 0, "output_tokens": 0} if chua_chay else {"input_tokens": 2, "output_tokens": 55}}
        if stop_reason is not None:
            kq["stop_reason"] = stop_reason
        kq = {k2: v for k2, v in kq.items() if v is not _VANG}
        return subprocess.CompletedProcess(cmd, rc, json.dumps(kq, ensure_ascii=False), "")
    return chay


def chay_lenh(m, env, cac_duong, thu_tu=None):
    """Bộ lái tối thiểu giống handler `cmd_llm_khai_niem`: trả (rc, kq|None, nhật ký chữ).
    Test lõi THUẦN mà không nạp cả CLI tl."""
    tt = m.doc_thu_tu(thu_tu) if thu_tu else m.THU_TU_MAC_DINH
    try:
        kq = m.tach_khai_niem(VAN_BAN, "134/2025/QH15", "claude-haiku-5-5", tt, env, cac_duong)
    except m.HetDuong as e:
        return m.MA_HET_DUONG, None, "HET DUONG " + str(e)
    except m.Dung as e:
        return m.MA_DUNG, None, "DUNG " + str(e)
    nhat = " ".join(f"[chuyen duong] {d}: {ly}" for d, ly in kq["lan_thu"])
    nhat += (f" DUONG: {kq['duong']} key={kq['nguon_key']}"
             f" TOKEN: input={kq['usage']['input']} output={kq['usage']['output']}")
    return (m.MA_LECH_NGUYEN_VAN if kq["lech"] else m.MA_OK), kq, nhat


def api(m, tao_client):
    return lambda *a: m.duong_api(*a, tao_client=tao_client)


def sub(m, chay, tim=lambda t: "/usr/bin/claude"):
    return lambda *a: m.duong_sub(*a, chay=chay, tim=tim)


def cam(ten):
    def _f(*a):
        raise TinHieuChotCa(f"duong {ten} KHONG duoc goi")
    return _f


KEY = {"TL_ANTHROPIC_API_KEY": KEY_GIA}


# ------------------------------------------------------------- ca: chọn đường

def ca_api_dat(m):
    nk = []
    rc, kq, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(nhat_ky=nk)), "sub": cam("sub")}, "api,sub")
    bang(rc == 0, f"rc={rc} {nhat}")
    bang("DUONG: api key=TL_ANTHROPIC_API_KEY" in nhat and "TOKEN: input=100 output=50" in nhat, nhat)
    bang(nk and nk[0]["output_config"]["format"]["type"] == "json_schema", f"khong dung structured output: {nk}")


def ca_mac_dinh_sub_truoc(m):
    bang(m.THU_TU_MAC_DINH == ("sub", "api"), f"mac dinh phai sub,api: {m.THU_TU_MAC_DINH}")
    rc, kq, nhat = chay_lenh(m, KEY, {"sub": sub(m, run_sub_gia()), "api": cam("api")})
    bang(rc == 0 and kq["duong"] == "sub" and not kq["lan_thu"], f"rc={rc} {nhat}")


def ca_uu_tien_bien_tl(m):
    ten, _ = m.lay_key({"ANTHROPIC_API_KEY": "a", "TL_ANTHROPIC_API_KEY": "b"})
    bang(ten == "TL_ANTHROPIC_API_KEY", f"phai uu tien TL_: {ten}")
    ten, _ = m.lay_key({"TL_ANTHROPIC_API_KEY": "   ", "ANTHROPIC_API_KEY": "a"})
    bang(ten == "ANTHROPIC_API_KEY", f"bien rong khong duoc tinh la key: {ten}")


def ca_thieu_key_chuyen_sub(m):
    rc, kq, nhat = chay_lenh(m, {}, {"api": api(m, client_gia()), "sub": sub(m, run_sub_gia())}, "api,sub")
    bang(rc == 0 and kq["duong"] == "sub" and "[chuyen duong] api: khong co" in nhat, nhat)


def ca_het_credit_402_chuyen_sub(m):
    # 402 KHÔNG kèm `type` để đo riêng nhánh mã trạng thái (có `billing_error` thì nhánh `kieu`
    # che mất, và đột biến gỡ 402 sống sót — đo 24-11-2026).
    for loi in (LoiGia(402, None, "payment required"), LoiGia(None, "billing_error", "billing"),
                LoiGia(400, "invalid_request_error", "Your credit balance is too low")):
        rc, kq, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(loi=loi)), "sub": sub(m, run_sub_gia())}, "api,sub")
        bang(rc == 0 and kq["duong"] == "sub", f"het credit ({loi.status_code}) phai chuyen sub: rc={rc} {nhat}")


def ca_400_khac_thi_dung(m):
    rc, _, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(loi=LoiGia(400, "invalid_request_error", "bad"))),
                                     "sub": cam("sub")}, "api,sub")
    bang(rc == m.MA_DUNG, f"400 thuong phai DUNG (rc 4), khong tieu tien lan hai: rc={rc} {nhat}")


def ca_ket_noi_chuyen_duong(m):
    bang(m.phan_loai_loi_api(LoiGia(ten="APIConnectionError")) is m.ChuyenDuong, "mat ket noi phai chuyen duong")
    bang(m.phan_loai_loi_api(LoiGia(429, "rate_limit_error")) is m.ChuyenDuong, "429 phai chuyen duong")
    bang(m.phan_loai_loi_api(LoiGia(500, "api_error")) is m.Dung, "500 khong nam trong tap chuyen duong")


def ca_sub_loi_sau_khoi_chay_thi_dung(m):
    # Rescue Checkpoint sau lượt 5: hết hạn mức gói SAU khi `claude -p` đã khởi chạy ⇒ DỪNG (không tự tiêu credit API);
    # thông báo chỉ đường chạy lại bằng `--thu-tu api`.
    rc, kq, nhat = chay_lenh(m, KEY, {"api": cam("api"),
                                      "sub": sub(m, run_sub_gia(rc=1, is_error=True, result="usage limit", usage={}))})
    bang(rc == m.MA_DUNG and "--thu-tu api" in nhat, f"rc={rc} {nhat}")


def ca_sub_go_key_va_cat_ngu_canh(m):
    nk = []
    env = {"ANTHROPIC_API_KEY": KEY_GIA, "TL_ANTHROPIC_API_KEY": KEY_GIA, "ANTHROPIC_AUTH_TOKEN": "x", "PATH": "/usr/bin"}
    m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", env,
                chay=run_sub_gia(nhat_ky=nk), tim=lambda t: "/usr/bin/claude")
    cmd, k = next(c for c in nk if "-p" in c[0])
    auth_cmd, auth_k = next(c for c in nk if "auth" in c[0] and "status" in c[0])
    bang("--setting-sources" in auth_cmd and auth_cmd[auth_cmd.index("--setting-sources") + 1] == "",
         f"auth status phai dung CUNG --setting-sources rong voi loi goi model (luot 3 M3): {auth_cmd}")
    bang(not any(b in auth_k["env"] for b in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "TL_ANTHROPIC_API_KEY")),
         "phep do auth status phai dung CUNG env da go key nhu loi goi model")
    bang(not any(b in k["env"] for b in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "TL_ANTHROPIC_API_KEY")),
         f"duong sub phai go key khoi env con: {sorted(k['env'])}")
    bang(k.get("stdin") is subprocess.DEVNULL, "duong sub phai stdin=DEVNULL")
    bang(cmd[cmd.index("--tools") + 1] == "", f"phai --tools rong: {cmd}")
    bang("--bare" not in cmd, "--bare bien sub thanh api")
    bang("--strict-mcp-config" in cmd and cmd[cmd.index("--setting-sources") + 1] == "",
         f"phai --setting-sources RONG (khong nap settings nguoi dung): {cmd}")


def ca_sub_sai_model_thi_dung(m):
    rc, _, nhat = chay_lenh(m, {}, {"sub": sub(m, run_sub_gia(model="claude-opus-5-5")), "api": cam("api")})
    bang(rc == m.MA_DUNG, f"model khac yeu cau phai DUNG: rc={rc} {nhat}")


def ca_het_duong(m):
    rc, _, nhat = chay_lenh(m, {}, {"api": api(m, client_gia()), "sub": sub(m, run_sub_gia(), tim=lambda t: None)})
    bang(rc == m.MA_HET_DUONG and "HET DUONG" in nhat, f"rc={rc} {nhat}")


def ca_tu_choi_thi_dung(m):
    rc, _, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(stop="refusal")), "sub": cam("sub")}, "api,sub")
    bang(rc == m.MA_DUNG, f"refusal phai DUNG, khong chuyen sub: rc={rc} {nhat}")


def ca_schema_sai_thi_dung(m):
    sai = {"khai_niem": [{"stt": "1", "thuat_ngu": "a", "dinh_nghia": "b"}]}
    rc, _, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(data=sai))}, "api")
    bang(rc == m.MA_DUNG, f"stt khong phai integer phai DUNG: rc={rc} {nhat}")


# ------------------------------------------------------------- ca: nguyên văn

def ca_lech_nguyen_van(m):
    sai = json.loads(json.dumps(DUNG))
    sai["khai_niem"][0]["dinh_nghia"] = "việc mô phỏng trí tuệ con người bằng máy."
    rc, _, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(data=sai))}, "api")
    bang(rc == m.MA_LECH_NGUYEN_VAN, f"dinh nghia bi dien giai phai rc 5: rc={rc} {nhat}")


def ca_chuan_hoa_chu_la(m):
    co_la = json.loads(json.dumps(DUNG))
    for k in co_la["khai_niem"]:
        k["dinh_nghia"] = "là " + k["dinh_nghia"]
    rc, kq, nhat = chay_lenh(m, {}, {"sub": sub(m, run_sub_gia(data=co_la))}, "sub")
    bang(rc == 0, f"rc={rc} {nhat}")
    bang(kq["khai_niem"] == [dict(k, tu_noi="là") for k in DUNG["khai_niem"]], f"hai duong phai ra CUNG ket qua sau chuan hoa: {kq['khai_niem']}")


def ca_tach_sai_cho(m):
    sai = json.loads(json.dumps(DUNG))
    sai["khai_niem"][0]["thuat_ngu"] = "Trí tuệ"   # mảnh vẫn là chuỗi con, cụm thì không
    rc, _, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia(data=sai))}, "api")
    bang(rc == m.MA_LECH_NGUYEN_VAN, f"tach sai ranh gioi phai rc 5: rc={rc} {nhat}")


def ca_khong_in_key(m):
    rc, kq, nhat = chay_lenh(m, KEY, {"api": api(m, client_gia())}, "api")
    with tempfile.TemporaryDirectory() as d:
        nk = Path(d) / "u.jsonl"
        m.ghi_nhat_ky(str(nk), kq, "thu")
        dong = nk.read_text(encoding="utf-8")
    bang(rc == 0, nhat)
    bang(KEY_GIA not in nhat + dong + json.dumps(kq, ensure_ascii=False, default=str),
         "gia tri key lot ra ket qua/nhat ky")
    bang(json.loads(dong)["duong"] == "api", f"nhat ky sai: {dong}")


# ------------------------------------------------------------- ca: thứ tự đường

def ca_thu_tu(m):
    bang(m.doc_thu_tu(None) == ("sub", "api"), "mac dinh sub,api")
    bang(m.doc_thu_tu("api, sub") == ("api", "sub"), "nhan khoang trang")
    for x in ("api,api", "openai", ",", ""):
        try:
            m.doc_thu_tu(x)
        except ValueError:
            continue
        raise TinHieuChotCa(f"thu tu {x!r} phai bi tu choi")


def ca_thu_tu_hieu_luc_va_luu(m):
    with tempfile.TemporaryDirectory() as d:
        tep = Path(d) / "con" / "llm.json"
        env = {"TL_LLM_ORDER_FILE": str(tep)}
        bang(m.thu_tu_hieu_luc(env=env) == (("sub", "api"), "mac dinh"), "khong gi ca phai la mac dinh")
        env["TL_LLM_ORDER"] = "api"
        bang(m.thu_tu_hieu_luc(env=env) == (("api",), "bien TL_LLM_ORDER"), "bien thang mac dinh")
        m.luu_thu_tu("api,sub", env=env)
        tt, nguon = m.thu_tu_hieu_luc(env=env)
        bang(tt == ("api", "sub") and nguon.startswith("tep "), f"tep da luu phai thang bien: {tt} {nguon}")
        bang(m.thu_tu_hieu_luc("sub", env=env) == (("sub",), "co --thu-tu"), "co phai thang tep")
        try:
            m.luu_thu_tu("openai", env=env)
            raise TinHieuChotCa("gia tri sai phai bi tu choi TRUOC khi ghi")
        except ValueError:
            pass
        bang(json.loads(tep.read_text(encoding="utf-8")) == {"thu_tu": "api,sub"}, "gia tri sai khong duoc ghi de tep")
        bang(not [x for x in tep.parent.iterdir() if x.name != tep.name], "con sot tep tam sau khi ghi")
        bang(m.xoa_thu_tu(env=env) and not tep.exists(), "reset phai xoa tep")
        bang(m.thu_tu_hieu_luc(env=env)[1] == "bien TL_LLM_ORDER", "sau reset phai ve bien")


def ca_tep_hong_fail_closed(m):
    with tempfile.TemporaryDirectory() as d:
        for noi_dung in ("{hong", '{"thu_tu": 5}', '{"thu_tu": "openai"}', "[]"):
            tep = Path(d) / "llm.json"
            tep.write_text(noi_dung, encoding="utf-8")
            try:
                kq = m.thu_tu_hieu_luc(env={"TL_LLM_ORDER_FILE": str(tep), "TL_LLM_ORDER": "api"})
            except ValueError:
                continue
            raise TinHieuChotCa(f"tep hong {noi_dung!r} phai fail-closed, KHONG lui ve {kq}")


# ------------------------------------------------------------- ca: lấy nguyên văn qua tl extract

def ca_lay_dieu_qua_extract(m):
    goi = []

    def chay(cmd, **k):
        goi.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "dau\n===== Điều 3 =====\n" + VAN_BAN + "\n", "[tl] canonical: X\n")

    vb, loi = m.lay_dieu_qua_extract("134/2025/QH15", "3", "/x/tl.py", chay=chay, them=["--profile", "P"])
    bang(vb == VAN_BAN.strip() and "canonical" in loi, f"cat sai: {vb!r}")
    bang(goi[0][1:6] == ["/x/tl.py", "extract", "134/2025/QH15", "--dieu", "3"] and goi[0][-2:] == ["--profile", "P"],
         f"phai goi dung tl extract: {goi[0]}")

    def chay_hong(cmd, **k):
        return subprocess.CompletedProcess(cmd, 1, "", "khong tim thay")
    try:
        m.lay_dieu_qua_extract("999/2099/QH99", "3", "/x/tl.py", chay=chay_hong)
    except ValueError:
        return
    raise TinHieuChotCa("extract loi phai nem ValueError, khong tra van ban rong")


# ------------------------------------------------------------- ca: cross-review lượt 1 (F1–F3)

VAN_BAN_SO = ("Điều 2. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\n"
              "1. Hồ sơ là tài liệu do cơ quan có thẩm quyền lập.\n"
              "2. Chủ thể là tổ chức hoặc cá nhân.")
# #1525: đường THÔ chỉ nhận khoản một dòng — khoản có điểm được đo ở đường cấu trúc (`ca_cau_truc_*`).
KN_SO = [{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu do cơ quan có thẩm quyền lập."},
         {"stt": 2, "thuat_ngu": "Chủ thể", "dinh_nghia": "tổ chức hoặc cá nhân."}]


def kh(vb):
    """#1525: khoản theo CẤU TRÚC (như `docx_khoan` trả) dựng từ văn bản có số — dòng mang số mở khoản, dòng khác nối vào.
    Dùng để đo logic so nguyên văn trên khoản có điểm, vốn nay chỉ đi đường cấu trúc."""
    out = []
    for ln in [x.strip() for x in vb.splitlines() if x.strip()][1:]:
        mm = re.match(r"^(?:(\d+)\s*[.)]|\((\d+)\))\s*", ln)
        if mm:
            out.append([int(mm.group(1) or mm.group(2)), ln[mm.end():]])
        elif out:
            out[-1][1] += "\n" + ln
    return [(a, b) for a, b in out]


def ca_dinh_nghia_bi_cat(m):
    cat = json.loads(json.dumps(KN_SO))
    cat[0]["dinh_nghia"] = "tài liệu"          # F1: chuỗi con của nguồn nhưng CẮT cụt
    bang(m.lech_nguyen_van(cat, VAN_BAN_SO) == [1], f"dinh nghia bi cat phai lech: {m.lech_nguyen_van(cat, VAN_BAN_SO)}")


def ca_bo_khoan_va_mang_rong(m):
    bang(m.lech_nguyen_van(KN_SO[:1], VAN_BAN_SO) == [2], "thieu khoan 2 phai lech [2]")
    bang(m.lech_nguyen_van([], VAN_BAN_SO) == [1, 2], "mang rong phai lech moi khoan")
    bang(m.lech_nguyen_van(KN_SO, "Không có khoản nào ở đây") != [], "nguon khong co khoan nao khop phai lech")


def ca_trao_so(m):
    trao = [dict(KN_SO[1], stt=1), dict(KN_SO[0], stt=2)]
    bang(m.lech_nguyen_van(trao, VAN_BAN_SO) == [1, 2], "trao thu tu khoan phai lech")
    sai_so = [dict(KN_SO[0], stt=2), dict(KN_SO[1], stt=1)]
    bang(m.lech_nguyen_van(sai_so, VAN_BAN_SO) == [2, 1], "dung thu tu ma sai stt phai lech")


def ca_khoan_co_so_va_diem_dat(m):
    bang(m.tach_khoan(VAN_BAN_SO) == [(1, "Hồ sơ là tài liệu do cơ quan có thẩm quyền lập."),
                                       (2, "Chủ thể là tổ chức hoặc cá nhân.")],
         f"tach sai: {m.tach_khoan(VAN_BAN_SO)}")
    bang(m.lech_nguyen_van(KN_SO, VAN_BAN_SO) == [], "ket qua dung (co diem a, b) bi chan oan")
    bang(m.lech_nguyen_van(m.chuan_hoa_khai_niem(json.loads(json.dumps(DUNG["khai_niem"]))), VAN_BAN) == [],
         "nguon mat so thu tu (Google Doc) bi chan oan")


def ca_sub_het_luot_schema_thi_dung(m):
    # usage={}: KHÔNG token ⇒ chỉ chốt subtype mới dừng được ca này (chốt "đã chạy model" không che nó).
    rc, _, nhat = chay_lenh(m, KEY, {"sub": sub(m, run_sub_gia(rc=1, is_error=True, usage={},
                                                               subtype="error_max_structured_output_retries")),
                                     "api": cam("api")})
    bang(rc == m.MA_DUNG, f"can luot sua schema la loi phia yeu cau, khong duoc tieu credit API: rc={rc} {nhat}")


def ca_sub_thieu_dau_duong_khong_nhan(m):
    # Mỗi tín hiệu lỗi TÁCH RIÊNG (F10): rc khác 0 một mình, is_error một mình, subtype lạ, thiếu trường. Đã khởi chạy
    # ⇒ DỪNG, có token hay không (Rescue Checkpoint sau lượt 5).
    hong = (dict(subtype="error_during_execution"), dict(is_error=_VANG), dict(subtype=_VANG), dict(rc=1),
            dict(is_error=True))
    for loi in hong:
        for usage in (_VANG_USAGE, {}):
            rc, kq, nhat = chay_lenh(m, KEY, {"sub": sub(m, run_sub_gia(usage=usage, **loi)), "api": cam("api")})
            bang(rc == m.MA_DUNG, f"envelope loi {loi} usage={usage!r}: phai DUNG, khong goi api: rc={rc} {nhat}")


def ca_sub_dinh_tuyen_nha_cung_cap(m):
    for env in ({"CLAUDE_CODE_USE_BEDROCK": "1"}, {"CLAUDE_CODE_USE_GATEWAY": "true"},
                {"claude_code_use_foundry": "yes"}, {"ANTHROPIC_BASE_URL": "https://gw.example.com/v1"},
                {"CLAUDE_CODE_USE_TUONG_LAI_CHUA_BIET": "1"}):     # tên lạ ⇒ fail-closed
        goi = []
        try:
            m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", env,
                        chay=run_sub_gia(nhat_ky=goi), tim=lambda t: "/usr/bin/claude")
        except m.ChuyenDuong:
            bang(not goi, f"da goi claude -p du moi truong dinh tuyen {env}")
            continue
        raise TinHieuChotCa(f"moi truong {env} phai bi tu choi o duong sub")
    # Phiên Claude Code trên web đặt CLAUDE_CODE_USE_CCR_V2 — chặn nó là chặn oan đường sub ở chính
    # môi trường dùng nhiều nhất (lộ ở lần chạy thật 24-11-2026).
    for env in ({"CLAUDE_CODE_USE_VERTEX": "0"}, {"ANTHROPIC_BASE_URL": "https://api.anthropic.com"},
                {"CLAUDE_CODE_USE_CCR_V2": "1", "CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"}):
        try:
            m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", env,
                        chay=run_sub_gia(), tim=lambda t: "/usr/bin/claude")
        except m.ChuyenDuong as e:
            raise TinHieuChotCa(f"moi truong hop le {env} bi CHAN OAN o duong sub: {e}") from e


def ca_qua_tai_chuyen_duong(m):
    for loi in (LoiGia(529, None, "overloaded"), LoiGia(503, None, "unavailable"),
                LoiGia(None, "overloaded_error", "overloaded")):
        bang(m.phan_loai_loi_api(loi) is m.ChuyenDuong, f"qua tai ({loi.status_code}/{loi.type}) phai chuyen duong")
    bang(m.phan_loai_loi_api(LoiGia(504, None, "x")) is m.Dung, "504 giu DUNG (yeu cau co the da duoc xu ly)")


def ca_co_rong_va_symlink_dut(m):
    with tempfile.TemporaryDirectory() as d:
        env = {"TL_LLM_ORDER_FILE": str(Path(d) / "khong_co.json"), "TL_LLM_ORDER": "api"}
        try:
            m.thu_tu_hieu_luc("", env=env)
            raise TinHieuChotCa("--thu-tu rong phai bi tu choi, khong roi sang bien")
        except ValueError:
            pass
        lk = Path(d) / "lk.json"
        try:
            lk.symlink_to(Path(d) / "da_chuyen_di.json")
        except (OSError, NotImplementedError):
            return   # nền không tạo được symlink (Windows thiếu quyền) — vế này KHÔNG ĐO ĐƯỢC ở đó
        env["TL_LLM_ORDER_FILE"] = str(lk)
        try:
            kq = m.thu_tu_hieu_luc(env=env)
            raise TinHieuChotCa(f"symlink dut phai fail-closed, khong roi ve {kq}")
        except ValueError:
            pass
        bang(m.xoa_thu_tu(env=env) is True and not lk.is_symlink(), "--reset phai xoa ca symlink dut")


def ca_extract_cham_tran(m):
    def chay(cmd, **k):
        return subprocess.CompletedProcess(cmd, 0, "===== Điều 3 =====\n" + VAN_BAN,
                                           "[tl] ⚠ độ dài chạm CAP export (~200k ký tự) — văn bản DÀI có thể bị CẮT\n")
    try:
        m.lay_dieu_qua_extract("1/2025/QH15", "3", "/x/tl.py", chay=chay)
    except ValueError as e:
        bang("--tep" in str(e) and ".docx" in str(e), f"thong bao phai chi duong .docx: {e}")
        return
    raise TinHieuChotCa("nguon cham tran phai dung TRUOC khi goi model")


# ------------------------------------------------------------- ca: cross-review lượt 2 (N1–N7)

def ca_nguon_mo_ho_thi_khong_dat(m):
    # N1: khoản "X là" xuống dòng ở nguồn MẤT số. Mỗi dòng là một khoản ⇒ "Hồ sơ là" (vế sau rỗng) và "tài liệu
    # lập." (không có từ nối) KHÔNG BAO GIỜ xác minh được ⇒ không câu trả lời nào đạt.
    mo_ho = "Điều 3a. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\nHồ sơ là\ntài liệu lập.\nChủ thể là cá nhân."
    for kn in ([{"stt": 1, "thuat_ngu": "Chủ thể", "dinh_nghia": "cá nhân."}],
               [{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu lập."},
                {"stt": 2, "thuat_ngu": "Chủ thể", "dinh_nghia": "cá nhân."}]):
        bang(m.lech_nguyen_van(kn, mo_ho) != [], f"nguon mo ho khong duoc bao dat: {kn}")
    truoc = "Điều 3. Giải thích từ ngữ\nĐoạn văn lạ không phải câu dẫn\nHồ sơ là tài liệu."
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."}], truoc) != [],
         "dong la truoc khoan dau khong duoc bi bo qua")


def ca_so_khoan_nguon_va_dang_so(m):
    dinh = "Điều 2.\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\n1.Hồ sơ là tài liệu.\n(2) Chủ thể là cá nhân."
    bang(m.tach_khoan(dinh) == [(1, "Hồ sơ là tài liệu."), (2, "Chủ thể là cá nhân.")], f"{m.tach_khoan(dinh)}")
    dung = [{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."},
            {"stt": 2, "thuat_ngu": "Chủ thể", "dinh_nghia": "cá nhân."}]
    bang(m.lech_nguyen_van(dung, dinh) == [], "so khoan dinh than / trong ngoac phai dat")
    bang(m.lech_nguyen_van([dung[0], dict(dung[1], stt=3)], dinh) == [3], "stt khac so nguon phai lech")


def ca_tach_tai_la_dau_tien(m):
    vb = "Điều 3.\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\nTổ chức là đơn vị là pháp nhân."
    sai = [{"stt": 1, "thuat_ngu": "Tổ chức là đơn vị", "dinh_nghia": "pháp nhân."}]
    bang(m.lech_nguyen_van(sai, vb) == [1], "tach tai chu 'la' thu hai phai lech")
    dung = [{"stt": 1, "thuat_ngu": "Tổ chức", "dinh_nghia": "đơn vị là pháp nhân."}]
    bang(m.lech_nguyen_van(dung, vb) == [], "tach tai chu 'la' dau tien phai dat")


def ca_khoan_mat_so_co_diem_dat(m):
    vb = "Điều 3.\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\nChủ thể là một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân.\nHồ sơ là tài liệu."
    kn = [{"stt": 1, "thuat_ngu": "Chủ thể", "dinh_nghia": "một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân."},
          {"stt": 2, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."}]
    # r9 (lượt 9 J1): nguồn mất số có dòng điểm ⇒ chặn (không phân biệt được khoản có điểm với lời dẫn nhóm); cùng nội dung CÓ số ⇒ đạt.
    bang(m.tach_khoan(vb) is None, f"r9: nguon mat so co diem phai bi chan: {m.tach_khoan(vb)}")
    vb_so = vb.replace("Chủ thể là", "1. Chủ thể là").replace("Hồ sơ l", "2. Hồ sơ l")
    bang(m.tach_khoan(vb_so) is None, "#1525: khoan co diem o duong THO phai bi chan")
    bang(m.lech_nguyen_van(kn, vb_so, kh(vb_so)) == [], "khoan co diem a, b theo CAU TRUC bi chan oan")
    # r16 (lượt 15 R3): ký tự vô hình che dấu điểm (hay số khoản) ⇒ từ chối CẢ nguồn thô; đối chứng sạch đạt.
    sach = "Điều 3.\nHồ sơ là tài liệu.\nDữ liệu là thông tin."
    bang(m.tach_khoan(sach) == [(None, "Hồ sơ là tài liệu."), (None, "Dữ liệu là thông tin.")], f"nguon tho sach bi chan: {m.tach_khoan(sach)}")
    # r17 (lượt 16 S1/S2): danh sách cho phép, kiểm TRƯỚC `splitlines`/`strip`; đúng MỘT BOM; NBSP + dấu in ấn đạt.
    bang(m.tach_khoan("\ufeff" + sach) is not None, "mot BOM dau van ban phai dat")
    bang(m.tach_khoan("\ufeff\ufeff" + sach) is None, "BOM thu hai phai bi chan")
    # r18 (lượt 17 T2): chốt CLI dùng chung — một BOM sạch, BOM thứ hai và ký tự lạ ở biên bị chặn.
    bang(m.ky_tu_ngoai_danh_sach("\ufeff" + sach) is None, "chot CLI: mot BOM phai sach")
    bang(m.ky_tu_ngoai_danh_sach("\ufeff\ufeff" + sach) is not None, "chot CLI: BOM thu hai phai bi chan")
    bang(m.ky_tu_ngoai_danh_sach(sach + "\x85") is not None, "chot CLI: NEL o bien phai bi chan")
    # Đường `<số hiệu>`: chỉ bỏ phần bao của `tl extract`, giữ ký tự lạ ở biên cho chốt.
    class _P:
        returncode = 0
        stdout = "===== Điều 3 =====\n" + sach + "\u3000\n"
        stderr = ""
    _argv = []
    vb_ex, _ = m.lay_dieu_qua_extract("1/2025/QH15", 3, "tl.py", chay=lambda a, **k: (_argv.append(list(a)), _P())[1])
    bang(vb_ex.endswith("\u3000"), f"extract nuot ky tu la o bien: {vb_ex[-5:]!r}")
    # r20 (lượt 19 V1): `tl extract` chạy `--markup-strict`; rc 3 (markup chưa chứng minh được đã lọc) ⇒ ValueError trước model.
    bang("--markup-strict" in _argv[0], f"lay_dieu_qua_extract khong truyen --markup-strict: {_argv[0]}")
    class _P3:
        returncode = 3
        stdout = ""
        stderr = '{"ok": false, "error": "MARKUP_UNVERIFIED"}'
    try:
        m.lay_dieu_qua_extract("1/2025/QH15", 3, "tl.py", chay=lambda *a, **k: _P3())
        raise TinHieuChotCa("extract rc 3 (MARKUP_UNVERIFIED) phai dung")
    except ValueError:
        pass
    # r20 (lượt 19 V4): nhãn điểm `a.` / `(a)` trên nguồn mất số ⇒ chặn; chữ viết tắt dính chữ không phải nhãn.
    for x in (sach.replace("Dữ liệu", "a. Dữ liệu"), sach.replace("Dữ liệu", "(a) Dữ liệu"),
              # r21 (lượt 20 W4): chữ hoa, chữ lặp (nhãn Word sau z).
              sach.replace("Dữ liệu", "A. Dữ liệu"), sach.replace("Dữ liệu", "B) Dữ liệu"), sach.replace("Dữ liệu", "aa. Dữ liệu"),
              sach.replace("Dữ liệu", "BB) Dữ liệu"), sach.replace("Dữ liệu", "(B) Dữ liệu"),
              # r22 (lượt 21 X3): chữ + gạch (lvlText `%N-` / `%N –`).
              sach.replace("Dữ liệu", "a- Dữ liệu"), sach.replace("Dữ liệu", "A – Dữ liệu"),
              # r23 (lượt 22 Y3): khoảng đệm (dấu cách, tab, NBSP), ngoặc có đệm, nhãn thập phân nhiều cấp.
              sach.replace("Dữ liệu", "( a ) Dữ liệu"), sach.replace("Dữ liệu", "a . Dữ liệu"), sach.replace("Dữ liệu", "a\t- Dữ liệu"),
              sach.replace("Dữ liệu", "a\u00a0) Dữ liệu"), sach.replace("Dữ liệu", "1.1. Dữ liệu"),
              # r24 (lượt 23 Z3): thập phân nhiều cấp trong ngoặc / dính thân.
              sach.replace("Dữ liệu", "(1.1) Dữ liệu"), sach.replace("Dữ liệu", "1.1.Dữ liệu"), sach.replace("Dữ liệu", "1.2) Dữ liệu"),
              # r25 (lượt 24 A2): thập phân nhiều cấp kết bằng gạch.
              sach.replace("Dữ liệu", "1.1- Dữ liệu"), sach.replace("Dữ liệu", "1.2 – Dữ liệu"),
              # r26 (lượt 25 B1): gạch nối các cấp, nhãn sát dấu mở trích dẫn, gạch nối chữ cái.
              sach.replace("Dữ liệu", "1-1. Dữ liệu"), sach.replace("Dữ liệu", "1.1-“Dữ liệu” là"), sach.replace("Dữ liệu", "1.1“Dữ liệu” là"),
              sach.replace("Dữ liệu", "a-b. Dữ liệu"), sach.replace("Dữ liệu", "1-1 Dữ liệu"),
              sach.replace("Dữ liệu là thông tin.", "a-“Dữ liệu” là thông tin."),
              # r27 (lượt 26 C1): số nhiều cấp có đệm / ngoặc, cả trên nguồn CÓ số (nhánh số khoản không được nhận trước).
              sach.replace("Dữ liệu", "1. 1 Dữ liệu"), sach.replace("Dữ liệu", "1(1) Dữ liệu"),
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2. 1 Dữ liệu là thông tin.",
              # r28 (lượt 27 D1): số–chữ, nhiều dấu nối liền, số và chữ dính nhau, chữ trước.
              sach.replace("Dữ liệu", "1.a. Dữ liệu"), sach.replace("Dữ liệu", "1).1 Dữ liệu"), sach.replace("Dữ liệu", "1a. Dữ liệu"),
              sach.replace("Dữ liệu", "a1) Dữ liệu"), sach.replace("Dữ liệu", "a1. Dữ liệu"), sach.replace("Dữ liệu", "a-b Dữ liệu"),
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2.a. Dữ liệu là thông tin.", "Điều 3.\n1. Hồ sơ là tài liệu.\n2).1 Dữ liệu là thông tin.",
              # r29 (lượt 28 E1): dấu ở ĐẦU nhãn (`.1.1.`, `.1`, `(.a)`, `.a`).
              sach.replace("Dữ liệu", ".1.1. Dữ liệu"), sach.replace("Dữ liệu", ".1 Dữ liệu"), sach.replace("Dữ liệu", "(.a) Dữ liệu"),
              sach.replace("Dữ liệu", ".a Dữ liệu"),
              # r30 (lượt 29 F1): một placeholder rồi nhiều dấu, kể cả khi số trùng số khoản kế.
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2.. Dữ liệu là thông tin.", sach.replace("Dữ liệu", "a). Dữ liệu"),
              # r31 (lượt 30 G2): số + dấu dính chữ cái (`1.a`), nhãn có đệm `1. a.`.
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2.a Dữ liệu là thông tin.", "Điều 3.\n1. Hồ sơ là tài liệu.\n2. a. Dữ liệu là thông tin.",
              # r32 (lượt 31 H2): đệm TRƯỚC dấu nối, chữ dính sau dấu.
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2 .a Dữ liệu là thông tin.", "Điều 3.\n1. Hồ sơ là tài liệu.\n2 )b Dữ liệu là thông tin.",
              # r33 (lượt 32 I2): hai placeholder chữ kề nhau có dấu kết.
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2.ab. Dữ liệu là thông tin.",
              # r34 (lượt 33 J1): dải chữ có đệm trước / số dính dải chữ, có dấu kết.
              "Điều 3.\n1. Hồ sơ là tài liệu.\n2. ab. Dữ liệu là thông tin.", sach.replace("Dữ liệu", "1ab. Dữ liệu")):
        bang(m.tach_khoan(x) is None, f"nhan diem tren nguon mat so phai bi chan: {x!r}")
    # r36 (danh sách cho phép, §2.38): `A1 …`, `1. A …`, `1. e-mail …` NAY bị chặn oan có chủ đích (r28/r34 từng nhận); từ ASCII
    # dài ≥ 2 đứng trước một từ khác vẫn là khoản.
    for x in ("Điều 3.\nA1 là hạng giấy phép.\nB2 là hạng khác.", "Điều 3.\n1. A là x.\n2. B là y.",
              "Điều 3.\n1. e-mail là thư điện tử.\n2. Ban hành là công bố."):
        bang(m.tach_khoan(x) is None, f"r36: dau than ngoai danh sach phai bi chan: {x!r}")
    bang(m.tach_khoan("Điều 3.\n1. Ban hành là công bố.\n2. Quy trình là cách.") == [(1, "Ban hành là công bố."), (2, "Quy trình là cách.")],
         "khoan than mo bang tu ASCII bi chan oan")
    # r34 (lượt 33 J2): nhãn chữ dài không dấu kết — không backtracking cấp số nhân.
    import time as _t34
    _d34 = _t34.monotonic()
    m.tach_khoan("Điều 3.\n1." + "a" * 4000 + "b là x.\n2. B là y.")
    bang(_t34.monotonic() - _d34 < 2.0, "regex nhan chu dai chay qua cham (backtracking)")
    # r31 (lượt 30 G2) → r39 (quyết định chủ kho "thu hẹp miền"): thân mở bằng cụm ngoặc nhiều vế `(Hồ sơ) …` có hai cách đọc ⇒ CHẶN;
    # cụm ngoặc đứng SAU từ đầu (`Hồ sơ (bản chính) là …`) vẫn nhận.
    bang(m.tach_khoan("Điều 3.\n1. (Hồ sơ) là tài liệu.\n2. Dữ liệu là thông tin.") is None, "r39: than mo bang cum ngoac nhieu ve phai bi chan")
    bang(m.tach_khoan("Điều 3.\n(Hồ sơ) là tài liệu.\nDữ liệu là thông tin.") is None, "r39: dong mo bang cum ngoac nhieu ve phai bi chan")
    bang(m.tach_khoan("Điều 3.\n1. Hồ sơ (bản chính) là tài liệu.\n2. Dữ liệu là thông tin.") is not None, "cum ngoac sau tu dau bi chan oan")
    vt = "Điều 3.\ne-mail là thư điện tử.\nTp. Hồ Chí Minh là thành phố."
    bang(m.tach_khoan(vt) is None, f"r36: chu viet tat dau dong phai bi chan (ngoai danh sach): {m.tach_khoan(vt)}")
    nel = sach.replace("tài liệu.\nDữ", "tài liệu.\x85Dữ").replace("\nHồ", "\n\x85Hồ")
    bang(m.tach_khoan(nel) is None, f"NEL thanh ranh gioi dong: {m.tach_khoan(nel)}")
    bang(m.tach_khoan(sach.replace("Dữ liệu", "\u3164- Dữ liệu")) is None, "ky tu trong nhom chu che dau diem")
    dep = "Điều 3.\nHồ sơ là tài\u00a0liệu “gốc” – bản chính (45°) § 1."
    bang(m.tach_khoan(dep) == [(None, "Hồ sơ là tài\u00a0liệu “gốc” – bản chính (45°) § 1.")], f"dau in an bi chan oan: {m.tach_khoan(dep)}")
    # r19 (lượt 18 U1): nhãn số mũ đầu dòng / nội dòng ở đường thô ⇒ chặn.
    for x in (sach.replace("Dữ liệu", "². Dữ liệu"), sach.replace("thông tin.", "thông tin ² nữa.")):
        bang(m.tach_khoan(x) is None, f"so mu tren duong tho phai bi chan: {x!r}")
    for c in ("\u200b", "\u00ad", "\u2060"):
        x = sach.replace("Dữ liệu", c + "- Dữ liệu")
        bang(m.tach_khoan(x) is None, f"R3: ky tu vo hinh {c!r} che dau diem tren nguon tho: {m.tach_khoan(x)}")


def ca_bom_tieu_de(m):
    bang(m.so_dieu_tu_tieu_de("\ufeffĐiều 15. Giải thích từ ngữ") == "15", "BOM che tieu de Dieu (N3)")
    bang(m.tach_khoan("\ufeffĐiều 3.\nHồ sơ là tài liệu.") == [(None, "Hồ sơ là tài liệu.")], "BOM lam lech tach khoan")


def ca_sub_stop_reason_va_kieu(m):
    for gia in (run_sub_gia(stop_reason="refusal"), run_sub_gia(stop_reason="max_tokens", rc=1, is_error=True)):
        rc, _, nhat = chay_lenh(m, KEY, {"sub": sub(m, gia), "api": cam("api")})
        bang(rc == m.MA_DUNG, f"stop_reason tu choi/cat dau ra phai DUNG, khong goi api: rc={rc} {nhat}")
    for gia in (run_sub_gia(subtype=[]), run_sub_gia(usage=[{"inputTokens": 1}]), run_sub_gia(usage={"x": None})):
        try:
            rc, _, nhat = chay_lenh(m, {}, {"sub": sub(m, gia), "api": cam("api")})
        except (TypeError, AttributeError) as e:
            raise TinHieuChotCa(f"envelope sai kieu lam no {type(e).__name__}") from e
        bang(rc != 0, f"envelope sai kieu khong duoc NHAN: rc={rc} {nhat}")
    rc, _, nhat = chay_lenh(m, {}, {"sub": sub(m, run_sub_gia(usage={"claude-haiku-5-5": {"inputTokens": 0, "outputTokens": 0,
                                                                                        "canonicalModel": "claude-haiku-5-5"}})),
                                    "api": cam("api")})
    bang(rc == m.MA_DUNG, f"thanh cong ma 0 token khong chung minh model chay: rc={rc} {nhat}")


def ca_sub_xac_thuc_tai_khoan(m):
    for auth, rc_a in (({"loggedIn": True, "authMethod": "api_key", "apiProvider": "firstParty"}, 0),
                       ({"loggedIn": True, "authMethod": "api_key_helper", "apiProvider": "firstParty"}, 0),
                       ({"loggedIn": True, "authMethod": "third_party", "apiProvider": "bedrock"}, 0),
                       ({"loggedIn": True, "authMethod": "claude.ai", "apiProvider": "vertex"}, 0),
                       ({"loggedIn": False, "authMethod": "none", "apiProvider": "firstParty"}, 0),
                       (AUTH_SUB, 1)):
        goi = []
        try:
            m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", {},
                        chay=run_sub_gia(auth=auth, auth_rc=rc_a, nhat_ky=goi), tim=lambda t: "/usr/bin/claude")
        except m.ChuyenDuong:
            bang(not [c for c in goi if "-p" in c[0]], f"da goi model du xac thuc {auth} rc={rc_a}")
            continue
        raise TinHieuChotCa(f"xac thuc {auth} rc={rc_a} khong phai subscription ma van di sub")
    for auth in (AUTH_SUB, {"loggedIn": True, "authMethod": "oauth_token", "apiProvider": "firstParty"}):
        try:
            m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", {},
                        chay=run_sub_gia(auth=auth), tim=lambda t: "/usr/bin/claude")
        except m.ChuyenDuong as e:
            raise TinHieuChotCa(f"xac thuc subscription {auth} bi chan oan: {e}") from e


def ca_cap_co_ranh_gioi(m):
    # Lượt 3 M4: chạm CAP ⇒ CHẶN mọi Điều, và KHÔNG được đọc lần hai để "xác nhận" ranh giới (bản đọc lần hai có
    # thể là bản khác). Đếm số lời gọi extract: đúng 1.
    goi = []

    def chay(cmd, **k):
        goi.append(cmd)
        d = cmd[cmd.index("--dieu") + 1]
        return subprocess.CompletedProcess(cmd, 0, f"===== Điều {d} =====\n" + VAN_BAN + "\n===== Điều 4 =====",
                                           "[tl] ⚠ độ dài chạm CAP export (~200k ký tự)\n")
    try:
        m.lay_dieu_qua_extract("1/2025/QH15", "3", "/x/tl.py", chay=chay)
        raise TinHieuChotCa("cham CAP phai chan")
    except ValueError:
        pass
    bang(len(goi) == 1, f"khong duoc doc lan hai de xac nhan ranh gioi: {len(goi)} loi goi extract")


def ca_504_uu_tien_ma(m):
    bang(m.phan_loai_loi_api(LoiGia(504, "overloaded_error", "x")) is m.Dung, "504 kem overloaded_error phai DUNG (ma thang body)")
    bang(m.phan_loai_loi_api(LoiGia(500, "rate_limit_error", "x")) is m.Dung, "500 kem rate_limit_error phai DUNG")
    bang(m.phan_loai_loi_api(LoiGia(None, "overloaded_error", "x")) is m.ChuyenDuong, "khong ma: dung type")


# ------------------------------------------------------------- ca: cross-review lượt 3 (M1–M3)

def ca_ngoac_goi_tat(m):
    vb = "Điều 3.\n1. Doanh nghiệp (sau đây gọi là DN) là tổ chức.\n2. Hồ sơ là tài liệu."
    dung = [{"stt": 1, "thuat_ngu": "Doanh nghiệp (sau đây gọi là DN)", "dinh_nghia": "tổ chức."},
            {"stt": 2, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."}]
    bang(m.lech_nguyen_van(dung, vb) == [], "tach ngoai ngoac phai dat")
    sai = [{"stt": 1, "thuat_ngu": "Doanh nghiệp (sau đây gọi", "dinh_nghia": "DN) là tổ chức."}, dung[1]]
    bang(m.lech_nguyen_van(sai, vb) == [1], "tach tai chu 'la' trong ngoac phai lech")


def ca_tron_co_so_va_mat_so(m):
    # Nguồn CÓ số: dòng không số không phải điểm/tiếp dòng ⇒ mơ hồ (có thể là khoản mất số) — ở giữa HAY ở cuối.
    for vb in ("Điều 3.\n1. Ấn bản là x.\n2. Bản sao là y.\nCơ quan là z.\n4. Đơn vị là t.",
               "Điều 3.\n1. Ấn bản là x.\n2. Bản sao là y.\nCơ quan là z.",
               # Lượt 5 R1: khoản mất số mở bằng "X bao gồm:" (không có từ nối cấp khoản).
               "Điều 3.\n1. Hồ sơ là tài liệu.\nThiết bị bao gồm: a) máy là công cụ.\n3. D là t."):
        bang(m.tach_khoan(vb) is None, f"nguon co so ma mot khoan mat so phai mo ho: {m.tach_khoan(vb)}")
    gop = [{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu. Thiết bị bao gồm: a) máy là công cụ."},
           {"stt": 3, "thuat_ngu": "D", "dinh_nghia": "t."}]
    bang(m.lech_nguyen_van(gop, "Điều 3.\n1. Hồ sơ là tài liệu.\nThiết bị bao gồm: a) máy là công cụ.\n3. D là t.")
         == [0], "gop khoan mat so vao khoan truoc phai khong dat")
    # Số khoản phải LIÊN TỤC từ 1: mất trọn một dòng khoản (thiếu số 2) ⇒ mơ hồ, kể cả khi câu trả lời khớp từng khoản.
    hut = "Điều 3.\n1. Ấn bản là x.\n3. Cơ quan là z."
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Ấn bản", "dinh_nghia": "x."}, {"stt": 3, "thuat_ngu": "Cơ quan", "dinh_nghia": "z."}],
                           hut) == [0], "so khoan dut quang phai khong dat")


def ca_khoan_bao_gom_bi_chan(m):
    vb = "Điều 3.\n1. Thiết bị bao gồm:\na) máy;\nb) dụng cụ."
    kn = [{"stt": 1, "thuat_ngu": "Thiết bị", "dinh_nghia": "bao gồm:\na) máy;\nb) dụng cụ."}]
    bang(m.lech_nguyen_van(kn, vb, kh(vb)) == [1], "khoan dung 'bao gom' khong xac minh duoc phai chan (khong nhan sai)")


def ca_auth_sai_kieu(m):
    try:
        m.duong_sub("he", "nd", {"type": "object"}, "claude-haiku-5-5", {},
                    chay=run_sub_gia(auth={"loggedIn": True, "authMethod": [], "apiProvider": "firstParty"}),
                    tim=lambda t: "/usr/bin/claude")
    except m.ChuyenDuong:
        return
    except TypeError as e:
        raise TinHieuChotCa(f"authMethod sai kieu lam no TypeError: {e}") from e
    raise TinHieuChotCa("authMethod sai kieu ma van di sub")


def ca_ranh_gioi_luot4(m):
    """Lượt 4 Q1/Q3: mỗi mẫu một chốt. Mẫu SAI phải lệch (nhận nhầm là điều cần chặn nhất); mẫu ĐÚNG phải đạt."""
    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    sai = (
        # Khoản mất phần đầu: thuật ngữ rỗng.
        ("Điều 3.\n1. là tài liệu số.", kn(("", "tài liệu số."))),
        # Chữ "là" trong tên gọi được trích dẫn (ngoặc kép thẳng / cong).
        ('Điều 3.\n1. "Tổ chức là gì" là tên gọi của dự án.', kn(('"Tổ chức', 'gì" là tên gọi của dự án.'))),
        ("Điều 3.\n1. \u201cTổ chức là gì\u201d là tên gọi.", kn(("\u201cTổ chức", "gì\u201d là tên gọi."))),
        # Khoản "bao gồm" mà điểm a) có chữ "là": không được cắt vào điểm (xuống dòng / viết liền sau dấu ":").
        ("Điều 3.\n1. Thiết bị bao gồm:\na) máy là công cụ;\nb) dụng cụ.",
         kn(("Thiết bị bao gồm: a) máy", "công cụ; b) dụng cụ."))),
        # Không có dấu ":" (chỉ chốt "dừng ở dòng điểm" chặn được).
        # #1604: "bao gồm" cuối dòng nay là từ nối hợp lệ ⇒ mẫu dùng đầu khoản KHÔNG có từ nối.
        ("Điều 3.\n1. Thiết bị như sau\na) máy là công cụ;\nb) dụng cụ.",
         kn(("Thiết bị như sau\na) máy", "công cụ;\nb) dụng cụ."))),
        # Dấu ":" trước "là" trên một dòng CÂN (không bị chốt nguồn mơ hồ che).
        ("Điều 3.\n1. Thiết bị gồm: máy là công cụ.", kn(("Thiết bị gồm: máy", "công cụ."))),
        ("Điều 3.\n1. Thiết bị bao gồm: a) máy là công cụ; b) dụng cụ.",
         kn(("Thiết bị bao gồm: a) máy", "công cụ; b) dụng cụ."))),
    )
    for vb, k in sai:
        # [1] (lệch khoản) hay [0] (nguồn mơ hồ — lượt 8 U1/U3) đều là CHẶN; chỉ [] là nhận nhầm.
        bang(m.lech_nguyen_van(k, vb) in ([1], [0]), f"ranh gioi sai phai lech: {vb!r} -> {m.lech_nguyen_van(k, vb)}")
        # #1525: cùng mẫu theo CẤU TRÚC (khoản có điểm) — logic `_tu_noi` phải tự chặn, không nhờ đường thô.
        if kh(vb):
            bang(m.lech_nguyen_van(k, vb, kh(vb)) != [], f"ranh gioi sai (cau truc) phai lech: {vb!r}")
    dung = (
        ('Điều 3.\n1. "Tổ chức là gì" là tên gọi của dự án.', kn(('"Tổ chức là gì"', "tên gọi của dự án."))),
        ("Điều 3.\n1. \u201cTổ chức là gì\u201d là tên gọi.", kn(("\u201cTổ chức là gì\u201d", "tên gọi."))),
        # Xuống dòng TRƯỚC từ nối: dòng mở bằng "là" là tiếp dòng, không phải khoản mất số.
        # Lượt 7 T1: ngoặc kép thẳng NẰM TRONG trích dẫn cong là nội dung — không lật trạng thái trích dẫn.
        ('Điều 3.\n1. \u201cKý hiệu " là dấu\u201d là ký tự trích dẫn.', kn(('\u201cKý hiệu " là dấu\u201d', "ký tự trích dẫn."))),
    )
    for vb, k in dung:
        bang(m.lech_nguyen_van(k, vb) == [], f"ket qua dung bi chan oan: {vb!r} -> {m.lech_nguyen_van(k, vb)}")
    # #1525: tiếp dòng mở bằng "là" (lượt 4 Q3) nay bị chặn ở đường thô — có thể là khoản mất số (giới hạn đã khai).
    bang(m.tach_khoan("Điều 3.\n1. Tài liệu số\nlà tài liệu ở dạng số.\n2. Hồ sơ là tập tài liệu.") is None,
         "#1525: tiep dong 'la' o duong tho phai bi chan")
    # Lượt 7 T1 (giới hạn đã khai): tiếp dòng KHÔNG dựa vào trạng thái ngoặc/trích dẫn ⇒ ngoặc trải hai dòng bị chặn,
    # và một dòng mất số sau `“"”` không bao giờ bị gộp.
    hai_dong = "Điều 3.\n1. Hồ sơ (gồm cả bản\nđiện tử là bản số) là tài liệu.\n2. Dữ liệu là thông tin."
    bang(m.tach_khoan(hai_dong) is None, f"ngoac trai hai dong phai bi chan: {m.tach_khoan(hai_dong)}")
    t1 = 'Điều 3.\n1. Ký hiệu là dấu \u201c"\u201d.\nDữ liệu là thông tin.\n2. Hồ sơ là tài liệu.'
    bang(m.tach_khoan(t1) is None, f"dong mat so sau trich dan phai mo ho: {m.tach_khoan(t1)}")
    # Lượt 5 R3: dấu ":" trong ngoặc LỒNG không phải dấu ":" cấp khoản.
    long = "Điều 3.\n1. Hồ sơ (nhóm: bản giấy (bản chính)) là tập tài liệu."
    bang(m.lech_nguyen_van(kn(("Hồ sơ (nhóm: bản giấy (bản chính))", "tập tài liệu.")), long) == [],
         "dau ':' trong ngoac long bi chan oan")
    # Lượt 5 R1 (nguồn mất số): dòng mở bằng "là" SAU một khoản đã có từ nối KHÔNG được gộp vào khoản ấy.
    mat = "Điều 3.\n1. Hồ sơ là tài liệu.\nlà bản sao.\n2. Dữ liệu là thông tin."
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu.\nlà bản sao."), ("Dữ liệu", "thông tin.")), mat) != [],
         "gop dong 'la ...' vao khoan da co tu noi")
    # Lượt 6 S2: (a) ngoặc tròn NẰM TRONG trích dẫn không mở/đóng ngoặc cú pháp; (b) nguồn MẤT số không có tiếp dòng;
    # (c) dòng "Điều 3 của …" không phải tiêu đề.
    mo_trich = "Điều 3.\n1. Ký hiệu mở là dấu \u201c(\u201d.\nDữ liệu là thông tin.\n2. Hồ sơ là tài liệu."
    bang(m.tach_khoan(mo_trich) is None, f"'(' trong trich dan khong duoc mo tiep dong: {m.tach_khoan(mo_trich)}")
    dong_trich = "Điều 3.\n1. Dấu đóng (chẳng hạn dấu \u201c)\u201d là ký hiệu kết thúc) là ký hiệu."
    bang(m.lech_nguyen_van(kn(("Dấu đóng (chẳng hạn dấu \u201c)\u201d là ký hiệu kết thúc)", "ký hiệu.")), dong_trich) == [],
         "')' trong trich dan dong nham ngoac: cach cat dung bi chan")
    bang(m.lech_nguyen_van(kn(("Dấu đóng (chẳng hạn dấu \u201c)\u201d", "ký hiệu kết thúc) là ký hiệu.")), dong_trich) != [],
         "')' trong trich dan dong nham ngoac: cach cat sai duoc nhan")
    gay = "Điều 3.\nHồ sơ\nlà tài liệu.\nDữ liệu là thông tin."
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu."), ("Dữ liệu", "thông tin.")), gay) != [],
         "nguon mat so: dong gay giua cau phai bi chan")
    khong_td = "Điều 3 của quy chế là điều khoản áp dụng.\nDữ liệu là thông tin."
    bang(m.so_dieu_tu_tieu_de(khong_td) is None, "dong 'Dieu 3 cua ...' khong phai tieu de")
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Dữ liệu", "dinh_nghia": "thông tin."}], khong_td) != [],
         "bo khoan dau (bi nhan nham la tieu de) phai lech")
    bang(m.lech_nguyen_van(kn(("Điều 3 của quy chế", "điều khoản áp dụng."), ("Dữ liệu", "thông tin.")), khong_td) == [],
         "du hai khoan cua tep khong tieu de phai dat")


def ca_sau_khoi_chay_khong_chuyen(m):
    """Rescue Checkpoint sau lượt 5 (R2): ranh giới chuyển đường là LÚC KHỞI CHẠY `claude -p`. Trước đó (spawn hỏng)
    ⇒ chuyển `api`; sau đó (quá hạn, mất envelope, envelope lỗi số đo 0) ⇒ DỪNG, 0 lượt `api`."""
    def gia(hanh_vi):
        def chay(cmd, **k):
            if "auth" in cmd and "status" in cmd:
                return subprocess.CompletedProcess(cmd, 0, json.dumps(AUTH_SUB), "")
            return hanh_vi(cmd)
        return chay

    def qua_han(cmd):
        raise subprocess.TimeoutExpired(cmd, 1)

    def spawn_hong(cmd):
        raise m.KhongKhoiChay(2, "khong co")

    def io_sau_khoi_chay(cmd):
        raise OSError(5, "EIO khi doc pipe")   # lượt 6 S1: OSError KHÁC KhongKhoiChay ⇒ đã qua mốc khởi chạy
    khong = {"input_tokens": 0, "output_tokens": 0}
    sau = (("qua han", qua_han), ("loi I/O sau khoi chay", io_sau_khoi_chay),
           ("mat envelope", lambda c: subprocess.CompletedProcess(c, 1, "Error: something", "")),
           ("loi so do 0", lambda c: subprocess.CompletedProcess(c, 1, json.dumps(
               {"subtype": "error_during_execution", "is_error": True, "result": "limit", "modelUsage": {},
                "usage": khong, "total_cost_usd": 0}), "")),
           ("success kem is_error", lambda c: subprocess.CompletedProcess(c, 0, json.dumps(
               {"subtype": "success", "is_error": True, "result": "x", "modelUsage": {}, "usage": khong}), "")))
    for ten, hv in sau:
        rc, _, nhat = chay_lenh(m, KEY, {"sub": sub(m, gia(hv)), "api": cam("api")})
        bang(rc == m.MA_DUNG, f"{ten} sau khi khoi chay: phai DUNG, khong goi api: rc={rc} {nhat}")
    rc, kq, nhat = chay_lenh(m, KEY, {"sub": sub(m, gia(spawn_hong)), "api": api(m, client_gia())})
    bang(rc == 0 and kq["duong"] == "api", f"khong khoi chay duoc claude -p (truoc model) phai chuyen api: rc={rc} {nhat}")
    # Mọi tiến trình con THẬT của phần dưới được GHI LẠI và luôn bị giết + thu hồi khi ca kết thúc — kể cả dưới một
    # đột biến bỏ bước giết (CI `ci_dang_ky --chay` báo "con cháu còn sống sau khi bộ thoát" nếu sót).
    da_tao = []
    goc_that = m.subprocess.Popen

    class PopenGhiLai(goc_that):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            da_tao.append(self)

    def phan_that():
        # Bộ chạy THẬT `_chay_co_moc`: spawn hỏng ⇒ KhongKhoiChay; tiến trình chạy được ⇒ CompletedProcess.
        try:
            m._chay_co_moc(["/khong/ton/tai/claude-gia"], timeout=10, text=True)
            raise TinHieuChotCa("spawn hong phai nem KhongKhoiChay")
        except OSError as e:
            bang(isinstance(e, m.KhongKhoiChay), f"spawn hong phai nem KhongKhoiChay, duoc {type(e).__name__}")
        p = m._chay_co_moc([sys.executable, "-c", "print('ok')"], timeout=30, text=True, stdin=subprocess.DEVNULL)
        bang(p.returncode == 0 and p.stdout.strip() == "ok", f"_chay_co_moc chay that: {p}")
        try:
            m._chay_co_moc([sys.executable, "-c", "import time; time.sleep(30)"], timeout=0.5, text=True)
            raise TinHieuChotCa("qua han phai nem TimeoutExpired")
        except m.KhongKhoiChay as e:
            raise TinHieuChotCa(f"qua han SAU khoi chay khong duoc thanh KhongKhoiChay: {e}") from e
        except subprocess.TimeoutExpired:
            pass
        # Lượt 7 T2: lỗi đọc LẶP LẠI ⇒ tiến trình con vẫn phải được giết VÀ thu hồi (không phụ thuộc vào đọc lại).
        giu = []
        goc_popen = m.subprocess.Popen

        class PopenDocHong(goc_popen):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                giu.append(self)

            def communicate(self, *a, **k):
                raise OSError(5, "EIO lap lai")
        m.subprocess.Popen = PopenDocHong
        try:
            try:
                m._chay_co_moc([sys.executable, "-c", "import time; time.sleep(30)"], timeout=10, text=True)
                raise TinHieuChotCa("loi doc phai noi len")
            except OSError as e:
                bang(not isinstance(e, m.KhongKhoiChay), "loi doc SAU khoi chay khong duoc thanh KhongKhoiChay")
        finally:
            m.subprocess.Popen = goc_popen
        bang(giu and giu[0].returncode is not None, f"tien trinh con chua duoc thu hoi sau loi doc: {giu and giu[0].returncode}")
        # Lượt 8 U2: giả lập nhánh Windows — KHÔNG được đóng pipe đồng bộ (luồng đọc nền có thể đang giữ nó), vẫn thu hồi.
        giu.clear()
        dong = []

        class PopenWin(PopenDocHong):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                for ten in ("stdout", "stderr"):
                    ong = getattr(self, ten)
                    setattr(self, ten, types.SimpleNamespace(close=lambda _t=ten, _o=ong: (dong.append(_t), _o.close())))
        m.subprocess.Popen, la_win = PopenWin, m._LA_WINDOWS
        m._LA_WINDOWS = True
        try:
            try:
                m._chay_co_moc([sys.executable, "-c", "import time; time.sleep(30)"], timeout=10, text=True)
            except OSError:
                pass
        finally:
            m.subprocess.Popen, m._LA_WINDOWS = goc_popen, la_win
        da_dong = list(dong)   # chụp TRƯỚC khi ca tự dọn pipe
        for p_ in giu:
            for ten in ("stdout", "stderr"):
                with contextlib.suppress(Exception):
                    getattr(p_, ten).close()
        bang(not da_dong, f"nhanh Windows khong duoc dong pipe dong bo: {da_dong}")
        bang(giu and giu[0].returncode is not None, "nhanh Windows van phai thu hoi tien trinh con")


    m.subprocess.Popen = PopenGhiLai
    try:
        phan_that()
    finally:
        m.subprocess.Popen = goc_that
        for p_ in da_tao:
            if p_.poll() is None:
                p_.kill()
            with contextlib.suppress(Exception):
                p_.wait(timeout=10)

def ca_nguon_mo_ho_luot8(m):
    """Lượt 8 U1/U3: nguồn có dòng mà ngoặc/trích dẫn không khép trong dòng, `)` lẻ, `”` lẻ, hay trích dẫn cong LỒNG
    cùng kiểu ⇒ từ chối CẢ nguồn, bất kể câu trả lời. Đối chứng: dấu số/điểm đầu dòng và ngoặc cân bằng vẫn đạt."""
    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    mo_ho = (
        # U3: trích dẫn hai dòng, dòng sau mở bằng số tình cờ nối tiếp số khoản.
        ('Điều 3.\n1. Quy tắc là văn bản ghi \u201c1. Bước đầu là chuẩn bị;\n2. Bước sau là thực hiện\u201d.',
         kn(("Quy tắc", "văn bản ghi \u201c1. Bước đầu là chuẩn bị;"), ("Bước sau", "thực hiện\u201d."))),
        # U1: trích dẫn cong lồng cùng kiểu.
        ("Điều 3.\n1. Tên gọi \u201cCụm \u201cx\u201d là y\u201d là tên.", kn(("Tên gọi \u201cCụm \u201cx\u201d", "y\u201d là tên."))),
        # Lồng mà dòng vẫn "cân" về số dấu: chỉ chốt trích-dẫn-lồng bắt được.
        ("Điều 3.\n1. Tên gọi \u201cCụm \u201cx\u201d là y \u201cz\u201d là tên.", kn(("Tên gọi \u201cCụm \u201cx\u201d", "y \u201cz\u201d là tên."))),
        # `)` lẻ rồi `(` bù lại về 0: chỉ chốt `)` lẻ bắt được.
        ("Điều 3.\nHồ sơ là tài liệu) gốc (bản.", kn(("Hồ sơ", "tài liệu) gốc (bản."))),   # r39: `)` lẻ SAU "là" (đầu dòng qua miền)
        ("Điều 3.\nHồ sơ (bản chính là tài liệu.", kn(("Hồ sơ (bản chính", "tài liệu."))),
        ("Điều 3.\nHồ sơ là tài liệu) gốc.", kn(("Hồ sơ", "tài liệu) gốc."))),
        ("Điều 3.\nHồ sơ\u201d là tài liệu.", kn(("Hồ sơ\u201d", "tài liệu."))),
        ('Điều 3.\nHồ sơ " là tài liệu.', kn(('Hồ sơ "', "tài liệu."))),
    )
    # Lượt 9 V1: kiểu dấu bộ quét KHÔNG hiểu — dù cân trong dòng — ⇒ mơ hồ (danh sách CHO PHÉP).
    # Lượt 11 X1 (nháy đơn thẳng) và X3 (tiêu đề Điều dính khoản đầu).
    mo_ho += (("Điều 3.\n1. Cụm từ 'Tổ chức là gì' là tên gọi.", kn(("Cụm từ 'Tổ chức", "gì' là tên gọi."))),
              ("Điều 3. Giải thích từ ngữ Hồ sơ là tài liệu.\nDữ liệu là thông tin.", kn(("Dữ liệu", "thông tin."))))
    for mo, dong in (("\u00ab", "\u00bb"), ("\u2018", "\u2019"), ("\u201e", "\u201c"), ("[", "]"), ("\u300c", "\u300d"),
                     ("\uff02", "\uff02"), ("\u2039", "\u203a")):
        vb = f"Điều 3.\n1. Cụm từ {mo}Tổ chức là gì{dong} là tên gọi."   # r36: dấu GIỮA dòng — đầu dòng thuộc danh sách cho phép
        mo_ho += ((vb, kn((f"Cụm từ {mo}Tổ chức", f"gì{dong} là tên gọi."))),)
    for vb, k in mo_ho:
        bang(m.tach_khoan(vb) is None and m.lech_nguyen_van(k, vb) == [0], f"nguon mo ho phai bi tu choi: {vb!r}")
    dung = ("Điều 3.\n(1) Hồ sơ (bản chính) là tài liệu;\na) bản giấy;\nb) bản số.\n2) Dữ liệu là thông tin.",
            kn(("Hồ sơ (bản chính)", "tài liệu;\na) bản giấy;\nb) bản số."), ("Dữ liệu", "thông tin.")))
    bang(m.lech_nguyen_van(dung[1], dung[0], kh(dung[0])) == [], f"dau so/diem dau dong bi chan oan: {kh(dung[0])}")
    tho = "Điều 3.\n(1) Hồ sơ (bản chính) là tài liệu.\n2) Dữ liệu là thông tin."
    bang(m.tach_khoan(tho) is not None, f"dau so '2)' dau dong (duong tho) bi chan oan: {m.tach_khoan(tho)}")


def ca_wp1514(m):
    """Packet #1514 (nợ #1512): X2 nháy kép thẳng >= 3 · X3b/X3c khoản phải kết thúc bằng dấu câu kết · X3 câu dẫn chỉ
    theo mẫu chuẩn · X4 so giữ ranh giới dòng. Mẫu SAI phải bị chặn; mẫu ĐÚNG phải đạt."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # X2: hai tầng trích dẫn bị làm phẳng thành `"` (4 dấu) ⇒ mơ hồ; một cặp `"…"` vẫn đạt.
    bang(m.tach_khoan('Điều 3.\n1. "Quy chế "A" là văn bản" là tài liệu.') is None, "X2: 4 dau nhay kep thang phai mo ho")
    bang(m.lech_nguyen_van(kn(('"Quy chế A"', "tài liệu.")), 'Điều 3.\n1. "Quy chế A" là tài liệu.') == [],
         "X2 doi chung: mot cap nhay kep thang bi chan oan")
    # X3b: nguồn mất số, khoản dài ngắt dòng trước một mệnh đề có "là" ⇒ mảnh đầu không kết câu ⇒ chặn.
    gay = f"Điều 3.\n{CD}\nHồ sơ là tập tài liệu, trong đó\nbản chính là bản gốc.\nDữ liệu là thông tin."
    bang(m.tach_khoan(gay) is None, f"X3b: dong gay giua cau phai mo ho: {m.tach_khoan(gay)}")
    # X3c: nguồn có số, khoản kết thúc ":" rồi dòng mang số (tiểu mục) ⇒ chặn; khoản không dấu câu kết rồi dòng số ⇒ chặn.
    for vb in (f"Điều 3.\n{CD}\n1. Quy trình là các bước sau:\n2. Bước đầu là chuẩn bị.",
               f"Điều 3.\n{CD}\n1. Quy trình là chuỗi bước gồm\n2. Bước đầu là chuẩn bị."):
        bang(m.tach_khoan(vb) is None, f"X3c: khoan chua ket cau truoc dong so phai mo ho: {vb!r}")
    # Đối chứng: "… sau:" + điểm a), b) kết thúc "." vẫn đạt; dấu đóng sau dấu chấm (`.”`) vẫn kết câu.
    diem = f"Điều 3.\n{CD}\n1. Chủ thể là một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân.\n2. Thông báo là văn bản ghi \u201cĐã nhận.\u201d"
    bang(m.lech_nguyen_van(kn(("Chủ thể", "một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân."),
                              ("Thông báo", "văn bản ghi \u201cĐã nhận.\u201d")), diem, kh(diem)) == [],
         f"doi chung diem + dau dong sau dau cham bi chan oan: {kh(diem)}")
    # X3: dòng đầu "X gồm:" KHÔNG phải câu dẫn ⇒ không bỏ ⇒ kết quả bỏ khoản đầu bị chặn.
    gom = "Điều 3.\nThiết bị gồm:\nDữ liệu là thông tin."
    bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), gom) != [], "X3: dong 'X gom:' bi bo nhu cau dan")
    for cd in (CD, "Trong Nghị định này, các từ ngữ dưới đây được giải thích như sau:"):
        bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"Điều 3.\n{cd}\nDữ liệu là thông tin.") == [],
             f"X3 doi chung: cau dan chuan khong duoc bo: {cd!r}")
    # X4: định nghĩa gộp các dòng điểm thành một dòng ⇒ lệch; giữ xuống dòng ⇒ đạt (đối chứng ở `diem` trên).
    bang(m.lech_nguyen_van(kn(("Chủ thể", "một trong các đối tượng sau: a) tổ chức; b) cá nhân."),
                              ("Thông báo", "văn bản ghi \u201cĐã nhận.\u201d")), diem, kh(diem)) == [1],
         "X4: gop dong diem thanh mot dong phai lech")


def ca_wp1514_luot2(m):
    """Lượt 2 của packet #1514: A1 dòng có từ nối mà trùng hậu tố câu dẫn KHÔNG bị bỏ · A2 (r2) `;` không kết khoản, tiêu
    đề có "là" bị từ chối, đánh số nội dòng bị từ chối · A3 dải đuôi khoảng trắng + dấu đóng · A4 Điều 3 THẬT 8/8."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # A1: dòng đầu có từ nối cấp khoản và kết bằng hậu tố câu dẫn ⇒ KHÔNG được bỏ như câu dẫn.
    a1 = "Điều 3.\nHồ sơ là các tài liệu được hiểu như sau:\nbản chính là bản gốc."
    bang(m.lech_nguyen_van(kn(("bản chính", "bản gốc.")), a1) != [], "A1: dong co tu noi bi bo nhu cau dan")
    # A2a: ngắt dòng sau `;` giữa một định nghĩa dài, hai mảnh đều có "là" ⇒ chặn.
    a2a = f"Điều 3.\n{CD}\nHồ sơ là tập tài liệu;\nbản chính là bản gốc của hồ sơ."
    bang(m.tach_khoan(a2a) is None, f"A2a: khoan ket bang ';' phai mo ho: {m.tach_khoan(a2a)}")
    # A2b: đánh số nội dòng trong thân khoản (tiểu mục) ⇒ chặn, kể cả khi số khoản liên tục và mọi khoản kết câu.
    a2b = f"Điều 3.\n{CD}\n1. Hồ sơ là tài liệu.\n2. Quy trình là các bước: 1. chuẩn bị, 2. thực hiện.\n3. Bước kết thúc là bàn giao."
    bang(m.tach_khoan(a2b) is None, f"A2b: danh so noi dong phai mo ho: {m.tach_khoan(a2b)}")
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu."), ("Mức phí", "1.5 triệu đồng.")),
                           f"Điều 3.\n{CD}\n1. Hồ sơ là tài liệu.\n2. Mức phí là 1.5 triệu đồng.") == [],
         "A2b doi chung: so thap phan bi chan oan")
    # A2c: tiêu đề `Điều 3: …` dính khoản đầu (có chữ "là" sau dấu ":") ⇒ từ chối.
    a2c = "Điều 3: Giải thích từ ngữ Hồ sơ là tài liệu.\nDữ liệu là thông tin."
    bang(m.tach_khoan(a2c) is None, f"A2c: tieu de co 'la' phai mo ho: {m.tach_khoan(a2c)}")
    # A3: dải đuôi xen khoảng trắng giữa các dấu đóng vẫn kết câu.
    a3 = f"Điều 3.\n{CD}\nThông báo là văn bản (ghi \u201cĐã nhận.\u201d )"
    bang(m.lech_nguyen_van(kn(("Thông báo", "văn bản (ghi \u201cĐã nhận.\u201d )")), a3) == [],
         f"A3: dau dong xen khoang trang bi chan oan: {m.tach_khoan(a3)}")
    # A4 (§4.6): Điều 3 THẬT + ba kết quả đã lưu ⇒ 8/8, không lệch.
    bang(len(m.tach_khoan(DIEU3_THAT) or []) == 8, f"A4: Dieu 3 that phai tach 8 khoan: {m.tach_khoan(DIEU3_THAT)}")
    for ten, kq in KN_DIEU3_THAT.items():
        bang(len(kq) == 8 and m.lech_nguyen_van(m.chuan_hoa_khai_niem([dict(x) for x in kq]), DIEU3_THAT) == [],
             f"A4: ket qua da luu {ten} phai dat 8/8")


def ca_wp1514_luot3(m):
    """r3 (lượt 3): C1 tiêu đề chỉ được bỏ khi cả dòng đúng hình dạng tiêu đề · C2 chốt đánh số nội dòng chỉ xét trong một dòng."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # C1: tiêu đề dính khoản đầu dùng từ nối KHÁC "là" ⇒ từ chối (không bỏ nguyên dòng).
    for td in ("Điều 3. Giải thích từ ngữ Thiết bị bao gồm máy và dụng cụ.", "Điều 3: Thiết bị bao gồm máy.",
               "Điều 3. Từ ngữ \u201clà\u201d được dùng như sau."):
        bang(m.tach_khoan(f"{td}\nDữ liệu là thông tin.") is None, f"C1: tieu de co phan du phai mo ho: {td!r}")
    # Đối chứng: các hình dạng tiêu đề hợp lệ vẫn được bỏ.
    for td in ("Điều 3. Giải thích từ ngữ", "Điều 3.", "Điều 3a. Giải thích từ ngữ", "Điều 15: giải thích từ ngữ."):
        bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"{td}\n{CD}\nDữ liệu là thông tin.") == [],
             f"C1 doi chung: tieu de hop le bi chan oan: {td!r}")
    # C2: số điều ở CUỐI một dòng điểm (theo sau là xuống dòng) không phải đánh số nội dòng.
    c2 = f"Điều 3.\n{CD}\n1. Chủ thể là một trong các đối tượng sau:\na) tổ chức theo Điều 5.\nb) cá nhân theo Điều 6."
    bang(m.lech_nguyen_van(kn(("Chủ thể", "một trong các đối tượng sau:\na) tổ chức theo Điều 5.\nb) cá nhân theo Điều 6.")), c2,
                           kh(c2)) == [], f"C2: so dieu cuoi dong diem bi chan oan: {kh(c2)}")
    c2_tho = f"Điều 3.\n{CD}\n1. Chủ thể là tổ chức theo Điều 5.\n2. Hồ sơ là tài liệu theo Điều 6."
    bang(m.lech_nguyen_van(kn(("Chủ thể", "tổ chức theo Điều 5."), ("Hồ sơ", "tài liệu theo Điều 6.")), c2_tho) == [],
         f"C2: so dieu cuoi khoan (duong tho) bi chan oan: {m.tach_khoan(c2_tho)}")


def ca_wp1514_luot4(m):
    """r4 (lượt 4): D1 đánh số nội dòng kề khoảng trắng không ngắt U+00A0 · D3 chỉ một câu dẫn, ở dòng đầu."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # D1: tiểu mục nội dòng dùng U+00A0 ⇒ vẫn mơ hồ.
    d1 = f"Điều 3.\n{CD}\n1. Hồ sơ là tài liệu.\n2. Quy trình là các bước: 1.\u00a0chuẩn bị,\u00a02.\u00a0thực hiện.\n3. Bước kết thúc là bàn giao."
    bang(m.tach_khoan(d1) is None, f"D1: danh so noi dong voi U+00A0 phai mo ho: {m.tach_khoan(d1)}")
    # D3: câu dẫn LẶP (dòng thứ hai cũng kết bằng hậu tố câu dẫn) ⇒ không được bỏ ⇒ kết quả bỏ dòng ấy bị chặn.
    d3 = f"Điều 3.\n{CD}\nCác thuật ngữ khác được hiểu như sau:\nDữ liệu là thông tin."
    bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), d3) != [], "D3: cau dan thu hai bi bo")
    # r6: câu dẫn CHUẨN lặp ở dòng thứ hai vẫn không được bỏ (chỉ dòng đầu).
    bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"Điều 3.\n{CD}\n{CD}\nDữ liệu là thông tin.") != [],
         "D3: cau dan chuan lap o dong hai bi bo")
    bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"Điều 3.\n{CD}\nDữ liệu là thông tin.") == [],
         "D3 doi chung: mot cau dan o dong dau bi chan oan")


def ca_wp1514_luot5(m):
    """r5 (lượt 5): E1 dấu số dính thân trong thân khoản · E2 câu dẫn phải có đúng một `:` và không có chữ "là"."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # E1: tiểu mục nội dòng dính thân (`1.chuẩn bị`) ⇒ mơ hồ; đối chứng số thập phân và số dính thân ở ĐẦU dòng vẫn qua.
    e1 = "Điều 3.\n1. Hồ sơ là tài liệu.\n2. Quy trình là các bước gồm 1.chuẩn bị và 2.thực hiện.\n3. Bàn giao là kết thúc."
    bang(m.tach_khoan(e1) is None, f"E1: so dinh than noi dong phai mo ho: {m.tach_khoan(e1)}")
    bang(m.tach_khoan("Điều 3.\n1.Hồ sơ là tài liệu nặng 1.5 kg.\n2.Quy trình là các bước.") is not None,
         "E1 doi chung: so thap phan / so dinh than dau dong bi chan oan")
    # E2a: dòng đầu có dấu `:` ở giữa (không chữ "là") ⇒ không phải câu dẫn ⇒ không được bỏ.
    e2a = "Điều 3.\nDữ liệu: thông tin số được hiểu như sau:\nHồ sơ là tài liệu."
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu.")), e2a) != [], "E2a: dong dau co hai dau hai cham bi bo nhu cau dan")
    # E2b: dòng đầu có "là" trong ngoặc (`_tu_noi` bỏ qua) ⇒ không được bỏ.
    e2b = "Điều 3.\nDữ liệu (là thông tin số) được hiểu như sau:\nHồ sơ là tài liệu."
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu.")), e2b) != [], "E2b: dong dau co chu la trong ngoac bi bo nhu cau dan")
    bang(m.lech_nguyen_van(kn(("Hồ sơ", "tài liệu.")), f"Điều 3.\n{CD}\nHồ sơ là tài liệu.") == [],
         "E2 doi chung: cau dan chuan bi chan oan")


def ca_wp1514_luot6(m):
    """r6 (lượt 6): F1 chốt nội dòng phủ trọn cú pháp số đầu dòng · F2 câu dẫn là danh sách cho phép NGUYÊN dòng."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    # F1: hai dạng `_RE_SO_KHOAN` nhận ở đầu dòng mà bản r5 không bắt trong thân: khoảng trắng trước dấu, dấu dính trích dẫn.
    for than in ("các bước gồm 1 . chuẩn bị và hoàn tất.", 'các bước gồm 1."chuẩn bị" và hoàn tất.'):
        vb = f"Điều 3.\n1. Hồ sơ là tài liệu.\n2. Quy trình là {than}\n3. Bàn giao là kết thúc."
        bang(m.tach_khoan(vb) is None, f"F1: so noi dong dang {than!r} phai mo ho: {m.tach_khoan(vb)}")
    # F2: dòng đầu dùng từ nối khác / chữ hoa, khớp hậu tố câu dẫn ⇒ không phải câu dẫn chuẩn ⇒ không được bỏ.
    for dau in ("Hồ sơ gồm các tài liệu được hiểu như sau:", "Dữ liệu Là thông tin được hiểu như sau:",
                "Trong Luật này, Hồ sơ gồm các tài liệu; các từ ngữ dưới đây được hiểu như sau:"):
        bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"Điều 3.\n{dau}\nDữ liệu là thông tin.") != [],
             f"F2: dong dau {dau!r} bi bo nhu cau dan")
    for cd in (CD, "Trong Nghị định này, những từ ngữ sau đây được giải thích như sau:", "Tại Thông tư này, các thuật ngữ dưới đây được hiểu như sau:"):
        bang(m.lech_nguyen_van(kn(("Dữ liệu", "thông tin.")), f"Điều 3.\n{cd}\nDữ liệu là thông tin.") == [],
             f"F2 doi chung: cau dan chuan {cd!r} bi chan oan")


def ca_wp1514_luot7(m):
    """r7/r8 (lượt 7 G1, lượt 8 H1): nguồn mất số không có câu dẫn chuẩn ⇒ dòng đầu không được nhận điểm nối vào."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"

    def kn(*cap):
        return [{"stt": i + 1, "thuat_ngu": a, "dinh_nghia": b} for i, (a, b) in enumerate(cap)]
    g1 = "Điều 3.\nCác từ ngữ là các khái niệm sau:\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin."
    bang(m.tach_khoan(g1) is None, f"G1: dong dau ket ':' ngoai danh sach phai mo ho: {m.tach_khoan(g1)}")
    bang(m.lech_nguyen_van(kn(("Các từ ngữ", "các khái niệm sau:\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin.")), g1) != [],
         "G1: khoi gop cau dan la + diem duoc nhan")
    # r8 (lượt 8 H1): chốt theo VAI TRÒ — dòng đầu kết bằng `：` (U+FF1A) hay không có dấu nào cũng bị chặn khi có điểm nối vào.
    for ket in ("\uff1a", " như sau", ";"):
        h1 = f"Điều 3.\nCác từ ngữ là các khái niệm sau{ket}\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin."
        bang(m.tach_khoan(h1) is None, f"H1: dong dau {ket!r} co diem noi vao phai mo ho: {m.tach_khoan(h1)}")
    # Đối chứng: khoản thật có điểm ở nguồn CÓ số ⇒ vẫn đạt (r9: nguồn mất số có điểm bị chặn cả khi có câu dẫn chuẩn).
    vb = f"Điều 3.\n{CD}\n1. Chủ thể là một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân."
    bang(m.lech_nguyen_van(kn(("Chủ thể", "một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân.")), vb, kh(vb)) == [],
         "G1 doi chung: khoan that co diem (cau truc) bi chan oan")


def ca_wp1514_luot9(m):
    """r9 (lượt 9 J1): nguồn mất số có dòng điểm ⇒ chặn — lời dẫn nhóm ở GIỮA nguồn, sau câu dẫn chuẩn và sau một khoản thật."""
    CD = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"
    for vb in (f"Điều 3.\n{CD}\nNhóm dữ liệu là các khái niệm sau:\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin.",
               f"Điều 3.\n{CD}\nTổ chức là đơn vị.\nNhóm dữ liệu là các khái niệm sau:\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin.",
               "Điều 3.\nTổ chức là đơn vị.\nNhóm dữ liệu là các khái niệm sau:\na) Hồ sơ là tài liệu;\nb) Dữ liệu là thông tin."):
        bang(m.tach_khoan(vb) is None, f"J1: nguon mat so co diem phai bi chan: {m.tach_khoan(vb)}")
    # Mọi dòng kết bằng "." (chốt dấu kết câu không che): điểm không được thành khoản riêng hay nối vào khoản trước.
    for vb in (f"Điều 3.\n{CD}\nNhóm dữ liệu là các khái niệm sau.\na) Hồ sơ là tài liệu.\nb) Dữ liệu là thông tin.",
               f"Điều 3.\n{CD}\n1. Nhóm dữ liệu là các khái niệm sau.\na) Hồ sơ là tài liệu.\nb) Dữ liệu là thông tin."):
        bang(m.tach_khoan(vb) is None, f"#1525: duong tho co dong diem phai bi chan: {m.tach_khoan(vb)}")
    # Đối chứng: nguồn mất số mỗi khoản một dòng vẫn đạt.
    bang(m.tach_khoan(f"Điều 3.\n{CD}\nTổ chức là đơn vị.\nHồ sơ là tài liệu.") == [(None, "Tổ chức là đơn vị."), (None, "Hồ sơ là tài liệu.")],
         "J1 doi chung: nguon mat so mot dong mot khoan bi chan oan")


# ------------------------------------------------------------------ #1525: đường CẤU TRÚC .docx

_WNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _lvl(il, fmt, txt, start=1, them=""):
    return (f'<w:lvl w:ilvl="{il}"><w:start w:val="{start}"/><w:numFmt w:val="{fmt}"/>'
            f'<w:lvlText w:val="{txt}"/>{them}</w:lvl>')


def numbering(*abstract, nums=None):
    """`abstract`: danh sách chuỗi các `w:lvl` (abstractNumId = vị trí); `nums`: [(numId, abstractId, phần thêm)]."""
    an = "".join(f'<w:abstractNum w:abstractNumId="{i}">{lv}</w:abstractNum>' for i, lv in enumerate(abstract))
    nm = "".join(f'<w:num w:numId="{n}"><w:abstractNumId w:val="{a}"/>{x}</w:num>' for n, a, x in (nums or [(1, 0, ""), (2, 0, "")]))
    return f'<w:numbering {_WNS}>{an}{nm}</w:numbering>'


_NUMBERING_CHUAN = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)"))


def p_docx(chu, num=None, ilvl=0, xoa=None, kieu=None, ngat=False):
    """Một `w:p`: `num` = numId (đánh số tự động), `xoa` = mẩu chữ GẠCH NGANG (chữ đã bỏ của dự thảo), `kieu` = pStyle."""
    pr = ""
    if num or kieu:
        pr = ("<w:pPr>" + (f'<w:pStyle w:val="{kieu}"/>' if kieu else "")
              + (f'<w:numPr><w:ilvl w:val="{ilvl}"/><w:numId w:val="{num}"/></w:numPr>' if num else "") + "</w:pPr>")
    dl = (f'<w:r><w:rPr><w:strike/></w:rPr><w:t xml:space="preserve">{xoa}</w:t></w:r>' if xoa else "")
    br = "<w:r><w:br/><w:t>Thân sau ngắt.</w:t></w:r>" if ngat else ""
    return f'<w:p>{pr}<w:r><w:t xml:space="preserve">{chu}</w:t></w:r>{dl}{br}</w:p>'


def p_tho(ruot, num=1, ilvl=0):
    """Đoạn đánh số với ruột run tự viết."""
    return f'<w:p><w:pPr><w:numPr><w:ilvl w:val="{ilvl}"/><w:numId w:val="{num}"/></w:numPr></w:pPr>{ruot}</w:p>'


def lam_docx(*doan, numbering=_NUMBERING_CHUAN, styles=None, them=None):
    import io as _io
    import zipfile as _zip
    buf = _io.BytesIO()
    with _zip.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{"".join(doan)}</w:body></w:document>')
        if numbering is not None:
            z.writestr("word/numbering.xml", numbering)
        if styles is not None:
            z.writestr("word/styles.xml", styles)
        for ten, nd in (them or {}).items():
            z.writestr(ten, nd)
    return buf.getvalue()


CD_CHUAN = "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:"
DOCX_DIEU3 = lam_docx(
    "<w:p/>", p_docx("Điều 3. Giải thích từ ngữ"), p_docx(CD_CHUAN),
    p_docx("Chủ thể là một trong các đối tượng sau:", 1), p_docx("tổ chức;", 1, 1), p_docx("cá nhân.", 1, 1),
    p_docx("Hồ sơ là tài liệu gồm:", 1), p_docx("bản chính.", 1, 1))


def _doc_hop_le(m, docx, dieu=3):
    try:
        vb, khoan = m.doc_dieu_cau_truc(docx, dieu)
    except ValueError as e:
        raise TinHieuChotCa(f"docx hop le bi chan oan: {type(e).__name__}: {e}") from None
    return vb, [(a, b) for a, b, *_ in khoan], khoan


def ca_cau_truc_docx_dat(m):
    """#1525: tệp chỉ chứa Điều cần đọc; khoản + điểm đánh số TỰ ĐỘNG ⇒ ranh giới từ cấu trúc."""
    H, A = p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1)
    vb, cap, khoan = _doc_hop_le(m, DOCX_DIEU3)
    bang(cap == [(1, "Chủ thể là một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân."), (2, "Hồ sơ là tài liệu gồm:\na) bản chính.")],
         f"khoan cau truc sai: {cap}")
    bang(vb.splitlines()[:3] == ["Điều 3. Giải thích từ ngữ", CD_CHUAN, "1. Chủ thể là một trong các đối tượng sau:"],
         f"van ban dua model sai: {vb!r}")
    dung = [{"stt": 1, "thuat_ngu": "Chủ thể", "dinh_nghia": "một trong các đối tượng sau:\na) tổ chức;\nb) cá nhân."},
            {"stt": 2, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu gồm:\na) bản chính."}]
    bang(m.lech_nguyen_van(dung, vb, khoan) == [], "ket qua dung (cau truc) bi chan oan")
    tach = [{"stt": 1, "thuat_ngu": "Chủ thể", "dinh_nghia": "một trong các đối tượng sau:"},
            {"stt": 2, "thuat_ngu": "tổ chức;", "dinh_nghia": ""}, {"stt": 3, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."}]
    bang(m.lech_nguyen_van(tach, vb, khoan) != [], "tach diem thanh khai niem rieng phai lech")
    # Chữ GẠCH NGANG không vào nguyên văn.
    vb2, cap2, _ = _doc_hop_le(m, lam_docx(H, p_docx("Hồ sơ là tài liệu.", 1, xoa=" CŨ")))
    bang(cap2 == [(1, "Hồ sơ là tài liệu.")] and "CŨ" not in vb2, f"chu da bo lot vao: {cap2}")
    # Khoản trong content control cấp khối (`w:sdt`) được giữ.
    sdt = f'<w:sdt><w:sdtContent>{p_docx("Dữ liệu là thông tin.", 1)}</w:sdtContent></w:sdt>'
    _, cap5, _ = _doc_hop_le(m, lam_docx(H, A, sdt, p_docx("Tổ chức là đơn vị.", 1)))
    bang(cap5 == [(1, "Hồ sơ là tài liệu."), (2, "Dữ liệu là thông tin."), (3, "Tổ chức là đơn vị.")], f"khoan trong sdt mat: {cap5}")
    # startOverride khác start gốc (5 → 1).
    so5 = numbering(_lvl(0, "decimal", "%1.", start=5),
                    nums=[(1, 0, ""), (2, 0, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>')])
    _, cap6, _ = _doc_hop_le(m, lam_docx(H, p_docx("Hồ sơ là tài liệu.", 2), numbering=so5))
    bang(cap6 == [(1, "Hồ sơ là tài liệu.")], f"startOverride sai: {cap6}")
    # Danh sách KHÔNG hỗ trợ mà Điều không dùng không chặn.
    ngoai = numbering(_lvl(0, "decimal", "%1."), _lvl(0, "upperRoman", "%1."),
                      nums=[(1, 0, ""), (3, 1, '<w:lvlOverride w:ilvl="0"><w:lvl w:ilvl="0"/></w:lvlOverride>')])
    _doc_hop_le(m, lam_docx(H, A, numbering=ngoai))
    # Từ nối dò CHỈ ở đầu khoản — "là" của một điểm nhãn ngoài `_RE_DIEM` (`A` — nhãn chỉ ngăn bằng khoảng trắng) không được thành từ nối cấp khoản.
    hoa = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "upperLetter", "%2"))
    vb7, _, k7 = _doc_hop_le(m, lam_docx(H, p_docx("Thiết bị như sau", 1), p_docx("máy là công cụ.", 1, 1), numbering=hoa))
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Thiết bị như sau\nA máy", "dinh_nghia": "công cụ."}], vb7, k7) == [1],
         "tu noi cua diem bi lay lam tu noi cap khoan")
    # Dấu nối không ngắt và tab căn lề (r7 F6) là chữ hiển thị.
    _, cap8, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài</w:t><w:noBreakHyphen/><w:t>liệu</w:t><w:ptab/>'
                                               '<w:t>số.</w:t></w:r>')))
    bang(cap8 == [(1, "Hồ sơ là tài-liệu số.")], f"noBreakHyphen/ptab sai: {cap8}")
    # Thân mở bằng số thập phân không phải số gõ tay.
    _, cap9, _ = _doc_hop_le(m, lam_docx(H, p_docx("1.5 lần là hệ số.", 1)))
    bang(cap9 == [(1, "1.5 lần là hệ số.")], f"so thap phan dau than bi chan: {cap9}")
    # Wrapper `w:customXml` có `w:customXmlPr` vẫn đọc được.
    _, cap10, _ = _doc_hop_le(m, lam_docx(H, f'<w:customXml w:element="k"><w:customXmlPr/>{A}</w:customXml>'))
    bang(cap10 == [(1, "Hồ sơ là tài liệu.")], f"customXml co customXmlPr bi chan: {cap10}")
    # Nhãn chữ kiểu Word sau z là aa, bb.
    bang((m._chu_cai(26, False), m._chu_cai(27, False), m._chu_cai(28, True)) == ("z", "aa", "BB"), "nhan chu sau z sai")
    # Content control NỘI DÒNG đọc được.
    _, cap13, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là </w:t></w:r><w:sdt><w:sdtPr/><w:sdtContent>'
                                                '<w:r><w:t>tài liệu.</w:t></w:r></w:sdtContent></w:sdt>')))
    bang(cap13 == [(1, "Hồ sơ là tài liệu.")], f"sdt noi dong bi chan: {cap13}")
    # Tắt gạch TRỰC TIẾP trên run là tuyệt đối.
    kg = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G"><w:rPr><w:strike/></w:rPr></w:style></w:styles>'
    _, cap14, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:rPr><w:rStyle w:val="G"/><w:strike w:val="0"/></w:rPr>'
                                                '<w:t>Hồ sơ là tài liệu.</w:t></w:r>'), styles=kg))
    bang(cap14 == [(1, "Hồ sơ là tài liệu.")], f"tat gach truc tiep bi chan oan: {cap14}")
    # E5: đọc XML GỐC — bộ lọc regex `strip_markup` gộp hai đoạn khi run rỗng tự đóng đứng trước run gạch ngang.
    gop = (p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r/>')
           + p_tho('<w:r><w:rPr><w:strike/></w:rPr><w:t>CŨ </w:t></w:r><w:r><w:t>Dữ liệu là thông tin.</w:t></w:r>'))
    _, cap15, _ = _doc_hop_le(m, lam_docx(H, gop))
    bang(cap15 == [(1, "Hồ sơ là tài liệu."), (2, "Dữ liệu là thông tin.")], f"ranh gioi doan bi gop: {cap15}")
    # E5/F6: chữ `w:moveFrom` (đã chuyển đi) bị bỏ; mốc phạm vi move CÂN được chấp nhận.
    mv = p_tho('<w:moveFromRangeStart w:id="7" w:author="x"/><w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r>'
               '<w:moveFrom w:id="3" w:author="x"><w:r><w:t> CŨ</w:t></w:r></w:moveFrom><w:moveFromRangeEnd w:id="7"/>')
    _, cap16, _ = _doc_hop_le(m, lam_docx(H, mv))
    bang(cap16 == [(1, "Hồ sơ là tài liệu.")], f"chu moveFrom / moc move sai: {cap16}")
    # F3: ID đánh số viết khác nhau của CÙNG một số (`01` ↔ `1`).
    _, cap17, _ = _doc_hop_le(m, lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('w:numId="1"', 'w:numId="01"')))
    bang(cap17 == [(1, "Hồ sơ là tài liệu.")], f"numId dang chu so khac bi chan: {cap17}")
    # r8 G2: styles ở part TÊN KHÁC, khai qua `document.xml.rels` — gạch ngang theo style vẫn được lọc.
    rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="kieu.xml"/>'
            '<Relationship Id="r2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" '
            'Target="numbering.xml"/></Relationships>')
    kgk = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G"><w:rPr><w:strike/></w:rPr></w:style></w:styles>'
    _, cap18, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><w:rStyle w:val="G"/></w:rPr>'
                                                '<w:t> CŨ</w:t></w:r>'),
                                          them={"word/_rels/document.xml.rels": rels, "word/kieu.xml": kgk}))
    bang(cap18 == [(1, "Hồ sơ là tài liệu.")], f"styles part ten khac bi bo qua: {cap18}")
    # r8 G4: ngắt TRANG không phải ngắt dòng mềm.
    _, cap19, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t><w:br w:type="page"/></w:r>')))
    bang(cap19 == [(1, "Hồ sơ là tài liệu.")], f"ngat trang bi chan: {cap19}")
    # r8 G6: tiêu đề viết HOA.
    _, cap20, _ = _doc_hop_le(m, lam_docx(p_docx("ĐIỀU 3."), A))
    bang(cap20 == [(1, "Hồ sơ là tài liệu.")], f"tieu de viet hoa bi chan: {cap20}")
    # r8 G5: abstractNumId viết khác (`00` ↔ `0`).
    _, cap21, _ = _doc_hop_le(m, lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('w:abstractNumId="0">', 'w:abstractNumId="00">')))
    bang(cap21 == [(1, "Hồ sơ là tài liệu.")], f"abstractNumId dang chu so khac bi chan: {cap21}")
    # r9 H2: part CHÍNH đổi tên qua `_rels/.rels`; bản `word/document.xml` cũ còn trong gói KHÔNG được dùng.
    goc_rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/chinh.xml"/>'
                '</Relationships>')
    chinh = f'<w:document {_WNS}><w:body>{H}{p_docx("Dữ liệu là thông tin.", 1)}</w:body></w:document>'
    _, cap22, _ = _doc_hop_le(m, lam_docx(H, A, them={"_rels/.rels": goc_rels, "word/chinh.xml": chinh}))
    bang(cap22 == [(1, "Dữ liệu là thông tin.")], f"doc nham part chinh cu: {cap22}")
    # r12 L3 đối chứng: thuật ngữ mở bằng "Mục vi …", "Phần thứ cấp" không phải tiêu đề.
    _, cap25, _ = _doc_hop_le(m, lam_docx(H, p_docx("Mục vi phạm là mục ghi lỗi.", 1), p_docx("Phần thứ cấp là phần phụ.", 1)))
    bang(cap25 == [(1, "Mục vi phạm là mục ghi lỗi."), (2, "Phần thứ cấp là phần phụ.")], f"thuat ngu bi nhan nham tieu de: {cap25}")
    # r14 N1 đối chứng: dẫn chiếu Điều KHÔNG ở đầu đoạn và thuật ngữ mở bằng "Điều kiện" (không có số) vẫn đạt.
    _, cap26, _ = _doc_hop_le(m, lam_docx(H, p_docx("Hồ sơ là tài liệu theo:", 1), p_docx("quy định tại Điều 5 của Luật này.", 1, 1),
                                          p_docx("Điều kiện là yêu cầu phải đáp ứng.", 1)))
    bang(cap26 == [(1, "Hồ sơ là tài liệu theo:\na) quy định tại Điều 5 của Luật này."), (2, "Điều kiện là yêu cầu phải đáp ứng.")],
         f"dan chieu Dieu giua doan / thuat ngu 'Dieu kien' bi chan oan: {cap26}")
    # r12 L1: quan hệ MỞ RỘNG trùng hậu tố `/styles` không được nhận làm styles.
    rels_mr = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               '<Relationship Id="r1" Type="http://example.com/ext/styles" Target="ngoai.xml"/>'
               '<Relationship Id="r2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" '
               'Target="numbering.xml"/></Relationships>')
    kng = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G"><w:rPr><w:strike/></w:rPr></w:style></w:styles>'
    _, cap27, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><w:rStyle w:val="G"/></w:rPr>'
                                                '<w:t xml:space="preserve"> Thêm.</w:t></w:r>'),
                                          them={"word/_rels/document.xml.rels": rels_mr, "word/ngoai.xml": kng}))
    bang(cap27 == [(1, "Hồ sơ là tài liệu. Thêm.")], f"quan he mo rong bi nhan lam styles: {cap27}")
    # r12 L5: part chính mã hoá UTF-16 có khai báo — parser tự đọc.
    import io as _io5
    import zipfile as _zip5
    _b5 = _io5.BytesIO()
    with _zip5.ZipFile(_b5, "w") as _z5:
        _z5.writestr("word/document.xml", ('<?xml version="1.0" encoding="UTF-16"?>'
                                            f'<w:document {_WNS}><w:body>{H}{A}</w:body></w:document>').encode("utf-16"))
        _z5.writestr("word/numbering.xml", _NUMBERING_CHUAN)
    _, cap28, _ = _doc_hop_le(m, _b5.getvalue())
    bang(cap28 == [(1, "Hồ sơ là tài liệu.")], f"part chinh UTF-16 sai: {cap28}")
    # r11 K2 đối chứng: khoản mở bằng "Mục tiêu" (không phải tiêu đề) đạt.
    _, cap24, _ = _doc_hop_le(m, lam_docx(H, p_docx("Mục tiêu là đích cần đạt.", 1)))
    bang(cap24 == [(1, "Mục tiêu là đích cần đạt.")], f"khoan 'Muc tieu' bi chan oan: {cap24}")
    # r17 đối chứng: dấu in ấn trong danh sách cho phép, NBSP và mốc quyền sửa (`permStart`/`permEnd`, S3) giữa hai run vẫn đạt.
    _, cap31, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là tài\u00a0liệu “gốc” – bản </w:t></w:r>'
                                                '<w:permStart w:id="5" w:edGrp="everyone"/><w:r><w:t>chính (45°) § 1.</w:t></w:r>'
                                                '<w:permEnd w:id="5"/>')))
    bang(cap31 == [(1, "Hồ sơ là tài liệu “gốc” – bản chính (45°) § 1.")], f"dau in an / permStart bi chan oan: {cap31}")
    # r21 W2 (chính sách r222): run gạch / `w:del` chỉ có khoảng trắng giữ khoảng trắng — hai từ không dính lại.
    _, cap34, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:r><w:rPr><w:strike/></w:rPr><w:t xml:space="preserve"> </w:t>'
                                                '</w:r><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap34 == [(1, "Hồ sơ là tài liệu.")], f"dau cach bi gach lam dinh chu: {cap34}")
    _, cap35, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:del w:id="9" w:author="x"><w:r>'
                                                '<w:delText xml:space="preserve"> </w:delText></w:r></w:del><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap35 == [(1, "Hồ sơ là tài liệu.")], f"dau cach trong w:del lam dinh chu: {cap35}")
    # r22 X1: `w:del` chỉ chứa tab / `delText` lạc chỉ có khoảng trắng — giữ phân cách.
    _, cap36, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:del w:id="9" w:author="x"><w:r><w:tab/></w:r></w:del>'
                                                '<w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap36 == [(1, "Hồ sơ là tài liệu.")], f"tab trong w:del lam dinh chu: {cap36}")
    _, cap37, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t><w:delText xml:space="preserve"> </w:delText>'
                                                '<w:t>tài liệu.</w:t></w:r>')))
    bang(cap37 == [(1, "Hồ sơ là tài liệu.")], f"delText lac chi co khoang trang lam dinh chu: {cap37}")
    # r23 Y1: run gạch mà ruột có CHỮ (kể cả `delText`) cùng tab ⇒ bỏ TRỌN (không giữ phân cách của mẩu đã bỏ).
    _, cap38, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:r><w:rPr><w:strike/></w:rPr><w:delText>cũ</w:delText><w:tab/>'
                                                '</w:r><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap38 == [(1, "Hồ sơ làtài liệu.")], f"run gach co chu van giu phan cach: {cap38}")
    # r26 B2: `xml:space="default"` ĐẶT LẠI giá trị kế thừa; ruột bị bỏ và `delText` lạc cũng theo `xml:space` hiệu lực.
    _, cap42, _ = _doc_hop_le(m, lam_docx(H, '<w:p xml:space="preserve"><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
                                              '<w:r><w:t xml:space="default">Hồ sơ là tài </w:t></w:r><w:r><w:t>liệu.</w:t></w:r></w:p>'))
    bang(cap42 == [(1, "Hồ sơ là tàiliệu.")], f"xml:space default khong dat lai ke thua: {cap42}")
    _, cap43, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:r><w:rPr><w:strike/></w:rPr><w:t>  </w:t></w:r>'
                                                '<w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap43 == [(1, "Hồ sơ làtài liệu.")], f"ruot bi bo khong preserve van giu trang: {cap43}")
    _, cap44, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t><w:delText> </w:delText><w:t>tài liệu.</w:t></w:r>')))
    bang(cap44 == [(1, "Hồ sơ làtài liệu.")], f"delText lac khong preserve van giu trang: {cap44}")
    # r27 C2: ký hiệu (`w:sym`) chỉ nằm trong run GẠCH bị bỏ trọn không làm cả Điều bị từ chối.
    _, cap47, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là </w:t></w:r><w:r><w:rPr><w:strike/></w:rPr>'
                                                '<w:t>cũ</w:t><w:sym w:font="S" w:char="F0B7"/></w:r><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap47 == [(1, "Hồ sơ là tài liệu.")], f"ky hieu trong run gach bi bo lam chan: {cap47}")
    # r26 B3: ngắt mềm / ngắt trang trong run GẠCH bị bỏ trọn không làm cả Điều bị từ chối.
    _, cap45, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là </w:t></w:r><w:r><w:rPr><w:strike/></w:rPr>'
                                                '<w:t>cũ</w:t><w:br/></w:r><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap45 == [(1, "Hồ sơ là tài liệu.")], f"ngat mem trong run gach bi bo lam chan: {cap45}")
    _, cap46, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là </w:t></w:r><w:r><w:rPr><w:strike/></w:rPr>'
                                                '<w:t>cũ</w:t><w:br w:type="page"/></w:r><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap46 == [(1, "Hồ sơ là tài liệu.")], f"ngat trang trong run gach bi bo lam chan: {cap46}")
    # r25 A1: khoảng trắng BIÊN của `w:t` chỉ có hiệu lực khi `xml:space="preserve"` (kế thừa từ tổ tiên).
    _, cap40, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài </w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>liệu.</w:t></w:r>')))
    bang(cap40 == [(1, "Hồ sơ là tàiliệu.")], f"khoang trang bien khong preserve phai bi bo: {cap40}")
    _, cap41, _ = _doc_hop_le(m, lam_docx(H, '<w:p xml:space="preserve"><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
                                              '<w:r><w:t>Hồ sơ là tài </w:t></w:r><w:r><w:t>liệu.</w:t></w:r></w:p>'))
    bang(cap41 == [(1, "Hồ sơ là tài liệu.")], f"xml:space preserve ke thua tu doan bi bo qua: {cap41}")
    # r24 Z1: `w:del` chứa ký hiệu (`w:sym`) cùng tab ⇒ bỏ TRỌN (ký hiệu là nội dung, không phải khoảng trắng).
    _, cap39, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t></w:r><w:del w:id="9" w:author="x"><w:r><w:sym w:font="S" w:char="F0B7"/>'
                                                '<w:tab/></w:r></w:del><w:r><w:t>tài liệu.</w:t></w:r>')))
    bang(cap39 == [(1, "Hồ sơ làtài liệu.")], f"ky hieu trong w:del bi doc la khoang trang: {cap39}")
    # r22 X2 đối chứng (A5): trường đơn trị khai nhiều lần ở danh sách KHÔNG dùng không chặn.
    _doc_hop_le(m, lam_docx(H, A, numbering=numbering(_lvl(0, "decimal", "%1."), _lvl(0, "decimal", "%1.", them='<w:start w:val="2"/>'),
                                                      nums=[(1, 0, ""), (6, 1, "")])))
    # r21 W5 đối chứng (A5): cấp trùng ở danh sách KHÔNG dùng không chặn.
    ngoai4 = numbering(_lvl(0, "decimal", "%1."), _lvl(0, "decimal", "%1.") + _lvl(0, "decimal", "%1.", start=3), nums=[(1, 0, ""), (5, 1, "")])
    _doc_hop_le(m, lam_docx(H, A, numbering=ngoai4))
    # r20 V2 đối chứng: mặc định đoạn KHÔNG có numPr (chỉ giãn dòng) vẫn đạt.
    kgd = (f'<w:styles {_WNS}><w:docDefaults><w:pPrDefault><w:pPr><w:spacing w:after="120"/></w:pPr></w:pPrDefault>'
           '</w:docDefaults></w:styles>')
    _, cap33, _ = _doc_hop_le(m, lam_docx(H, A, styles=kgd))
    bang(cap33 == [(1, "Hồ sơ là tài liệu.")], f"mac dinh doan khong danh so bi chan oan: {cap33}")
    # r33 I1 đối chứng: `rStyle` trỏ khoá nội bộ = style VẮNG (Word bỏ qua) — đọc bình thường, không traceback.
    knb2 = f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="TD"/></w:styles>'
    _, cap49, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3.", kieu="TD"),
                                          p_tho('<w:r><w:rPr><w:rStyle w:val="#loai"/></w:rPr><w:t>Hồ sơ là tài liệu.</w:t></w:r>'), styles=knb2))
    bang(cap49 == [(1, "Hồ sơ là tài liệu.")], f"rStyle tro khoa noi bo: {cap49}")
    # `basedOn` trỏ khoá nội bộ = cha VẮNG (Word bỏ qua) — chuỗi dừng, không traceback.
    knb3 = (f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="TD"/><w:style w:type="paragraph" w:styleId="BB">'
            '<w:basedOn w:val="#numPr_mac_dinh"/></w:style></w:styles>')
    _, cap50, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3.", kieu="TD"), p_docx("Hồ sơ là tài liệu.", 1, kieu="BB"), styles=knb3))
    bang(cap50 == [(1, "Hồ sơ là tài liệu.")], f"basedOn tro khoa noi bo: {cap50}")
    # r32 H1: style đoạn mặc định KHÔNG khai `w:type` (ngầm paragraph) mang gạch — đoạn không `pStyle` bị lọc theo nó.
    kmd0 = (f'<w:styles {_WNS}><w:style w:default="1" w:styleId="MD"><w:rPr><w:strike/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="TD"/></w:styles>')
    _, cap48, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3.", kieu="TD"),
                                          p_tho('<w:r><w:rPr><w:strike w:val="0"/></w:rPr><w:t>Hồ sơ là tài liệu.</w:t></w:r>'
                                                '<w:r><w:t xml:space="preserve"> CŨ</w:t></w:r>'), styles=kmd0))
    bang(cap48 == [(1, "Hồ sơ là tài liệu.")], f"style mac dinh khong khai type khong duoc ap: {cap48}")
    # r19 U1 đối chứng: số thập phân sát dấu chấm trong thân vẫn đạt.
    _, cap32, _ = _doc_hop_le(m, lam_docx(H, p_docx("Hệ số là 1.5 lần mức chuẩn theo Điều 5 của Luật này.", 1)))
    bang(cap32 == [(1, "Hệ số là 1.5 lần mức chuẩn theo Điều 5 của Luật này.")], f"so thap phan bi chan oan: {cap32}")
    # r14 N2 đối chứng (A5): ID số QUÁ DÀI ở định nghĩa KHÔNG dùng không làm hỏng lần đọc (`int()` có trần độ dài chuỗi).
    dai = "9" * 5000
    ngoai3 = _NUMBERING_CHUAN.replace("</w:numbering>", f'<w:abstractNum w:abstractNumId="{dai}">{_lvl(0, "decimal", "%1.")}'
                                                     f'</w:abstractNum><w:num w:numId="{dai}"><w:abstractNumId w:val="{dai}"/></w:num>'
                                                     "</w:numbering>")
    _, cap29, _ = _doc_hop_le(m, lam_docx(H, A, numbering=ngoai3))
    bang(cap29 == [(1, "Hồ sơ là tài liệu.")], f"ID qua dai o dinh nghia khong dung lam hong lan doc: {cap29}")
    # r13 M2 đối chứng (A5): định nghĩa/style có `ilvl` LỖI mà Điều KHÔNG dùng để đánh số thì không chặn.
    ngoai2 = numbering(_lvl(0, "decimal", "%1."), _lvl(0, "decimal", "%1.").replace('<w:lvl w:ilvl="0">', '<w:lvl>'),
                       nums=[(1, 0, ""), (3, 1, ""), (4, 0, '<w:lvlOverride><w:startOverride w:val="1"/></w:lvlOverride>')])
    _doc_hop_le(m, lam_docx(H, A, numbering=ngoai2))
    kil0 = f'<w:styles {_WNS}><w:style w:styleId="K0"><w:pPr><w:numPr><w:ilvl/></w:numPr></w:pPr></w:style></w:styles>'
    _, cap30, _ = _doc_hop_le(m, lam_docx(H, p_docx(CD_CHUAN, kieu="K0"), A, styles=kil0))
    bang(cap30 == [(1, "Hồ sơ là tài liệu.")], f"style ilvl loi khong dung de danh so bi chan oan: {cap30}")
    # r10 J5: chữ GẠCH NGANG sau ngắt trang bị lọc, không làm đoạn thành "ngắt mềm".
    _, cap23, _ = _doc_hop_le(m, lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t><w:br w:type="page"/></w:r>'
                                                '<w:r><w:rPr><w:strike/></w:rPr><w:t>2. CŨ</w:t></w:r>')))
    bang(cap23 == [(1, "Hồ sơ là tài liệu.")], f"chu gach sau ngat trang bi chan oan: {cap23}")
    # .docx Strict ⇒ ValueError có chẩn đoán rõ.
    import io as _io
    import zipfile as _zip
    _b = _io.BytesIO()
    with _zip.ZipFile(_b, "w") as _z:
        _z.writestr("word/document.xml", '<w:document xmlns:w="http://purl.oclc.org/ooxml/wordprocessingml/main"><w:body>'
                    '<w:p><w:r><w:t>Điều 3.</w:t></w:r></w:p></w:body></w:document>')
    try:
        m.doc_dieu_cau_truc(_b.getvalue(), 3)
    except ValueError as e:
        bang("Transitional" in str(e), f"chan doan Strict khong ro: {e}")
    else:
        raise TinHieuChotCa("docx Strict phai bi chan")


def ca_cau_truc_docx_bang(m):
    """Bảng ⇒ chặn — kể cả khi ô chỉ có chữ mà nhánh khác có thể nhận."""
    o = '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Dữ liệu là thông tin.</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
    try:
        m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1), o), 3)
    except ValueError:
        return
    raise TinHieuChotCa("bang trong tep phai bi chan")


def ca_cau_truc_docx_diem_gach(m):
    """r9 (lượt 8 H3): điểm gõ tay dạng GẠCH (riêng, không lẫn mẫu khác) ⇒ chặn."""
    try:
        m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu gồm:", 1), p_docx("- bản sao.")), 3)
    except ValueError:
        return
    raise TinHieuChotCa("diem go tay dang gach phai bi chan")


def ca_cau_truc_docx_abstract_id(m):
    """r9 (lượt 8 H3): `abstractNumId` viết khác (`00` ↔ `0`) — riêng, numId giữ nguyên dạng chuẩn."""
    _, cap, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1),
                                        numbering=_NUMBERING_CHUAN.replace('w:abstractNumId="0">', 'w:abstractNumId="00">')))
    bang(cap == [(1, "Hồ sơ là tài liệu.")], f"abstractNumId dang khac bi chan: {cap}")


def ca_cau_truc_docx_numbering_ten_khac(m):
    """r9 (lượt 8 H3): part numbering ĐỔI TÊN qua quan hệ — phải đọc đúng part ấy."""
    rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="dso.xml"/></Relationships>')
    _, cap, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1), numbering=None,
                                        them={"word/_rels/document.xml.rels": rels, "word/dso.xml": _NUMBERING_CHUAN}))
    bang(cap == [(1, "Hồ sơ là tài liệu.")], f"numbering ten khac bi bo qua: {cap}")


def ca_cau_truc_docx_rels_part_chinh(m):
    """r10 (lượt 9 J4): part chính ĐỔI TÊN có tệp quan hệ RIÊNG trỏ numbering khác tên — phải đọc quan hệ của part chính."""
    goc_rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/chinh.xml"/>'
                '</Relationships>')
    rels_c = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" '
              'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="dso2.xml"/></Relationships>')
    H, A = p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1)
    chinh = f'<w:document {_WNS}><w:body>{H}{A}</w:body></w:document>'
    _, cap, _ = _doc_hop_le(m, lam_docx(H, A, numbering=numbering(_lvl(0, "lowerLetter", "%1.")),
                                        them={"_rels/.rels": goc_rels, "word/chinh.xml": chinh,
                                              "word/_rels/chinh.xml.rels": rels_c, "word/dso2.xml": _NUMBERING_CHUAN}))
    bang(cap == [(1, "Hồ sơ là tài liệu.")], f"khong doc quan he cua part chinh doi ten: {cap}")


def ca_cau_truc_docx_chan(m):
    """#1525: cấu trúc mơ hồ/không hỗ trợ, tệp không chỉ chứa Điều cần đọc, hoặc không có đánh số tự động ⇒ ValueError."""
    def chan(docx, ly_do, dieu=3):
        try:
            m.doc_dieu_cau_truc(docx, dieu)
        except ValueError:
            return
        except Exception as e:  # noqa: BLE001 — chặn phải là ValueError có kiểm soát, không phải lỗi vô can
            raise TinHieuChotCa(f"{ly_do}: no {type(e).__name__} thay vi ValueError") from None
        raise TinHieuChotCa(f"{ly_do}: phai bi chan")
    H, A, B = p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1), p_docx("Dữ liệu là thông tin.", 1)
    chan(lam_docx(H, A, p_docx("Tổ chức là đơn vị."), B), "doan khong so giua cac khoan")
    chan(lam_docx(H, p_docx("Hồ sơ là tài liệu gồm:", 1), p_docx("a) bản chính.")), "diem go tay chu (F2)")
    # r8 G1: ID không phải số nguyên thập phân; điểm NHẢY cấp.
    chan(lam_docx(H, p_docx("Hồ sơ là tài liệu.", "1a"), numbering=_NUMBERING_CHUAN.replace('w:numId="1"', 'w:numId="1a"')), "numId khong phai so")
    sau = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)") + _lvl(2, "lowerLetter", "%3)"))
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 2), numbering=sau), "diem nhay cap")
    # r8 G2: quan hệ styles trỏ part vắng / ra ngoài gói.
    rels_x = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              '<Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="khong_co.xml"/>'
              '<Relationship Id="r2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" '
              'Target="numbering.xml"/></Relationships>')
    chan(lam_docx(H, A, them={"word/_rels/document.xml.rels": rels_x}), "quan he styles tro part vang")
    # r9 H1: tiêu đề Điều VIẾT HOA ở cấp con cùng danh sách.
    chan(lam_docx(H, A, p_docx("ĐIỀU 4. Phạm vi.", 1, 1)), "tieu de Dieu viet hoa o cap con")
    # r9 H2: quan hệ gốc trỏ part chính vắng.
    rels_g = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" '
              'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/vang.xml"/>'
              '</Relationships>')
    chan(lam_docx(H, A, them={"_rels/.rels": rels_g}), "quan he goc tro part chinh vang")
    # r9 H4: style khai numId LỖI dùng cho câu dẫn.
    kl = (f'<w:styles {_WNS}><w:style w:styleId="L"><w:pPr><w:numPr><w:numId w:val="x1"/></w:numPr></w:pPr></w:style></w:styles>')
    chan(lam_docx(H, p_docx(CD_CHUAN, kieu="L"), A, styles=kl), "numId loi khai qua style")
    # r10 J1: style mang ilvl (không numId) + numId trực tiếp ⇒ chặn.
    kil = f'<w:styles {_WNS}><w:style w:styleId="C1"><w:pPr><w:numPr><w:ilvl w:val="1"/></w:numPr></w:pPr></w:style></w:styles>'
    chan(lam_docx(H, A, '<w:p><w:pPr><w:pStyle w:val="C1"/><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>tổ chức.</w:t></w:r></w:p>',
                  styles=kil), "style mang ilvl + numId truc tiep")
    # r10 J2: `mc:AlternateContent` trong rPr của run / trong styles / trong pPr.
    mc = 'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
    chan(lam_docx(H, p_tho(f'<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><mc:AlternateContent {mc}><mc:Choice Requires="w14">'
                           '<w:strike/></mc:Choice></mc:AlternateContent></w:rPr><w:t> CŨ</w:t></w:r>')), "mc trong rPr cua run")
    kmc = (f'<w:styles {_WNS} {mc}><w:style w:type="character" w:styleId="G"><w:rPr><mc:AlternateContent><mc:Choice Requires="w14"><w:strike/>'
           '</mc:Choice></mc:AlternateContent></w:rPr></w:style></w:styles>')
    chan(lam_docx(H, A, styles=kmc), "mc trong styles")
    chan(lam_docx(H, f'<w:p><w:pPr><mc:AlternateContent {mc}/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
                     '<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r></w:p>'), "mc trong pPr")
    # r11 K1: `mc:` trong numbering.
    nmc = _NUMBERING_CHUAN.replace('<w:num w:numId="2">', f'<mc:AlternateContent {mc}/><w:num w:numId="2">')
    chan(lam_docx(H, A, numbering=nmc), "mc trong numbering")
    # r11 K2: tiêu đề Phần với số thứ tự viết bằng chữ ở cấp con.
    chan(lam_docx(H, A, p_docx("Phần thứ hai", 1, 1)), "tieu de 'Phan thu hai' o cap con")
    # r12 L2: tiêu đề Điều THIẾU dấu sau số ở cấp con.
    chan(lam_docx(H, A, p_docx("Điều 4 Phạm vi", 1, 1)), "tieu de Dieu thieu dau o cap con")
    # r13 M1: tiêu đề thiếu dấu sau số có dấu câu GIỮA tên / gạch dài sát số.
    chan(lam_docx(H, A, p_docx("Điều 4 Phạm vi, đối tượng áp dụng", 1, 1)), "tieu de Dieu co dau phay giua ten")
    chan(lam_docx(H, A, p_docx("Điều 4—Phạm vi điều chỉnh", 1, 1)), "tieu de Dieu gach dai sat so")
    # r14 N1 (cấm tiền tố): MỌI đoạn mở bằng `Điều <số>` trong thân — gạch dưới, dính số, ký hiệu đầu đoạn, NFD, Ð (U+00D0),
    # cả dẫn chiếu kết bằng dấu câu (cái giá đã khai).
    for t in ("Điều 4_Phạm vi", "Điều4 Phạm vi", "“Điều 4 Phạm vi”", unicodedata.normalize("NFD", "Điều 4 Phạm vi"),
              "Ðiều 4 Phạm vi", "Điều 5 của Luật này.", "Điều 5 của Luật này quy định: “bản chính.”"):
        chan(lam_docx(H, p_docx("Hồ sơ là tài liệu theo:", 1), p_docx(t, 1, 1)), f"doan mo bang Dieu + so: {t!r}")
    chan(lam_docx(H, A, p_docx("_Chương II", 1, 1)), "tieu de Chuong sau ky hieu dau doan")
    # r15 Q1: biên ký tự — ký tự định dạng vô hình giữa chữ và số / giữa chữ; gạch dưới sát số thứ tự Chương/Mục/Phần.
    for t in ("Chương II_Quy định chung", "Mục 2_Hồ sơ"):
        chan(lam_docx(H, p_docx("Hồ sơ là tài liệu theo:", 1), p_docx(t, 1, 1)), f"tien to cau truc qua bien ky tu: {t!r}")
    # r16 R1: chữ của Điều có ký tự vô hình / dấu tổ hợp lạ ⇒ TỪ CHỐI (kể cả ở tiêu đề). #1604 (chủ kho 03-12-2026): chữ NFD
    # nay được chuẩn hoá NFC trước chốt (đo ở `ca_wp1604_lop_quet`); dấu tổ hợp không ghép được và ký hiệu Ohm (NFC ⇒ Ω ngoài
    # danh sách) vẫn bị chặn.
    for t in ("Điều\u200b4 Phạm vi", "Die\u200b\u0300u 4 Phạm vi", "Hồ sơ là tài\u00ad liệu.", "Hồ sơ là tài liệu\ufe0f.",
              "Hồ sơ là b\u0301 tài liệu.", "\u200b1. Hồ sơ là tài liệu.", "Hồ sơ là đơn vị \u2126."):
        chan(lam_docx(H, p_docx(t, 1)), f"ky tu la trong Dieu: {t!r}")
    chan(lam_docx(p_docx("Điều 3.\u200b"), A), "ky tu la o tieu de Dieu")
    # r17 S1/S2: danh sách cho phép trên chữ GỐC — ký tự trống thuộc nhóm chữ, NEL bị gộp thành khoảng trắng, kể cả ở tiêu đề.
    for t in ("\u3164Điều 4 Phạm vi", "Hồ sơ là\x85tài liệu.", "Hồ sơ là tài liệu\u3000.", "Hồ sơ là 資料."):
        chan(lam_docx(H, p_docx(t, 1)), f"ky tu ngoai danh sach cho phep: {t!r}")
    chan(lam_docx(p_docx("Điều 3.\x85"), A), "NEL o tieu de Dieu (bi gop truoc khi kiem)")
    # r18 T1 → r19 U1: số mũ ở MỌI vị trí (cú pháp lẫn thân) ⇒ ngoài danh sách cho phép.
    for t in ("Điều ² Phạm vi", "Chương ² Quy định chung", "1.² Hồ sơ", "Diện tích là phần đất m²."):
        chan(lam_docx(H, p_docx("Hồ sơ là tài liệu theo:", 1), p_docx(t, 1, 1)), f"so mu: {t!r}")
    chan(lam_docx(H, p_docx("². Hồ sơ là tài liệu.", 1)), "so go tay bang so mu")
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)&#9;"))),
         "lvlText co tab")
    # r20 V2: đánh số ở mặc định đoạn (`docDefaults/pPrDefault/numPr`) ⇒ chặn.
    kmd = (f'<w:styles {_WNS}><w:docDefaults><w:pPrDefault><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
           '</w:pPr></w:pPrDefault></w:docDefaults></w:styles>')
    chan(lam_docx(H, A, styles=kmd), "danh so o mac dinh doan")
    # r22 X2: trường đơn trị khai nhiều lần — `start` của cấp đang dùng, `abstractNumId` của `w:num`, `numPr` của đoạn, `basedOn` của style.
    chan(lam_docx(H, A, numbering=numbering(_lvl(0, "decimal", "%1.", them='<w:start w:val="3"/>'))), "start khai hai lan")
    chan(lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('<w:abstractNumId w:val="0"/>', '<w:abstractNumId w:val="0"/><w:abstractNumId w:val="0"/>', 1)),
         "abstractNumId khai hai lan")
    chan(lam_docx(H, '<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:numPr><w:ilvl w:val="1"/>'
                     '<w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r></w:p>'), "numPr khai hai lan")
    kbo = f'<w:styles {_WNS}><w:style w:styleId="Z"><w:basedOn w:val="A1"/><w:basedOn w:val="B1"/></w:style></w:styles>'
    chan(lam_docx(H, A, styles=kbo), "basedOn khai hai lan")
    # r23 Y2: nút chọn vùng / khoá style đơn trị — hai `sdtContent`, `sdt` thiếu nội dung hay có con lạ, hai `styleId`.
    B2 = p_docx("Dữ liệu là thông tin.", 1)
    chan(lam_docx(H, f'<w:sdt><w:sdtContent>{A}</w:sdtContent><w:sdtContent>{B2}</w:sdtContent></w:sdt>'), "sdt hai sdtContent")
    chan(lam_docx(H, A, '<w:sdt><w:sdtPr/></w:sdt>'), "sdt thieu sdtContent")
    chan(lam_docx(H, f'<w:sdt><w:sdtContent>{A}</w:sdtContent><w:p/></w:sdt>'), "sdt co con la")
    chan(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là </w:t></w:r><w:sdt><w:sdtContent><w:r><w:t>tài liệu.</w:t></w:r></w:sdtContent><w:r/></w:sdt>')),
         "sdt noi dong co con la")
    kst = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G"/><w:style w:type="character" w:styleId="G"><w:rPr><w:strike/></w:rPr></w:style></w:styles>'
    chan(lam_docx(H, A, styles=kst), "styleId khai hai lan")
    # r30 F2: `pStyle` trỏ style KHÔNG CÓ (style đoạn mặc định mang gạch) ⇒ chặn, không đoán fallback.
    kdut = (f'<w:styles {_WNS}><w:style w:type="paragraph" w:default="1" w:styleId="MD"><w:rPr><w:strike/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="TD"/></w:styles>')
    chan(lam_docx(p_docx("Điều 3.", kieu="TD"), p_docx("Hồ sơ là tài liệu.", 1, kieu="KhongCo"), styles=kdut), "pStyle tro style vang")
    # r31 G1: tham chiếu style SAI LOẠI — `pStyle` trỏ character style, `rStyle` trỏ paragraph style; `basedOn` đổi loại.
    kloai = (f'<w:styles {_WNS}><w:style w:type="paragraph" w:default="1" w:styleId="MD"><w:rPr><w:strike/></w:rPr></w:style>'
             '<w:style w:type="paragraph" w:styleId="TD"/><w:style w:type="character" w:styleId="KT"/></w:styles>')
    chan(lam_docx(p_docx("Điều 3.", kieu="TD"), p_docx("Hồ sơ là tài liệu.", 1, kieu="KT"), styles=kloai), "pStyle tro character style")
    kloai2 = (f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="PG"><w:rPr><w:strike/></w:rPr></w:style></w:styles>')
    chan(lam_docx(H, p_tho('<w:r><w:t xml:space="preserve">Hồ sơ là </w:t></w:r><w:r><w:rPr><w:rStyle w:val="PG"/></w:rPr><w:t>tài liệu.</w:t></w:r>'),
                  styles=kloai2), "rStyle tro paragraph style")
    kloai3 = (f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="PG"/><w:style w:type="character" w:styleId="KC">'
              '<w:basedOn w:val="PG"/></w:style></w:styles>')
    chan(lam_docx(H, A, styles=kloai3), "basedOn doi loai")
    # r33 I1: THAM CHIẾU (pStyle / rStyle / basedOn) tới khoá nội bộ ⇒ chẩn đoán có kiểm soát, không traceback.
    knb = f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="TD"/><w:style w:type="paragraph" w:styleId="BB"><w:basedOn w:val="#numPr_mac_dinh"/></w:style></w:styles>'
    chan(lam_docx(p_docx("Điều 3.", kieu="TD"), p_docx("Hồ sơ là tài liệu.", 1, kieu="#numPr_mac_dinh"), styles=knb), "pStyle tro khoa noi bo")
    # r32 H3: styleId trùng miền khoá nội bộ (`#…`, rỗng) ⇒ từ chối có chẩn đoán (không traceback), kể cả style không dùng.
    for sid_la in ("#numPr_mac_dinh", "#loai", ""):
        chan(lam_docx(H, A, styles=f'<w:styles {_WNS}><w:style w:type="paragraph" w:styleId="{sid_la}"/></w:styles>'), f"styleId noi bo {sid_la!r}")
    # r24 Z4: metadata content control đơn trị — mỗi ca vi phạm đúng MỘT trường.
    chan(lam_docx(H, f'<w:sdt><w:sdtPr/><w:sdtPr/><w:sdtContent>{A}</w:sdtContent></w:sdt>'), "sdt hai sdtPr")
    chan(lam_docx(H, f'<w:sdt><w:sdtEndPr/><w:sdtEndPr/><w:sdtContent>{A}</w:sdtContent></w:sdt>'), "sdt hai sdtEndPr")
    # r24 Z2: member ZIP trùng tên.
    import io as _io24
    import warnings as _w24
    import zipfile as _zip24
    _b24 = _io24.BytesIO()
    with _w24.catch_warnings():
        _w24.simplefilter("ignore")
        with _zip24.ZipFile(_b24, "w") as _z24:
            _z24.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{H}{A}{B2}</w:body></w:document>')
            _z24.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{H}{A}</w:body></w:document>')
            _z24.writestr("word/numbering.xml", _NUMBERING_CHUAN)
    chan(_b24.getvalue(), "member ZIP trung ten")
    import io as _io23
    import zipfile as _zip23
    _b23 = _io23.BytesIO()
    with _zip23.ZipFile(_b23, "w") as _z23:
        _z23.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{H}{A}</w:body><w:body>{B2}</w:body></w:document>')
        _z23.writestr("word/numbering.xml", _NUMBERING_CHUAN)
    chan(_b23.getvalue(), "document hai body")
    # r21 W5: hai `w:lvl` cùng cấp / hai `lvlOverride` cùng cấp ở danh sách ĐANG DÙNG ⇒ chặn.
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)")
                                                                     + _lvl(1, "lowerLetter", "%2)", start=3))), "lvl cung cap trung")
    chan(lam_docx(H, A, numbering=numbering(_lvl(0, "decimal", "%1."),
                                            nums=[(1, 0, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>'
                                                         '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>')])),
         "lvlOverride cung cap trung")
    # r16 R2: số gõ tay ngoặc KÍN dính thân bắt đầu bằng chữ số.
    chan(lam_docx(H, p_docx("(1)5 lần là hệ số.", 1)), "so go tay ngoac kin dinh chu so")
    # r14 N3: khối trùng tên cục bộ `p`/`sdt`/`customXml` nhưng NGOÀI namespace Word ⇒ khối lạ (trước và trong Điều).
    npr = '<w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>Dữ liệu là thông tin.</w:t></w:r>'
    chan(lam_docx(H, A, f'<x:p xmlns:x="urn:la">{npr}</x:p>'), "khoi p ngoai namespace Word (trong Dieu)")
    chan(lam_docx(H, A, f'<p xmlns="">{npr}</p>'), "khoi p khong namespace (trong Dieu)")
    chan(lam_docx(f'<p xmlns="">{npr}</p>', H, A), "khoi p khong namespace (truoc Dieu)")
    chan(lam_docx(H, A, f'<x:sdt xmlns:x="urn:la"><w:sdtContent>{p_docx("Dữ liệu là thông tin.", 1)}</w:sdtContent></x:sdt>'),
         "wrapper sdt ngoai namespace Word")
    chan(lam_docx(H, A, f'<customXml xmlns="">{p_docx("Dữ liệu là thông tin.", 1)}</customXml>'), "wrapper customXml khong namespace")
    # r13 M2: thuộc tính cấp vắng/sai dạng ⇒ ValueError có kiểm soát (không TypeError), ở đoạn, style, lvl, lvlOverride, mốc move.
    chan(lam_docx(H, '<w:p><w:pPr><w:numPr><w:ilvl/><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r></w:p>'),
         "ilvl doan thieu val")
    kiv = f'<w:styles {_WNS}><w:style w:styleId="K1"><w:pPr><w:numPr><w:ilvl/></w:numPr></w:pPr></w:style></w:styles>'
    chan(lam_docx(H, '<w:p><w:pPr><w:pStyle w:val="K1"/><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r></w:p>',
                  styles=kiv), "ilvl style thieu val tren doan danh so")
    chan(lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('<w:lvl w:ilvl="0">', '<w:lvl>')), "lvl thieu ilvl (dang dung)")
    chan(lam_docx(H, A, numbering=numbering(_lvl(0, "decimal", "%1.", start=5),
                                            nums=[(1, 0, '<w:lvlOverride><w:startOverride w:val="1"/></w:lvlOverride>')])),
         "lvlOverride thieu ilvl (dang dung)")
    chan(lam_docx(H, p_tho('<w:moveFromRangeStart w:id="8" w:author="x"/><w:moveFromRangeStart w:author="x"/><w:r><w:t>Hồ sơ là tài liệu.</w:t>'
                           '</w:r><w:moveFromRangeEnd w:id="8"/><w:moveFromRangeEnd w:id="7"/>')),
         "moc move thieu id")
    # r12 L4: thiếu `w:val` ở lvlText / start ⇒ ValueError có kiểm soát (không TypeError).
    chan(lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('<w:lvlText w:val="%1."/>', '<w:lvlText/>')), "lvlText thieu val")
    chan(lam_docx(H, A, numbering=_NUMBERING_CHUAN.replace('<w:start w:val="1"/>', '<w:start/>', 1)), "start thieu val")
    # r11 K3: lvlText ngoài danh sách cho phép (chữ số trần, `%` lẻ).
    for lt in ("1.", "%2%"):
        chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "decimal", lt))),
             f"lvlText {lt!r}")
    # r10 J3: nhãn cấp con có CHỮ (tiêu đề sinh từ lvlText).
    chan(lam_docx(H, A, p_docx("Phạm vi.", 1, 1), numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "decimal", "Điều %2."))),
         "lvlText co chu")
    # r9 H5: chữ SAU ngắt trang trong cùng đoạn (che số khoản gõ tay).
    chan(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t><w:br w:type="page"/><w:t>2. Dữ liệu là thông tin.</w:t></w:r>')),
         "chu sau ngat trang")
    chan(lam_docx(H, p_docx("Hồ sơ gồm các tài liệu sau:"), A, B), "doan truoc khoan dau khong phai cau dan chuan")
    chan(lam_docx(H, p_docx(CD_CHUAN), p_docx(CD_CHUAN), A, B), "hai cau dan")
    chan(lam_docx(H, p_docx("1. Hồ sơ là tài liệu.", 1), B), "so go tay trong doan danh so")
    chan(lam_docx(H, A, p_docx("Dữ liệu là thông tin.", 2)), "hai danh sach o cap khoan")
    chan(lam_docx(H, p_docx("tổ chức;", 1, 1), A), "doan danh so dau tien o cap con")
    chan(lam_docx(H, A, p_docx("tổ chức;", 2, 1)), "diem thuoc danh sach khac")
    # r7 F1: tệp chỉ chứa ĐÚNG Điều cần đọc.
    chan(lam_docx(p_docx("Luật số 1/2025/QH15"), H, A), "noi dung truoc tieu de Dieu")
    chan(lam_docx(p_docx("Điều 4."), A), "tieu de Dieu khac")
    chan(lam_docx(H, A, p_docx("Điều 4. Nguyên tắc", 1)), "tep co them tieu de Dieu (ke ca doan danh so)")
    chan(lam_docx(H, A, p_docx("Chương II quy định chung.", 1)), "tep co them tieu de Chuong (ke ca doan danh so)")
    chan(lam_docx(H, A, "<w:altChunk/>"), "khoi la")
    chan(lam_docx(p_docx("Điều 3. Hồ sơ là tài liệu."), B), "tieu de dinh than khoan")
    chan(lam_docx('<w:p><w:r><w:t>Điều 3.</w:t><w:sym w:font="S" w:char="F0B7"/></w:r></w:p>', A, B), "tieu de co phan tu la")
    chan(lam_docx('<w:p><w:r><w:t>Điều 3.</w:t><w:br/></w:r></w:p>', A, B), "tieu de co ngat mem (chu khop mau)")
    chan(lam_docx(p_docx("Điều 3.", 2), A, B), "tieu de duoc danh so tu dong")
    chan(lam_docx(H, A, p_docx("Dữ liệu là thông tin.", 1, ngat=True)), "ngat dong mem trong khoan")
    chan(lam_docx(H, A, B, p_docx("", 1)), "doan danh so rong")
    chan(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là</w:t><w:sym w:font="Symbol" w:char="F0B7"/></w:r>')), "phan tu hien thi chua hieu (w:sym)")
    kieu = (f'<w:styles {_WNS}><w:style w:styleId="DS"><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
            '</w:style><w:style w:styleId="DS2"><w:basedOn w:val="DS"/></w:style></w:styles>')
    chan(lam_docx(H, A, p_docx("Dữ liệu là thông tin.", kieu="DS2"), styles=kieu), "danh so qua style trong Dieu")
    chan(lam_docx(H, p_docx(CD_CHUAN, kieu="DS2"), A, styles=kieu), "cau dan danh so qua style")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.", start=2))), "so khoan khong bat dau tu 1")
    chan(lam_docx(H, p_docx("Hồ sơ «là bản» là tài liệu.", 1)), "dau trich dan ngoai danh sach o dau khoan")
    chan(lam_docx(H, p_docx("a) Hồ sơ là tài liệu.", 1)), "doan danh so tu dong mo bang dau diem")
    chan(lam_docx(H, p_docx("Hồ sơ là tài liệu."), p_docx("Dữ liệu là thông tin.")), "Dieu khong danh so tu dong")
    # Định nghĩa danh sách không hỗ trợ.
    tron = numbering(_lvl(0, "decimal", "%1."), nums=[(1, 0, '<w:lvlOverride w:ilvl="0"><w:lvl w:ilvl="0"/></w:lvlOverride>')])
    chan(lam_docx(H, A, B, numbering=tron), "lvlOverride ngoai startOverride")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "lowerLetter", "%1."))), "cap khoan khong phai decimal")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "Khoản %1."))), "nhan khoan khong phai '%1.'")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.", them="<w:lvlRestart w:val=\"0\"/>"))), "lvlRestart")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.", them="<w:isLgl/>"))), "isLgl")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.", them='<w:pStyle w:val="X"/>'))), "lvl gan pStyle")
    lk = _NUMBERING_CHUAN.replace('<w:abstractNum w:abstractNumId="0">', '<w:abstractNum w:abstractNumId="0"><w:numStyleLink w:val="S"/>')
    chan(lam_docx(H, A, B, numbering=lk), "numStyleLink")
    chan(lam_docx(H, A, B, numbering=lk.replace("numStyleLink", "styleLink")), "styleLink")
    rs = _NUMBERING_CHUAN.replace('<w:abstractNum w:abstractNumId="0">', '<w:abstractNum w:abstractNumId="0" '
                                  'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" w15:restartNumberingAfterBreak="1">')
    chan(lam_docx(H, A, B, numbering=rs), "restartNumberingAfterBreak")
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerRoman", "%1)"))),
         "numFmt khong ho tro o cap con (lvlText khong tham chieu cap minh)")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(9, "decimal", "%10."))), "ilvl ngoai mien (lvl)")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1."), nums=[(1, 0, '<w:lvlOverride w:ilvl="9">'
                                                                                  '<w:startOverride w:val="1"/></w:lvlOverride>')])),
         "ilvl ngoai mien (lvlOverride)")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1.", start=1000))), "start vuot tran")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1."), nums=[(1, 0, '<w:lvlOverride w:ilvl="0">'
                                                                                  '<w:startOverride w:val="5000"/></w:lvlOverride>')])),
         "startOverride vuot tran")
    chan(lam_docx(H, A, p_docx("x.", 1, 1), p_docx("y.", 1, 1),
                  numbering=numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)", start=999))), "so thu tu vuot tran")
    chan(lam_docx(H, A, B, numbering=numbering(_lvl(0, "decimal", "%1."), nums=[(1, 0, ""), ("01", 0, "")])), "numId trung sau chuan hoa")
    # Markup không giải được.
    k22 = (f'<w:styles {_WNS}><w:style w:type="character" w:styleId="Cha"><w:rPr><w:strike/></w:rPr></w:style>'
           '<w:style w:type="character" w:styleId="Con"><w:basedOn w:val="Cha"/><w:rPr><w:strike/></w:rPr></w:style></w:styles>')
    chan(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu</w:t></w:r><w:r><w:rPr><w:rStyle w:val="Con"/></w:rPr><w:t xml:space="preserve"> số.</w:t></w:r>'),
                  styles=k22), "gach toggle bat hai tang")
    gop = ('<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:rPr><w:del w:id="9" w:author="x"/></w:rPr></w:pPr>'
           '<w:r><w:t>Hồ sơ là</w:t></w:r></w:p>')
    chan(lam_docx(H, gop, p_docx("tài liệu.", 1)), "sua doi dau doan (gop doan)")
    chan(lam_docx(H, p_tho('<w:moveFromRangeStart w:id="7" w:author="x"/><w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r>')), "moc move khong can")
    k3 = f'<w:styles {_WNS}><w:docDefaults><w:rPrDefault><w:rPr><w:strike/></w:rPr></w:rPrDefault></w:docDefaults></w:styles>'
    chan(lam_docx(H, A, styles=k3), "gach ngang tu docDefaults (tieu de bi loc)")

    def bo(docx, ly_do):
        """Chữ gạch ngang hiệu lực bị LỌC (không vào nguyên văn), không phải chặn cả nguồn."""
        try:
            _, k = m.doc_dieu_cau_truc(docx, 3)
        except ValueError as e:
            raise TinHieuChotCa(f"{ly_do}: bi chan oan ({e})") from None
        bang([(a, b) for a, b, *_ in k] == [(1, "Hồ sơ là tài liệu.")], f"{ly_do}: chu gach ngang lot vao {k}")
    x = 'xmlns:x="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    bo(lam_docx(H, p_tho(f'<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><x:r {x}><x:rPr><x:strike/></x:rPr><x:t> CŨ</x:t></x:r>')),
       "gach ngang tien to khac")
    kg = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G"><w:rPr><w:strike/></w:rPr></w:style></w:styles>'
    bo(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><w:rStyle w:val="G"/></w:rPr><w:t> CŨ</w:t></w:r>'),
                styles=kg), "gach ngang theo style")
    k2 = f'<w:styles {_WNS}><w:style w:type="character" w:styleId="G2"><w:rPr><w:dstrike/></w:rPr></w:style></w:styles>'
    bo(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><w:rStyle w:val="G2"/><w:strike w:val="0"/></w:rPr>'
                         '<w:t> CŨ</w:t></w:r>'), styles=k2), "gach kep theo style bi che boi tat gach don")
    kc = (f'<w:styles {_WNS}><w:style w:type="character" w:styleId="Cha"><w:rPr><w:strike/></w:rPr></w:style>'
          '<w:style w:type="character" w:styleId="Con"><w:basedOn w:val="Cha"/><w:rPr><w:strike w:val="0"/></w:rPr></w:style></w:styles>')
    bo(lam_docx(H, p_tho('<w:r><w:t>Hồ sơ là tài liệu.</w:t></w:r><w:r><w:rPr><w:rStyle w:val="Con"/></w:rPr><w:t> CŨ</w:t></w:r>'),
                styles=kc), "gach toggle: style con tat khong tat gach cua cha")



def _phan_loai_ps(rc, ra, loi):
    """r44 (lượt 43): phân loại MỘT lần hỏi `ps -o stat= -p PID` → `con_song` · `da_ket_thuc` · `khong_do_duoc`. Chỉ rc 1 + stdout rỗng +
    stderr rỗng là "PID vắng" (quy ước procps); rc 0 + trạng thái `Z` là zombie (đã chết); mọi dạng khác KHÔNG đo được."""
    ra, loi = (ra or "").strip(), (loi or "").strip()
    if rc == 0 and ra and not loi and re.fullmatch(r"[A-Za-z<+]+", ra):
        return "da_ket_thuc" if ra[:1] == "Z" else "con_song"   # r45: chỉ token trạng thái hợp lệ, stderr rỗng
    if rc == 1 and not ra and not loi:
        return "da_ket_thuc"
    return "khong_do_duoc"


def _trang_thai_pid(pid):
    """Oracle thu hồi: procfs nếu có (dò trên CHÍNH tiến trình này), không thì `ps` (dò cú pháp trên tiến trình sống trước, có timeout)."""
    if os.path.exists(f"/proc/{os.getpid()}/stat"):
        try:
            st = open(f"/proc/{pid}/stat").read().split(")")[-1].split()[0]
        except FileNotFoundError:
            return "da_ket_thuc"
        except OSError:
            return "khong_do_duoc"
        return "da_ket_thuc" if st in ("Z", "X") else "con_song"
    import subprocess as _sp
    try:
        do = _sp.run(["ps", "-o", "stat=", "-p", str(os.getpid())], capture_output=True, text=True, timeout=10)
        if _phan_loai_ps(do.returncode, do.stdout, do.stderr) != "con_song":
            return "khong_do_duoc"
        kq = _sp.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True, timeout=10)
    except (OSError, _sp.SubprocessError):
        return "khong_do_duoc"
    return _phan_loai_ps(kq.returncode, kq.stdout, kq.stderr)


def ca_r35_lop_loi(m):
    """#1525 r35 (lượt 34): ba LỚP lỗi — mỗi lớp một chốt chung, ca phủ MIỀN hình dạng, không từng biểu hiện.
    `ranh-gioi-khoan`: r35 bộ quét nhãn → r36 DANH SÁCH CHO PHÉP đầu dòng (`dau_dong_cho_phep`) cho nguồn có số lẫn mất số. `can-tai-nguyen-doc-nguon`: ngân sách đọc (số dài, quét
    lùi tuyến tính, độ sâu XML, độ dài nhãn, tổng chữ). `ranh-gioi-ky-tu`: kiểm chữ gốc trên MỌI đoạn trước khi chọn tiêu đề."""
    import time as _t35
    # r44 (lượt 43): tự kiểm bộ phân loại oracle `ps` — lỗi lệnh/định dạng KHÔNG được đọc thành "PID vắng".
    for _vao, _mong in (((0, "S", ""), "con_song"), ((0, "Z", ""), "da_ket_thuc"), ((1, "", ""), "da_ket_thuc"),
                        ((1, "", "ps: loi"), "khong_do_duoc"), ((0, "", ""), "khong_do_duoc"), ((2, "", "x"), "khong_do_duoc"),
                        ((0, "Zs", ""), "da_ket_thuc"), ((0, "Z rac", ""), "khong_do_duoc"), ((0, "Z", "canh bao"), "khong_do_duoc"),
                        ((0, "S+", ""), "con_song")):
        bang(_phan_loai_ps(*_vao) == _mong, f"phan loai ps sai: {_vao} -> {_phan_loai_ps(*_vao)}")

    tach = m.tach_khoan   # r36: KHÔNG bọc đổi kiểu ngoại lệ — lỗi vô can phải rơi vào "tín dụng giả" của bộ chạy đột biến
    # --- ranh-gioi-khoan: bảng hình dạng nhãn × (đầu thân của số khoản · dòng nguồn mất số)
    nhan = ["ab-“Dữ liệu” là b.", "ab -(Dữ liệu) là b.", "ab( Dữ liệu là b.", "ab. Dữ liệu là b.", "(a) Dữ liệu là b.",
            "ab-cd. Dữ liệu là b.", "ab1) Dữ liệu là b.", "AB) Dữ liệu là b.", "a-1 Dữ liệu là b."]
    for L in nhan:
        bang(tach(f"Điều 3.\n1. Hồ sơ là a.\n2. {L}") is None, f"so khoan + than mo bang nhan lot: {L!r}")
        bang(tach(f"Điều 3.\n1. Hồ sơ là a.\n2.{L}") is None, f"so khoan dinh nhan lot: {L!r}")
        bang(tach(f"Điều 3.\nHồ sơ là a.\n{L}") is None, f"dong mat so mo bang nhan lot: {L!r}")
    for L in ("2 ab. Dữ liệu là b.", "2 a) Dữ liệu là b."):
        bang(tach(f"Điều 3.\nHồ sơ là a.\n{L}") is None, f"nhan noi bang dem lot: {L!r}")
    # đối chứng đã duyệt: chữ đầu thân, từ ghép, mã hạng, cụm ngoặc, chữ viết tắt hoa đầu.
    # r36 (danh sách cho phép): đầu thân ngoài danh sách bị chặn oan CÓ CHỦ ĐÍCH — kể cả các dạng r35 từng nhận.
    for L in ("e-mail là thư điện tử.", "A1 là hạng.", "Tp. Hồ Chí Minh là thành phố.", "ASEAN (Hiệp hội) là tổ chức.",
              "aa là nhãn.", "a tổ chức là x.", "2020 là năm.", "§ 1 là mục.", "Ab. Dữ liệu là b."):
        bang(tach(f"Điều 3.\n1. Hồ sơ là a.\n2. {L}") is None, f"dau than ngoai danh sach lot (co so): {L!r}")
        bang(tach(f"Điều 3.\nHồ sơ là a.\n{L}") is None, f"dau than ngoai danh sach lot (mat so): {L!r}")
    # r39 (quyết định chủ kho "THU HẸP MIỀN"): hai phía miền. ÂM — mở đầu có hình dạng nhãn điểm nhiều vế (≥ 2 vế chỉ ngăn bằng đệm,
    # không có "là", rồi dấu kết nhãn và còn chữ sau). DƯƠNG — cụm từ đứng trước "là", gạch nối giữa từ dài, ngoặc sau từ đầu.
    for L in ("ab c. Dữ liệu là b.", "Ban a) Dữ liệu là b.", "(Ban a) Dữ liệu là b.", "(Hồ sơ) là tài liệu.", "ab c - Dữ liệu là b.",
              "Hồ sơ gốc. Dữ liệu là b.", "đ e) Dữ liệu là b.", "1 a. Dữ liệu là b.",
              # r40 (lượt 39): mọi số vế/độ dài vế với gạch; gạch dài; `là` trong ngoặc/nháy mở hay dính dấu kết không thoát.
              "ab cd ef gh - Dữ liệu là b.", "abcd efgh - Dữ liệu là b.", "ab c — Dữ liệu là b.", "(là a) Dữ liệu là b.",
              "ab là. Dữ liệu là b.", "“ab c) Dữ” liệu là b.", "Phát triển kinh tế - xã hội là mục tiêu.",
              # r41 (lượt 40): dấu kết SAU cụm đóng cân (nháy thẳng/cong, ngoặc), `là` + đệm + dấu kết, dấu kết TRONG nháy đầu thân.
              "ab (c). Dữ liệu là b.", "“ab c”. Dữ liệu là b.", '"ab c". Dữ liệu là b.',
              "“ab c. Dữ” liệu là b.", "ab c - “Dữ liệu” là b.",
              # r42 (lượt 41): ngoặc chứa nháy có `(` lẻ (cùng máy trạng thái `_quet`); `là` dính dấu trước không phải từ nối.
              'ab ("x(" c). Dữ liệu là b.', "ab,là c. Dữ liệu là b."):
        bang(tach(f"Điều 3.\n1. Hồ sơ là a.\n2. {L}") is None, f"r39 mo dau nhieu ve lot (co so): {L!r}")
        bang(tach(f"Điều 3.\nHồ sơ là a.\n{L}") is None, f"r39 mo dau nhieu ve lot (mat so): {L!r}")
    for than in ("Quy trình là cách làm.", "“Hồ sơ” là tài liệu.", "Ban hành là công bố.", "HỒ SƠ là tài liệu.",
                 "Quy chuẩn kỹ thuật quốc gia (QCVN) là văn bản.",
                 "Hồ sơ là tài liệu (bản chính).", "Hồ sơ gồm các tài liệu.", "Hồ sơ là tài liệu gốc. Bản sao không dùng.",
                 "Thư e-mail là thư.", "Hồ sơ, tài liệu là x.", "“Hồ sơ (bản chính)” là x.",
                 "“Thư e-mail” là thư.", "Hồ sơ (ghi “x)” vào) là tài liệu.", 'Hồ sơ (ghi "x)" vào) là tài liệu.',
                 "ab là . Hồ sơ là a."):
        bang(tach(f"Điều 3.\n1. {than}\n2. Dữ liệu là thông tin.") == [(1, than), (2, "Dữ liệu là thông tin.")],
             f"so khoan + than hop le bi chan oan: {than!r}")
        bang(tach(f"Điều 3.\n{than}\nDữ liệu là thông tin.") == [(None, than), (None, "Dữ liệu là thông tin.")],
             f"dong mat so hop le bi chan oan: {than!r}")
    # r38 (lượt 37): nhãn điểm GÕ TAY bằng chữ tiếng Việt (`đ)`, `(đ)`, `đ.`, `đ-`, có/không đệm) ở hai vị trí × hai đường.
    for L in ("đ) Dữ liệu là b.", "(đ) Dữ liệu là b.", "đ. Dữ liệu là b.", "đ - Dữ liệu là b.", "đ ) Dữ liệu là b.", "ơ) Dữ liệu là b.",
              "Đ) Dữ liệu là b.", "đđ) Dữ liệu là b."):
        bang(tach(f"Điều 3.\n1. Hồ sơ là a.\n2. {L}") is None, f"nhan chu Viet sau so khoan lot: {L!r}")
        bang(tach(f"Điều 3.\nHồ sơ là a.\n{L}") is None, f"nhan chu Viet dau dong lot: {L!r}")
    bang(tach("Điều 3.\nĐiều 3 của quy chế là điều khoản.\nDữ liệu là thông tin.") is not None, "tu truoc chu so bi chan oan")
    # --- can-tai-nguyen-doc-nguon
    # r39 (lượt 38): hạn chót phủ cả `wait` — tiến trình đóng ống rồi vẫn chạy ⇒ quá hạn có kiểm soát, không treo; biên đúng trần.
    import subprocess as _sp39
    _d39 = _t35.monotonic()
    try:
        m._chay_gioi_han([sys.executable, "-c", "import os, time; os.close(1); os.close(2); time.sleep(8)"], timeout=1)
        raise TinHieuChotCa("tien trinh dong ong roi treo khong bi cat")
    except _sp39.TimeoutExpired:
        pass
    bang(_t35.monotonic() - _d39 < 5.0, "han chot khong phu wait")
    _dung = m._chay_gioi_han([sys.executable, "-c", "import sys; sys.stdout.write('x' * 5000)"], tran=5000)
    bang(_dung.stdout == "x" * 5000, "dung tran byte bi chan oan")
    # r43 (lượt 42): `là` + đệm + dấu là từ nối THEO PHÉP SO (§2.44) — khoá cả phân đoạn lẫn phép so.
    _la = "Điều 3.\nab là . Hồ sơ là a.\nDữ liệu là thông tin."
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "ab", "dinh_nghia": ". Hồ sơ là a."},
                            {"stt": 2, "thuat_ngu": "Dữ liệu", "dinh_nghia": "thông tin."}], _la) == [],
         "la + dem + dau: phep so khong dung cung tu noi")
    bang("nhieu ve" in m.PHAM_VI_KIEM and "TU CHOI" in m.PHAM_VI_KIEM and "van duoc nhan" in m.PHAM_VI_KIEM,
         "pham_vi_kiem chua khoa hai phia mien nhan nhieu ve")
    # r40 (lượt 39): tiến trình GIẢ — lỗi luồng đọc về người gọi; mỗi lần đọc ≤ phần còn lại + 1; thu hồi có hạn; qua hạn thì không nhận.
    import time as _tg

    class _Ong:
        def __init__(self, khoi, loi=None):
            self.khoi, self.loi, self.co = list(khoi), loi, []

        dong = False

        def close(self):
            self.dong = True

        def read1(self, n):
            self.co.append(n)
            if not self.khoi and self.loi:
                raise self.loi
            return self.khoi.pop(0)[:max(n, 0)] if self.khoi else b""

    class _P:
        cu = None

        def __init__(self, *a, **k):
            self.stdout, self.stderr, self.returncode, self.giet, self.cho = _P.ra(), _Ong([]), 0, False, []
            _P.cu = self

        def kill(self):
            self.giet = True

        def wait(self, timeout=None):
            self.cho.append(timeout)
            _tg.sleep(_P.ngu)
            return 0
    _popen = m.subprocess.Popen
    try:
        m.subprocess.Popen = _P
        _P.ra, _P.ngu = (lambda: _Ong([b"ab"], OSError("hong"))), 0
        try:
            m._chay_gioi_han(["x"], tran=100, timeout=5)
            raise TinHieuChotCa("loi luong doc bi nuot, du lieu doc do duoc tra nhu da du")
        except ValueError:
            pass
        bang(_P.cu.giet and 5 in _P.cu.cho, f"loi doc khong thu hoi co han: giet={_P.cu.giet} cho={_P.cu.cho}")
        _P.ra = lambda: _Ong([b"x" * 50000] * 3)
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=5)
        except ValueError:
            pass
        bang(max(_P.cu.stdout.co) <= 11, f"doc vuot phan con lai + 1: {_P.cu.stdout.co[:3]}")
        _P.ra, _P.ngu = (lambda: _Ong([])), 0.2
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=0.05)
            raise TinHieuChotCa("ket qua qua han van duoc nhan")
        except _sp39.TimeoutExpired:
            pass
    finally:
        m.subprocess.Popen = _popen
    # r41 (lượt 40): lỗi luồng đọc ở STDERR (đối xứng stdout); thời gian chờ `join` kẹp theo phần còn lại (luồng giả ghi nhận).
    import threading as _th41
    _popen41, _thread41 = m.subprocess.Popen, _th41.Thread
    try:
        m.subprocess.Popen = _P

        class _PE(_P):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.stdout, self.stderr = _Ong([]), _Ong([b"e"], OSError("hong"))
        m.subprocess.Popen, _P.ngu = _PE, 0
        try:
            m._chay_gioi_han(["x"], tran=100, timeout=5)
            raise TinHieuChotCa("loi doc stderr bi nuot")
        except ValueError:
            pass
        _cho41 = []

        class _T:
            ident, name = 1, "gia"   # luồng giả "đã start"

            def __init__(self, *a, **k):
                pass

            def start(self):
                pass

            def is_alive(self):
                return True

            def join(self, t=None):
                _cho41.append(t)
                _tg.sleep(t or 0)
        m.subprocess.Popen, _P.ra, _th41.Thread = _P, (lambda: _Ong([])), _T
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=0.01)
            raise TinHieuChotCa("luong ket khong qua han")
        except _sp39.TimeoutExpired as e:
            _ghi41 = " ".join(getattr(e, "__notes__", ()))
        bang(_cho41 and max(_cho41) <= 0.011, f"join khong kep theo phan con lai: {_cho41[:4]}")
        # r45 (lượt 44): luồng giả CHƯA giành quyền ống ⇒ thu hồi giành quyền và đóng cả hai ống.
        bang(_P.cu.stdout.dong and _P.cu.stderr.dong, f"ong chua co luong giu khong duoc dong ({_ghi41!r})")
    finally:
        m.subprocess.Popen, _th41.Thread = _popen41, _thread41
    # r45 (lượt 44): luồng đọc THẬT đang giữ ống (chặn trong read1) ⇒ thu hồi KHÔNG đóng ống ấy, báo cáo gắn vào lỗi gốc.
    import threading as _th45
    _mo45 = _th45.Event()

    class _OngKet(_Ong):
        def read1(self, n):
            _mo45.wait(10)
            return b""

    class _PK(_P):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.stdout = _OngKet([])
    _popen45 = m.subprocess.Popen
    try:
        m.subprocess.Popen, _P.ngu = _PK, 0
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=0.3)
            raise TinHieuChotCa("luong ket khong qua han")
        except _sp39.TimeoutExpired as e:
            _ghi45 = " ".join(getattr(e, "__notes__", ()))
        bang(not _P.cu.stdout.dong, "dong ong trong khi luong doc con giu (tranh khoa)")
        bang(_P.cu.stderr.dong, "ong da xong khong duoc dong")
        bang("con giu ong" in _ghi45, f"bao cao thu hoi thieu ong bi giu: {_ghi45!r}")
    finally:
        _mo45.set()
        m.subprocess.Popen = _popen45
    # r45 (lượt 44): lỗi đọc GIỮ nguyên văn + `__cause__`; lỗi kill vào báo cáo; tiến trình đã biến mất không phải lỗi.
    try:
        m.subprocess.Popen, _P.ra, _P.ngu = _P, (lambda: _Ong([b"ab"], OSError("ong hong 45"))), 0
        try:
            m._chay_gioi_han(["x"], tran=100, timeout=5)
            raise TinHieuChotCa("loi doc bi nuot")
        except ValueError as e:
            bang("ong hong 45" in str(e) and isinstance(e.__cause__, OSError), f"loi doc mat thong diep/cause: {e!r}")
        for _loi_kill, _phai_bao in ((PermissionError("cam"), True), (ProcessLookupError(), False)):
            class _PX(_P):
                def kill(self, _l=_loi_kill):
                    raise _l
            m.subprocess.Popen, _P.ra, _P.ngu = _PX, (lambda: _Ong([])), 0.2
            try:
                m._chay_gioi_han(["x"], tran=10, timeout=0.05)
                raise TinHieuChotCa("qua han khong bao")
            except _sp39.TimeoutExpired as e:
                _g = " ".join(getattr(e, "__notes__", ()))
            bang(("kill:" in _g) == _phai_bao, f"bao cao loi kill sai ({type(_loi_kill).__name__}): {_g!r}")
    finally:
        m.subprocess.Popen = _popen45
    # r41 (lượt 40): CHÁU giữ bản sao ống ⇒ quá hạn phải thu hồi CẢ NHÓM tiến trình (POSIX) — cháu không được sống sót.
    if os.name != "nt":
        import tempfile as _tf41
        with _tf41.TemporaryDirectory() as _d41:
            _pf = os.path.join(_d41, "pid")
            _ma = ("import subprocess, sys; g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)']); "
                   f"open({_pf!r}, 'w').write(str(g.pid))")
            _t0 = _tg.monotonic()
            try:
                m._chay_gioi_han([sys.executable, "-c", _ma], tran=1000, timeout=2)
            except _sp39.TimeoutExpired:
                pass
            bang(_tg.monotonic() - _t0 < 15, "thu hoi chau giu ong khong co han")
            _pid = int(open(_pf).read())
            _tg.sleep(0.3)
            # r42 → r44 (lượt 41–43): oracle BA trạng thái — chỉ ĐÃ_KẾT_THÚC thoả ca; KHÔNG_ĐO_ĐƯỢC làm ca ĐỎ (không đọc thành "đã chết").
            _tt = _trang_thai_pid(_pid)
            if _tt == "con_song":
                with contextlib.suppress(Exception):
                    os.kill(_pid, 9)
                raise TinHieuChotCa("chau giu ong con song sau thu hoi")
            if _tt != "da_ket_thuc":
                raise TinHieuChotCa(f"KHONG DO DUOC trang thai chau: {_tt}")
    # r42 (lượt 41): lỗi SAU `Popen` (khởi động luồng thứ hai lỗi) cũng đi qua điểm thu hồi chung.
    _popen42, _thread42 = m.subprocess.Popen, _th41.Thread
    _dem42 = [0]

    class _T42(_thread42):
        def start(self):
            _dem42[0] += 1
            if _dem42[0] == 2:
                raise RuntimeError("khong khoi dong duoc luong")
            super().start()
    try:
        m.subprocess.Popen, _P.ra, _P.ngu, _th41.Thread = _P, (lambda: _Ong([])), 0, _T42
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=5)
            raise TinHieuChotCa("loi khoi dong luong bi nuot")
        except ValueError as e:
            # r43 → r44: lỗi VẬN HÀNH quy về ValueError (CLI rc 2) mà vẫn mang NGUYÊN VĂN lỗi gốc và chuỗi `__cause__`.
            bang("khong khoi dong duoc luong" in str(e) and isinstance(e.__cause__, RuntimeError), f"loi goc bi che: {e!r}")
        except RuntimeError as e:
            raise TinHieuChotCa(f"loi van hanh khong quy ve loi nguon (hoac thu hoi che loi goc): {e}") from None
        bang(_P.cu.giet and 5 in _P.cu.cho, f"loi sau Popen khong thu hoi: giet={_P.cu.giet} cho={_P.cu.cho}")
        bang(_P.cu.stdout.dong and _P.cu.stderr.dong, "ong khong luong nao giu chua duoc dong")
        # r44 (lượt 43): NGẮT giữa `start` (luồng chưa bootstrap xong, `join` ném) ⇒ ngắt GIỮ NGUYÊN, không bị lỗi `join` thay.
        _dem42[0] = 0

        class _TB(_thread42):
            def start(self):
                _dem42[0] += 1
                if _dem42[0] == 1:
                    raise KeyboardInterrupt
                super().start()

            def join(self, t=None):
                raise RuntimeError("cannot join thread before it is started")
        _th41.Thread = _TB
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=5)
            raise TinHieuChotCa("ngat bi nuot")
        except KeyboardInterrupt:
            pass
        except RuntimeError as e:
            raise TinHieuChotCa(f"loi join che ngat goc: {e}") from None
        # r45 (lượt 44): lỗi ở CONSTRUCTOR luồng đầu ⇒ cả hai ống (đã ghi sổ ngay sau Popen) vẫn được đóng.

        class _TC(_thread42):
            def __init__(self, *a, **k):
                raise RuntimeError("khong dung duoc luong")
        _th41.Thread = _TC
        try:
            m._chay_gioi_han(["x"], tran=10, timeout=5)
            raise TinHieuChotCa("loi constructor bi nuot")
        except ValueError:
            pass
        bang(_P.cu.stdout.dong and _P.cu.stderr.dong, "ong chua ghi so khi constructor luong loi")
    finally:
        m.subprocess.Popen, _th41.Thread = _popen42, _thread42
    # r38 (lượt 37): bộ chạy `tl extract` đọc ống THEO KHỐI có trần — vượt ⇒ giết tiến trình + ValueError; trong hạn ⇒ trả đủ.
    _ok = m._chay_gioi_han([sys.executable, "-c", "import sys; sys.stdout.write('x' * 1000); sys.stderr.write('e')"], tran=5000)
    bang(_ok.returncode == 0 and _ok.stdout == "x" * 1000 and _ok.stderr == "e", f"chay gioi han sai ket qua: {_ok!r}"[:120])
    for _ong in ("stdout", "stderr"):
        try:
            m._chay_gioi_han([sys.executable, "-c", f"import sys; sys.{_ong}.write('x' * 6000)"], tran=5000, timeout=20)
            raise TinHieuChotCa(f"{_ong} vuot tran khong bi chan")
        except ValueError:
            pass
    try:
        _dai = tach("Điều 3.\n" + "1" * 5000 + ". Hồ sơ là a.")
    except ValueError as e:   # đúng tính chất đang đo: số dài không được làm `int` ném
        raise TinHieuChotCa(f"so khoan qua dai nem ValueError: {str(e)[:60]}") from None
    bang(_dai is None, "so khoan qua dai khong bi chan")
    bang(m.vuot_ngan_sach("Điều 3.\n12345. Hồ sơ là a.") is not None and m.vuot_ngan_sach("Điều 3.\n1234. Hồ sơ là a.") is None,
         "r36: chot so qua dai truoc model sai bien")
    lon = "Điều 3.\nHồ sơ là " + "a" * 400_001 + "."
    bang(m.vuot_ngan_sach(lon) is not None and tach(lon) is None, "nguon vuot ngan sach khong bi chan")
    bang(tach("Điều 3.\nHồ sơ là " + "a" * 1000 + ".") is not None, "nguon trong han bi chan oan")
    _d = _t35.monotonic()
    tach("Điều 3.\nHồ sơ là a" + " " * 40_000 + "b.")
    bang(_t35.monotonic() - _d < 1.0, "dau ket cau quet bac hai")

    def chan(docx, ly_do):
        try:
            m.doc_dieu_cau_truc(docx, 3)
        except ValueError:
            return
        except Exception as e:  # noqa: BLE001
            raise TinHieuChotCa(f"{ly_do}: no {type(e).__name__} thay vi ValueError") from None
        raise TinHieuChotCa(f"{ly_do}: phai bi chan")
    H, A, B = p_docx("Điều 3."), p_docx("Hồ sơ là tài liệu.", 1), p_docx("Dữ liệu là thông tin.", 1)
    sau = "<w:customXml>" * 1500 + p_docx("Điều 3.") + "</w:customXml>" * 1500
    chan(lam_docx(sau, A, B), "cay XML qua sau")
    dai = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%1." + "-" * 70 + "%2)"))
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=dai), "lvlText qua dai")
    # r36: lvlText NGẮN mà nhãn MỞ RỘNG dài (chữ lặp 33 ký tự × 2) ⇒ chốt sau mở rộng.
    mo_rong = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2.%2)", start=833))
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=mo_rong), "nhan mo rong qua dai")
    # r36 (lượt 36): số thứ tự ÂM ở cấp con decimal ⇒ chặn trước khi dựng nhãn.
    am = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "decimal", "%2.", start=-5))
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=am), "so thu tu am")
    # r38 (lượt 37): miền bộ đếm chốt khi CẬP NHẬT — cả cấp bullet (không qua callback `%N`).
    am_b = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "bullet", "-", start=-5))
    chan(lam_docx(H, A, p_docx("tổ chức.", 1, 1), numbering=am_b), "so thu tu am cap bullet")
    # r39 (lượt 38): số entry THẬT của thư mục ZIP đếm TRƯỚC `ZipFile` (stub ném lỗi khác nếu bị gọi); số khai lệch ⇒ chặn.
    _goi5 = lam_docx(H, A, B, them={f"x{i}.xml": "<a/>" for i in range(3)})
    _cu_z, _cu_n = m.zipfile.ZipFile, m._TRAN_MEMBER

    class _ChuaDuocGoi(Exception):   # r41: KHÔNG thuộc nhóm lỗi zipfile được chuẩn hoá — gọi sớm phải lộ ra
        pass

    def _stub(*a, **k):
        raise _ChuaDuocGoi("ZipFile bi goi truoc khi chot so entry")
    m.zipfile.ZipFile, m._TRAN_MEMBER = _stub, 3
    try:
        chan(_goi5, "so entry that vuot tran truoc ZipFile")
    finally:
        m.zipfile.ZipFile, m._TRAN_MEMBER = _cu_z, _cu_n
    _ie = _goi5.rfind(b"PK\x05\x06")
    _lech = _goi5[:_ie + 8] + (1).to_bytes(2, "little") + (1).to_bytes(2, "little") + _goi5[_ie + 12:]
    chan(_lech, "so entry khai lech so that")
    # r40 (lượt 39): locator ZIP64 ở VỊ TRÍ TUYỆT ĐỐI trước EOCD — kể cả khi bản ghi thư mục cuối "che" nó bằng comment (quét CD vẫn qua).
    _g = bytearray(lam_docx(H, A, B))
    _ie = bytes(_g).rfind(b"PK\x05\x06")
    _ic = bytes(_g).rfind(b"PK\x01\x02")
    _cm = int.from_bytes(_g[_ic + 32:_ic + 34], "little") + 20
    _g[_ic + 32:_ic + 34] = _cm.to_bytes(2, "little")
    _g[_ie + 12:_ie + 16] = (int.from_bytes(_g[_ie + 12:_ie + 16], "little") + 20).to_bytes(4, "little")
    _g[_ie:_ie] = b"PK\x06\x07" + bytes(16)
    chan(bytes(_g), "locator ZIP64 che trong comment ban ghi")
    # r41 (lượt 40): locator ZIP64 NGOÀI cửa sổ đuôi (comment EOCD dài) — chốt vị trí tuyệt đối phải chặn TRƯỚC `ZipFile`.
    _g2 = bytearray(_g)
    _ie2 = bytes(_g2).rfind(b"PK\x05\x06")
    _g2[_ie2 + 20:_ie2 + 22] = (65535).to_bytes(2, "little")
    _g2 += b"c" * 65535
    m.zipfile.ZipFile = _stub
    try:
        chan(bytes(_g2), "locator ZIP64 ngoai cua so duoi")
    finally:
        m.zipfile.ZipFile = _cu_z
    # r41 → r43 (lượt 42): CHÍNH SÁCH CODEC trước `ZipFile` — chỉ stored/deflate, không mã hoá. Kiểu nén lạ (99), cờ mã hoá, member
    # ZIP_LZMA đều bị chặn KHI ĐẾM bản ghi thư mục (stub `ZipFile` ném lỗi khác nếu bị gọi).
    import io as _io42
    import zipfile as _zf42
    _goc = lam_docx(H, A, B)
    _cac = []
    for _ten, _vt, _gt in (("kieu nen la", 8, (99).to_bytes(2, "little")), ("member ma hoa", 6, (1).to_bytes(2, "little"))):
        _h = bytearray(_goc)
        for _sig, _lech in ((b"PK\x03\x04", 0), (b"PK\x01\x02", 2)):
            _k = 0
            while True:
                _k = bytes(_h).find(_sig, _k)
                if _k < 0:
                    break
                _h[_k + _vt + _lech:_k + _vt + _lech + 2] = _gt
                _k += 4
        _cac.append((_ten, bytes(_h)))
    _b42 = _io42.BytesIO()
    with _zf42.ZipFile(_b42, "w") as _z:
        _z.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{H}{A}{B}</w:body></w:document>', compress_type=_zf42.ZIP_LZMA)
        _z.writestr("word/numbering.xml", _NUMBERING_CHUAN)
    _cac.append(("member LZMA", _b42.getvalue()))
    m.zipfile.ZipFile = _stub
    try:
        for _ten, _g3 in _cac:
            chan(_g3, f"codec ngoai mien truoc ZipFile ({_ten})")
    finally:
        m.zipfile.ZipFile = _cu_z
    # r43: lỗi ĐỌC stream deflate hỏng (codec trong miền) ⇒ ValueError ở biên đọc member.
    _bd = _io42.BytesIO()
    with _zf42.ZipFile(_bd, "w", compression=_zf42.ZIP_DEFLATED) as _z:
        _z.writestr("word/document.xml", f'<w:document {_WNS}><w:body>{H}{A}{B}</w:body></w:document>' + " " * 4000)
        _z.writestr("word/numbering.xml", _NUMBERING_CHUAN)
    _dh = bytearray(_bd.getvalue())
    _kd = bytes(_dh).find(b"word/document.xml") + len("word/document.xml") + 5
    _dh[_kd:_kd + 30] = b"\xff" * 30
    chan(bytes(_dh), "deflate hong khi doc member")
    # r36 (lượt 36): chuỗi `basedOn` dài dùng chung bởi nhiều đoạn — phân giải có nhớ, không bậc hai.
    _n = 2500
    _st = "".join(f'<w:style w:type="paragraph" w:styleId="S{i}">' + (f'<w:basedOn w:val="S{i - 1}"/>' if i else "") + "</w:style>"
                  for i in range(_n))
    _sty = f'<w:styles {_WNS}>{_st}</w:styles>'
    _d36 = _t35.monotonic()
    chan(lam_docx(H, A, *[p_docx("Dữ liệu.", kieu=f"S{_n - 1}")] * _n, styles=_sty), "doan khong so sau khoan")
    bang(_t35.monotonic() - _d36 < 3.0, "phan giai chuoi basedOn bac hai")
    # r36 (lượt 36): trần byte cả gói đo TRƯỚC khi mở ZIP.
    _cu = m._TRAN_GOI
    m._TRAN_GOI = 100
    try:
        chan(lam_docx(H, A, B), "goi vuot tran byte")
    finally:
        m._TRAN_GOI = _cu
    # r37 (lượt 36, quyết định chủ kho "khai giới hạn"): nhãn điểm số trùng số khoản là giới hạn ĐÃ KHAI, khoá vào `pham_vi_kiem`.
    bang("trung hinh dang so khoan" in m.PHAM_VI_KIEM and "--tep" in m.PHAM_VI_KIEM, "pham_vi_kiem duong tho thieu gioi han nhan so")
    # r36 (lượt 36): tiền kiểm số dài dùng CÙNG quy tắc dòng/BOM với `tach_khoan`.
    for x in ("\ufeff12345. Hồ sơ là a.", "Điều 3.\r12345. Hồ sơ là a.", "Điều 3.\r\n12345. Hồ sơ là a."):
        bang(m.vuot_ngan_sach(x) is not None, f"tien kiem so dai lot: {x!r}")
    bang(tach("Điều 3.\nĐa dạng sinh học là sự phong phú.") == [(None, "Đa dạng sinh học là sự phong phú.")],
         "tu mo bang Đ bi chan oan")
    # r36 (lượt 35): trần SỐ NÚT đo ở parser — hạ trần tạm thời để fixture nhỏ.
    _cu = m._TRAN_NUT_XML
    m._TRAN_NUT_XML = 50
    try:
        chan(lam_docx(H, A, *[p_docx("Dữ liệu là thông tin.", 1)] * 20), "qua nhieu nut XML")
    finally:
        m._TRAN_NUT_XML = _cu
    # r36 (lượt 35): biên tổng đúng — Điều dựng ra ĐÚNG trần được nhận, vượt một ký tự thì chặn.
    _bien = 400_000 - len("Điều 3.") - 1 - len("1. ")
    _doc_hop_le(m, lam_docx(H, p_docx("Hồ sơ là " + "a" * (_bien - len("Hồ sơ là ")), 1)))
    chan(lam_docx(H, p_docx("Hồ sơ là " + "a" * (_bien - len("Hồ sơ là ") + 1), 1)), "Dieu vuot tran mot ky tu")
    chan(lam_docx(H, p_docx("Hồ sơ là " + "a" * 400_001 + ".", 1)), "Dieu docx vuot tran tong chu")
    _doc_hop_le(m, lam_docx(H, A, p_docx("tổ chức.", 1, 1), B))   # đối chứng: điểm tự động trong hạn
    # --- ranh-gioi-ky-tu: đoạn chỉ có khoảng trắng NGOÀI danh sách ở trước tiêu đề / trong vùng / cuối tệp
    W = p_docx("　")
    chan(lam_docx(W, H, A, B), "khoang trang ngoai danh sach truoc tieu de")
    chan(lam_docx(H, W, A, B), "khoang trang ngoai danh sach trong vung")
    chan(lam_docx(H, A, B, W), "khoang trang ngoai danh sach cuoi tep")
    _doc_hop_le(m, lam_docx("<w:p/>", H, A, B))   # đối chứng: đoạn rỗng chỉ có phân cách được phép
    _doc_hop_le(m, lam_docx(H, p_docx("Hồ sơ là tài liệu.", 1, xoa="x　y"), B))   # ký tự ngoài miền trọn trong mẩu đã bỏ

def ca_usage_thieu_truong(m):
    bang(m._usage_sub({"x": {"outputTokens": 3}}) is None, "thieu inputTokens khong duoc bu 0")
    bang(m._usage_sub({"x": {}}) is None, "muc rong khong duoc thanh 4 so 0")


def ca_wp1604_tu_noi(m):
    """#1604: từ nối "là" | "bao gồm" | "gồm" (danh sách cho phép), từ nối SỚM NHẤT ngoài ngoặc; `tu_noi` phải khớp nguồn."""
    vb = ("Điều 3. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\n"
          "1. Hoạt động viễn thông bao gồm đầu tư, kinh doanh dịch vụ.\n"
          "2.\u00a0Hệ thống hạ tầng\u00a0gồm công trình giao thông (sau đây gọi là công trình).\n"
          "3. Thiết bị là thiết bị kỹ thuật, bao gồm phần cứng.\n"
          "4. Văn bản bao\u00a0gồm văn bản giấy.")
    kn = [{"stt": 1, "thuat_ngu": "Hoạt động viễn thông", "tu_noi": "bao gồm", "dinh_nghia": "bao gồm đầu tư, kinh doanh dịch vụ."},
          {"stt": 2, "thuat_ngu": "Hệ thống hạ tầng", "tu_noi": "gồm",
           "dinh_nghia": "công trình giao thông (sau đây gọi là công trình)."},
          {"stt": 3, "thuat_ngu": "Thiết bị", "dinh_nghia": "là thiết bị kỹ thuật, bao gồm phần cứng."},
          {"stt": 4, "thuat_ngu": "Văn bản", "tu_noi": "bao  gồm", "dinh_nghia": "văn bản giấy."}]
    kn = m.chuan_hoa_khai_niem(kn)
    bang(kn[2]["tu_noi"] == "là" and kn[3]["tu_noi"] == "bao gồm", f"tu_noi vang => 'la', khoang trang gop: {kn}")
    lech = m.lech_nguyen_van(kn, vb)
    bang(lech == [], f"khoan 'bao gom'/'gom' (ca NBSP) va 'la ... bao gom' phai dat: {lech}")
    # #1604 r6 (lượt 8 F1): từ nối lặp ở đầu định nghĩa được bỏ ở phép so (một chỗ) — giá trị xuất là bản đã bỏ.
    bang(kn[0]["dinh_nghia"] == "đầu tư, kinh doanh dịch vụ.", f"phai cat tu noi 'bao gom' dau dinh nghia: {kn[0]}")
    sai = [dict(x) for x in kn]
    sai[0]["tu_noi"] = "là"
    sai[2]["tu_noi"] = "bao gồm"
    bang(m.lech_nguyen_van(sai, vb) == [1, 3], f"tu_noi khac nguon phai lech: {m.lech_nguyen_van(sai, vb)}")
    vang = [dict(x) for x in kn]
    del vang[0]["tu_noi"]
    bang(m.lech_nguyen_van(vang, vb) == [1], "tu_noi vang tren khoan 'bao gom' phai lech (vang = 'la')")
    # "bao gồm:" — dấu `:` sau từ nối không thuộc định nghĩa (model giữ nó ⇒ lệch).
    vb2 = "Điều 3.\n1. Thiết bị bao gồm: máy và công cụ."
    kn2 = [{"stt": 1, "thuat_ngu": "Thiết bị", "tu_noi": "bao gồm", "dinh_nghia": ": máy và công cụ."}]
    bang(m.lech_nguyen_van(kn2, vb2) == [1], "dau ':' sau tu noi khong thuoc dinh nghia")
    # Từ nối ngoài danh sách cho phép: giữ nguyên định nghĩa (không cắt), để bộ so chặn.
    la = m.chuan_hoa_khai_niem([{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "được hiểu là", "dinh_nghia": "được hiểu là tài liệu."}])
    bang(m.lech_nguyen_van(la, "Điều 3.\n1. Hồ sơ được hiểu là tài liệu.") == [1] and la[0]["dinh_nghia"] == "được hiểu là tài liệu.",
         f"tu noi ngoai TU_NOI khong duoc cat: {la}")
    # Schema nhận `tu_noi` (chuỗi); vắng vẫn hợp lệ (⇒ "là"), sai kiểu thì dừng.
    try:
        m.kiem_schema({"khai_niem": [{"stt": 1, "thuat_ngu": "X", "tu_noi": "gồm", "dinh_nghia": "y"},
                                     {"stt": 2, "thuat_ngu": "Z", "dinh_nghia": "t"}]}, m.SCHEMA_KHAI_NIEM)
    except m.Dung as e:
        bang(False, f"schema phai nhan tu_noi va cho phep vang: {e}")
    try:
        m.kiem_schema({"khai_niem": [{"stt": 1, "thuat_ngu": "X", "tu_noi": 1, "dinh_nghia": "y"}]}, m.SCHEMA_KHAI_NIEM)
        bang(False, "tu_noi khong phai chuoi phai dung")
    except m.Dung:
        pass


def ca_wp1604_lop_quet(m):
    """#1604: các lớp tìm ra khi quét 558 văn bản kho nền (03-12-2026), chủ kho duyệt sửa cùng packet."""
    H = "Điều 3. Giải thích từ ngữ\nTrong Nghị định này, các từ ngữ dưới đây được hiểu như sau:\n"

    def dat(dong, kn, ly_do):
        vb = H + "\n".join(dong)
        lech = m.lech_nguyen_van(m.chuan_hoa_khai_niem([dict(x) for x in kn]), vb)
        bang(lech == [], f"{ly_do}: {lech} {m.tach_khoan(vb)}")
        return vb
    # Lớp 5: `X: là …`, `X: Là …` — dấu `:` thuộc từ nối; "Là" hoa CHỈ sau `:`.
    vb = dat(["1. Dữ liệu số: là dữ liệu dạng số.", "2. Thu chế độ: Là thu của quỹ."],
             [{"stt": 1, "thuat_ngu": "Dữ liệu số", "tu_noi": "là", "dinh_nghia": "dữ liệu dạng số."},
              {"stt": 2, "thuat_ngu": "Thu chế độ", "tu_noi": "là", "dinh_nghia": "Là thu của quỹ."}], "'X: la' / 'X: La'")
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Dữ liệu số:", "dinh_nghia": "dữ liệu dạng số."},
                            {"stt": 2, "thuat_ngu": "Thu chế độ", "dinh_nghia": "thu của quỹ."}], vb) == [1],
         "dau ':' truoc tu noi khong thuoc thuat ngu")
    bang(m._tu_noi("Hồ sơ Là tài liệu.") is None, "'La' hoa khong sau ':' khong phai tu noi")
    bang(m._tu_noi("Hồ sơ: tài liệu là bản giấy.") is None, "dau ':' khong mo tu noi van chan (luot 4 Q1)")
    # Lớp 6: `bao gồm:` / `, gồm:` mở danh sách.
    dat(["1. Vũ khí quân dụng bao gồm: súng, đạn.", "2. Địa bàn khó khăn, gồm: thôn, xã."],
        [{"stt": 1, "thuat_ngu": "Vũ khí quân dụng", "tu_noi": "bao gồm", "dinh_nghia": "súng, đạn."},
         {"stt": 2, "thuat_ngu": "Địa bàn khó khăn", "tu_noi": "gồm", "dinh_nghia": "thôn, xã."}], "'bao gom:' / ', gom:'")
    # Lớp 4: thuật ngữ trong ĐÚNG MỘT cặp ngoặc kép — model bỏ hay giữ ngoặc đều nhận.
    vb = dat(["1. “Đơn yêu cầu” là đơn đề nghị.", '2. "Hồ sơ gốc" là bản chính.'],
             [{"stt": 1, "thuat_ngu": "Đơn yêu cầu", "dinh_nghia": "đơn đề nghị."},
              {"stt": 2, "thuat_ngu": '"Hồ sơ gốc"', "dinh_nghia": "bản chính."}], "thuat ngu trong ngoac kep")
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "“Đơn yêu cầu", "dinh_nghia": "đơn đề nghị."},
                            {"stt": 2, "thuat_ngu": "Hồ sơ gốc", "dinh_nghia": "bản chính."}], vb) == [1],
         "chi bo TRON mot cap ngoac, khong bo mot nua")
    bang(m._thuat_ngu_nhan("“A” và “B”") == {"“A” và “B”"}, "hai cum trich dan khong duoc bo ngoac ngoai")
    bang(m._thuat_ngu_nhan("“A”") == {"“A”", "A"} and m._thuat_ngu_nhan("“”") == {"“”"}, "cap ngoac kep bao tron")
    bang(m._thuat_ngu_nhan("“Hồ sơ gốc") == {"“Hồ sơ gốc"}, "ngoac mo khong dong khong duoc bo")
    # Lớp 2: câu dẫn biến thể (danh sách cho phép nguyên dòng).
    for cd in ("Trong Nghị định này các từ ngữ dưới đây được hiểu như sau:",
               "Trong Nghị định này, từ ngữ dưới đây được hiểu như sau:",
               "Trong Thông tư này, một số từ ngữ dưới đây được hiểu như sau:",
               "Trong văn bản này, các từ ngữ dưới đây được hiểu như sau:",
               "Trong luật này, các từ ngữ dưới đây được hiểu như sau:",
               "Trong Nghị quyết này, các từ ngữ sau đây được hiểu như sau:"):
        bang(m.tach_khoan(f"Điều 3. Giải thích từ ngữ\n{cd}\n1. Hồ sơ là tài liệu.") == [(1, "Hồ sơ là tài liệu.")],
             f"cau dan bien the bi chan: {cd}")
    bang(m.tach_khoan("Điều 3. Giải thích từ ngữ\nTrong văn bản này, một số từ ngữ được dùng:\n1. Hồ sơ là tài liệu.") is None,
         "cau dan ngoai danh sach van chan")
    # Lớp 3: dấu thanh tách rời ⇒ NFC; dấu tổ hợp không ghép được vẫn bị chặn.
    nfd = "Quy hoa\u0323ch la\u0300 vie\u0302\u0323c."
    bang(m.ky_tu_ngoai_danh_sach(nfd) is not None and m.chuan_nfc(nfd) == "Quy hoạch là việc."
         and m.ky_tu_ngoai_danh_sach(m.chuan_nfc(nfd)) is None, "NFC phai ghep dau thanh tach roi")
    bang(m.ky_tu_ngoai_danh_sach(m.chuan_nfc("Hồ sơ b\u0301")) is not None, "dau to hop khong ghep duoc van bi chan")
    vb_d, _, _ = _doc_hop_le(m, lam_docx(p_docx("Điều 3."), p_docx("Quy hoa\u0323ch la\u0300 vie\u0302\u0323c.", 1)))
    bang("Quy hoạch là việc." in vb_d, f"duong docx phai NFC: {vb_d!r}")
    # Lớp 9: nháy lửng U+2019 giữa hai chữ không phải trích dẫn; đứng rời vẫn mơ hồ.
    bang(not m._dong_mo_ho("Investigator\u2019s Brochure là tài liệu."), "nhay lung giua hai chu bi chan oan")
    bang(m._dong_mo_ho("x \u2019trích\u2019 là y") and m._dong_mo_ho("Investigator\u2019 là y"), "nhay don roi van mo ho")
    # Khoản không có từ nối ⇒ biết trước model.
    bang(m.khoan_khong_tu_noi([(1, "Hồ sơ là tài liệu."), (2, "Tỷ số được tính bằng phép chia.")]) == [2],
         "khoan khong tu noi phai duoc chi ra")


def ca_wp1604_luot1(m):
    """#1604 lượt 1 (lời gọi Codex 1/10): F1 phủ định/ranh giới đầu khoản · F3 rỗng ≠ vắng · F4 tiền kiểm đòi hai vế ·
    F5 các chốt cần đo đúng lý do."""
    H = "Điều 3. Giải thích từ ngữ\nTrong Luật này, các từ ngữ dưới đây được hiểu như sau:\n"
    # F1 (r4, chủ kho chọn sau checkpoint): "gồm"/"bao gồm" chỉ nhận khi là token từ nối DUY NHẤT ngoài ngoặc ở phần đầu.
    for cau in ("Hồ sơ không bao gồm bản sao là hồ sơ gốc.", "Hồ sơ không gồm bản sao là hồ sơ gốc.",
                "Hồ sơ không chỉ bao gồm bản sao là hồ sơ đầy đủ.", "Hồ sơ chưa từng gồm phụ lục là hồ sơ rút gọn.",
                "Phương án bao gồm hoặc loại trừ khoản dự phòng là phương án dự toán.",
                "Hồ sơ vận chuyển hàng không bao gồm tài liệu là bản chính.", "Cụm từ chưa bao gồm là cách diễn đạt.",
                "Hồ sơ gồm tài liệu là bản chính.", "Hồ sơ gồm 1.5 tấn là hàng nặng.",
                "Hồ sơ không bao gồm bản sao do Công ty A. xác nhận là hồ sơ gốc.",
                "Phương án không bao gồm chi phí thẩm định; chỉ tính chi phí vận chuyển là phương án dự toán.",
                "Hồ sơ không gồm: Là tài liệu.", "Hồ sơ gồm tài liệu: Là bản chính.", "Hồ sơ gồm tài liệu,là bản chính.",
                "Bội chi bao gồm A và B. Bội chi là phần thiếu.", "Hồ sơ gồm A; B là bản chính.",
                "Hồ sơ gồm A, B và C\nlà bản chính."):
        bang(m._tu_noi(cau) is None, f"tu noi mo ho phai None: {cau}")
        vb = H + "1. " + cau
        bang(m.chot_truoc_model(vb) is not None, f"mo ho phai chan truoc model: {cau}")
        if m.tach_khoan(vb):
            bang("[1]" in m.chot_truoc_model(vb), f"mo ho phai neu so khoan: {cau}")
        _g = re.search(r"\s(bao\s)?gồm:?\s", cau)
        sai = [{"stt": 1, "thuat_ngu": cau[:_g.start()], "tu_noi": "bao gồm" if _g.group(1) else "gồm",
                "dinh_nghia": cau[_g.end():]}]
        bang(m.lech_nguyen_van(sai, vb) == ([1] if m.tach_khoan(vb) else [0]),
             f"tach tai 'gom' cua khoan mo ho phai lech: {cau} {m.lech_nguyen_van(sai, vb)}")
    for cau, tu in (("Hồ sơ vận chuyển hàng không gồm giấy phép và vận đơn.", "gồm"), ("Hồ sơ không là tài liệu.", "là"),
                    ("Hồ sơ gồm hồ sơ việc làm.", "gồm"), ("Vũ khí bao gồm: súng, đạn.", "bao gồm"),
                    ("Thiết bị là thiết bị kỹ thuật, bao gồm phần cứng.", "là"),
                    ("Hệ thống gồm công trình (sau đây gọi là công trình).", "gồm")):
        _mt = m._tu_noi(cau)
        bang(_mt is not None and _mt.group("tu") == tu, f"tu noi phai la {tu!r}: {cau}")
    # F1b: phần đầu khoản "gồm" vẫn soi nhãn điểm sau từ nối (không lỏng hơn trước #1604).
    bang(m._mo_dau_nhieu_ve("Nhóm gồm a. Hồ sơ là tài liệu."), "nhan diem sau 'gom' van mo nhieu ve")
    bang(m._tu_noi("Nhóm gồm a. hồ sơ và tài liệu.") is not None and m._mo_dau_nhieu_ve("Nhóm gồm a. hồ sơ và tài liệu."),
         "'gom' (token duy nhat) khong khep phan dau: nhan diem sau no van bi soi")
    bang(not m._mo_dau_nhieu_ve("Hồ sơ là a. tài liệu."), "'la' van khep phan dau nhu truoc")
    # Lượt 2 F3: dạng mới `X: Là`, `X: là`, `X,là` không khép phần đầu — nhãn điểm sau đó vẫn bị soi.
    for cau in ("Nhóm hồ sơ: Là a. Hồ sơ là tài liệu.", "Nhóm hồ sơ: là a. Hồ sơ là tài liệu.", "Nhóm hồ sơ,là a. Hồ sơ là tài liệu."):
        bang(m._mo_dau_nhieu_ve(cau) and m.tach_khoan(H + "1. " + cau) is None, f"dang moi khong duoc khep phan dau: {cau}")
    bang(m.tach_khoan(H + "1. Thu chế độ: Là thu của quỹ.") == [(1, "Thu chế độ: Là thu của quỹ.")], "dang ': La' dung van qua")
    # Lượt 3 F3: hậu tố `là:` cũng không khép phần đầu.
    bang(m._mo_dau_nhieu_ve("Nhóm hồ sơ là: a. Hồ sơ là tài liệu.") and not m._mo_dau_nhieu_ve("Nhóm hồ sơ là: tài liệu."),
         "hau to 'la:' khong khep phan dau")
    # Lượt 3 F4: nhãn điểm không phải nội dung của vế phải.
    bang(m.khoan_khong_tu_noi([(1, "Hồ sơ bao gồm:\na) .", "Hồ sơ bao gồm:"), (2, "Hồ sơ bao gồm:\na) tài liệu.", "Hồ sơ bao gồm:"),
                               (3, "Hồ sơ bao gồm:\na) 1,5.", "Hồ sơ bao gồm:"), (4, "Hồ sơ bao gồm:\na) :\nb) ?", "Hồ sơ bao gồm:")])
         == [1, 4], "diem chi co nhan va dau cau la ve thieu")
    # Lượt 2 F4: vế chỉ gồm dấu câu là vế thiếu.
    bang(m.khoan_khong_tu_noi([(1, "Hồ sơ gồm :"), (2, ", : gồm hồ sơ."), (3, "Hồ sơ gồm: ."), (4, "Hồ sơ gồm 3."),
                               (5, "Hồ sơ gồm: :")]) == [1, 2, 3, 5], "ve chi co dau cau phai bi chi ra")
    # F3: chuỗi rỗng khai tường minh KHÔNG thành "là"; vắng/null thì là "là".
    vb = H + "1. Hồ sơ là tài liệu."
    kn = m.chuan_hoa_khai_niem([{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "", "dinh_nghia": "tài liệu."}])
    bang(kn[0]["tu_noi"] == "" and m.lech_nguyen_van(kn, vb) == [1], f"tu_noi rong phai lech: {kn}")
    for k in ({"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."},
              {"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": None, "dinh_nghia": "tài liệu."}):
        bang(m.lech_nguyen_van(m.chuan_hoa_khai_niem([k]), vb) == [], f"vang/null => 'la': {k}")
    # F5: chữ hoa trong tu_noi được hạ ở chuẩn hoá.
    kh = m.chuan_hoa_khai_niem([{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "BAO GỒM", "dinh_nghia": "bao gồm tài liệu."}])
    bang(kh[0]["tu_noi"] == "bao gồm" and m.lech_nguyen_van(kh, "Điều 3.\n1. Hồ sơ bao gồm tài liệu.") == []
         and kh[0]["dinh_nghia"] == "tài liệu.",
         f"tu_noi hoa phai ha: {kh}")
    # F4: tiền kiểm đòi HAI VẾ, đúng phép của bộ so.
    bang(m.khoan_khong_tu_noi([(1, "là tài liệu."), (2, "Hồ sơ là tài liệu."), (3, "Hồ sơ gồm:")]) == [1, 3],
         "khoan thieu mot ve phai bi chi ra truoc model")
    bang(m.khoan_khong_tu_noi([(1, "Hồ sơ bao gồm:\na) bản chính;", "Hồ sơ bao gồm:")]) == [],
         "khoan 'bao gom:' co diem con khong duoc chan oan")
    # F5: thứ tự — từ nối SỚM NHẤT thắng.
    _mg = m._tu_noi("Hồ sơ là tài liệu gồm bản chính.")
    bang(_mg is not None and _mg.group("tu") == "là", "tu noi som nhat 'la' phai thang")
    # Lượt 2 F5: chốt trước model (logic CLI) đo bằng tín hiệu của ca này.
    bang(m.chot_truoc_model("Điều 3.\n1. Hồ sơ là tài liệu:\na) văn bản;") is not None
         and "ranh gioi khoan" in m.chot_truoc_model("Điều 3.\n1. Hồ sơ là tài liệu:\na) văn bản;"), "ranh gioi khong xac dinh phai chan")
    bang(m.chot_truoc_model(H + "1. Hồ sơ là tài liệu.\n2. Tỷ số được tính bằng phép chia.") is not None
         and "[2]" in m.chot_truoc_model(H + "1. Hồ sơ là tài liệu.\n2. Tỷ số được tính bằng phép chia."), "khoan khong tu noi phai chan")
    bang(m.chot_truoc_model(H + "1. Hồ sơ là tài liệu.") is None, "khoan dung khong duoc chan")
    bang(m.chot_truoc_model("bất kỳ", [(1, "Hồ sơ là tài liệu.")]) is None
         and m.chot_truoc_model("bất kỳ", [(1, "là tài liệu.")]) is not None, "khoan tu cau truc dung thay van ban")
    # F5: ngoặc kép bao khoảng trắng — không thêm nhãn rỗng.
    bang(m._thuat_ngu_nhan("“ ”") == {"“ ”"}, f"ruot trang khong thanh nhan: {m._thuat_ngu_nhan('“ ”')}")
    # F5: nháy lửng phải có chữ ở CẢ HAI bên.
    bang(m.tach_khoan("Điều 3.\n1. Hồ sơ là ’tài liệu.") is None, "nhay ’ khong co chu ben trai van mo ho")
    # Lượt 4 F1 (#1604 r5): vế phải của khoản .docx đo trên CHỮ điểm đọc từ cấu trúc, không đoán ngược nhãn bằng `_RE_DIEM`.
    # Nhãn sinh không dấu (`%2`), nhãn ghép cấp (`%1%2)`) + điểm toàn dấu câu ⇒ thiếu vế; điểm chỉ có giá trị số ⇒ đủ vế.
    for _lt, _diem, _thieu in (("%2", "?", [1]), ("%1%2)", "?", [1]), ("%2)", "1.5.", []), ("%2)", "?", [1]),
                               ("%2)", "1,5.", []), ("%2", "1.5.", [])):
        for _dau in ("Hồ sơ bao gồm:", "Hồ sơ là"):
            _nums = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", _lt))
            try:
                _, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(_dau, 1), p_docx(_diem, 1, 1),
                                                     numbering=_nums), 3)
            except ValueError as e:
                raise TinHieuChotCa(f"docx {_lt!r} {_diem!r} bi chan oan: {e}") from None
            bang(m.khoan_khong_tu_noi(_k) == _thieu,
                 f"lvlText {_lt!r} diem {_diem!r} dau {_dau!r}: khoan thieu ve {m.khoan_khong_tu_noi(_k)} != {_thieu}")
            bang((m.chot_truoc_model("bất kỳ", _k) is None) == (not _thieu), f"chot truoc model lech {_lt!r} {_diem!r}")


def ca_wp1604_luot5(m):
    """#1604 r5 (lượt 5 F2, chủ kho chọn sau checkpoint): bước chuẩn bị văn bản trước model gom về `van_ban_truoc_model` —
    mỗi bước có đột biến riêng chết tại đây; token từ nối trong cụm trích dẫn không được đếm."""
    import unicodedata as _ud
    nfd = _ud.normalize("NFD", "Hồ sơ là tài liệu.")
    bang(nfd != "Hồ sơ là tài liệu.", "fixture NFD phai khac NFC")
    vb, loi = m.van_ban_truoc_model("Điều 3. Giải thích từ ngữ\n1. " + nfd)
    bang(loi is None and vb == "Điều 3. Giải thích từ ngữ\n1. Hồ sơ là tài liệu.", f"than NFD phai thanh NFC va dat: {vb!r} {loi!r}")
    bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Hồ sơ", "dinh_nghia": "tài liệu."}], vb) == [], "van ban NFC tra ve phai so dat")
    bang(m.van_ban_truoc_model("")[1] == "van ban rong", f"van ban rong phai chan: {m.van_ban_truoc_model('')!r}")
    _la = m.van_ban_truoc_model("Điều 3.\n1. Hồ sơ là tài\u200b liệu.")[1]
    bang(_la is not None and "khong doc an toan" in _la, f"ky tu ngoai danh sach (duong tho) phai chan: {_la!r}")
    # Lượt 6 F3: ngân sách đọc đo RIÊNG (toàn ký tự cho phép) — lý do phải là vượt trần, không phải lý do của tầng sau.
    # Lượt 7 F1: prompt và bộ so dùng CÙNG ranh giới khi từ nối mới nằm trong thuật ngữ bọc ngoặc kép.
    bang("NGOÀI cụm trong ngoặc kép" in m.HE_THONG_KHAI_NIEM, "prompt phai bo qua tu noi trong ngoac kep nhu bo so")
    for _tu, _q in (("gồm", "“”"), ("bao gồm", '""')):
        _vb = f"Điều 3.\n1. {_q[0]}Danh mục {_tu} bản sao{_q[1]} là bộ hồ sơ."
        bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": f"Danh mục {_tu} bản sao", "tu_noi": "là", "dinh_nghia": "bộ hồ sơ."}], _vb) == []
             and m.lech_nguyen_van([{"stt": 1, "thuat_ngu": f"{_q[0]}Danh mục", "tu_noi": _tu,
                                     "dinh_nghia": f"bản sao{_q[1]} là bộ hồ sơ."}], _vb) == [1], f"ranh gioi trong ngoac kep: {_vb!r}")
    # Lượt 7 F2: chữ "Là" thật ở đầu định nghĩa không bị cắt; từ nối lặp viết thường vẫn được bỏ.
    _vb = "Điều 3.\n1. Tên tiết mục là Là ai?"
    for _dn in ("Là ai?", "là Là ai?"):
        _kh = m.chuan_hoa_khai_niem([{"stt": 1, "thuat_ngu": "Tên tiết mục", "dinh_nghia": _dn}])
        _l = m.lech_nguyen_van(_kh, _vb)
        bang(_l == [] and _kh[0]["dinh_nghia"] == "Là ai?", f"cat nham dau dinh nghia: {_dn!r} -> {_l} {_kh}")
    # Lượt 8 F1: bỏ từ nối lặp ĐÚNG MỘT lần, ở MỘT chỗ (phép so) — hai tiền tố lặp hay phần còn lại sai đều lệch; chữ thật
    # mở đầu định nghĩa (sau `: Là`) không bị chuẩn hoá cắt trước khi so.
    for _src, _tu, _dn, _mong in (("Hồ sơ là tài liệu.", "là", "là Là tài liệu.", [1]), ("Hồ sơ là tài liệu.", "là", "là là tài liệu.", [1]),
                                  ("Hồ sơ gồm tài liệu.", "gồm", "gồm gồm tài liệu.", [1]),
                                  ("Hồ sơ bao gồm tài liệu.", "bao gồm", "bao gồm Bao Gồm tài liệu.", [1]),
                                  ("Hồ sơ là tài liệu.", "là", "là bản sao.", [1]),
                                  ("Hồ sơ gồm tài liệu.", "gồm", "Gồm tài liệu.", []),
                                  ("Hồ sơ bao gồm tài liệu.", "bao gồm", "BAO GỒM tài liệu.", []),
                                  ("Tên tiết mục: Là là ai?", "là", "là ai?", [])):
        _kh = m.chuan_hoa_khai_niem([{"stt": 1, "thuat_ngu": _src.split(":")[0].split(f" {_tu} ")[0], "tu_noi": _tu, "dinh_nghia": _dn}])
        _l = m.lech_nguyen_van(_kh, "Điều 3.\n1. " + _src)
        bang(_l == _mong, f"Tu noi {_tu!r}, dau dinh nghia {_dn!r}: lech {_l} != {_mong}")
        if not _mong:
            _xuat = "là ai?" if _src.startswith("Tên tiết mục") else "tài liệu."
            bang(_kh[0]["dinh_nghia"] == _xuat, f"gia tri xuat sai: {_kh} != {_xuat!r}")
    # Lượt 8 F2: vế trái của khoản .docx chỉ là một nhãn điểm gõ tay ⇒ thiếu vế (chặn trước model); thuật ngữ ngắn `A` vẫn đạt.
    for _ve, _thieu in (("a.", [1]), ("(a)", [1]), ("aa.", [1]), ("a.a.", [1]), ("A", [])):
        for _tu in ("gồm", "bao gồm"):
            _, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(f"{_ve} {_tu} tài liệu.", 1)), 3)
            bang(m.khoan_khong_tu_noi(_k) == _thieu, f"ve trai {_ve!r} {_tu!r}: {m.khoan_khong_tu_noi(_k)} != {_thieu}")
    # Lượt 7 F3: tab giữa "bao" và "gồm" vẫn là từ nối "bao gồm" (khoảng trắng bất kỳ, §2.1).
    _vb = "Điều 3.\n1. Hồ sơ bao\tgồm tài liệu."
    bang((m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "bao gồm", "dinh_nghia": "tài liệu."}], _vb),
          m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Hồ sơ bao", "tu_noi": "gồm", "dinh_nghia": "tài liệu."}], _vb)) == ([], [1]),
         "tab giua 'bao' va 'gom' phai la tu noi 'bao gom'")
    _ns = m.van_ban_truoc_model("Điều 3.\n1. Hồ sơ là " + "t" * 400_000 + ".")[1]
    bang(_ns is not None and "vuot tran" in _ns, f"vuot ngan sach phai chan dung ly do: {(_ns or '')[:120]!r}")
    # Đường cấu trúc .docx: chốt ký tự không áp lên văn bản (ranh giới từ cấu trúc), chỉ còn chốt hai vế trên khoản.
    bang(m.van_ban_truoc_model("Điều 3.\n1. Hồ sơ là tài\u200b liệu.", [(1, "Hồ sơ là tài liệu.")])[1] is None,
         "duong cau truc khong ap chot ky tu len van ban")
    _k = m.van_ban_truoc_model("Điều 3.\n1. Hồ sơ là tài liệu.\n2. Tỷ số được tính bằng phép chia.")[1]
    bang(_k is not None and "[2]" in _k, f"khoan khong tu noi phai chan truoc model: {_k!r}")
    bang(m.so_dieu_tu_tieu_de("Đie\u0302\u0300u 3. Giải thích từ ngữ") == "3", "tieu de NFD phai doc duoc so Dieu")
    # Lượt 5 F2 ý 2: token trong cụm trích dẫn (nháy cong lẫn thẳng) không tính vào phép đếm token duy nhất.
    for _cau in ("Hồ sơ gồm mục mang tên “là bản chính”.", 'Hồ sơ gồm mục mang tên "là bản chính".'):
        bang(m._dem_ung_vien(_cau) == 1, f"token trong trich dan bi dem: {_cau!r} -> {m._dem_ung_vien(_cau)}")
        _dn = _cau[len("Hồ sơ gồm "):]
        bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "gồm", "dinh_nghia": _dn}], "Điều 3.\n1. " + _cau) == [],
             f"khoan gom co 'la' trong trich dan phai dat: {_cau!r}")


def ca_wp1604_luot9(m):
    """#1604 r7 (lượt 9, chủ kho bảo xử lý): F1 — vế trái là GIÁ TRỊ số (`-3`, `(1.5)`) trên khoản .docx không bị coi là nhãn;
    nhãn thật (`a.`, `(1)`, `1.`) vẫn chặn. F2 — nháy lửng U+2019 trong tên (`O’Là`, `G’Gồm`) không tạo token từ nối giả;
    hai token thật vẫn chặn."""
    for _ve, _dn in (("-3", "mức nhiệt âm ba độ C."), ("(1.5)", "số hiệu của công thức thứ năm."), ("+2", "mức tăng hai bậc."),
                     ("(1,5)", "hệ số điều chỉnh.")):
        for _tu in ("là", "gồm", "bao gồm"):
            _vb, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(f"{_ve} {_tu} {_dn}", 1)), 3)
            bang(m.van_ban_truoc_model(_vb, _k)[1] is None, f"gia tri so {_ve!r} {_tu!r} bi chan: {m.van_ban_truoc_model(_vb, _k)[1]!r}")
            _kn = [{"stt": 1, "thuat_ngu": _ve, "tu_noi": _tu, "dinh_nghia": _dn}]
            bang(m.lech_nguyen_van(_kn, _vb, _k) == [], f"gia tri so {_ve!r} {_tu!r} phai so dat")
    for _ve in ("(1)", "1.", "1)", "-3."):
        bang(m._chi_nhan(_ve), f"nhan so {_ve!r} phai van la nhan")
    for _ve in ("a.", "-", "(a)"):
        _, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(f"{_ve} gồm tài liệu.", 1)), 3)
        bang(m.khoan_khong_tu_noi(_k) == [1], f"nhan {_ve!r} phai van chan: {m.khoan_khong_tu_noi(_k)}")
    for _tu, _ten in (("gồm", "O\u2019Là"), ("bao gồm", "G\u2019Gồm"), ("gồm", "D\u2019là")):
        _dn = f"tài liệu mang tên {_ten}."
        _than = f"Danh mục {_tu} {_dn}"
        _vb = "Điều 3.\n1. " + _than
        bang(m._dem_ung_vien(_than) == 1, f"nhay lung tao token gia: {_than!r} -> {m._dem_ung_vien(_than)}")
        bang(m.van_ban_truoc_model(_vb)[1] is None, f"nhay lung bi chan truoc model: {m.van_ban_truoc_model(_vb)[1]!r}")
        bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Danh mục", "tu_noi": _tu, "dinh_nghia": _dn}], _vb) == [],
             f"nhay lung phai so dat: {_than!r}")
    # Đối chứng: hai token thật, nháy đứng rời, token sát dấu phẩy — vẫn đếm 2.
    for _than in ("Danh mục gồm tài liệu, là mẫu lưu.", "Danh mục gồm tài liệu \u2019 là mẫu lưu.",
                  "Danh mục gồm tài liệu O\u2019 là mẫu.", "Danh mục gồm tài liệu \u2019là mẫu.", "Danh mục gồm tài liệu,là mẫu."):
        bang(m._dem_ung_vien(_than) == 2, f"doi chung hai token: {_than!r} -> {m._dem_ung_vien(_than)}")
    # Lượt 10 F1: nhãn nhiều cấp `(1.1.2)` không phải giá trị số — vẫn chặn trên .docx cấp 0 qua ba từ nối; `(-1.5)` vẫn đạt.
    for _ve, _thieu in (("(1.1.2)", [1]), ("(1.2.3.4)", [1]), ("(-1.1.2)", [1]), ("(-1.5)", [])):
        for _tu in ("là", "gồm", "bao gồm"):
            _, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(f"{_ve} {_tu} tài liệu.", 1)), 3)
            bang(m.khoan_khong_tu_noi(_k) == _thieu, f"ve trai {_ve!r} {_tu!r}: {m.khoan_khong_tu_noi(_k)} != {_thieu}")
    # Lượt 10 F2: "bao gồm" dính sau dấu ngoài §2.1 không được tách ở hậu tố "gồm"; dấu được phép và "bao" tách rời vẫn đạt.
    for _than in ("Hồ sơ (mẫu A)bao gồm: tài liệu.", "Hồ sơ;bao gồm tài liệu.", "Hồ sơ “mẫu”bao gồm tài liệu."):
        _vb = "Điều 3.\n1. " + _than
        bang(m.van_ban_truoc_model(_vb)[1] is not None, f"hau to 'gom' cua 'bao gom' phai chan: {_than!r}")
        bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": _than.split("bao")[0] + "bao", "tu_noi": "gồm", "dinh_nghia": "tài liệu."}],
                               _vb) == [1], f"tach giua cum 'bao gom' khong duoc dat: {_than!r}")
    for _than, _tn, _tu in (("Hồ sơ (mẫu bao) gồm tài liệu.", "Hồ sơ (mẫu bao)", "gồm"), ("Hồ sơ bao, gồm tài liệu.", "Hồ sơ bao", "gồm"),
                            ("Hồ sơ:bao gồm tài liệu.", "Hồ sơ", "bao gồm")):
        bang(m.lech_nguyen_van([{"stt": 1, "thuat_ngu": _tn, "tu_noi": _tu, "dinh_nghia": "tài liệu."}], "Điều 3.\n1. " + _than) == [],
             f"doi chung 'bao' tach roi / dau hop le phai dat: {_than!r}")
    # Lượt 11 F1: nhãn nhiều cấp THIẾU dấu kết (`1.1.2`, `1-1-2`, `1.2.3.4`) là nhãn — chặn trên .docx cấp 0; số nguyên trần
    # `3` và các giá trị số vẫn đạt.
    for _ve, _thieu in (("1.1.2", [1]), ("1-1-2", [1]), ("1.2.3.4", [1]), ("3", []), ("1.5", [])):
        for _tu in ("là", "gồm", "bao gồm"):
            _, _k = m.doc_dieu_cau_truc(lam_docx(p_docx("Điều 3."), p_docx(f"{_ve} {_tu} tài liệu.", 1)), 3)
            bang(m.khoan_khong_tu_noi(_k) == _thieu, f"ve trai {_ve!r} {_tu!r}: {m.khoan_khong_tu_noi(_k)} != {_thieu}")
    # Lượt 11 F2: chốt hậu tố dùng cùng quy tắc `_RE_LA` — `Bao` hoa và `O’bao` (nháy lửng thuộc từ) không phải chữ "bao" của cụm.
    for _ten in ("Danh mục O\u2019bao", "Danh mục Ánh Bao", "Danh mục D\u2019bao"):
        _vb = f"Điều 3.\n1. {_ten} gồm tài liệu."
        bang(m.van_ban_truoc_model(_vb)[1] is None
             and m.lech_nguyen_van([{"stt": 1, "thuat_ngu": _ten, "tu_noi": "gồm", "dinh_nghia": "tài liệu."}], _vb) == [],
             f"ten ket bang 'bao' bi chan nham: {_ten!r}")
    bang(m.van_ban_truoc_model("Điều 3.\n1. Hồ sơ \u2019bao gồm tài liệu.")[1] is not None, "nhay roi truoc 'bao gom' van phai chan")
    # Lượt 10 F3: `,bao gồm` viết liền — nhận đúng cụm ghép, bản tách `…,bao | gồm` lệch.
    _vb = "Điều 3.\n1. Dữ liệu số,bao gồm: tài liệu."
    bang((m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Dữ liệu số", "tu_noi": "bao gồm", "dinh_nghia": "tài liệu."}], _vb),
          m.lech_nguyen_van([{"stt": 1, "thuat_ngu": "Dữ liệu số,bao", "tu_noi": "gồm", "dinh_nghia": "tài liệu."}], _vb)) == ([], [1]),
         "',bao gom' viet lien phai la tu noi ghep")


CA = [ca_r35_lop_loi, ca_api_dat, ca_mac_dinh_sub_truoc, ca_uu_tien_bien_tl, ca_thieu_key_chuyen_sub, ca_het_credit_402_chuyen_sub,
      ca_400_khac_thi_dung, ca_ket_noi_chuyen_duong, ca_sub_loi_sau_khoi_chay_thi_dung, ca_sub_go_key_va_cat_ngu_canh,
      ca_sub_sai_model_thi_dung, ca_het_duong, ca_tu_choi_thi_dung, ca_schema_sai_thi_dung,
      ca_lech_nguyen_van, ca_chuan_hoa_chu_la, ca_tach_sai_cho, ca_khong_in_key,
      ca_thu_tu, ca_thu_tu_hieu_luc_va_luu, ca_tep_hong_fail_closed, ca_lay_dieu_qua_extract,
      ca_dinh_nghia_bi_cat, ca_bo_khoan_va_mang_rong, ca_trao_so, ca_khoan_co_so_va_diem_dat,
      ca_sub_het_luot_schema_thi_dung, ca_sub_thieu_dau_duong_khong_nhan, ca_sub_dinh_tuyen_nha_cung_cap,
      ca_qua_tai_chuyen_duong, ca_co_rong_va_symlink_dut, ca_extract_cham_tran,
      ca_nguon_mo_ho_thi_khong_dat, ca_so_khoan_nguon_va_dang_so, ca_tach_tai_la_dau_tien, ca_khoan_mat_so_co_diem_dat,
      ca_bom_tieu_de, ca_sub_stop_reason_va_kieu, ca_sub_xac_thuc_tai_khoan, ca_cap_co_ranh_gioi, ca_504_uu_tien_ma,
      ca_ngoac_goi_tat, ca_tron_co_so_va_mat_so, ca_khoan_bao_gom_bi_chan, ca_auth_sai_kieu,
      ca_usage_thieu_truong, ca_ranh_gioi_luot4, ca_sau_khoi_chay_khong_chuyen, ca_nguon_mo_ho_luot8, ca_wp1514, ca_wp1514_luot2, ca_wp1514_luot3, ca_wp1514_luot4, ca_wp1514_luot5, ca_wp1514_luot6, ca_wp1514_luot7, ca_wp1514_luot9, ca_cau_truc_docx_dat, ca_cau_truc_docx_chan, ca_cau_truc_docx_bang, ca_cau_truc_docx_diem_gach,
      ca_cau_truc_docx_abstract_id, ca_cau_truc_docx_numbering_ten_khac, ca_cau_truc_docx_rels_part_chinh,
      ca_wp1604_tu_noi, ca_wp1604_lop_quet, ca_wp1604_luot1, ca_wp1604_luot5, ca_wp1604_luot9]

# (tên, (chuỗi gốc, chuỗi thay), ca đích PHẢI đỏ bằng TinHieuChotCa)

DOT_BIEN = [
    # #1604: mỗi chốt từ nối một đột biến.
    ('wp1604_bo_bao_gom', ('|bao\\s+gồm|gồm)', '|gồm)'), 'ca_wp1604_tu_noi'),
    ('wp1604_bo_gom', ('|bao\\s+gồm|gồm)', '|bao\\s+gồm)'), 'ca_wp1604_tu_noi'),
    ('wp1604_bao_gom_mot_dau_cach', ('|bao\\s+gồm|gồm)', '|bao gồm|gồm)'), 'ca_wp1604_tu_noi'),
    ('wp1604_khong_so_tu_noi', (' and tu == tu_nguon', ''), 'ca_wp1604_tu_noi'),
    ('wp1604_vang_khong_phai_la', ('    return "là" if v is None else', '    return "bao gồm" if v is None else'), 'ca_wp1604_tu_noi'),
    # Lượt 1 (lời gọi 1/10) F1–F5: mỗi chốt một đột biến.
    ('wp1604_l1_rong_thanh_mac_dinh', ('"là" if v is None else', '"là" if not v else'), 'ca_wp1604_luot1'),
    ('wp1604_l1_tu_noi_khai_khong_ha', ('else " ".join(str(v).split()).lower()', 'else " ".join(str(v).split())'), 'ca_wp1604_luot1'),
    ('wp1604_l1_mo_dau_gom_khep', ('m and m.group("tu") == "là" and m.group(0)', 'm and m.group(0)'), 'ca_wp1604_luot1'),
    # Lượt 2 (lời gọi 2/10) F1/F3/F4/F5/F6: mỗi chốt một đột biến.
    # r4 (sau checkpoint lượt 3): mỗi chốt một đột biến.
    ('wp1604_l3_bo_duy_nhat', ('and _dem_ung_vien(dau) != 1', 'and False'), 'ca_wp1604_luot1'),
    ('wp1604_l3_duy_nhat_ca_la', ('if m.group("tu").lower() != "là" and _dem_ung_vien', 'if _dem_ung_vien'), 'ca_wp1604_luot1'),
    ('wp1604_l3_dem_trong_ngoac', ('" " if trong else ("x"', '("x"'), 'ca_wp1604_luot1'),
    ('wp1604_l3_dem_phan_biet_hoa', (', re.IGNORECASE)\n\n\ndef _dem_ung_vien', ')\n\n\ndef _dem_ung_vien'), 'ca_wp1604_luot1'),
    ('wp1604_l3_dem_khong_bien_tu', ('r"(?<!\\w)(?:là|gồm)(?!\\w)"', 'r"(?:là|gồm)"'), 'ca_wp1604_luot1'),
    ('wp1604_l3_mo_dau_hau_to', (' and not m.group(0).rstrip().endswith(":")', ''), 'ca_wp1604_luot1'),
    ('wp1604_l3_nhan_diem_la_noi_dung', ('ln.strip()[_RE_DIEM.match(ln.strip()).end():] if _RE_DIEM.match(ln.strip()) else ln', 'ln'), 'ca_wp1604_luot1'),
    ('wp1604_l2_mo_dau_dang_moi', (' and m.group(0)[:1] not in ":,"', ''), 'ca_wp1604_luot1'),
    ('wp1604_l2_mo_dau_bo_phay', ('m.group(0)[:1] not in ":,"', 'm.group(0)[:1] not in ":"'), 'ca_wp1604_luot1'),
    ('wp1604_l2_ve_trai_dau_cau', ('any(c.isalnum() for c in tn) and any', 'bool(tn) and any'), 'ca_wp1604_luot1'),
    ('wp1604_l2_ve_phai_dau_cau', ('for c in tn) and any(c.isalnum() for c in dn_nd)', 'for c in tn) and bool(dn)'), 'ca_wp1604_luot1'),
    ('wp1604_l2_chot_bo_ranh_gioi', ('    if not ds:\n        return ("khong xac dinh', '    if not ds:\n        return None\n        return ("khong xac dinh'), 'ca_wp1604_luot1'),
    ('wp1604_l2_chot_bo_thieu', ('    thieu = khoan_khong_tu_noi(ds)\n', '    thieu = []\n'), 'ca_wp1604_luot1'),
    ('wp1604_l2_chot_bo_khoan_ct', ('    ds = khoan if khoan is not None else tach_khoan(van_ban)', '    ds = tach_khoan(van_ban)'), 'ca_wp1604_luot1'),
    ('wp1604_l1_tien_kiem_chi_tu_noi', ('    return [i + 1 for i, k in enumerate(khoan) if not _hai_ve(k)]', '    return [i + 1 for i, k in enumerate(khoan) if not _tu_noi(k[2] if len(k) > 2 else k[1])]'), 'ca_wp1604_luot1'),
    ('wp1604_l1_nhay_lung_chi_phai', ('ln[i - 1].isalpha() and ln[i + 1].isalpha()', 'ln[i + 1].isalpha()'), 'ca_wp1604_luot1'),
    ('wp1604_khong_cat_tu_noi', ('                        k["dinh_nghia"] = k["dinh_nghia"].strip()[_m.end():].lstrip()\n', ''), 'ca_wp1604_tu_noi'),
    ('wp1604_cat_ngoai_danh_sach', ('                if dn != dn_nguon and tu in TU_NOI:', '                if dn != dn_nguon:'), 'ca_wp1604_tu_noi'),
    ('wp1604_schema_thieu_tu_noi', ('                               "tu_noi": {"type": "string"}, "dinh_nghia"', '                               "dinh_nghia"'), 'ca_wp1604_tu_noi'),
    ('wp1604_schema_tu_noi_khong_kieu', ('"tu_noi": {"type": "string"}', '"tu_noi": {}'), 'ca_wp1604_tu_noi'),
    ('wp1604_hai_cham_truoc_bo', ('(?:(?P<hc>:)[^\\S\\n]*|,[^\\S\\n]*|^|\\s)', '(?:(?P<hc>(?!)):|,[^\\S\\n]*|^|\\s)'), 'ca_wp1604_lop_quet'),
    ('wp1604_phay_truoc_bo', ('|,[^\\S\\n]*|^|\\s)', '|^|\\s)'), 'ca_wp1604_lop_quet'),
    ('wp1604_la_hoa_moi_noi', ('(?(hc)Là|(?!))', 'Là'), 'ca_wp1604_lop_quet'),
    ('wp1604_hai_cham_sau_bo', ('|gồm):?(?:\\s|$)")', '|gồm)(?:\\s|$)")'), 'ca_wp1604_lop_quet'),
    ('wp1604_chot_hai_cham_truoc_tu_noi', ('        # #1604: xét từ nối TRƯỚC chốt `:`', '        if c == ":":\n            return None\n        # #1604: xét từ nối TRƯỚC chốt `:`'), 'ca_wp1604_lop_quet'),
    ('wp1604_tu_noi_phan_biet_hoa', ('tu_nguon = " ".join(m.group("tu").split()).lower()', 'tu_nguon = " ".join(m.group("tu").split())'), 'ca_wp1604_lop_quet'),
    ('wp1604_thuat_ngu_khong_bo_ngoac', ('    nhan = {tn_nguon}\n', '    return {tn_nguon}\n'), 'ca_wp1604_lop_quet'),
    ('wp1604_ngoac_ruot_con_ngoac', (' and not any(q in ruot for q in \'"\\u201c\\u201d\')', ''), 'ca_wp1604_lop_quet'),
    ('wp1604_ngoac_ruot_rong', ('            if ruot.strip() and not any', '            if not any'), 'ca_wp1604_luot1'),
    ('wp1604_ngoac_mot_nua', ('tn_nguon.startswith(mo) and tn_nguon.endswith(dong)', 'tn_nguon.startswith(mo)'), 'ca_wp1604_lop_quet'),
    ('wp1604_cau_dan_khong_phay', ('|văn bản) này,? "', '|văn bản) này, "'), 'ca_wp1604_lop_quet'),
    ('wp1604_cau_dan_bat_buoc_cac', ('    r"(?:(?:các|những|một số) )?(?:từ ngữ', '    r"(?:các|những|một số) (?:từ ngữ'), 'ca_wp1604_lop_quet'),
    ('wp1604_cau_dan_khong_van_ban', ('|Quyết định|văn bản) này', '|Quyết định) này'), 'ca_wp1604_lop_quet'),
    ('wp1604_khong_nfc', ('    return unicodedata.normalize("NFC", str(van_ban))', '    return str(van_ban)'), 'ca_wp1604_lop_quet'),
    ('wp1604_docx_khong_nfc', ('    tho = chuan_nfc("".join(kq["phan"]))', '    tho = "".join(kq["phan"])'), 'ca_wp1604_lop_quet'),
    ('wp1604_nhay_lung_bo', ('        if c == "\\u2019" and _nhay_lung(ln, i):\n            continue', '        pass'), 'ca_wp1604_lop_quet'),
    ('wp1604_nhay_lung_mot_ben', ('ln[i - 1].isalpha() and ln[i + 1].isalpha()', 'ln[i - 1].isalpha()'), 'ca_wp1604_lop_quet'),
    ('wp1604_khoan_khong_tu_noi_rong', ('    return [i + 1 for i, k in enumerate(khoan) if not _hai_ve(k)]', '    return []'), 'ca_wp1604_lop_quet'),
    ('wp1604_vang_khong_gop', ('else " ".join(str(v).split()).lower()', 'else str(v).lower()'), 'ca_wp1604_tu_noi'),
    ('wp1525_thu_hoi_khong_dong_ong', ('        buoc(f"dong ong {ten}", muc["ong"].close)', '        pass'), 'ca_r35_lop_loi'),
    # r45 (lượt 44): hợp đồng vòng đời bộ chạy extract — mỗi chốt một đột biến.
    ('wp1525_so_ong_sau_popen', [('        so["out"]["ong"], so["err"]["ong"] = p.stdout, p.stderr', '        pass'),
                                  ('        so[ten]["luong"] = threading.Thread(target=doc, args=(ten,), daemon=True, name=f"doc-{ten}")',
                                   '        so[ten]["luong"] = threading.Thread(target=doc, args=(ten,), daemon=True, name=f"doc-{ten}")\n        so[ten]["ong"] = p.stdout if ten == "out" else p.stderr')],
     'ca_r35_lop_loi'),
    ('wp1525_thu_hoi_dong_khi_reader_giu', ('            if not muc["xong"]:\n                bao_cao.append(f"luong doc {ten} con giu ong', '            if False:\n                bao_cao.append(f"luong doc {ten} con giu ong'), 'ca_r35_lop_loi'),
    ('wp1525_loi_doc_mat_cause', ('{type(loi[0]).__name__}: {loi[0]}") from loi[0]', '{type(loi[0]).__name__}") from None'), 'ca_r35_lop_loi'),
    ('wp1525_thu_hoi_nuot_loi', ('            bao_cao.append(f"{ten}: {type(e).__name__}")\n            return None', '            return None'), 'ca_r35_lop_loi'),
    ('wp1525_thu_hoi_bao_process_lookup', ('        except ProcessLookupError:\n            return None   # đã biến mất', '        except ZeroDivisionError:\n            return None   # đã biến mất'), 'ca_r35_lop_loi'),
    # r44 (lượt 43): mỗi chốt một đột biến.
    ('wp1525_extract_khong_quy_loi_van_hanh', ('        if isinstance(e, (RuntimeError, OSError)):', '        if False:'), 'ca_r35_lop_loi'),
    ('wp1525_extract_bo_bao_cao_thu_hoi', ('        if bao_cao and hasattr(e, "add_note"):', '        if False:'), 'ca_r35_lop_loi'),
    # r43 (lượt 42): mỗi chốt một đột biến.
    ('wp1525_trang_thai_nhay_trong_ngoac', ("        elif c == '\"':\n            trich = '\"'\n        elif c == \"\\u201c\":\n            trich = \"\\u201d\"\n    yield", "        elif c == '\"' and not sau:\n            trich = '\"'\n        elif c == \"\\u201c\":\n            trich = \"\\u201d\"\n    yield"), 'ca_r35_lop_loi'),
    ('wp1525_mo_ho_bo_trang_thai_cuoi', ('            return sau != 0 or trich is not None   # trạng thái CUỐI', '            return False   # trạng thái CUỐI'), 'ca_nguon_mo_ho_luot8'),
    ('wp1525_zip_chinh_sach_codec', ('        if int.from_bytes(h[10:12], "little") not in (0, 8) or int.from_bytes(h[8:10], "little") & 1:', '        if False:'), 'ca_r35_lop_loi'),
    ('wp1525_zip_ma_hoa_khong_chan', ('not in (0, 8) or int.from_bytes(h[8:10], "little") & 1:', 'not in (0, 8):'), 'ca_r35_lop_loi'),
    ('wp1525_zip_doc_khong_bien', ('        with _bien_zip(f"doc {ten}"):\n            return doc_gioi_han(z, ten)', '        return doc_gioi_han(z, ten)'), 'ca_r35_lop_loi'),
    # r42 (lượt 41): mỗi chốt một đột biến.
    ('wp1525_nv_khong_dung_tu_noi', ('    het = m.start() if m and m.group("tu") == "là" and m.group(0)[:1] not in ":," and not m.group(0).rstrip().endswith(":") else len(t)', '    het = len(t)'), 'ca_r35_lop_loi'),
    ('wp1525_nv_ngoac_dau_khong_tinh', ('                nhom_dau, sau_tt = not co_tu, 0', '                nhom_dau, sau_tt = False, 0'), 'ca_r35_lop_loi'),
    ('wp1525_nv_trich_khong_soi', ('                sau_tt = max(0, sau_tt - 1)\n            elif _la_dau_ket(t, i) and cuoi > i:\n                return True', '                sau_tt = max(0, sau_tt - 1)'), 'ca_r35_lop_loi'),
    ('wp1525_nv_trich_ngoac_le', ('                if not sau_tt and cuoi > i:', '                if False:'), 'ca_r35_lop_loi'),
    ('wp1525_nv_gach_dinh_chu', ('        return ke == "" or ke.isspace() or ke in _DEM_NGANG or ke in _MO_NHIEU_VE', '        return True'), 'ca_r35_lop_loi'),
    ('wp1525_nv_trang_thai_rieng', ('    for i, c, sau, trich, _ in _quet_trang_thai(t):\n        if i >= het:', '    for i, c, sau, trich, _ in ((k, x, 0, None, None) for k, x in enumerate(t)):\n        if i >= het:'), 'ca_r35_lop_loi'),
    ('wp1525_extract_loi_sau_popen', ('    except BaseException as e:\n        bao_cao = _thu_hoi(p, so)', '    except ZeroDivisionError as e:\n        bao_cao = _thu_hoi(p, so)'), 'ca_r35_lop_loi'),
    ('wp1525_extract_nhan_qua_han', ('    if time.monotonic() > han:\n        # r40', '    if False:\n        # r40'), 'ca_r35_lop_loi'),
    *([('wp1525_extract_khong_giet_nhom', ('        buoc("killpg", lambda: os.killpg(p.pid, signal.SIGKILL))', '        pass'), 'ca_r35_lop_loi')]
      if os.name != "nt" else []),   # chốt nhóm POSIX: ca đích chỉ đo được trên POSIX — trên Windows không có mutant không đo được
    # r41 (lượt 40): mỗi chốt một đột biến.
    ('wp1525_zip64_cua_so_cu', ('        co_loc = fh.read(4) == b"PK\\x06\\x07"', '        co_loc = i >= 20 and b[i - 20:i - 16] == b"PK\\x06\\x07"'), 'ca_r35_lop_loi'),
    ('wp1525_extract_join_khong_kep', ('            t.join(min(0.05, con_lai()))', '            t.join(0.05)'), 'ca_r35_lop_loi'),
    ('wp1525_extract_wait_vo_han', ('    p.wait(timeout=con_lai())', '    p.wait()'), 'ca_r35_lop_loi'),
    ('wp1525_extract_nuot_loi_doc', ('            loi.append(e)', '            pass'), 'ca_r35_lop_loi'),
    ('wp1525_extract_doc_khoi_lon', ('                k = muc["ong"].read1(min(65536, con))', '                k = muc["ong"].read1(65536)'), 'ca_r35_lop_loi'),
    ('wp1525_extract_thu_hoi_vo_han', ('    buoc("wait", lambda: p.wait(timeout=5))', '    buoc("wait", lambda: p.wait())'), 'ca_r35_lop_loi'),
    ('wp1525_zip64_loc_trong_cua_so', ('        co_loc = fh.read(4) == b"PK\\x06\\x07"', '        co_loc = False'), 'ca_r35_lop_loi'),
    ('wp1525_zip_tin_so_khai', ('    if vt != vt_eocd or n != n_khai:', '    if vt != vt_eocd:'), 'ca_r35_lop_loi'),
    ('wp1525_zip_dem_sau_zipfile', ('        n_entry = _dem_entry_zip(fh, co)\n        if n_entry > _TRAN_MEMBER:', '        n_entry = 0\n        if n_entry > _TRAN_MEMBER:'), 'ca_r35_lop_loi'),
    ('wp1525_pham_vi_bo_nhieu_ve', ("""                "dong co phan mo dau dang nhan diem nhieu ve (vd 'ab c.', 'Ban a)', '(Ho so)') bi TU CHOI ca Dieu — "\n""", ""), 'ca_r35_lop_loi'),
    ('wp1525_nhieu_ve_bo_chot', ('    if _mo_dau_nhieu_ve(ln[m.end() if m else 0:]):', '    if False:'), 'ca_r35_lop_loi'),
    ('wp1525_extract_khong_tran', ('                if con <= 0:\n                    vuot.append(ten)', '                if False:\n                    vuot.append(ten)'), 'ca_r35_lop_loi'),
    ('wp1525_pham_vi_bo_gioi_han', ("""                "diem danh so dang 'N.' 'N)' '(N)' trung hinh dang so khoan — co the bi nhan thanh khoan rieng; "\n""", ""), 'ca_r35_lop_loi'),
    # r36 (§2.38): danh sách cho phép đầu dòng — mỗi điều kiện một đột biến riêng.
    ('wp1525_cho_phep_bo_chot', ('    loai = [dau_dong_cho_phep(ln) for ln in dong]', '    loai = [dau_dong_cho_phep(ln) or ("than",) for ln in dong]'), 'ca_r35_lop_loi'),
    ('wp1525_cho_phep_moi_chu_ascii', ('    co_dau = any(c not in _CHU_PH for c in tu)', '    co_dau = True'), 'ca_r35_lop_loi'),
    ('wp1525_cho_phep_bo_chu_lap', ('    if not co_dau and (len(tu) < 2 or tu == tu[0] * len(tu)):', '    if not co_dau and len(tu) < 2:'), 'ca_r35_lop_loi'),
    ('wp1525_cho_phep_bo_tu_sau', ('    if k == j or k >= len(ln) or not ln[k].isalnum():', '    if k == j or k >= len(ln):'), 'ca_r35_lop_loi'),
    ('wp1525_cho_phep_so_khong_tran', [('% (_TRAN_CHU_SO, _TRAN_CHU_SO))', '% (9999, 9999))'),
                                       ('    if any(_RE_SO_QUA_DAI.match(', '    if False and any(_RE_SO_QUA_DAI.match(')], 'ca_r35_lop_loi'),
    # r35 (lượt 34): mỗi chốt của ba lớp một đột biến riêng.
    ('wp1525_ngan_sach_bo', ('    if vuot_ngan_sach(s):\n        return None   # r35', '    if False:\n        return None   # r35'), 'ca_r35_lop_loi'),
    ('wp1525_ket_cau_regex', ("""    s = str(txt)\n    i = len(s)\n    while i and""", """    s = re.sub(r'[\\s)"\\u201d]+$', "", str(txt))\n    i = len(s)\n    while False and"""), 'ca_r35_lop_loi'),
    ('wp1525_xml_sau_bo', ('                if tt["sau"] > _TRAN_SAU_XML:', '                if False:'), 'ca_r35_lop_loi'),
    ('wp1525_xml_nut_bo', ('                if tt["nut"] > _TRAN_NUT_XML:', '                if False:'), 'ca_r35_lop_loi'),
    ('wp1525_nhan_dai_bo', ('        if dai[0] > _TRAN_NHAN:', '        if False:'), 'ca_r35_lop_loi'),
    ('wp1525_nhan_so_am', [('        if n < 0:\n            raise ValueError(f"so thu tu am', '        if False:\n            raise ValueError(f"so thu tu am'),
                           ('                if dem[il] > _TRAN_SO or dem[il] < 0:', '                if dem[il] > _TRAN_SO:')], 'ca_r35_lop_loi'),
    ('wp1525_dem_am_cap_bullet', ('                if dem[il] > _TRAN_SO or dem[il] < 0:', '                if dem[il] > _TRAN_SO:'), 'ca_r35_lop_loi'),
    ('wp1525_tong_docx_bo', [('        if con[0] < 0:', '        if False:'),
                             ('    if sum(len(d["chu"]) for d in vung) > _TRAN_VAN_BAN:', '    if False:')], 'ca_r35_lop_loi'),
    ('wp1525_tong_docx_thua_mot', ('    con = [_TRAN_VAN_BAN - len(tieu_de)]', '    con = [_TRAN_VAN_BAN - len(tieu_de) - 1]'), 'ca_r35_lop_loi'),
    ('wp1525_style_khong_nho', ('    while sid and sid in loai and (sid, chi_so, gop) not in nho:', '    nho = {}\n    while sid and sid in loai and (sid, chi_so, gop) not in nho:'), 'ca_r35_lop_loi'),
    ('wp1525_goi_khong_tran', ('    if co > _TRAN_GOI:', '    if False:'), 'ca_r35_lop_loi'),
    ('wp1525_ngan_sach_khong_bom', ('for ln in _bo_mot_bom(s).splitlines()):', 'for ln in s.split("\\n")):'), 'ca_r35_lop_loi'),
    ('wp1525_ngan_sach_so_bo', ('    if any(_RE_SO_QUA_DAI.match(', '    if False and any(_RE_SO_QUA_DAI.match('), 'ca_r35_lop_loi'),
    # wp1514 lượt 2 (A1/A2/A3/A4).
    ('wp1514_l2_cau_dan_bo_tu_noi', ('elif i_dong == 0 and _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):', 'elif i_dong == 0 and " ".join(ln.split()).endswith("được hiểu như sau:"):'), 'ca_wp1514_luot2'),
    ("wp1514_l2_cham_phay_ket_cau", ('_DAU_CAU_KET = frozenset(".!?")', '_DAU_CAU_KET = frozenset(".;!?")'), "ca_wp1514_luot2"),
    ("wp1514_l2_hai_cham_ket_cau", ('_DAU_CAU_KET = frozenset(".!?")', '_DAU_CAU_KET = frozenset(".!?:")'), "ca_wp1514"),
    ("wp1514_l2_bo_so_noi_dong", ("    if any(_RE_SO_NOI_DONG.search(txt) for _, txt in khoan):\n        return None", "    if False:\n        return None"), "ca_wp1514_luot2"),
    ('wp1514_l2_so_noi_dong_nhan_thap_phan', ('_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?![\\d\\n]|$)")', '_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?![\\n]|$)")'), 'ca_wp1514_luot2'),
    # r3 (lượt 3 C1/C2).
    ("wp1514_l3_tieu_de_chi_do_la", ('        if not _RE_TIEU_DE_TRON.match(" ".join(dong[0].split())):\n', '        if _RE_LA.search(dong[0]):\n'), "ca_wp1514_luot3"),
    # r4 (lượt 4 D1/D3).
    ('wp1514_l4_chi_cach_ascii', ('_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?![\\d\\n]|$)")', '_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?=[ \\t])")'), 'ca_wp1514_luot4'),
    # r5 (lượt 5 E1/E2).
    ('wp1514_l5_so_dinh_than', ('_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?![\\d\\n]|$)")', '_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?=[^\\S\\n])")'), 'ca_wp1514_luot5'),
    ('wp1514_l5_cau_dan_nhieu_hai_cham', ('elif i_dong == 0 and _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):', 'elif i_dong == 0 and " ".join(ln.split()).endswith("được hiểu như sau:") and not re.search(r"(?<!\\w)là(?!\\w)", ln):'), 'ca_wp1514_luot5'),
    ('wp1514_l5_cau_dan_la_trong_ngoac', ('elif i_dong == 0 and _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):', 'elif i_dong == 0 and " ".join(ln.split()).endswith("được hiểu như sau:") and ln.count(":") == 1:'), 'ca_wp1514_luot5'),
    # r6 (lượt 6 F1/F2).
    ('wp1514_l6_so_lieu_ke_dang_sau', ('_RE_SO_NOI_DONG = re.compile(r"(?<![\\w.,])(?:\\(\\d+\\)|\\d+[^\\S\\n]*[.)])(?![\\d\\n]|$)")', '_RE_SO_NOI_DONG = re.compile(r"(?:^|[^\\S\\n])\\(?\\d+[.)](?=[^\\S\\n]|[^\\W\\d_])")'), 'ca_wp1514_luot6'),
    ('wp1514_l6_cau_dan_mo_rong_chu_ngu', ('r"(?:Trong|Tại) (?:Luật|luật|Bộ luật|Pháp lệnh|Nghị định|Nghị quyết|Thông tư|Thông tư liên tịch|Quyết định|văn bản) này,? "', 'r".*"'), 'ca_wp1514_luot6'),
    # #1525: đường cấu trúc .docx — mỗi chốt một đột biến.
    ('wp1525_nhan_bang', ('    if any(d["loai"] != "p" or d["trong_bang"] for d in doan):', '    if False:'), 'ca_cau_truc_docx_bang'),
    ('wp1525_bo_qua_sdt', ('            else:\n                yield from _doan_trong(nd, trong_bang)\n', '            else:\n                pass\n'), 'ca_cau_truc_docx_dat'),
    ('wp1525_customxmlpr_la', ('"commentRangeEnd", "customXmlPr", "sdtPr", "sdtEndPr",', '"commentRangeEnd", "sdtPr", "sdtEndPr",'), 'ca_cau_truc_docx_dat'),
    ('wp1525_khoi_la_bo_qua', ('        elif ten not in _KHOI_BO_QUA:\n            yield ("la", el, trong_bang)', '        elif False:\n            yield ("la", el, trong_bang)'), 'ca_cau_truc_docx_chan'),
    ('wp1525_noi_dung_truoc_tieu_de', ('    if not re_dau.match(doan[i0]["chu"]):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_tieu_de_danh_so', ('        raise ValueError("doan tieu de Dieu duoc danh so tu dong")', '        pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_tieu_de_ngat_mem', ('    if doan[i0]["ngat"]:\n', '    if False:\n'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_tieu_de_dinh_than', ('    if not _RE_TIEU_DE_TRON.match(doan[i0]["chu"]):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_tieu_de_la', ('    if doan[i0]["la"]:\n', '    if False:\n'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_phan_tu_la_vung', ('    if any(d["la"] for d in vung):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_phan_tu_la', ('                la_run = True   # B4', '                pass   # B4'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_ngat_mem_vung', ('    if any(d["ngat"] for d in vung):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_doan_so_rong', ('    if any(d["so"] is not None and not d["chu"] for d in vung):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_style_trong_dieu', ('    if any(d["so_tu_style"] for d in vung):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_qua_style_danh_so', ('    nid, il = _theo_kieu(kieu, psid, 1), _theo_kieu(kieu, psid, 2)', '    nid, il = None, None'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_khong_danh_so', ('        raise ValueError(f"Dieu {dieu} khong co doan danh so tu dong', '        raise IndexError(f"Dieu {dieu} khong co doan danh so tu dong'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_so_go_tay', ('        if _RE_SO_GO_TAY_DOCX.match(chu):', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_so_go_tay_nuot_thap_phan', ('|\\(?\\d+[^\\S\\n]*[.)](?!\\d))")', '|\\(?\\d+[^\\S\\n]*[.)])")'), 'ca_cau_truc_docx_dat'),
    # r16 (lượt 15 R1–R3): mỗi chốt một đột biến.
    ('wp1525_ngoac_kin_theo_thap_phan', ('r"^(?:\\(\\s*\\d+\\s*\\)|', 'r"^(?:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_tu_choi_ky_tu_la_docx', ('        if la:   # r16', '        if False:   # r16'), 'ca_cau_truc_docx_chan'),
    # r17 (lượt 16 S1/S2): danh sách cho phép, kiểm trên chữ GỐC.
    ('wp1525_cho_phep_moi_chu_cai', ('        if c not in _KY_TU_CHO_PHEP and not', '        if not c.isalpha() and c not in _KY_TU_CHO_PHEP and not'), 'ca_cau_truc_docx_chan'),
    ('wp1525_lvltext_khoang_trang_rong', ('[.)(\\-– ])+", txt)', '[.)(\\-–\\s])+", txt)'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bom_nhieu_lan', ('    return s[1:] if s.startswith("\\ufeff") else s', '    return s.lstrip("\\ufeff")'), 'ca_khoan_mat_so_co_diem_dat'),
    # r20 (lượt 19 V1/V2/V4).
    ('wp1525_extract_bo_markup_strict', ('str(dieu), "--markup-strict", *them]', 'str(dieu), *them]'), 'ca_khoan_mat_so_co_diem_dat'),
    ('wp1525_bo_chan_numpr_mac_dinh', ('    if kieu.get("#numPr_mac_dinh"):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_numpr_mac_dinh_qua_rong', ('/{_W}pPr/{_W}numPr") is not None', '/{_W}pPr") is not None'), 'ca_cau_truc_docx_dat'),
    # r34 (lượt 33 J1/J2): dải chữ phẳng + dấu kết.
    # r33 (lượt 32 I1/I2).
    ('wp1525_pstyle_dut_khong_chan', ('"la": ps is not None and loai_kieu.get(psid) != "paragraph",', '"la": False,'), 'ca_cau_truc_docx_chan'),
    ('wp1525_pstyle_chi_kiem_co_mat', ('"la": ps is not None and loai_kieu.get(psid) != "paragraph",', '"la": ps is not None and psid not in kieu,'), 'ca_cau_truc_docx_chan'),
    ('wp1525_style_tra_khoa_noi_bo', ('    loai = kieu.get("#loai", {})   # r33 (lượt 32 I1)', '    loai = {k: 1 for k in kieu if k != ""}   # r33 (lượt 32 I1)'), 'ca_cau_truc_docx_chan'),
    # r30 (lượt 29 F1/F2) → r31 (lượt 30 G1/G2).
    ('wp1525_mac_dinh_loai_tho', ('        if (st.get(_W + "type") or "paragraph") == "paragraph" and', '        if st.get(_W + "type") == "paragraph" and'), 'ca_cau_truc_docx_dat'),
    ('wp1525_style_id_noi_bo', ('        if not st.get(_W + "styleId") or st.get(_W + "styleId").startswith("#"):', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_rstyle_sai_loai', ('                kq["la"] = True   # r31', '                pass   # r31'), 'ca_cau_truc_docx_chan'),
    ('wp1525_basedon_doi_loai', ('        if goc_sid in loai and loai[goc_sid] != ten_loai:', '        if False:'), 'ca_cau_truc_docx_chan'),
    # r29 (lượt 28 E1): tiền tố dấu của nhãn.
    # r28 (lượt 27 D1): ngữ pháp nhãn nhiều thành phần — mỗi nhánh một đột biến.
    # r27 (lượt 26 C1/C2).
    ('wp1525_la_ghi_truoc_gach', ('                la_run = True   # B4', '                kq["la"] = True   # B4'), 'ca_cau_truc_docx_dat'),
    # r26 (lượt 25 B1–B3): mỗi nhánh ngữ pháp nhãn một đột biến; trạng thái ngắt; `xml:space` đặt lại / ruột / delText.
    ('wp1525_chu_sau_ngat_trang', ('                if sau_trang and chu.strip():', '                if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ngat_ghi_truoc_gach', ('                    ngat_mem = True', '                    kq["ngat"] = True'), 'ca_cau_truc_docx_dat'),
    ('wp1525_trang_ghi_truoc_gach', ('                    sau_trang = True   # r8', '                    kq["sau_ngat_trang"] = sau_trang = True   # r8'), 'ca_cau_truc_docx_dat'),
    ('wp1525_xml_space_dinh', ('        gia = el.get(_XML_SPACE, gia)', '        gia = "preserve" if gia == "preserve" else el.get(_XML_SPACE, gia)'), 'ca_cau_truc_docx_dat'),
    ('wp1525_ruot_doc_text_tho', ('                phan.append(_chu_t(e))   # r25', '                phan.append(e.text or "")   # r25'), 'ca_cau_truc_docx_dat'),
    ('wp1525_deltext_lac_text_tho', ('                if _chu_t(c) and not _chu_t(c).strip():   # r25 (lượt 24 A1): theo `xml:space` hiệu lực\n                    chu_run.append(_chu_t(c))', '                if c.text and not c.text.strip():\n                    chu_run.append(c.text)'), 'ca_cau_truc_docx_dat'),
    # r25 (lượt 24 A1/A2).
    ('wp1525_bo_xml_space', ('    return s if id(e) in _GIU_TRANG["tap"] else s.strip(" \\t\\r\\n")', '    return s'), 'ca_cau_truc_docx_dat'),
    ('wp1525_xml_space_khong_ke_thua', ('        gia = el.get(_XML_SPACE, gia)', '        gia = el.get(_XML_SPACE, "default")'), 'ca_cau_truc_docx_dat'),
    # r24 (lượt 23 Z1–Z4).
    ('wp1525_ruot_ky_hieu_la_trang', ('            else:\n                phan.append("\\x00")\n    return "".join(phan)', '            else:\n                pass\n    return "".join(phan)'), 'ca_cau_truc_docx_dat'),
    ('wp1525_zip_trung_ten', ('        if len(_ten) != len(set(_ten)):', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_sdtpr_khong_don_tri', ('"sdt": ("sdtPr", "sdtEndPr", "sdtContent")', '"sdt": ("sdtEndPr", "sdtContent")'), 'ca_cau_truc_docx_chan'),
    ('wp1525_sdtendpr_khong_don_tri', ('"sdt": ("sdtPr", "sdtEndPr", "sdtContent")', '"sdt": ("sdtPr", "sdtContent")'), 'ca_cau_truc_docx_chan'),
    # r23 (lượt 22 Y1/Y2/Y3): mỗi nhánh ngữ pháp nhãn một đột biến.
    ('wp1525_gach_doc_ruot_rieng', ('            ruot = _ruot_bi_bo(r)   # r23', '            ruot = "".join(chu_run)   # r23'), 'ca_cau_truc_docx_dat'),
    ('wp1525_sdt_nhan_con_la', ('    return all(c.tag in (_W + "sdtPr", _W + "sdtEndPr", _W + "sdtContent") for c in el)', '    return True'), 'ca_cau_truc_docx_chan'),
    ('wp1525_style_trung_ghi_de', ('        if st.get(_W + "styleId") in kq:   # r23', '        if False:   # r23'), 'ca_cau_truc_docx_chan'),
    ('wp1525_body_khong_don_tri', ('"document": ("body",), ', ''), 'ca_cau_truc_docx_chan'),
    # r22 (lượt 21 X1/X2/X3).
    ('wp1525_ruot_bo_tab_khong_la_cach', ('            elif ten in ("tab", "ptab", "br", "cr"):\n                phan.append(" ")', '            elif False:\n                phan.append(" ")'), 'ca_cau_truc_docx_dat'),
    ('wp1525_deltext_lac_bo_cach', ('                if _chu_t(c) and not _chu_t(c).strip():', '                if False:'), 'ca_cau_truc_docx_dat'),
    ('wp1525_bo_don_tri_document', ('    _kiem_don_tri(goc_cay, _DON_TRI_DOCUMENT, "document")', '    pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_don_tri_styles', ('    _kiem_don_tri(goc, _DON_TRI_STYLES, "styles")', '    pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_don_tri_lvl', ('            if any(len(lvl.findall(_W + t)) > 1 for t in _DON_TRI_LVL):', '            if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_don_tri_num', ('        if len(num.findall(_W + "abstractNumId")) > 1:', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_don_tri_lvl_nem_ngay', ('                loi = loi or f"cap {il}: truong don tri khai nhieu lan"', '                raise ValueError("x")'), 'ca_cau_truc_docx_dat'),
    # r21 (lượt 20 W2/W4/W5).
    ('wp1525_gach_bo_ca_khoang_trang', ('            if ruot and not ruot.strip():\n                kq["phan"].append(ruot)\n            return', '            return'), 'ca_cau_truc_docx_dat'),
    ('wp1525_del_bo_ca_khoang_trang', ('                if ruot and not ruot.strip():\n                    kq["phan"].append(ruot)\n                continue', '                continue'), 'ca_cau_truc_docx_dat'),
    ('wp1525_lvl_trung_ghi_de', ('            if il in muc:   # r20→r21', '            if False:   # r20→r21'), 'ca_cau_truc_docx_chan'),
    ('wp1525_override_trung_ghi_de', ('            if il in da_ov:   # r21', '            if False:   # r21'), 'ca_cau_truc_docx_chan'),
    # r19 (lượt 18 U1): số mũ ngoài danh sách cho phép.
    ('wp1525_nhan_so_mu', ('    ds |= set("đĐ\\u00a0\\t“”‘’–—…«»§°±×÷≤≥€₫‰•·№")', '    ds |= set("đĐ\\u00a0\\t“”‘’–—…«»§°±×÷≤≥€₫‰•·№¹²³")'), 'ca_cau_truc_docx_chan'),
    ('wp1525_extract_strip_chung', ('    return out.split(dau, 1)[1].strip(" \\t\\r\\n"), p.stderr or ""', '    return out.split(dau, 1)[1].strip(), p.stderr or ""'), 'ca_khoan_mat_so_co_diem_dat'),
    ('wp1525_kiem_ky_tu_khong_bo_bom', ('    return _ky_tu_la(_bo_mot_bom(van_ban), xuong_dong=True)', '    return _ky_tu_la(str(van_ban), xuong_dong=True)'), 'ca_khoan_mat_so_co_diem_dat'),
    ('wp1525_tho_kiem_sau_tach_dong', ('    if _ky_tu_la(s, xuong_dong=True):', '    if any(_ky_tu_la(ln) for ln in s.splitlines()):'), 'ca_khoan_mat_so_co_diem_dat'),
    ('wp1525_docx_kiem_sau_gop', ('"ky_tu_la": _ky_tu_la(tho)', '"ky_tu_la": _ky_tu_la(_gon_doan(tho))'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ky_tu_sau_i0', ('    for d in doan:\n        # r17 (lượt 16 S2) → r35', '    for d in [x for x in doan if x["chu"] or x["so"] is not None or x["la"]]:\n        # r17 (lượt 16 S2) → r35'), 'ca_r35_lop_loi'),
    ('wp1525_tho_bo_tu_choi_ky_tu_la', ('    if _ky_tu_la(s, xuong_dong=True):', '    if False:'), 'ca_khoan_mat_so_co_diem_dat'),
    ('wp1525_gop_danh_sach_khac', ('            raise ValueError("doan danh so khong thuoc danh sach khoan (hoac cap con truoc khoan dau)")', '            khoan[-1][1] += "\\n" + chu'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_lien_tuc', ('    if [so for so, *_ in khoan] != list(range(1, len(khoan) + 1)):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_chu_cap_khoan', ('    if fmt0 != "decimal" or not re.fullmatch', '    if False and not re.fullmatch'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_nhan_khoan_tu_do', (' or not re.fullmatch(rf"%{cap0 + 1}[.)]", txt0):', ':'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_qua_loi_danh_sach', ('        if dn["loi"]:\n', '        if False:\n'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_lvlrestart', ('            if lvl.find(_W + "lvlRestart") is not None or _bat_ooxml(lvl.find(_W + "isLgl")):', '            if _bat_ooxml(lvl.find(_W + "isLgl")):'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_islgl', ('            if lvl.find(_W + "lvlRestart") is not None or _bat_ooxml(lvl.find(_W + "isLgl")):', '            if lvl.find(_W + "lvlRestart") is not None:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_lvl_pstyle', ('            if lvl.find(_W + "pStyle") is not None:', '            if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_numstylelink', ('        if an.find(_W + "numStyleLink") is not None:', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_stylelink', ('        if an.find(_W + "styleLink") is not None:', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_restart_section', ('            loi = "abstractNum restartNumberingAfterBreak (danh so lai sau ngat section) khong ho tro"   # r5 (lượt 4 D2)', '            pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_fmt_cap_con', ('    if fmt not in ("decimal", "lowerLetter", "upperLetter"):\n        raise ValueError(f"numFmt {fmt!r} khong ho tro")', '    if False:\n        raise ValueError(f"numFmt {fmt!r} khong ho tro")'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_qua_override_la', ('                loi = loi or f"lvlOverride cap {il} ngoai startOverride"\n', ''), 'ca_cau_truc_docx_chan'),
    ('wp1525_ilvl_ngoai_mien', ('            if not 0 <= il <= 8:   # r6 (lượt 5 E6): miền cấp OOXML 0–8', '            if False:   # r6 (lượt 5 E6): miền cấp OOXML 0–8'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ilvl_override_ngoai_mien', ('                loi = loi or f"lvlOverride ilvl {il} ngoai mien 0-8"', '                pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_dem_vuot_tran', ('                if dem[il] > _TRAN_SO or dem[il] < 0:', '                if dem[il] < 0:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_numid_trung', ('        if nid in kq:\n            kq[nid] = {"muc": {}, "loi": f"numId {nid} trung sau chuan hoa"}', '        if False:\n            kq[nid] = {"muc": {}, "loi": f"numId {nid} trung sau chuan hoa"}'), 'ca_cau_truc_docx_chan'),
    ('wp1525_khong_loc_gach', ('        if hl["strike"] or hl["dstrike"]:\n            # r5', '        if False:\n            # r5'), 'ca_cau_truc_docx_chan'),
    ('wp1525_gach_kep_bi_che', ('        if hl["strike"] or hl["dstrike"]:\n            # r5', '        if hl["strike"]:\n            # r5'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_qua_docdefaults', ('    dem_nen = {t: (1 if mac[k] else 0) + _dem_bat_trong_chuoi', '    dem_nen = {t: 0 + _dem_bat_trong_chuoi'), 'ca_cau_truc_docx_chan'),
    ('wp1525_gach_khong_theo_chuoi', ('                    dem[t] += _dem_bat_trong_chuoi(kieu, rs.get(_W + "val"), ci)', '                    dem[t] += 1 if (kieu.get(rs.get(_W + "val")) or (0, 0, 0, 0, 0))[ci] else 0'), 'ca_cau_truc_docx_chan'),
    ('wp1525_toggle_hai_tang_nhan', ('            elif dem[t] > 1:\n', '            elif False:\n'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_gop_dau_doan', ('            raise ValueError("tai lieu co sua doi dau doan (track changes gop/tach doan) — ranh gioi doan khong tin duoc")', '            pass'), 'ca_cau_truc_docx_chan'),
    ('wp1525_moc_move_khong_can', ('        if dau != cuoi:', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_mat_ptab', ('_CON_RUN_CHU = {"t": None, "tab": " ", "ptab": " ", "noBreakHyphen": "-", "softHyphen": ""}', '_CON_RUN_CHU = {"t": None, "tab": " ", "noBreakHyphen": "-", "softHyphen": ""}'), 'ca_cau_truc_docx_dat'),
    ('wp1525_mat_noi_khong_ngat', ('_CON_RUN_CHU = {"t": None, "tab": " ", "ptab": " ", "noBreakHyphen": "-", "softHyphen": ""}', '_CON_RUN_CHU = {"t": None, "tab": " ", "ptab": " ", "softHyphen": ""}'), 'ca_cau_truc_docx_dat'),
    ('wp1525_moc_move_la', ('"commentRangeEnd"} | _MOC_MOVE', '"commentRangeEnd"}'), 'ca_cau_truc_docx_dat'),
    ('wp1525_doc_chu_movefrom', ('_CON_DOAN_DI_VAO = {"ins", "moveTo", "hyperlink", "smartTag", "customXml"}', '_CON_DOAN_DI_VAO = {"ins", "moveTo", "moveFrom", "hyperlink", "smartTag", "customXml"}'), 'ca_cau_truc_docx_dat'),
    ('wp1525_sdt_noi_dong_la', ('            elif ten == "sdt":   # r4 (lượt 3 C5)', '            elif ten == "khong_co":   # r4 (lượt 3 C5)'), 'ca_cau_truc_docx_dat'),
    ('wp1525_nhan_strict', ('    if goc_cay.tag != _W + "document":', '    if False:'), 'ca_cau_truc_docx_dat'),
    ('wp1525_chu_cai_kieu_cot', ('    s = chr(ord("a") + (n - 1) % 26) * ((n - 1) // 26 + 1)', '    s = ("" if n <= 26 else chr(ord("a") + (n - 1) // 26 - 1)) + chr(ord("a") + (n - 1) % 26)'), 'ca_cau_truc_docx_dat'),
    ('wp1525_khong_dat_lai_cap_con', ('                for k in [k for k in dem if k > il]:\n                    del dem[k]\n', ''), 'ca_cau_truc_docx_dat'),
    ('wp1525_tu_noi_ca_khoan', ('    m = _tu_noi(k[2] if len(k) > 2 else k[1])\n    if not m:', '    m = _tu_noi(k[1])\n    if not m:'), 'ca_cau_truc_docx_dat'),
    ('wp1525_cau_dan_nhieu', ('    if len(cd) > 1 or (cd and not _RE_CAU_DAN_TRON', '    if False or (cd and not _RE_CAU_DAN_TRON'), 'ca_cau_truc_docx_chan'),
    ('wp1525_cau_dan_tu_do', ('(cd and not _RE_CAU_DAN_TRON.fullmatch(" ".join(cd[0].split())))', 'False'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_dau_mo_ho_cau_truc', ('        if _dong_mo_ho(chu):', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_id_long_leo', ('    return (v.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", v) else None', '    return (v.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", v) else (v or None)'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_nhay_cap', ('                if any(k not in dem for k in range(il)):', '                if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_quan_he_part_vang', ('    if ten.startswith("..") or ten not in z.namelist():', '    if ten.startswith(".."):'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ngat_trang_la_ngat_mem', ('                if c.get(_W + "type") not in ("page", "column"):', '                if True:'), 'ca_cau_truc_docx_dat'),
    ('wp1525_tieu_de_phan_biet_hoa', ('    re_dau = re.compile(rf"^Điều\\s+{re.escape(str(dieu))}\\s*[.:]", re.IGNORECASE)', '    re_dau = re.compile(rf"^Điều\\s+{re.escape(str(dieu))}\\s*[.:]")'), 'ca_cau_truc_docx_dat'),
    ('wp1525_styles_ten_mac_dinh', ('    ten = _phan_qua_quan_he(z, doc_gioi_han, "styles", "word/styles.xml", chinh)', '    ten = "word/styles.xml"'), 'ca_cau_truc_docx_dat'),
    ('wp1525_numbering_ten_mac_dinh', ('    ten = _phan_qua_quan_he(z, doc_gioi_han, "numbering", "word/numbering.xml", chinh)', '    ten = "word/numbering.xml"'), 'ca_cau_truc_docx_numbering_ten_khac'),
    ('wp1525_gop_doan_khong_so', ('                raise ValueError(f"doan khong danh so sau khoan dau (diem phai danh so tu dong): {chu[:60]!r}")', '                khoan[-1][1] += "\\n" + chu'), 'ca_cau_truc_docx_diem_gach'),
    ('wp1525_id_khong_chuan_hoa', ('    return (v.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", v) else None', '    return v or None'), 'ca_cau_truc_docx_abstract_id'),
    ('wp1525_id_int_tran_do_dai', ('    return (v.lstrip("0") or "0") if re.fullmatch(r"[0-9]+", v) else None', '    return str(int(v)) if re.fullmatch(r"[0-9]+", v) else None'), 'ca_cau_truc_docx_dat'),
    ('wp1525_dieu_phan_biet_hoa', ('_RE_DIEU_TRONG_THAN = re.compile(r"^[ĐÐ]iều\\s*\\d", re.IGNORECASE)', '_RE_DIEU_TRONG_THAN = re.compile(r"^[ĐÐ]iều\\s*\\d")'), 'ca_cau_truc_docx_chan'),
    ('wp1525_dieu_doi_khoang_trang', ('r"^[ĐÐ]iều\\s*\\d"', 'r"^[ĐÐ]iều\\s+\\d"'), 'ca_cau_truc_docx_chan'),
    ('wp1525_dieu_bo_eth', ('r"^[ĐÐ]iều\\s*\\d"', 'r"^Điều\\s*\\d"'), 'ca_cau_truc_docx_chan'),
    ('wp1525_dau_doan_giu_ky_hieu', ('"".join(c if c.isalnum() else " " for c in chu)', 'chu'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ranh_gioi_lon_tho', ('_RE_RANH_GIOI_LON.match(_dau_doan(d["chu"]))', '_RE_RANH_GIOI_LON.match(d["chu"])'), 'ca_cau_truc_docx_chan'),
    ('wp1525_khoi_ten_cuc_bo', ('        ten = el.tag[len(_W):] if isinstance(el.tag, str) and el.tag.startswith(_W) else None', '        ten = el.tag.split("}")[-1]'), 'ca_cau_truc_docx_chan'),
    ('wp1525_phan_chinh_mac_dinh', ('        chinh = _phan_chinh(z, doc_gioi_han)', '        chinh = "word/document.xml"'), 'ca_cau_truc_docx_dat'),
    ('wp1525_numid_style_loi_la_vang', ('            nid = (_so_id(e.get(_W + "val")) or "!") if e is not None else None', '            nid = _so_id(e.get(_W + "val")) if e is not None else None'), 'ca_cau_truc_docx_chan'),
    ('wp1525_style_chi_ilvl_bo_qua', ('    tu_style = nid is not None or il is not None', '    tu_style = nid is not None'), 'ca_cau_truc_docx_chan'),
    ('wp1525_rels_part_chinh_mac_dinh', ('    thu_muc, ten_chinh = posixpath.split(chinh)', '    thu_muc, ten_chinh = posixpath.split("word/document.xml")'), 'ca_cau_truc_docx_rels_part_chinh'),
    ('wp1525_gach_sau_ngat_la_ngat', ('                    chu_sau_ngat = True   # r9', '                    kq["ngat"] = True   # r9'), 'ca_cau_truc_docx_dat'),
    ('wp1525_mc_bo_qua', ('    if any(str(e.tag).startswith(_MC) for e in goc.iter()):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_lvltext_tu_do', ('    if len(txt) > _TRAN_NHAN or not re.fullmatch(r"(?:%[1-9]|[.)(\\-– ])+", txt) or "%" not in txt:', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_nhan_them_tieu_de', ('    if any(_mo_bang_dieu(d["chu"]) or _RE_RANH_GIOI_LON.match(_dau_doan(d["chu"])) for d in vung):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_cam_tien_to_dieu', ('    if any(_mo_bang_dieu(d["chu"]) or ', '    if any('), 'ca_cau_truc_docx_chan'),
    # r13 (lượt 12 M2): mỗi chốt một đột biến.
    ('wp1525_ilvl_doan_int', ('        il = _so_nguyen(e.get(_W + "val")) if e is not None else il', '        il = int(e.get(_W + "val")) if e is not None else il'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ilvl_style_bo_qua', ('                il = "!"', '                il = None'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ilvl_style_nem_ngay', ('                il = "!"', '                raise'), 'ca_cau_truc_docx_dat'),
    ('wp1525_lvl_ilvl_mac_dinh', ('                il = _so_nguyen(lvl.get(_W + "ilvl"))', '                il = int(lvl.get(_W + "ilvl", "0"))'), 'ca_cau_truc_docx_chan'),
    ('wp1525_lvl_loi_nem_ngay', ('                loi = loi or f"lvl: {e}"', '                raise'), 'ca_cau_truc_docx_dat'),
    ('wp1525_override_ilvl_mac_dinh', ('                il = _so_nguyen(ov.get(_W + "ilvl"))', '                il = int(ov.get(_W + "ilvl", "0"))'), 'ca_cau_truc_docx_chan'),
    ('wp1525_override_loi_nem_ngay', ('                loi = loi or f"lvlOverride: {e}"', '                raise'), 'ca_cau_truc_docx_dat'),
    ('wp1525_moc_move_bo_kiem_id', ('        if None in dau or None in cuoi:', '        if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_bo_qua_start_override', ('            muc[il] = (fmt, txt, _so_nguyen(ov.find(_W + "startOverride").get(_W + "val")))', '            pass'), 'ca_cau_truc_docx_dat'),
    ('wp1525_loc_bang_regex', ('    goc_cay = _xml_cay(goc_xml)', '    _nap_doc_gioi_han()\n    import docx_markup as _dmx\n    goc_cay = _xml_cay(_dmx.strip_markup(goc_xml.decode("utf-8"), "strip")[0])'), 'ca_cau_truc_docx_dat'),
    ('wp1525_ranh_gioi_lon_chi_so', ('(?:[IVXLCDM]+|\\d+|(?i:thứ\\s+(?:nhất|hai|ba|tư|bốn|năm|sáu|bảy|tám|chín|mười)(?!\\w))|[A-ZĐ])', '(?:[IVXLCDM]+|\\d+)'), 'ca_cau_truc_docx_chan'),
    ('wp1525_la_ma_khong_phan_biet_hoa', ('(?:[IVXLCDM]+|\\d+|(?i:thứ', '(?:(?i:[IVXLCDM]+)|\\d+|(?i:thứ'), 'ca_cau_truc_docx_dat'),
    ('wp1525_quan_he_hau_to', ('    dich = [r_ for r_ in rels.findall(ns + "Relationship") if str(r_.get("Type", "")).strip() == uri]', '    dich = [r_ for r_ in rels.findall(ns + "Relationship") if str(r_.get("Type", "")).endswith("/" + loai)]'), 'ca_cau_truc_docx_dat'),
    ('wp1525_so_nguyen_tho', ('    if v is None or not re.fullmatch(r"-?[0-9]+", str(v).strip()):', '    if False:'), 'ca_cau_truc_docx_chan'),
    ('wp1525_lvltext_none', ('                       (txt.get(_W + "val") or "") if txt is not None else "",', '                       txt.get(_W + "val") if txt is not None else "",'), 'ca_cau_truc_docx_chan'),
    ('wp1525_ep_utf8', ('        goc_xml = _doc_thanh_phan(z, chinh, doc_gioi_han)   # r12', '        goc_xml = _doc_thanh_phan(z, chinh, doc_gioi_han).decode("utf-8")   # r12'), 'ca_cau_truc_docx_dat'),
    # #1525: đường thô không nhận dòng điểm.
    # r9 (lượt 7 G1 · lượt 8 H1 · lượt 9 J1): nguồn mất số không được có dòng điểm.
    ('wp1514_l4_cau_dan_moi_vi_tri', ('elif i_dong == 0 and _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):', 'elif _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):'), 'ca_wp1514_luot4'),
    ("wp1514_l2_duoi_mot_luot", ("""    while i and (s[i - 1].isspace() or s[i - 1] in ')"\\u201d'):""", """    if i and (s[i - 1].isspace() or s[i - 1] in ')"\\u201d'):"""), "ca_wp1514_luot2"),
    # wp1514: mỗi chốt mới một đột biến.
    ("wp1514_bo_x2", ("    if ln.count('\"') >= 3:\n        return True", "    if False:\n        return True"), "ca_wp1514"),
    ("wp1514_bo_ket_cau", ("    if not all(_ket_thuc_cau(txt) for _, txt in khoan):\n        return None", "    if False:\n        return None"), "ca_wp1514"),
    ('wp1514_cau_dan_moi_hai_cham', ('elif i_dong == 0 and _RE_CAU_DAN_TRON.fullmatch(" ".join(ln.split())):', 'elif i_dong == 0 and ln.endswith(":"):'), 'ca_wp1514'),
    ("wp1514_gon_gop_dong", ('    return "\\n".join(" ".join(ln.split()) for ln in str(s).split("\\n") if ln.strip())', '    return " ".join(str(s).split())'), "ca_wp1514"),
    # Lượt 11 X1/X3.
    ("bo_nhay_don_thang", ('_DAU_KEP_PO = frozenset({"\'", ', "_DAU_KEP_PO = frozenset({"), "ca_nguon_mo_ho_luot8"),
    # Lượt 9 V1: danh sách CHO PHÉP kiểu dấu.
    ("cho_dau_ngoai_danh_sach", ('            return True   # lượt 9 V1', '            pass   # lượt 9 V1'), "ca_nguon_mo_ho_luot8"),
    ("chi_xet_pi_pf", ('unicodedata.category(c) in ("Ps", "Pe", "Pi", "Pf")', 'unicodedata.category(c) in ("Pi", "Pf")'), "ca_nguon_mo_ho_luot8"),
    ("bo_dau_kep_po", ("or c in _DAU_KEP_PO):", "):"), "ca_nguon_mo_ho_luot8"),
    # Lượt 8 U1/U3/U2: mỗi chốt của `_dong_mo_ho` một đột biến.
    ("bo_chot_nguon_mo_ho", ("    if any(_dong_mo_ho(ln[q[2]:] if q[0] == \"so\" else ln) for ln, q in zip(dong, loai)):\n        return None", "    if False:\n        return None"),
     "ca_nguon_mo_ho_luot8"),
    ("mo_ho_khong_dung_span", ("_dong_mo_ho(ln[q[2]:] if q[0] == \"so\" else ln)", "_dong_mo_ho(ln)"), "ca_nguon_mo_ho_luot8"),
    ("cho_trich_dan_long", ('            if c == "\\u201c" and trich == "\\u201d":\n                su_kien = "long"\n', '            if c == "\\u201c" and trich == "\\u201d":\n                su_kien = None\n'), "ca_nguon_mo_ho_luot8"),
    ("cho_ngoac_dong_le", ('        elif c == ")" and not sau:\n            su_kien = "dong_le"\n', ""), "ca_nguon_mo_ho_luot8"),
    ("cho_dong_cong_le", ('        elif c == "\\u201d":\n            su_kien = "dong_cong_le"\n', ""), "ca_nguon_mo_ho_luot8"),
    ("cho_ngoac_mo_qua_dong", ("    return sau != 0 or trich is not None", "    return trich is not None"), "ca_nguon_mo_ho_luot8"),
    ("cho_trich_dan_qua_dong", ("    return sau != 0 or trich is not None", "    return sau != 0"), "ca_nguon_mo_ho_luot8"),
    ("dong_ong_tren_windows", ("        if not _LA_WINDOWS:\n", "        if True:\n"), "ca_sau_khoi_chay_khong_chuyen"),
    # Lượt 7 T1/T2.
    ("bo_trich_dan_thang", ("        elif c == '\"':\n            trich = '\"'\n        elif c == \"\\u201c\":\n            trich = \"\\u201d\"\n    yield len(txt)",
                            "        elif c == \"\\u201c\":\n            trich = \"\\u201d\"\n    yield len(txt)"), "ca_ranh_gioi_luot4"),
    ("bo_trich_dan_cong", ('        elif c == "\\u201c":\n            trich = "\\u201d"\n    yield len(txt)', "        pass\n    yield len(txt)"),
     "ca_ranh_gioi_luot4"),
    ("dau_dong_khac_khep_trich_dan", ("        if trich is not None:\n            if c == trich:\n",
                                      "        if trich is not None:\n            if c in ('\"', \"\\u201d\"):\n"),
     "ca_ranh_gioi_luot4"),
    ("ngoac_dong_trong_trich_dan", ("        if trich is not None:\n            if c == trich:\n                trich = None\n",
                                    "        if trich is not None:\n            if c == trich:\n                trich = None\n            elif c == \")\" and sau:\n                sau -= 1\n"),
     "ca_ranh_gioi_luot4"),
    ("khong_thu_hoi_sau_loi_doc", ("        with contextlib.suppress(Exception):\n            proc.wait(timeout=5)\n", ""),
     "ca_sau_khoi_chay_khong_chuyen"),
    # Rescue Checkpoint sau lượt 5: ranh giới khoản theo CẤU TRÚC — mỗi chốt một đột biến.
    ("dong_la_trong_nguon_co_so_bi_bo_qua", ("        else:\n            return None\n    if co_so", "        else:\n            continue\n    if co_so"),
     "ca_tron_co_so_va_mat_so"),
    ("bo_so_lien_tuc", ("    if co_so and [so for so, _ in khoan] != list(range(1, len(khoan) + 1)):\n        return None\n", ""),
     "ca_tron_co_so_va_mat_so"),
    ("nguon_mat_so_khong_tach", ("        elif not co_so:\n            khoan.append([None, ln])\n", ""), "ca_khoan_co_so_va_diem_dat"),
    # Lượt 6 S2.
    ("tieu_de_long", ('_RE_TIEU_DE_DIEU = re.compile(r"^\\s*Điều\\s+(\\d+[a-zđ]?)\\s*[.:]")',
                      '_RE_TIEU_DE_DIEU = re.compile(r"^\\s*Điều\\s+(\\d+[a-zđ]?)\\b")'), "ca_ranh_gioi_luot4"),
    ("tach_tai_la_cuoi", ("\n        if i in vi_tri_la:\n            m = vi_tri_la[i]", "\n        if i in vi_tri_la and i == max(vi_tri_la):\n            m = vi_tri_la[i]"),
     "ca_tach_tai_la_dau_tien"),
    ("la_trong_ngoac_cung_tinh", ("        if trong:\n            continue\n", ""), "ca_ngoac_goi_tat"),
    ("ngoac_mot_tang_coi_la_ngoai", ("        yield i, c, sau > 0 or trich", "        yield i, c, sau > 1 or trich"),
     "ca_ranh_gioi_luot4"),
    # #1604: "bao gồm:" nay là từ nối ⇒ mẫu của `ca_ranh_gioi_luot4` không còn đi qua chốt `:`; ca đích là ca #1604.
    ("bo_chan_hai_cham", ('        if c == ":":\n            return None\n', ""), "ca_wp1604_lop_quet"),
    ("bo_hai_ve_khac_rong", ("    return (m, tn, dn) if any(c.isalnum() for c in tn) and any(c.isalnum() for c in dn_nd) else None", "    return (m, tn, dn)"), "ca_ranh_gioi_luot4"),
    # Rescue Checkpoint sau lượt 5: ranh giới chuyển đường là LÚC KHỞI CHẠY `claude -p`.
    ("bo_stop_reason", ("            and stop not in STOP_REASON_LOI_YEU_CAU):", "            ):"), "ca_sub_stop_reason_va_kieu"),
    ("loi_sau_khoi_chay_chuyen", ('        raise Dung(f"claude -p rc={p.returncode} subtype={subtype} stop_reason=',
                                  '        raise ChuyenDuong(f"claude -p rc={p.returncode} subtype={subtype} stop_reason='),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("qua_han_chuyen", ('        raise Dung(f"claude -p qua han', '        raise ChuyenDuong(f"claude -p qua han'),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("mat_envelope_chuyen", ('        raise Dung(f"claude -p rc={p.returncode}: khong co envelope',
                             '        raise ChuyenDuong(f"claude -p rc={p.returncode}: khong co envelope'),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("spawn_hong_thi_dung", ('        raise ChuyenDuong(f"khong khoi chay duoc claude -p', '        raise Dung(f"khong khoi chay duoc claude -p'),
     "ca_sau_khoi_chay_khong_chuyen"),
    # Lượt 6 S1.
    ("io_sau_khoi_chay_chuyen", ('        raise Dung(f"claude -p loi I/O sau khi khoi chay', '        raise ChuyenDuong(f"claude -p loi I/O sau khi khoi chay'),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("popen_hong_khong_danh_dau", ("        raise KhongKhoiChay(e.errno, f\"khong khoi chay duoc {cmd[0]}", "        raise OSError(e.errno, f\"khong khoi chay duoc {cmd[0]}"),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("qua_han_thanh_khong_khoi_chay", ("        out, err = proc.communicate(timeout=timeout)\n    except BaseException:",
                                       "        out, err = proc.communicate(timeout=timeout)\n    except subprocess.TimeoutExpired as e:\n        raise KhongKhoiChay(0, 'x') from e\n    except BaseException:"),
     "ca_sau_khoi_chay_khong_chuyen"),
    ("402_khong_chuyen", ("MA_CHUYEN_DUONG = frozenset({401, 402, 403, 429, 503, 529})",
                          "MA_CHUYEN_DUONG = frozenset({401, 403, 429, 503, 529})"), "ca_het_credit_402_chuyen_sub"),
    ("529_khong_chuyen", ("MA_CHUYEN_DUONG = frozenset({401, 402, 403, 429, 503, 529})",
                          "MA_CHUYEN_DUONG = frozenset({401, 402, 403, 429, 503})"), "ca_qua_tai_chuyen_duong"),
    ("type_thang_ma", ("    if isinstance(ma, int) and not isinstance(ma, bool):\n        if ma in MA_CHUYEN_DUONG:",
                       "    if kieu in KIEU_CHUYEN_DUONG:\n        return ChuyenDuong\n    if isinstance(ma, int) and not isinstance(ma, bool):\n        if ma in MA_CHUYEN_DUONG:"),
     "ca_504_uu_tien_ma"),
    ("moi_400_deu_chuyen", ('if ma == 400 and "credit balance" in thong_bao:', "if ma == 400:"), "ca_400_khac_thi_dung"),
    ("sub_giu_key", ("if k not in BIEN_GO_KHOI_SUB}", "}"), "ca_sub_go_key_va_cat_ngu_canh"),
    ("them_bare", ('"--no-session-persistence", "--tools", "",', '"--no-session-persistence", "--bare", "--tools", "",'),
     "ca_sub_go_key_va_cat_ngu_canh"),
    ("bo_kiem_model_sub", ("    if da_chay != {model}:\n", "    if False:\n"), "ca_sub_sai_model_thi_dung"),
    ("refusal_chuyen_duong", ('raise Dung(f"model tu choi', 'raise ChuyenDuong(f"model tu choi'), "ca_tu_choi_thi_dung"),
    ("bo_kiem_schema", ('    kiem_schema(kq["data"], SCHEMA_KHAI_NIEM)\n', ""), "ca_schema_sai_thi_dung"),
    ("bo_kiem_nguyen_van", ('kq["lech"] = lech_nguyen_van(kq["khai_niem"], van_ban, khoan)', 'kq["lech"] = []'),
     "ca_lech_nguyen_van"),
    ("bo_chuan_hoa_la", ("                if dn != dn_nguon and tu in TU_NOI:", "                if False:"), "ca_chuan_hoa_chu_la"),
    ("so_chuoi_con", ("(tn in _thuat_ngu_nhan(tn_nguon) and dn == dn_nguon", "(tn in _thuat_ngu_nhan(tn_nguon) and dn in dn_nguon"),
     "ca_dinh_nghia_bi_cat"),
    ("so_ca_nguon", ("(tn in _thuat_ngu_nhan(tn_nguon) and dn == dn_nguon", "(tn in _thuat_ngu_nhan(tn_nguon) and dn in _gon(van_ban)"),
     "ca_dinh_nghia_bi_cat"),
    ("bo_khoan_thieu", ("    lech.extend(so_cua[len(khai_niem):])\n", ""), "ca_bo_khoan_va_mang_rong"),
    ("bo_kiem_stt", ('if i < len(khoan) and k.get("stt") == so_cua[i]:', "if i < len(khoan):"), "ca_trao_so"),
    ("so_khoan_can_khoang_trang", ('[.)]|\\\\(([0-9]{1,%d})\\\\))[ \\t\\u00a0]*"', '[.)]|\\\\(([0-9]{1,%d})\\\\))[ \\t\\u00a0]+"'),
     "ca_so_khoan_nguon_va_dang_so"),
    ("bo_hai_ve_khac_rong_luot4", ("    return (m, tn, dn) if any(c.isalnum() for c in tn) and any(c.isalnum() for c in dn_nd) else None", "    return (m, tn, dn)"),
     "ca_ranh_gioi_luot4"),
    ("tu_noi_trong_diem", ("        if dau and _RE_DIEM.match(ln.strip()):\n            break\n", ""), "ca_ranh_gioi_luot4"),
    ("bom_khong_go", ('    dong = next((ln for ln in chuan_nfc(van_ban).lstrip("\\ufeff").splitlines() if ln.strip()), "")',
                      '    dong = next((ln for ln in chuan_nfc(van_ban).splitlines() if ln.strip()), "")'), "ca_bom_tieu_de"),
    ("nhan_0_token", ('    if u is None or not (u["input"] or u["output"]):\n        raise Dung(',
                      '    if False:\n        raise Dung('), "ca_sub_stop_reason_va_kieu"),
    ("usage_bu_0_khi_thieu", ('        if "inputTokens" not in v or "outputTokens" not in v:\n            return None\n', ""),
     "ca_usage_thieu_truong"),
    ("bo_kiem_xac_thuc", ("    kiem_xac_thuc_sub(claude_bin, env, chay)\n", ""), "ca_sub_xac_thuc_tai_khoan"),
    ("cho_api_key_la_sub", ('AUTH_SUBSCRIPTION = frozenset({"claude.ai", "oauth_token"})',
                            'AUTH_SUBSCRIPTION = frozenset({"claude.ai", "oauth_token", "api_key"})'), "ca_sub_xac_thuc_tai_khoan"),
    ("bo_kiem_nha_cung_cap", ('            and nha_cc == "firstParty"):', '            ):'), "ca_sub_xac_thuc_tai_khoan"),
    ("auth_khong_kiem_kieu", ("isinstance(phuong_thuc, str) and phuong_thuc in AUTH_SUBSCRIPTION",
                              "phuong_thuc in AUTH_SUBSCRIPTION"), "ca_auth_sai_kieu"),
    ("auth_doc_settings_nguoi_dung", ('            p = chay([claude_bin, "--setting-sources", "", "auth", "status", "--json"]',
                                      '            p = chay([claude_bin, "auth", "status", "--json"]'), "ca_sub_go_key_va_cat_ngu_canh"),
    ("cap_cho_qua_het", ('    if MAU_CAP_EXTRACT in (p.stderr or ""):\n        raise ValueError(',
                         '    if False:\n        raise ValueError('), "ca_cap_co_ranh_gioi"),
    ("nhan_khi_thieu_is_error", ('kq.get("is_error") is False', 'not kq.get("is_error")'),
     "ca_sub_thieu_dau_duong_khong_nhan"),
    ("nhan_khi_thieu_subtype", ('subtype == "success" and kq.get', 'subtype in ("success", None) and kq.get'),
     "ca_sub_thieu_dau_duong_khong_nhan"),
    ("bo_kiem_dinh_tuyen", ("    kiem_dinh_tuyen_sub(env)\n", ""), "ca_sub_dinh_tuyen_nha_cung_cap"),
    ("dinh_tuyen_theo_ten", ('if k.upper().startswith("CLAUDE_CODE_USE_") and k.upper() not in CO_CLAUDE_CODE_VO_HAI and _bat(v)',
                             'if k in ("CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX") and _bat(v)'),
     "ca_sub_dinh_tuyen_nha_cung_cap"),
    ("chan_ca_co_vo_hai", ('and k.upper() not in CO_CLAUDE_CODE_VO_HAI and _bat(v)', 'and _bat(v)'),
     "ca_sub_dinh_tuyen_nha_cung_cap"),
    ("cho_phep_qua_rong", ('CO_CLAUDE_CODE_VO_HAI = frozenset({"CLAUDE_CODE_USE_CCR_V2", ',
                           'CO_CLAUDE_CODE_VO_HAI = frozenset({"CLAUDE_CODE_USE_TUONG_LAI_CHUA_BIET", "CLAUDE_CODE_USE_CCR_V2", '),
     "ca_sub_dinh_tuyen_nha_cung_cap"),
    ("base_url_khong_kiem_host", ("        if host != HOST_API_ANTHROPIC:", "        if False:"),
     "ca_sub_dinh_tuyen_nha_cung_cap"),
    ("uu_tien_bien_chuan", ('BIEN_KEY = ("TL_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY")',
                            'BIEN_KEY = ("ANTHROPIC_API_KEY", "TL_ANTHROPIC_API_KEY")'), "ca_uu_tien_bien_tl"),
    ("mac_dinh_api_truoc", ('THU_TU_MAC_DINH = ("sub", "api")', 'THU_TU_MAC_DINH = ("api", "sub")'),
     "ca_mac_dinh_sub_truoc"),
    ("bien_thang_tep", ("    if tep.exists() or tep.is_symlink():\n        try:",
                        "    if (tep.exists() or tep.is_symlink()) and not env.get(BIEN_THU_TU):\n        try:"),
     "ca_thu_tu_hieu_luc_va_luu"),
    ("co_rong_la_vang", ("    if cli is not None:\n", "    if cli:\n"), "ca_co_rong_va_symlink_dut"),
    ("symlink_dut_la_khong_co", ("    if tep.exists() or tep.is_symlink():\n        try:", "    if tep.exists():\n        try:"),
     "ca_co_rong_va_symlink_dut"),
    ("bo_chot_cap", ("    if MAU_CAP_EXTRACT in (p.stderr or \"\"):\n", "    if False:\n"), "ca_extract_cham_tran"),
    ("bo_kiem_rc_sub", ('if not (p.returncode == 0 and subtype == "success"', 'if not (subtype == "success"'),
     "ca_sub_thieu_dau_duong_khong_nhan"),
    ("doc_settings_nguoi_dung", ('"--strict-mcp-config",\n            "--setting-sources", "",', '"--strict-mcp-config",\n            "--setting-sources", "user",'),
     "ca_sub_go_key_va_cat_ngu_canh"),
    ("tep_hong_lui_mac_dinh", ('            raise ValueError(f"tep thu tu {tep} hong', '            return THU_TU_MAC_DINH, "mac dinh"\n            raise ValueError(f"tep thu tu {tep} hong'),
     "ca_tep_hong_fail_closed"),
    ("luu_truoc_kiem", ("    thu_tu = doc_thu_tu(gia_tri)\n    tep = tep_thu_tu(env)",
                        "    thu_tu = tuple(str(gia_tri).split(','))\n    tep = tep_thu_tu(env)"), "ca_thu_tu_hieu_luc_va_luu"),
    ("wp1604_l4_diem_doan_nhan", ("    if len(k) > 3:\n        dn_nd =", "    if False:\n        dn_nd ="), "ca_wp1604_luot1"),
    ("wp1604_l4_bo_chu_diem", ("            khoan[-1][3].append(chu)\n", ""), "ca_wp1604_luot1"),
    ("wp1604_l4_diem_kem_nhan", ('        dn_nd = "\\n".join([dong[0], *k[3]])', '        dn_nd = "\\n".join(dong)'), "ca_wp1604_luot1"),
    ("wp1604_l5_bo_nfc", ("    vb = chuan_nfc(van_ban)\n    if not vb:", "    vb = str(van_ban)\n    if not vb:"), "ca_wp1604_luot5"),
    ("wp1604_l5_bo_rong", ('    if not vb:\n        return vb, "van ban rong"', '    if False:\n        return vb, "van ban rong"'), "ca_wp1604_luot5"),
    ("wp1604_l7_prompt_bo_ngoac_kep", ("NGOÀI ngoặc tròn VÀ NGOÀI cụm trong ", "NGOÀI ngoặc tròn (cụm trong "), "ca_wp1604_luot5"),
    ("wp1604_l8_cat_hai_lan", ('        k["tu_noi"] = _tu_noi_khai(k)   # "Là" sau `:` (#1604) ⇒ "là"\n',
                               '        k["tu_noi"] = _tu_noi_khai(k)   # "Là" sau `:` (#1604) ⇒ "là"\n'
                               '        _c = re.match(r"\\s+".join(map(re.escape, k["tu_noi"].split())) + r"\\s+", k["dinh_nghia"], re.IGNORECASE)\n'
                               '        k["dinh_nghia"] = k["dinh_nghia"][_c.end():] if _c else k["dinh_nghia"]\n'), "ca_wp1604_luot5"),
    ("wp1604_l8_lap_chi_la", ("                if dn != dn_nguon and tu in TU_NOI:", '                if dn != dn_nguon and tu == "là":'), "ca_wp1604_luot5"),
    ("wp1604_l11_bo_chi_so_va_dau", ("    if _RE_CHI_SO_VA_DAU.fullmatch(s):\n        return True", "    if False:\n        return True"), "ca_wp1604_luot9"),
    ("wp1604_l11_hau_to_khong_phan_biet_hoa", ('re.search(r"(?<!\\w)bao\\s+$", dau[:m.start("tu")])', 're.search(r"(?<!\\w)bao\\s+$", dau[:m.start("tu")], re.IGNORECASE)'), "ca_wp1604_luot9"),
    ("wp1604_l11_hau_to_bo_nhay_lung", ('if _b and not (_b.start() > 0 and dau[_b.start() - 1] == "\\u2019" and _nhay_lung(dau, _b.start() - 1)):', 'if _b:'), "ca_wp1604_luot9"),
    ("wp1604_l10_gia_tri_so_nhieu_cap", (r'|\([-–+]?\d+[.,]\d+\)")', r'|\([-–+]?\d+(?:[.,]\d+)+\)")'), "ca_wp1604_luot9"),
    ("wp1604_l10_bo_hau_to_bao", ('            if _b and not (', '            if False and not ('), "ca_wp1604_luot9"),
    ("wp1604_l10_phay_lien", (r"|,[^\S\n]*|^|\s)", r"|,[^\S\n]+|^|\s)"), "ca_wp1604_luot9"),
    ("wp1604_l9_gia_tri_so_la_nhan", ("    if _RE_GIA_TRI_SO.fullmatch(s):\n        return False", "    if False:\n        return False"), "ca_wp1604_luot9"),
    ("wp1604_l9_gia_tri_so_nuot_nhan", ('_RE_GIA_TRI_SO = re.compile(r"[-–+]', '_RE_GIA_TRI_SO = re.compile(r"\\(?\\d+[.)]?\\)?|[-–+]'), "ca_wp1604_luot9"),
    ("wp1604_l9_dem_bo_nhay_lung", ('("x" if c == "\\u2019" and _nhay_lung(dau, i) else c)', 'c'), "ca_wp1604_luot9"),
    ("wp1604_l9_dem_nhay_moi_cho", ('("x" if c == "\\u2019" and _nhay_lung(dau, i) else c)', '("x" if c == "\\u2019" else c)'), "ca_wp1604_luot9"),
    ("wp1604_l8_bo_nhan_ve_trai", ("    if _chi_nhan(tn):\n        return None", "    if False:\n        return None"), "ca_wp1604_luot5"),
    ("wp1604_l7_bao_gom_bo_tab", ("|bao\\s+gồm|gồm)", "|bao[ \\u00a0]+gồm|gồm)"), "ca_wp1604_luot5"),
    ("wp1604_l7_bo_thu_bo_tu_noi_lap", ("                if dn != dn_nguon and tu in TU_NOI:", "                if False:"), "ca_wp1604_lop_quet"),
    ("wp1604_l6_bo_ngan_sach", ("        la = vuot_ngan_sach(vb) or ky_tu_ngoai_danh_sach(vb)", "        la = ky_tu_ngoai_danh_sach(vb)"), "ca_wp1604_luot5"),
    ("wp1604_l5_bo_ky_tu", ("        la = vuot_ngan_sach(vb) or ky_tu_ngoai_danh_sach(vb)", "        la = vuot_ngan_sach(vb)"), "ca_wp1604_luot5"),
    ("wp1604_l5_ky_tu_ca_cau_truc", ("    if khoan is None:\n        la = vuot_ngan_sach(vb)", "    if True:\n        la = vuot_ngan_sach(vb)"), "ca_wp1604_luot5"),
    ("wp1604_l5_bo_chot", ("    return vb, chot_truoc_model(vb, khoan)", "    return vb, None"), "ca_wp1604_luot5"),
    ("wp1604_l5_tieu_de_khong_nfc", ('chuan_nfc(van_ban).lstrip("\\ufeff")', 'str(van_ban).lstrip("\\ufeff")'), "ca_wp1604_luot5"),
    ("wp1604_l5_dem_trong_trich", ('    ngoai = "".join(" " if trong else ("x" if c == "\\u2019" and _nhay_lung(dau, i) else c) for i, c, trong in _quet(dau))',
                                   '    ngoai = "".join(" " if sau else ("x" if c == "\\u2019" and _nhay_lung(dau, i) else c) for i, c, sau, _, _ in _quet_trang_thai(dau) if c is not None)'),
     "ca_wp1604_luot5"),
    ("extract_loi_tra_rong", ('    if p.returncode != 0 or dau not in out:\n        raise ValueError(',
                              '    if dau not in out:\n        return "", ""\n    if False:\n        raise ValueError('),
     "ca_lay_dieu_qua_extract"),
]


def chay_ca(m, ds):
    qua, hong = 0, []
    for f in ds:
        try:
            f(m)
            qua += 1
        except TinHieuChotCa as e:
            hong.append((f.__name__, f"CHOT: {e}"))
        except Exception as e:  # noqa: BLE001
            hong.append((f.__name__, f"LOI VO CAN {type(e).__name__}: {e}"))
    return qua, hong


def chay_dot_bien():
    goc = NGUON.read_text(encoding="utf-8")
    giet, ket = 0, []
    theo_ten = {f.__name__: f for f in CA}
    for ten, cap, dich in DOT_BIEN:
        # r35: một đột biến có thể là NHIỀU cặp (cu, moi) — đo một LỚP chốt khi lớp kia bị tắt (chốt chồng nhau).
        cac_cap = [cap] if isinstance(cap[0], str) else list(cap)
        sai = [cu for cu, _ in cac_cap if goc.count(cu) != 1]
        if sai:
            ket.append(f"  {ten}: KHONG AP DUOC (neo xuat hien {goc.count(sai[0])} lan)")
            continue
        ban = goc
        for cu, moi in cac_cap:
            ban = ban.replace(cu, moi)
        with tempfile.TemporaryDirectory() as d:
            tep = Path(d) / f"llm_route_db_{ten}.py"
            tep.write_text(ban, encoding="utf-8")
            try:
                m = nap(tep, f"llm_route_db_{ten}")
            except Exception as e:  # noqa: BLE001
                ket.append(f"  {ten}: TIN DUNG GIA (nap loi {type(e).__name__})")
                continue
            try:
                theo_ten[dich](m)
                ket.append(f"  {ten}: SONG — {dich} van qua")
            except TinHieuChotCa:
                giet += 1
            except Exception as e:  # noqa: BLE001
                ket.append(f"  {ten}: TIN DUNG GIA ({dich} chet vi {type(e).__name__})")
    return giet, ket


def main() -> int:
    m = nap()
    qua, hong = chay_ca(m, CA)
    for ten, ly_do in hong:
        print(f"HONG {ten}: {ly_do}")
    giet, ket = chay_dot_bien()
    for d in ket:
        print(d)
    print(f"llm_route tests: {qua}/{len(CA)} ca QUA · {giet}/{len(DOT_BIEN)} dot bien GIET")
    return 0 if (not hong and giet == len(DOT_BIEN)) else 1


if __name__ == "__main__":
    sys.exit(main())
