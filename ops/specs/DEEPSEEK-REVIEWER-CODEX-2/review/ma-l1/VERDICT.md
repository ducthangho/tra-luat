VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/3434ea94/ket-qua.json); `kiem-verdict` xác nhận hợp lệ, rc=0.

- SHA review: `8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0`.
- Tree: `e97da9e23c4c4bddc87da4a955484eb984c64d00`.
- Nền: `70b62c38b9b7f78fd896bdbb399b8a793f141885`.
- Đặc tả r2/g1: băm tự đo khớp `f48eec4a75b94e0e302548b896605807769e14868285c661c205579dea04f3af`.
- Đúng write set: 7 tệp, 284 dòng thêm; classifier trả `sensitive`.

Reviewer thực tế theo metadata run: `openai_codex / codex_cli / machine`, họ `openai`; model/effort phục vụ không đo được. Môi trường Linux, Python 3.13.18, sandbox `workspace-write`; không sửa checkout. HEAD/tree và trạng thái Git đầu–cuối không đổi; chưa đối chiếu toàn bộ nội dung ignored.

**Windows:** bước 1 không khớp làn lưu trữ; bước 2 khớp vì chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2: **required**. Chưa có bằng chứng cặp nền/ứng viên Windows trong lượt này.

| class_slug | Bất biến | Số chỗ/nhóm đã quét | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình đúng đi hết vòng; cấu hình sai bị chặn | 9 cửa, từ hai vai lease tới `mo-lai` | Không | Sạch trong phạm vi B1/B2 | — |
| `loi-phep-do-thanh-dat` | Đột biến §6 chết đúng hành vi, không nhờ sập | 2 bộ đột biến, 110 đột biến | Không | Sạch trong phạm vi T9; M01 không được coi là đã vá | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca có đối chứng và kiểm đầu ra hợp đồng | 4 nhóm ca | Không | Sạch | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu khớp các cổng thực tế | 4 đoạn sửa, thêm quét docs/adapters | Không | Sạch | — |
| `hoi-quy-ngoai-deepseek` | Không đổi hành vi ngoài DeepSeek | 3 nhóm đối chứng | Không | Sạch trong phạm vi đo | — |

**Findings:** không có finding mới.

Ba điểm executor nêu đã được xét riêng:

- Lease Reviewer có `reviewer_model_family` dư khác họ chính vẫn được nhận; B1.4 chỉ yêu cầu đồng nhất ba trường đã liệt kê tại [lease_publish.py:317](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/lease_publish.py:317).
- `_ds_hop_le` nhận ngữ cảnh reviewer Codex mang họ Gemini khi sửa tay state; B2 không yêu cầu đối chiếu họ tại [packet_loop.py:672](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop.py:672). Hai điểm này chưa được siết, nhưng không vi phạm hợp đồng mã đã đóng băng.
- Bỏ B4 thực tế còn **1/17 ca đạt**, 16 ca đỏ. Không dùng “0/17” trong đặc tả làm số ca thực đo; đặc tả nằm ngoài đối tượng review.

**Đã kiểm và sạch.** Các lệnh Python đều đặt `PYTHONDONTWRITEBYTECODE=1`, tệp tạm nằm trong `nhap`.

| Lệnh/phép đo | Kết quả |
|---|---|
| `loc.py <kho> 0/1 ca ds1899_` | rc=0; 12/12 |
| `do_t9.py <kho> i/4`, đủ bốn mảnh | mỗi rc=0; tổng 47/47 |
| `do_t9.py <kho> --tu-kiem` | rc=0; 6/6 |
| `do_lease.py <kho>` | rc=0; 50/50 + 13/13 đột biến |
| `do_lease.py <kho> --gay-sap` | rc=1 đúng kỳ vọng; bác lỗi sập |
| `probe.py` | rc=0; 34.320 cấu hình chỉ nhận đúng 4/5 cấu hình; 1.050 đầu vào sai bị chặn; 1.064 đối chứng ngoài DeepSeek và 315 lease thật không lệch nền |
| `state_probe.py` | rc=0; 240 state sai trả mã 8, giữ nguyên byte |
| `flow_probe.py` | rc=0; 8/8 đường Desktop/Service qua `accept`, `mo-lai` |
| `deepseek_ban_va_test.py` | rc=0; 17/17 ca, 166/166 đột biến |
| `doctrine-scan`, `adr-song`, `git diff --check` | rc=0; lần lượt 21 tệp sạch, 72/72 ADR, không lỗi |
| Ruff contract | rc=0; `3 []` |

**Failed và không đo được:** `bien_nhan_v2_test.py` trả rc=1: **100/104 ca**, 168/168 đột biến, 2/2 tự kiểm. Bốn ca `c1`, `c14`, `c40`, `c76` vướng `origin/HEAD` trỏ ref không tồn tại. Chạy mã validator nền và ứng viên trên cùng clone đều trả rc=2 với cùng chẩn đoán. Không tính T4 là pass.

Bare Ruff trả rc=1 ở cả nền và ứng viên, cùng 16 diagnostics; **delta=0** đạt tiêu chí không tăng lỗi. Không có ca `skipped` trong các nhóm chọn lọc đã báo đạt.

**Not run:** Windows, CI, `full_mutant_audit`, toàn bộ `packet_loop_test.py` và toàn bộ `lease_publish_test.py`. Không nâng các số đo được cung cấp trong prompt thành kết quả tự kiểm.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu bằng chứng Windows và các gate đầy đủ trên exact SHA; T4 còn đỏ trong môi trường clone này. Chi tiết lệnh, rc và log ở [evidence.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3434ea94/evidence.json).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "DEEPSEEK-REVIEWER-CODEX-2",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0",
  "luc": "2026-12-28T16:13:13Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [],
  "doi_chieu": []
}
```

KET_LUAN: approve
