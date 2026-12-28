VERDICT: changes_requested

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/44099f77/ket-qua.json). **M01 vẫn mở, mức P2.**

- SHA đã review: `8985d23c786a457d632b45898d039e7d41612488`.
- Tree: `6c17dfe49ec460100300a1a40c79840207e22365`.
- Base: `fdc876c4e25f2018ad2d054db950a2f674f50a1e`.
- Spec hash đã đối chiếu: `cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f`.
- Reviewer: `openai_codex / codex_cli / machine`, họ `openai`; model/effort phục vụ: `KHONG_DO_DUOC` từ hiện vật được cấp.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`. Checkout giữ nguyên HEAD/tree và trạng thái tracked/untracked ở hai mốc kiểm tra.

**Windows — `required`.** ADR-0060 M3: bước 1 không khớp vì đây không phải làn lưu trữ; bước 2 khớp vì diff chạm `.claude/dev/**`, đồng thời đặc tả khai `windows: required`. Dừng tại bước 2. Chưa có bằng chứng Windows hoàn tất để xác nhận đạt.

**Bảng lớp**

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình reviewer hợp lệ nhất quán qua các cửa | 8 cửa; 9 cấu hình lease; 872 đầu vào sai | — | Sạch trong phạm vi đo | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca kiểm hành vi phải giết đột biến đúng chốt | 15 ca; 113 đột biến đã chạy | — | Sạch trong phạm vi đo | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Điều f, k và protocol khớp mã | 4 đoạn sửa; tìm đối chiếu trong 122 tệp Markdown và kế hoạch AG | — | Sạch | — |
| `loi-phep-do-thanh-dat` | Lỗi thực thi/fixture không được tính là `GIET` | 6 điểm harness; 18 lượt phản chứng độc lập | M01 | Mở | P2 |

**ĐỐI CHIẾU LƯỢT TRƯỚC — M01: VÁ HỜ**

Các đường `KeyError`, `CalledProcessError` và giới hạn bắt `TypeError` đã được sửa. Tuy nhiên, cùng cơ chế biến ngoại lệ thành tín dụng giết đột biến vẫn tồn tại với tên ngoại lệ ngoài bộ nhận diện.

Phép đo độc lập trên bản sao ứng viên:

| Đầu vào | Kết quả |
|---|---|
| Không cài lỗi | 3/3 ca đạt |
| `KeyError`, `CalledProcessError` tại `_bieu_dien_duong` | 6/6 lượt thành `TIN_DUNG_GIA`, đúng |
| `Exception` tại `_bieu_dien_duong` và `_ds_duong` | 6/6 lượt thành `GIET`, sai |
| `decimal.InvalidOperation` tại `_bieu_dien_duong` | 3/3 lượt thành `GIET`, sai |

Lệnh: `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-44099f77 python3 /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-44099f77/probe_m01.py` — **rc=0**, tái hiện thành công. [Script](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-44099f77/probe_m01.py), [kết quả đầy đủ](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-44099f77/m01-probes.json).

**M01 — P2 — `loi-phep-do-thanh-dat`**

Vị trí chính: [packet_loop_test.py:21722](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21722), [packet_loop_test.py:21723](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21723).

Bộ tên loại riêng `Exception`; regex cũng không nhận tên này hoặc `InvalidOperation`. Khi ngoại lệ đi qua nhánh bắt rộng tại [packet_loop.py:2870](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop.py:2870), CLI trả mã 7 và thông báo ngoại lệ nhưng không có traceback. `_ds_doi` biến sai mã thoát thành `ChotDs`; [chay_suite:9315](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:9315) tiếp tục tính là `GIET`.

Đầu vào cụ thể: thêm `raise Exception('reviewer probe')` ở đầu `_bieu_dien_duong` trong bản sao, rồi chạy `ds1899_begin`. Kết quả:

```text
ChotDs: record-lease: đòi rc=0, được rc=7;
stderr='I2(Đ): KHÔNG_XÁC_ĐỊNH khi quét lease toàn kho: Exception: reviewer probe'
classification=GIET
```

Ca chết khi dựng lease, trước hành vi `begin-attempt` cần đo. Vì vậy số đột biến bị giết vẫn có thể chứa tín dụng giả.

Đề xuất vá cả lớp: nhận diện các chẩn đoán ngoại lệ được bọc tại mọi cửa liên quan, thay vì tiếp tục bổ sung từng tên vào danh sách. Chỉ cho qua những đường từ chối chủ ý đã xác định. Thêm ca trên bản sao thật cho `Exception` và ngoại lệ không có hậu tố `Error/Expired/Exception`, tại cả hai hàm đã tái hiện; đòi `TIN_DUNG_GIA`. Thêm đột biến bỏ từng chốt nhận diện, đồng thời giữ đối chứng lỗi hợp đồng thật thành `GIET`. Cần tránh bắt nhầm tên ngoại lệ xuất hiện như dữ liệu thông thường.

Giữ ID **M01** theo ADR-0069 Q5; không phát sinh finding mới M02.

**Đã kiểm và sạch**

| Lệnh/phép đo | rc | Bằng chứng |
|---|---:|---|
| `loc.py <kho> 0/1 ca ds1899_` | 0 | 13/13 ca |
| `lease_publish_test.py --chi-ca=t312_` | 0 | 1/1 ca; 50/50 đột biến đúng chốt |
| `lease_publish_test.py --chi-ca=t314_` | 0 | 1/1 ca; 13/13 đột biến đúng chốt |
| `loc.py <kho> 0/1 db ds` | 0 | **47** đột biến sản phẩm thực chạy, đều đúng chốt |
| `check_harness.py` sau sửa fixture reviewer | 0 | 3/3 đột biến harness; 6 đối chứng bộ chạy, khôi phục cờ đúng |
| `check_matrix.py` | 0 | 872 đầu vào sai bị chặn; 448 đầu vào ngoài DeepSeek không đổi; 315 lease không lệch cổng danh tính |
| `doctrine-scan --root .` | 0 | 21 tệp, không chép doctrine |
| `adr-song --root .` | 0 | 72 ADR khớp 72 dòng protocol |
| `git diff --check <base> <head>` | 0 | Không lỗi whitespace |

Thứ tự kiểm `execution_surface`, ca L23 bổ sung và câu sửa tại ADR-0071 điều f không gây lệch đo được.

Ruff 0.17.8: bare lint `--no-cache --select F` trên năm tệp Python **failed, rc=1 ở cả nền và ứng viên**, cùng 16 chẩn đoán; delta 0 sau đối chiếu dịch dòng. Ruff pin/probe contract: **passed**, 3 điểm kiểm, không lỗi.

**Không đo được / chưa chạy**

- Helper `loc.py` bỏ qua 14 đột biến harness nhưng vẫn in tổng `61/61`; không coi tổng ấy là 61 đột biến đã đạt. Đã chạy riêng 3; 11 còn lại `not_run`.
- Bộ `packet_loop_test.py` đầy đủ, `bien_nhan_v2_test.py`, `deepseek_ban_va_test.py` đầy đủ, CI và Windows: `not_run` trong lượt này. Không nhận các lượt đang chạy ngoài phiên là pass.
- Ref đặc tả được cấp chưa chứa toàn văn verdict mã lượt 3. Đối chiếu lịch sử M01 dựa trên prompt; bằng chứng hiện tại do reviewer tự chạy.
- Chưa xác minh độc lập authority/lease g2 trên GitHub vì phạm vi review cấm mạng.
- Các giới hạn §10 của đặc tả được giữ nguyên.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "DEEPSEEK-REVIEWER-CODEX",
  "loai": "ma",
  "luot": 4,
  "doi_tuong": "8985d23c786a457d632b45898d039e7d41612488",
  "luc": "2026-12-28T13:20:02Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M01",
      "class_slug": "loi-phep-do-thanh-dat",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "loi-phep-do-thanh-dat",
      "finding_ids": [
        "M01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M01",
      "class_slug": "loi-phep-do-thanh-dat",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã chạy probe_m01.py trên bản sao của SHA 8985d23c786a457d632b45898d039e7d41612488, rc=0: 3 ca gốc đạt; 6 lượt KeyError/CalledProcessError được phân loại TIN_DUNG_GIA; 9 lượt Exception tại _bieu_dien_duong/_ds_duong hoặc decimal.InvalidOperation tại _bieu_dien_duong vẫn bị tính GIET qua ChotDs dù record-lease lỗi rc=7. Bằng chứng: /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-44099f77/m01-probes.json. Cùng cơ chế M01 nêu trong prompt; toàn văn verdict mã lượt 3 không có trên ref đặc tả được cấp."
    }
  ]
}
```

KET_LUAN: changes_requested
