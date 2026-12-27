VERDICT: changes_requested

Đã review `958f33c711ab50cd50b31702eddef21f03bb6a09`, tree `78279714cf20115f89f67681e3fce0db1c3559ed`, trên nền `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`. Đặc tả r1/g1 khớp SHA-256 được giao; diff đúng 7 tệp, thêm 281 dòng; Review Class `sensitive`.

Reviewer: `codex/openai`; execution surface `codex_cli`, transport `machine`, xác nhận từ metadata run. Môi trường Linux, Python 3.13.18, sandbox `workspace-write`; repository được sử dụng chỉ đọc. HEAD/tree, diff/index và tracked/untracked sạch cuối lượt. Model/effort phục vụ không đo độc lập.

**Windows: `required`.** Theo ADR-0060 M3: bước 1 không khớp vì đây không phải làn lưu trữ; bước 2 khớp vì diff chạm `.claude/dev/**` và đặc tả khai `windows: required`. Dừng tại bước 2; không áp bước miễn tài liệu. Windows chưa chạy.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình được nhận phải nhất quán xuyên vòng | 10 cửa¹ | — | Sạch trong phạm vi đo | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca dương/âm kiểm mã trả về, state và biên nhận | 3 nhóm: t312, t314, ds1899 | — | Sạch về khẳng định hành vi; phân loại ngoại lệ ở M01 | — |
| `loi-phep-do-thanh-dat` | Ngoại lệ bất ngờ không được tính thành đột biến giết đúng chốt | 6 vị trí² | M01 | Mở | P2 |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu thống nhất với phạm vi mã | 4 điểm sửa và quét tài liệu liên quan | — | Sạch | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Số đếm phải đúng tập được chọn | 2 tập tên | C01 đã đóng | Đóng | — |

¹ Hai vai lease, `init`, `_load`, `record-lease`, `begin-attempt`, `record-review`, `mo-lai`, `accept`, `_thieu`.  
² `_ds_doi`, `_doi`, ma trận danh tính, `chay_suite`, `_phan_loai_giet`, bảng đột biến DeepSeek.

**ĐỐI CHIẾU C01: ĐÃ VÁ THẬT về phạm vi đếm.** Đếm trực tiếp cho **46 tên `ds*` và một `r812_bo_h_check`**, tổng 47 đột biến được bộ chọn lấy vào. Nhãn phân tách trong chỉ dẫn thi công đúng. Con số trong đặc tả đóng băng không được dùng thay số đo hiện tại. Tính hợp lệ của tín dụng “GIẾT” là vấn đề riêng tại M01. [Bằng chứng đếm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/probe.log).

**M01 — P2 — `loi-phep-do-thanh-dat`: bộ đột biến tính CLI sập thành giết đúng chốt.**

Vị trí: [packet_loop_test.py:21344](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21344), [ma trận mới:21430](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21430), [đột biến:21601](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21601).

`_ds_doi` phát hiện traceback nhưng ném `AssertionError`, nên `chay_suite` và `_phan_loai_giet` vẫn cấp nhãn `GIET`. Ngoại lệ trực tiếp từ `_ds_hop_le` trong ma trận mới cũng được cấp nhãn ấy.

Phản chứng đã chạy bằng [mutation_probe.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/mutation_probe.py), rc **0**:

| Đối chứng | Kết quả thực tế |
|---|---|
| Ứng viên nguyên bản | `ds1899_init` đạt; 3 đối chứng khác họ đạt |
| Đột biến `ds_init_bo_reviewer_ag` trên nền | Bị bắt đúng hành vi: đòi rc 4, nhận rc 0 |
| Cùng đột biến trên ứng viên | Đầu vào executor DeepSeek đủ bộ, reviewer Claude không cờ danh tính: **rc 1, traceback `KeyError: 'claude'`**, nhưng được tính `GIET`; 3 đối chứng vẫn đạt |
| Chỉ gây `TypeError` trong `_ds_hop_le` | `ds1899_danh_tinh` cũng được tính `GIET` |

[Log đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/mutation-proof.log), [mã thoát sản phẩm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/mutation-product-rc.json). Vì vậy kết quả bộ chọn `24/24 + 23/23`, dù rc 0, **chưa chứng minh nghiệm thu đột biến đạt**.

Đề xuất vá cả lớp:

- Dùng tín hiệu riêng cho lỗi thực thi; traceback, mã thoát ngoài hợp đồng và ngoại lệ bất ngờ phải thành `TIN_DUNG_GIA`.
- Chỉ cấp tín dụng khi đúng khẳng định hành vi của ca đích thất bại; áp cho cả đường CLI và gọi hàm trực tiếp.
- Thêm ca tự kiểm cho hai phản chứng trên và một đột biến ngữ nghĩa không sập. Đã đo lựa chọn cụ thể: reviewer Claude **đủ bộ danh tính** trả rc 4 trên mã gốc, rc 0 khi bảng reviewer bị nới; cả hai không traceback. [Ca và kết quả đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/semantic_control.py).

**Đã kiểm và sạch.** Các lệnh Python dùng `PYTHONDONTWRITEBYTECODE=1`; tệp tạm nằm ngoài kho. [Danh sách lệnh, mã thoát và log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/evidence.json).

| Phép đo | rc | Bằng chứng |
|---|---:|---|
| `lease_publish_test.py --chi-ca=t312_` | 0 | 1/1 ca; 50/50 đột biến đúng chốt, gồm L23 |
| `lease_publish_test.py --chi-ca=t314_` | 0 | 1/1 ca; 13/13 đột biến đúng chốt; 4 cấu hình Executor, 5 Reviewer |
| Bộ chọn `ca ds1899_` | 0 | 12/12 ca |
| `deepseek_ban_va_test.py` | 0 | 17/17 ca; 166/166 đột biến |
| `probe.py` | 0 | 910 biến thể lease, 110 biến thể state sai bị từ chối; cổng danh tính trên 315 lease cũ không lệch nền |
| `doctrine-scan`, `adr-song`, `git diff --check` | 0 từng lệnh | Sạch |
| Ruff pin/probe contract | 0 | 3 phép kiểm, không lỗi |

Thứ tự kiểm bề mặt mới tại `_kiem_deepseek`, ca L23 bổ sung và câu sửa ở ADR-0071 điều f phù hợp các phép đo trên. Không thấy mâu thuẫn mới tại điều f/k và hai chỗ protocol.

**Kết quả không đạt và giới hạn đo:**

- `bien_nhan_v2_test.py`: **rc 1**, 100/104 ca đạt; 168/168 đột biến thường và 2/2 tự kiểm đạt. Bốn ca `c1`, `c14`, `c40`, `c76` vướng `origin/HEAD` trỏ ref không tồn tại. Cả bốn tái hiện với mã biên nhận nền trên cùng bộ ref; đây không phải lượt chạy toàn cây nền. [Đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-121bbaba/receipt-base.log).
- Bare Ruff: **rc 1 ở cả nền và ứng viên**, cùng 16 lỗi, delta 0; không ghi thành lint sạch tuyệt đối.
- `skipped`: không có ca bị bỏ qua trong các bộ đã chạy.
- `not_run`: Windows, CI, `full_mutant_audit`, toàn bộ `packet_loop_test.py`, toàn bộ `lease_publish_test.py` và phép T6 nguyên bản. Giữ các giới hạn §10 của đặc tả; chưa xác minh đầy đủ bytes của ignored artifacts đầu/cuối.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/121bbaba/ket-qua.json), đúng cấu trúc Q5:

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "DEEPSEEK-REVIEWER-CODEX",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "958f33c711ab50cd50b31702eddef21f03bb6a09",
  "luc": "2026-12-27T14:06:19Z",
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
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
