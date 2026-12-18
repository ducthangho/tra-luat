#!/usr/bin/env python3
"""Tổng hợp ket_qua/code.jsonl của `phat_lai.py`.

Loại khỏi bảng (in riêng lý do):
- hạ tầng hỏng: không model nào thực chạy (`model_da_chay` rỗng, vd 401 trước lời gọi đầu tiên);
- không sạch: thư mục lượt có trong LOAI_BO kèm lý do.
Chi phí DeepSeek tính lại từ token trong `modelUsage` của agent.out theo giá CAO ĐIỂM niêm yết 18-12-2026 — con số
`total_cost_usd` của Claude Code áp bảng giá Anthropic nên sai với backend DeepSeek. Claude đi gói thuê bao: cột USD là
ước tính của CLI theo giá API, không phải tiền bị trừ.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KQ = Path(__file__).resolve().parent / "ket_qua" / "code.jsonl"
# (vào cache-miss, vào cache-hit, ra) USD / 1M token, giờ cao điểm
GIA_DS = {"deepseek-flash": (0.30, 0.006, 1.20), "deepseek-v4-pro": (1.32, 0.044, 3.96)}
LOAI_BO = {
    "wp1619-deepseek-flash-l1-043749": "bắt đầu ~1,5 phút trước khi khoá quyền đọc kho chính và scratchpad "
                                       "(nơi có bản vá thật) — chạy lại với nhãn l1r",
}


def usd_deepseek(thu_muc, model):
    try:
        # ưu tiên bản chép trong kho (thư mục lượt ở /opt/eval/runs là tạm); lượt mới chưa chép thì đọc tại chỗ
        chep = KQ.parent / "agent_out" / f"{Path(thu_muc).name}.json"
        out = (chep if chep.exists() else Path(thu_muc) / "agent.out").read_text(encoding="utf-8")
        d = json.JSONDecoder().raw_decode(out[out.index("{"):])[0]
    except (OSError, ValueError):
        return None
    tong = 0.0
    for ten, u in (d.get("modelUsage") or {}).items():
        g = GIA_DS.get(ten) or GIA_DS.get(model)
        if not g:
            return None
        tong += (u.get("inputTokens", 0) + u.get("cacheCreationInputTokens", 0)) * g[0] / 1e6
        tong += u.get("cacheReadInputTokens", 0) * g[1] / 1e6 + u.get("outputTokens", 0) * g[2] / 1e6
    return tong


def main():
    hang, bo, ban_ghi = [], [], []
    moi_nhat = {}
    for x in KQ.read_text(encoding="utf-8").splitlines():   # dòng SAU CÙNG của mỗi thư mục lượt thắng (cham_lai.py)
        d = json.loads(x)
        moi_nhat[d["thu_muc"]] = d
    for d in moi_nhat.values():
        ten = Path(d["thu_muc"]).name
        if not d.get("model_da_chay"):
            bo.append((ten, "hạ tầng hỏng: " + (d.get("loi_cuoi") or "")[:80]))
            continue
        if ten in LOAI_BO:
            bo.append((ten, "không sạch: " + LOAI_BO[ten]))
            continue
        m = d["model_yeu_cau"]
        usd = usd_deepseek(d["thu_muc"], m) if m.startswith("deepseek") else d.get("usd_cli")
        luot = {"l1r": "l1"}.get(d.get("luot") or "l1", d.get("luot") or "l1")   # l1r = bản chạy lại sạch của l1
        ban_ghi.append((d["packet"], m, luot, d.get("an_dat") or 0, d.get("an_tong") or 0, d.get("hoi_quy_do") or 0,
                        d["giay"], usd))
        if luot != "l1":
            continue   # hai bảng dưới giữ nguyên phạm vi lượt 1 để so được với kết quả đã báo
        hang.append((d["packet"], m, f"{d.get('an_dat')}/{d.get('an_tong')}",
                     f"{(d.get('hoi_quy_tong') or 0) - (d.get('hoi_quy_do') or 0)}/{d.get('hoi_quy_tong')}",
                     d["giay"], d.get("so_luot_agent"), (d.get("diff_stat") or ["-"])[0].strip(),
                     "?" if usd is None else f"{usd:.2f}" + ("" if m.startswith("deepseek") else " (ước tính, gói)"),
                     ",".join(d["model_da_chay"])))
    print("| packet | model | test ẩn | hồi quy | giây | lượt công cụ | diff | USD | model đã chạy |")
    print("|---|---|---|---|---|---|---|---|---|")
    for h in sorted(hang):
        print("| " + " | ".join(str(c) for c in h) + " |")
    tong = {}
    for h in hang:
        t = tong.setdefault(h[1], [0, 0, 0, 0, 0, 0.0, 0])
        a_, b_ = (int(x) for x in h[2].split("/"))
        c_, d_ = (int(x) for x in h[3].split("/"))
        t[0] += a_; t[1] += b_; t[2] += d_ - c_; t[3] += a_ == b_; t[4] += 1; t[6] += h[4]
        if not str(h[7]).startswith("?"):
            t[5] += float(str(h[7]).split()[0])
    print("\n| model | packet đạt trọn | ca ẩn | ca hồi quy đỏ | tổng giây | USD (DeepSeek thật / Claude ước tính) |")
    print("|---|---|---|---|---|---|")
    for m_, t in sorted(tong.items()):
        print(f"| {m_} | {t[3]}/{t[4]} | {t[0]}/{t[1]} | {t[2]} | {t[6]} | {t[5]:.2f} |")
    dao_dong(ban_ghi)
    if bo:
        print("\nLoại khỏi bảng:")
        for ten, ly_do in bo:
            print(f"- {ten}: {ly_do}")
    print(GHI_CHU)


def dao_dong(ban_ghi):
    """Độ dao động giữa các lượt: một lượt ĐẠT khi đạt trọn ca ẩn VÀ không đỏ ca hồi quy nào."""
    cac_luot = sorted({b[2] for b in ban_ghi})
    if len(cac_luot) < 2:
        return
    theo = {}
    for p_, m_, l_, a_, t_, hq_, giay, usd in ban_ghi:
        theo.setdefault(m_, {}).setdefault(l_, {})[p_] = (a_, t_, hq_, giay, usd)
    print(f"\n## Độ dao động qua các lượt ({', '.join(cac_luot)})\n")
    print("| model | " + " | ".join(f"{l} (packet đạt · ca ẩn · hồi quy đỏ)" for l in cac_luot)
          + " | ổn định | dao động | luôn trượt | USD/lượt (TB) | giây/lượt (TB) |")
    print("|---|" + "---|" * (len(cac_luot) + 5))
    chi_tiet = []
    for m_, ll in sorted(theo.items()):
        o = []
        for l in cac_luot:
            r = ll.get(l, {})
            o.append(f"{sum(a == t and h == 0 for a, t, h, _, _ in r.values())}/{len(r)} · "
                     f"{sum(x[0] for x in r.values())}/{sum(x[1] for x in r.values())} · {sum(x[2] for x in r.values())}")
        packet = sorted({p for r in ll.values() for p in r})
        on = dd = luon = 0
        for p in packet:
            v = [ll.get(l, {}).get(p) for l in cac_luot]
            dat = [x is not None and x[0] == x[1] and x[2] == 0 for x in v]
            if all(dat):
                on += 1
            elif any(dat):
                dd += 1
            else:
                luon += 1
            if not all(dat):
                chi_tiet.append(f"{m_} {p}: " + " ".join("—" if x is None else f"{x[0]}/{x[1]}" + (f"+{x[2]}đỏ" if x[2] else "")
                                                           for x in v))
        usd = [x[4] for r in ll.values() for x in r.values() if x[4] is not None]
        giay = [x[3] for r in ll.values() for x in r.values()]
        print(f"| {m_} | " + " | ".join(o) + f" | {on} | {dd} | {luon} | "
              f"{(sum(usd) / len(ll)) if usd else 0:.2f} | {round(sum(giay) / len(ll))} |")
    print("\nPacket chưa đạt ở mọi lượt (ca ẩn đạt/tổng, +N đỏ = ca hồi quy đỏ; theo thứ tự lượt):")
    print("\n".join(f"- {x}" for x in chi_tiet) or "(không có)")


GHI_CHU = """
Ghi chú (đọc lý do từng ca trượt, 18-12-2026):
- kv1687_thieu_tep (Opus, V4-Pro): thiếu đối số TEP trả rc=2 của argparse thay vì 12. Vùng biên — đặc tả nói "ca sai đòi
  rc=12" nhưng không nêu riêng ca thiếu đối số.
- kv1687_reviewer_rong (V4-Pro): nhận verdict có reviewer rỗng (rc=0, phải 12) — thiếu một luật kiểm hợp lệ.
- moc_dot_bien_phai_khop_DUNG_MOT_CHO (Sonnet, hồi quy): mã mới thêm một chỗ khớp chuỗi ("findings", , làm mốc đột
  biến pl_f01_bo_findings có sẵn khớp 2 chỗ — đột biến có thể sửa nhầm chỗ và mất răng.
- Nhật ký proxy lọc (ket_noi_proxy_loc.jsonl, ket_noi_proxy_loc_dot2.jsonl): mọi kết nối của agent DeepSeek chỉ tới
  api.deepseek.com (lần TU_CHOI duy nhất là phép tự kiểm của cach_ly.sh, trước lượt đầu).
- Đợt 3 lượt (ket_noi_proxy_loc_dot3.jsonl): 985 kết nối được phép, đều tới api.deepseek.com. Ngoài phép tự kiểm, 6
  lần bị chặn tới api.github.com + api.githubcopilot.com theo cặp cùng giây: Claude Code tự nối máy chủ MCP GitHub khai
  trong `.mcp.json` của kho (có trong bản kho agent nhận) dù đã bật --strict-mcp-config — hành vi client lúc khởi động.
  Không có proxy lọc, proxy gốc sẽ gắn token GitHub thật vào các request ấy.
- Opus hau-merge lượt 2: viết docstring nhắc "§10.2.2" không kèm mốc cùng câu — ca t98b của kho canh quy ước này.
- wp1683: loại tường minh a125/a133/a209 — đỏ ngẫu nhiên ngay trên bản vá thật (đã đo 3 lần chấm).
- wp1561: loại n2_nem_dung_lai(_ghi_loi) — tiêm lỗi vào hàm phụ `_giu_bang_chung` không có trong đặc tả (4/4 model
  trượt). n2_nem_can_tn_gop (Sonnet, Opus) giữ: đo báo cáo của `_gop`, hàm có trong đặc tả. V4-Pro trượt 17 ca ẩn,
  phần lớn là quy tắc Q3 của đặc tả (sau khi nổ, các bước sau không được gọi).
"""


if __name__ == "__main__":
    main()
