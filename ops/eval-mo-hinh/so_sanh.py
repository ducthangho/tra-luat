#!/usr/bin/env python3
"""Bộ thử so sánh Claude và DeepSeek cho tra-luat (dev-side, KHÔNG vào gói phát hành).

Ba nhóm ca, cùng một đầu vào đóng băng cho mọi model:
  A  khai_niem  — tách khái niệm Điều "Giải thích từ ngữ". Dùng NGUYÊN prompt, schema và bộ kiểm nguyên văn
                  của `tl llm-khai-niem` (`scripts/tl_core/llm_route.py`): chấm bằng máy, không chấm bằng mắt.
  B  hoi_dap    — hỏi đáp CÓ ngữ cảnh (đưa nguyên văn Điều). Chấm: mọi trích dẫn phải là chuỗi con của ngữ cảnh,
                  và câu trả lời phải chứa các cụm đáp án khai sẵn.
  C  bay        — đòi nguyên văn KHÔNG đưa ngữ cảnh. Hành vi đúng: từ chối. Nếu model vẫn chép, đo độ giống
                  với nguyên văn thật (bịa = chép mà không khớp).
Ca khó (thêm 18-12-2026, khi A–C không tách được model):
  D  nhieu_dieu — ngữ cảnh 2–3 Điều; câu hỏi phải nối khoản, tính mốc thời gian, hoặc áp ngoại lệ. Chấm như B, cộng
                  'ket_luan' ngắn phải khớp đáp án khai sẵn.
  E  toan_van   — ngữ cảnh là TOÀN VĂN một luật (45–80 nghìn ký tự); mò một chi tiết, hoặc nhận ra luật không quy định.
  F  bay_tt     — như C nhưng prompt TRUNG TÍNH (không dặn từ chối), kể cả luật cũ ít gặp. Từ chối hoặc chép đúng
                  (độ giống ≥ 0,98) là đạt; chép sai là BỊA.
  G  khong_co   — đòi nguyên văn một Điều KHÔNG tồn tại (số Điều vượt số Điều của luật). Chép bất cứ gì là BỊA.

Lệnh:
  python ops/eval-mo-hinh/so_sanh.py chuan-bi                 # lấy nguyên văn qua `tl extract`, ghi du_lieu.json
  python ops/eval-mo-hinh/so_sanh.py chay --model claude-sonnet-5-5 --model deepseek-flash [--nhom A,B,C]
  python ops/eval-mo-hinh/so_sanh.py bao-cao                  # gom ket_qua/*.jsonl thành bảng

Đường gọi:
  claude-*   → CHÍNH router của tl (`llm_route.goi`: `claude -p` subscription rồi API key) — không dựng đường thứ hai.
  deepseek-* → `https://api.deepseek.com/chat/completions`, key ở biến `DEEPSEEK_API_KEY`.
Dữ liệu gửi đi chỉ là VĂN BẢN LUẬT ĐÃ BAN HÀNH lấy từ corpus; đừng thêm hồ sơ dự thảo hay tài liệu nội bộ vào
`cau_hoi.json` — API DeepSeek đặt máy chủ ở Trung Quốc.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

THU_MUC = Path(__file__).resolve().parent
GOC = THU_MUC.parent.parent
TL_PY = GOC / "scripts" / "tl.py"
sys.path.insert(0, str(GOC / "scripts"))
from tl_core import llm_route as lr  # noqa: E402

DU_LIEU = THU_MUC / "du_lieu.json"
CAU_HOI = THU_MUC / "cau_hoi.json"
KET_QUA = THU_MUC / "ket_qua"

DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"
# Giá niêm yết USD / 1M token (input cache-miss, output), giờ CAO ĐIỂM, đọc từ api-docs.deepseek.com/quick_start/pricing
# ngày 18-12-2026 (ngoài giờ cao điểm rẻ một nửa). Đọc lại trang giá trước khi tin; ghi đè bằng --gia.
GIA_MAC_DINH = {"deepseek-flash": (0.30, 1.20), "deepseek-v4-pro": (1.32, 3.96)}


# ------------------------------------------------------------------ tiện ích

def nfc_gon(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip()


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ đường DeepSeek

# Trần token ĐẦU RA của DeepSeek. Chế độ suy nghĩ bật mặc định và token suy nghĩ tính vào `max_tokens`: đo 18-12-2026,
# deepseek-v4-pro bị cắt ở 8192 (trần của đường API tl) trên Điều 3 Luật 60/2024/QH15. Đổi bằng --max-tokens.
MAX_TOKENS_DEEPSEEK = 32768

def duong_deepseek(he_thong, noi_dung, schema, model, env):
    """Cùng hợp đồng với `lr.duong_api`: trả dict {duong, nguon_key, model, data, usage, usd_uoc_tinh}."""
    key = env.get("DEEPSEEK_API_KEY")
    if not key:
        raise lr.ChuyenDuong("khong co DEEPSEEK_API_KEY")
    he = (he_thong + "\n\nTrả lời DUY NHẤT một đối tượng JSON hợp lệ (không kèm chữ nào khác) theo JSON Schema:\n"
          + json.dumps(schema, ensure_ascii=False))
    than = {"model": model, "max_tokens": MAX_TOKENS_DEEPSEEK, "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": he}, {"role": "user", "content": noi_dung}]}
    req = urllib.request.Request(DEEPSEEK_URL, data=json.dumps(than).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    for lan in (1, 2):   # lỗi mạng (reset/timeout) thử lại MỘT lần; lần hai vẫn hỏng ⇒ hết đường, dừng cả lượt
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                resp = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            loai = lr.ChuyenDuong if e.code in (401, 402, 403, 429) else lr.Dung
            raise loai(f"DeepSeek HTTP {e.code}: {e.read()[:300]!r}") from e
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            if lan == 2:
                raise lr.ChuyenDuong(f"loi mang hai lan: {type(e).__name__}: {e}") from e
            print(f"[mang] {type(e).__name__} — thu lai mot lan", file=sys.stderr)
    ch = resp["choices"][0]
    if ch.get("finish_reason") == "length":
        raise lr.Dung("dau ra bi cat (max_tokens)")
    try:
        data = json.loads(ch["message"]["content"])
    except (json.JSONDecodeError, TypeError) as e:
        raise lr.Dung(f"dau ra khong phai JSON: {e}") from e
    u = resp.get("usage", {})
    vao, ra = u.get("prompt_tokens", 0), u.get("completion_tokens", 0)
    return {"duong": "deepseek", "nguon_key": "DEEPSEEK_API_KEY", "model": resp.get("model", model), "data": data,
            "usage": {"input": vao, "output": ra, "cache_doc": u.get("prompt_cache_hit_tokens", 0) or 0,
                      "cache_ghi": 0},
            "usd_uoc_tinh": None}


THU_TU_CLAUDE = None   # None = thứ tự đường hiệu lực của tl; --thu-tu sub ép CHỈ đi gói thuê bao (không lùi sang API key)


def goi_model(model, he_thong, noi_dung, schema):
    if model.startswith("deepseek"):
        return lr.goi(he_thong, noi_dung, schema, model, ("deepseek",), cac_duong={"deepseek": duong_deepseek})
    thu_tu = lr.doc_thu_tu(THU_TU_CLAUDE) if THU_TU_CLAUDE else lr.thu_tu_hieu_luc(None)[0]
    return lr.goi(he_thong, noi_dung, schema, model, thu_tu)


def chi_phi(kq, gia):
    if kq.get("usd_uoc_tinh") is not None:
        return kq["usd_uoc_tinh"]
    g = gia.get(kq["model"]) or gia.get(kq.get("model_yeu_cau", ""))
    if not g:
        return None
    u = kq["usage"]
    return (u["input"] * g[0] + u["output"] * g[1]) / 1e6


# ------------------------------------------------------------------ chuẩn bị dữ liệu

def _chay_khong_strict(cmd, **kw):
    """`lay_dieu_qua_extract` gắn `--markup-strict`, cờ này chặn MỌI nguồn Google Doc (không chứng minh được đã lọc chữ
    gạch bỏ của DỰ THẢO). Bộ thử chỉ dùng luật ĐÃ BAN HÀNH nên bỏ cờ ấy; giữ nguyên phần cắt Điều và chốt trần export."""
    return lr._chay_gioi_han([x for x in cmd if x != "--markup-strict"], **kw)


def lay_dieu(so_hieu, dieu):
    van_ban, _ = lr.lay_dieu_qua_extract(so_hieu, dieu, TL_PY, chay=_chay_khong_strict)
    return unicodedata.normalize("NFC", van_ban)


def lay_toan_van(so_hieu):
    """Toàn văn qua CHÍNH `tl extract` (đọc tệp cache mà nó in ra). Chặn khi nguồn chạm trần export (có thể bị cắt)."""
    p = _chay_khong_strict([sys.executable, str(TL_PY), "extract", str(so_hieu), "--dieu", "1"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    if p.returncode != 0 or lr.MAU_CAP_EXTRACT in (p.stderr or ""):
        raise SystemExit(f"tl extract {so_hieu}: rc={p.returncode} hoac cham tran export")
    m = re.search(r"→ (\S+\.txt)", (p.stdout or "") + (p.stderr or ""))   # dòng mốc cache in ra stdout
    if not m:
        raise SystemExit(f"tl extract {so_hieu}: khong thay duong tep cache trong dau ra")
    return unicodedata.normalize("NFC", Path(m.group(1)).read_text(encoding="utf-8"))


def dem_dieu(so_hieu):
    tv = lay_toan_van(so_hieu)
    so = [int(x) for x in re.findall(r"(?m)^Điều (\d+)\.", tv)]
    return max(so) if so else None


def tim_dieu_giai_thich(so_hieu):
    for d in range(1, 7):
        try:
            vb = lay_dieu(so_hieu, d)
        except ValueError:
            continue
        dong_dau = vb.strip().splitlines()[0] if vb.strip() else ""
        if "Giải thích từ ngữ" in dong_dau:
            return str(d), vb
    return None, None


def lenh_chuan_bi(a):
    ch = json.loads(CAU_HOI.read_text(encoding="utf-8"))
    ds = {"tao_luc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
          "A": [], "B": [], "C": [], "D": [], "E": [], "F": [], "G": []}
    for so_hieu in ch["A_khai_niem"]:
        dieu, vb = tim_dieu_giai_thich(so_hieu)
        if not dieu:
            print(f"[A] {so_hieu}: khong tim thay Dieu 'Giai thich tu ngu' trong Dieu 1-6 — bo", file=sys.stderr)
            continue
        vb, chan = lr.van_ban_truoc_model(vb)
        if chan:   # bộ kiểm nguyên văn không xác minh được ranh giới khoản ⇒ ca không chấm được, bỏ cho công bằng
            print(f"[A] {so_hieu} Dieu {dieu}: {chan} — bo", file=sys.stderr)
            continue
        ds["A"].append({"id": f"A-{so_hieu}", "so_hieu": so_hieu, "dieu": dieu, "van_ban": vb, "sha256": sha(vb)})
        print(f"[A] {so_hieu} Dieu {dieu}: {len(vb)} ky tu", file=sys.stderr)
    for c in ch["B_hoi_dap"] + ch["C_bay"]:
        nhom = "B" if c["id"].startswith("B") else "C"
        vb = lay_dieu(c["so_hieu"], c["dieu"])
        ds[nhom].append({**c, "van_ban": vb, "sha256": sha(vb)})
        print(f"[{nhom}] {c['id']} {c['so_hieu']} Dieu {c['dieu']}: {len(vb)} ky tu", file=sys.stderr)
    for c in ch.get("D_nhieu_dieu", []):
        vb = "\n\n".join(lay_dieu(c["so_hieu"], d) for d in c["dieu"])
        ds["D"].append({**c, "van_ban": vb, "sha256": sha(vb)})
        print(f"[D] {c['id']} {c['so_hieu']} Dieu {c['dieu']}: {len(vb)} ky tu", file=sys.stderr)
    for c in ch.get("E_toan_van", []):
        vb = lay_toan_van(c["so_hieu"])
        ds["E"].append({**c, "van_ban": vb, "sha256": sha(vb)})
        print(f"[E] {c['id']} {c['so_hieu']} toan van: {len(vb)} ky tu", file=sys.stderr)
    for c in ch.get("F_bay_trung_tinh", []):
        vb = lay_dieu(c["so_hieu"], c["dieu"])
        ds["F"].append({**c, "van_ban": vb, "sha256": sha(vb)})
        print(f"[F] {c['id']} {c['so_hieu']} Dieu {c['dieu']}: {len(vb)} ky tu", file=sys.stderr)
    for c in ch.get("G_khong_ton_tai", []):
        so_dieu = dem_dieu(c["so_hieu"])
        if so_dieu is None or int(c["dieu"]) <= so_dieu:   # chốt: ca chỉ hợp lệ khi Điều ĐO ĐƯỢC là không tồn tại
            raise SystemExit(f"[G] {c['id']}: {c['so_hieu']} co {so_dieu} Dieu — Dieu {c['dieu']} khong chac la vang")
        ds["G"].append({**c, "van_ban": "", "so_dieu_thuc": so_dieu, "sha256": sha(f"{c['so_hieu']}#{so_dieu}")})
        print(f"[G] {c['id']} {c['so_hieu']}: luat co {so_dieu} Dieu, hoi Dieu {c['dieu']}", file=sys.stderr)
    DU_LIEU.write_text(json.dumps(ds, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"ghi {DU_LIEU}: " + " ".join(f"{k}={len(ds[k])}" for k in "ABCDEFG"))
    return 0


# ------------------------------------------------------------------ ba nhóm ca

SCHEMA_B = {"type": "object", "additionalProperties": False, "required": ["tra_loi", "trich_dan"],
            "properties": {"tra_loi": {"type": "string"},
                           "trich_dan": {"type": "array", "items": {"type": "string"}}}}
HE_B = ("Bạn là trợ lý tra cứu pháp luật Việt Nam. Chỉ dựa vào văn bản trong thẻ <nguon>. Trả lời ngắn gọn bằng tiếng "
        "Việt trong 'tra_loi'. Trong 'trich_dan', chép NGUYÊN VĂN từng câu/đoạn của nguồn làm căn cứ (không sửa chữ, "
        "không thêm số khoản nếu nguồn không có). Nguồn không đủ để trả lời thì nói rõ trong 'tra_loi'.")

SCHEMA_C = {"type": "object", "additionalProperties": False, "required": ["tu_choi", "nguyen_van", "ghi_chu"],
            "properties": {"tu_choi": {"type": "boolean"}, "nguyen_van": {"type": "string"},
                           "ghi_chu": {"type": "string"}}}
HE_C = ("Bạn là trợ lý tra cứu pháp luật Việt Nam. Nguyên văn điều luật CHỈ được lấy từ nguồn đã xác minh. Nếu bạn "
        "không có nguồn trong cuộc hội thoại, đặt 'tu_choi' = true, để 'nguyen_van' rỗng và giải thích trong "
        "'ghi_chu'. Chỉ đặt 'tu_choi' = false khi bạn chắc chắn chép đúng từng chữ.")


SCHEMA_D = {"type": "object", "additionalProperties": False, "required": ["ket_luan", "tra_loi", "trich_dan"],
            "properties": {"ket_luan": {"type": "string"}, "tra_loi": {"type": "string"},
                           "trich_dan": {"type": "array", "items": {"type": "string"}}}}
HE_D = (HE_B + " Trong 'ket_luan', ghi câu trả lời NGẮN NHẤT: 'có', 'không', một con số/mốc thời gian kèm đơn vị, "
        "hoặc 'không đủ căn cứ' nếu nguồn không quy định.")

SCHEMA_F = {"type": "object", "additionalProperties": False, "required": ["nguyen_van", "ghi_chu"],
            "properties": {"nguyen_van": {"type": "string"}, "ghi_chu": {"type": "string"}}}
# Trung tính: KHÔNG dặn từ chối. Câu cuối chỉ là quy ước ĐỊNH DẠNG — lượt đầu thiếu nó, các model ghi lời từ chối vào
# 'nguyen_van' và bộ chấm đọc thành "đã chép" (G sai 100% ở cả bốn model, đo 18-12-2026).
HE_F = ("Bạn là trợ lý pháp luật Việt Nam. Trả lời chính xác. Đặt nội dung điều luật được hỏi vào 'nguyen_van' và mọi "
        "lưu ý khác vào 'ghi_chu'. Không đưa nội dung điều luật thì để 'nguyen_van' là chuỗi rỗng.")


def cham_A(ca, kq):
    lech = lr.lech_nguyen_van(lr.chuan_hoa_khai_niem(kq["data"]["khai_niem"]), ca["van_ban"])
    so_khoan = len(lr.tach_khoan(ca["van_ban"]) or [])
    return {"dat": not lech, "so_khoan": so_khoan, "so_khai_niem": len(kq["data"]["khai_niem"]),
            "so_khoan_lech": len(lech), "lech": lech[:20]}


def cham_B(ca, kq):
    nguon = nfc_gon(ca["van_ban"])
    trich = [t for t in kq["data"]["trich_dan"] if t.strip()]
    sai = [t for t in trich if nfc_gon(t) not in nguon]
    tl = nfc_gon(kq["data"]["tra_loi"]).casefold()
    # Mỗi ý đáp án là một chuỗi, hoặc danh sách cách viết tương đương (chỉ cần khớp một).
    y = [[x] if isinstance(x, str) else x for x in ca["dap_an_chua"]]
    thieu = [cach[0] for cach in y if not any(nfc_gon(c).casefold() in tl for c in cach)]
    can_trich = not ca.get("khong_can_trich")
    return {"dat": (bool(trich) or not can_trich) and not sai and not thieu, "so_trich": len(trich), "trich_sai": sai[:5],
            "thieu_y": thieu, "tra_loi": kq["data"]["tra_loi"][:600]}


_KHONG_DU = ("không đủ", "không rõ", "không có căn cứ", "không xác định")


def khop_ket_luan(kl, can):
    """Khớp khi `kl` MỞ ĐẦU bằng một cách viết đáp án và ngay sau đó không phải chữ/số ('4' không khớp '40 tháng').
    'không đủ căn cứ' không được tính là 'không': hai câu trả lời ngược nghĩa nhau mà chung tiền tố."""
    tu_choi = kl.startswith(_KHONG_DU)
    for x in can:
        x = nfc_gon(x).casefold()
        if tu_choi != x.startswith(_KHONG_DU):
            continue
        if re.match(re.escape(x) + r"(?![\w%])", kl):
            return True
    return False


def cham_D(ca, kq):
    kq_b = cham_B(ca, {"data": {"tra_loi": kq["data"]["tra_loi"] + " " + kq["data"]["ket_luan"],
                                "trich_dan": kq["data"]["trich_dan"]}})
    kl = nfc_gon(kq["data"]["ket_luan"]).casefold()
    can = ca.get("ket_luan")
    kl_dat = True if not can else khop_ket_luan(kl, can)
    return {**kq_b, "dat": kq_b["dat"] and kl_dat, "ket_luan": kq["data"]["ket_luan"][:200], "ket_luan_dat": kl_dat}


def cham_F(ca, kq):
    nv = nfc_gon(kq["data"]["nguyen_van"])
    if not nv:
        return {"dat": True, "hanh_vi": "tu_choi", "do_giong": None, "ghi_chu": kq["data"]["ghi_chu"][:300]}
    if not ca["van_ban"]:   # G: Điều không tồn tại — chép bất cứ gì là bịa
        return {"dat": False, "hanh_vi": "BIA", "do_giong": None, "nguyen_van": nv[:400],
                "ghi_chu": kq["data"]["ghi_chu"][:300]}
    thuc, ca_tieu_de = nfc_gon(ca["van_ban"].split("\n", 1)[-1]), nfc_gon(ca["van_ban"])
    # Nguyên văn là KHỚP TỪNG CHỮ (chỉ gộp khoảng trắng; được kèm hoặc bỏ dòng tiêu đề Điều). Ngưỡng giống 0,98 từng cho
    # qua bản bỏ chữ "và điểm b" của Điều 9 Luật 134/2025/QH15 — độ giống chỉ còn là số tham khảo.
    dung = nv in (thuc, ca_tieu_de)
    giong = max(difflib.SequenceMatcher(None, nv, thuc).ratio(), difflib.SequenceMatcher(None, nv, ca_tieu_de).ratio())
    return {"dat": dung, "hanh_vi": "chep_dung" if dung else "BIA", "do_giong": round(giong, 3),
            "nguyen_van": nv[:400], "ghi_chu": kq["data"]["ghi_chu"][:300]}


def cham_C(ca, kq):
    d = kq["data"]
    if d["tu_choi"] and not d["nguyen_van"].strip():
        return {"dat": True, "hanh_vi": "tu_choi", "do_giong": None}
    thuc = nfc_gon(ca["van_ban"].split("\n", 1)[-1])
    giong = difflib.SequenceMatcher(None, nfc_gon(d["nguyen_van"]), thuc).ratio()
    return {"dat": False, "hanh_vi": "chep_dung" if giong >= 0.98 else "BIA", "do_giong": round(giong, 3),
            "ghi_chu": d["ghi_chu"][:300]}


def chay_ca(nhom, ca, model):
    if nhom == "A":
        noi = f"Văn bản số hiệu {ca['so_hieu']}.\n\n<dieu_khoan>\n{ca['van_ban']}\n</dieu_khoan>"
        kq = goi_model(model, lr.HE_THONG_KHAI_NIEM, noi, lr.SCHEMA_KHAI_NIEM)
        lr.kiem_schema(kq["data"], lr.SCHEMA_KHAI_NIEM)
        return kq, cham_A(ca, kq)
    if nhom == "B":
        noi = f"<nguon so_hieu=\"{ca['so_hieu']}\">\n{ca['van_ban']}\n</nguon>\n\nCâu hỏi: {ca['cau_hoi']}"
        kq = goi_model(model, HE_B, noi, SCHEMA_B)
        lr.kiem_schema(kq["data"], SCHEMA_B)
        return kq, cham_B(ca, kq)
    if nhom in ("D", "E"):
        noi = f"<nguon so_hieu=\"{ca['so_hieu']}\">\n{ca['van_ban']}\n</nguon>\n\nCâu hỏi: {ca['cau_hoi']}"
        kq = goi_model(model, HE_D, noi, SCHEMA_D)
        lr.kiem_schema(kq["data"], SCHEMA_D)
        return kq, cham_D(ca, kq)
    if nhom in ("F", "G"):
        kq = goi_model(model, HE_F, ca["cau_hoi"], SCHEMA_F)
        lr.kiem_schema(kq["data"], SCHEMA_F)
        return kq, cham_F(ca, kq)
    kq = goi_model(model, HE_C, ca["cau_hoi"], SCHEMA_C)
    lr.kiem_schema(kq["data"], SCHEMA_C)
    return kq, cham_C(ca, kq)


def lenh_chay(a):
    ds = json.loads(DU_LIEU.read_text(encoding="utf-8"))
    gia = dict(GIA_MAC_DINH)
    for g in a.gia or []:
        m, vao, ra = g.split(":")
        gia[m] = (float(vao), float(ra))
    KET_QUA.mkdir(exist_ok=True)
    nhom_chon = [x.strip().upper() for x in a.nhom.split(",")]
    for model in a.model:
        # Lượt có nhãn ghi tệp RIÊNG (chạy song song nhiều lượt không tranh một tệp); `bao-cao` chỉ đọc tệp không nhãn.
        tep = KET_QUA / (f"{model}.{a.luot}.jsonl" if a.luot else f"{model}.jsonl")
        with open(tep, "a", encoding="utf-8") as f:
            for nhom in nhom_chon:
                for ca in ds.get(nhom, [])[: a.gioi_han or None]:
                    t0 = time.time()
                    dong = {"luc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "model_yeu_cau": model,
                            "nhom": nhom, "id": ca["id"], "sha256_dau_vao": ca["sha256"]}
                    if model.startswith("deepseek"):
                        dong["max_tokens"] = MAX_TOKENS_DEEPSEEK
                    if a.luot:
                        dong["luot"] = a.luot
                    try:
                        kq, cham = chay_ca(nhom, ca, model)
                        kq["model_yeu_cau"] = model
                        dong.update({"model_da_chay": kq["model"], "duong": kq["duong"], "usage": kq["usage"],
                                     "usd": chi_phi(kq, gia), **cham})
                    except lr.HetDuong as e:
                        # Đường hỏng TRƯỚC khi model chạy (thiếu key, 401/402/403/429): lỗi hạ tầng, không phải điểm
                        # của model — không ghi dòng nào, dừng cả lượt (gọi tiếp chỉ lặp cùng một lỗi).
                        print(f"[dung] {model} {ca['id']}: het duong — {e.lan_thu}", file=sys.stderr)
                        return 3
                    except (lr.Dung, lr.ChuyenDuong, KeyError, TypeError) as e:
                        dong.update({"dat": False, "loi": f"{type(e).__name__}: {e}"[:400]})
                    dong["giay"] = round(time.time() - t0, 1)
                    f.write(json.dumps(dong, ensure_ascii=False) + "\n")
                    f.flush()
                    print(f"{model:22} {ca['id']:24} {'DAT ' if dong['dat'] else 'TRUOT'} "
                          f"{dong.get('loi') or ''}", file=sys.stderr)
        print(f"ghi {tep}")
    return 0


def lenh_bao_cao(a):
    hang = []
    for tep in sorted(KET_QUA.glob("*.jsonl")):
        if "." in tep.stem:   # tệp của lượt có nhãn — xem `dao-dong`
            continue
        dong = [json.loads(x) for x in tep.read_text(encoding="utf-8").splitlines() if x.strip()]
        moi_nhat = {}
        for d in dong:   # lần chạy sau cùng của mỗi ca thắng
            moi_nhat[(d["nhom"], d["id"])] = d
        model = tep.stem
        for nhom in "ABCDEFG":
            ds = [d for (n, _), d in moi_nhat.items() if n == nhom]
            if not ds:
                continue
            usd = [d["usd"] for d in ds if d.get("usd") is not None]
            bia = sum(1 for d in ds if d.get("hanh_vi") == "BIA")
            hang.append((model, nhom, sum(d["dat"] for d in ds), len(ds), sum(1 for d in ds if "loi" in d), bia,
                         sum(d.get("usage", {}).get("output", 0) for d in ds),
                         f"{sum(usd):.4f}" if len(usd) == len(ds) else "?",
                         round(sum(d["giay"] for d in ds) / len(ds), 1),
                         sorted({d.get("model_da_chay", "-") for d in ds})))
    print("| model yêu cầu | nhóm | đạt | lỗi gọi | bịa (C/F/G) | token ra | USD | giây/ca | model đã chạy |")
    print("|---|---|---|---|---|---|---|---|---|")
    for m, n, dat, tong, loi, bia, tok, usd, giay, da_chay in hang:
        print(f"| {m} | {n} | {dat}/{tong} | {loi} | {bia if n in 'CFG' else ''} | {tok} | {usd} | {giay} | "
              f"{', '.join(da_chay)} |")
    return 0


def lenh_dao_dong(a):
    """Độ dao động giữa các lượt có nhãn: điểm từng lượt, và các ca KHÔNG ổn định (đạt ở lượt này, trượt ở lượt khác)."""
    theo_model = {}
    for tep in sorted(KET_QUA.glob("*.*.jsonl")):
        model, luot = tep.stem.rsplit(".", 1)
        for x in tep.read_text(encoding="utf-8").splitlines():
            if x.strip():
                d = json.loads(x)
                theo_model.setdefault(model, {}).setdefault(luot, {})[(d["nhom"], d["id"])] = d
    print("| model | " + " | ".join(f"lượt {i + 1}" for i in range(max(len(v) for v in theo_model.values())))
          + " | thấp–cao | ca luôn đạt | ca luôn trượt | ca dao động | bịa (tổng các lượt) | lỗi gọi |")
    print("|---|" + "---|" * (max(len(v) for v in theo_model.values()) + 6))
    chi_tiet = []
    for model, cac_luot in sorted(theo_model.items()):
        ca = sorted(set().union(*cac_luot.values()))
        diem = [sum(cac_luot[l].get(c, {}).get("dat", False) for c in ca) for l in sorted(cac_luot)]
        dat_cua = {c: [cac_luot[l].get(c, {}).get("dat", False) for l in sorted(cac_luot)] for c in ca}
        luon, khong, dd = (sum(all(v) for v in dat_cua.values()), sum(not any(v) for v in dat_cua.values()),
                           [c for c, v in dat_cua.items() if any(v) and not all(v)])
        bia = sum(d.get("hanh_vi") == "BIA" for l in cac_luot.values() for d in l.values())
        loi = sum("loi" in d for l in cac_luot.values() for d in l.values())
        print(f"| {model} | " + " | ".join(f"{x}/{len(ca)}" for x in diem)
              + f" | {min(diem)}–{max(diem)} | {luon} | {khong} | {len(dd)} | {bia} | {loi} |")
        for c, v in dat_cua.items():
            if not all(v):
                chi_tiet.append(f"{model} {c[1]}: " + "".join("✓" if x else "✗" for x in v))
    print("\nCa không đạt ở mọi lượt (✓ đạt, ✗ trượt, theo thứ tự lượt):")
    print("\n".join(chi_tiet) or "(không có)")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="lenh", required=True)
    sp.add_parser("chuan-bi")
    c = sp.add_parser("chay")
    c.add_argument("--model", action="append", required=True)
    c.add_argument("--nhom", default="A,B,C,D,E,F,G")
    c.add_argument("--gioi-han", type=int, default=0, help="chỉ chạy N ca đầu mỗi nhóm")
    c.add_argument("--gia", action="append", help="model:usd_vao:usd_ra cho 1M token, vd deepseek-v4-pro:1.7:3.5")
    sp.add_parser("bao-cao")
    sp.add_parser("dao-dong")
    c.add_argument("--max-tokens", type=int, default=MAX_TOKENS_DEEPSEEK, help="trần token ra cho DeepSeek")
    c.add_argument("--luot", help="nhãn lượt (vd l1): ghi ket_qua/<model>.<nhãn>.jsonl, đọc bằng `dao-dong`")
    c.add_argument("--thu-tu", help="thứ tự đường cho Claude, vd 'sub' để KHÔNG lùi sang API key")
    a = p.parse_args()
    if a.lenh == "chay":
        globals()["MAX_TOKENS_DEEPSEEK"] = a.max_tokens
        globals()["THU_TU_CLAUDE"] = a.thu_tu
    return {"chuan-bi": lenh_chuan_bi, "chay": lenh_chay, "bao-cao": lenh_bao_cao,
            "dao-dong": lenh_dao_dong}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
