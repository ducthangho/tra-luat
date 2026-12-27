VERDICT: changes_requested

Đã review SHA `03a2d086af82c54747f43652259471429594afe2`, tree `1623e030e28eafa6207d1cb1afd737182c34e87f`, trên nền `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`. Đặc tả r1/g1 khớp băm `cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f`; diff đúng 7 tệp, 324 dòng thêm; Review Class `sensitive`.

Reviewer: `codex/openai`, execution surface `codex_cli`, transport `machine`, xác nhận từ metadata run. Môi trường Linux, Python 3.13.18, sandbox `workspace-write`; repository được sử dụng chỉ đọc. HEAD/tree, index và trạng thái worktree không đổi.

**Windows: `required`.** ADR-0060 M3: bước 1 không khớp vì không thuộc làn lưu trữ; bước 2 khớp vì chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2. Windows chưa chạy.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình reviewer nhất quán xuyên vòng | 10 cửa, gồm hai vai lease | — | Sạch trong phạm vi đo | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca kiểm đúng đầu ra, state và biên nhận | 3 nhóm: t312, t314, ds1899 | — | Sạch về khẳng định hành vi; phân loại lỗi ở M01 | — |
| `loi-phep-do-thanh-dat` | Lỗi thực thi không được tính thành giết đúng chốt | 12 điểm kiểm/helper/bộ chấm | M01 | Mở | P2 |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu khớp phạm vi mã | 4 điểm sửa và quét tài liệu liên quan | — | Sạch | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Đếm đúng tập thực sự chạy | 3 tập đột biến | — | Sạch; C01 vẫn đóng | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC — M01: VÁ HỜ.**

`_ds_doi`, ngoại lệ trực tiếp kiểu `TypeError` và lỗi Git dựng fixture đã được phân loại đúng. Ba đột biến `t1992_*` đều bị ca tự kiểm bắt. Tuy nhiên, hai đường dưới đây vẫn cấp tín dụng giả. Giữ ID **M01** theo Q5 vì finding chưa đóng; không tạo ID mới cho cùng cơ chế. Tỷ lệ đóng lớp lượt 1 → 2 là **0/1**.

**M01 — P2 — `loi-phep-do-thanh-dat`: còn đường biến lỗi thực thi thành `GIET`.**

Tại [_ds_den:21510](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21510), kết quả `record-review` chỉ được kiểm traceback trên stdout rồi trả về. Hai ca `accept` đưa kết quả ấy qua [_r834:8820](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:8820), nơi `_doi` biến rc 1/traceback stderr thành `AssertionError`. [chay_suite:9308](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:9308) sau đó tính nó là `GIET`.

Cùng bộ chấm cũng nhận `AssertionError` phát sinh **trong mã sản phẩm** ở [lời gọi _ds_hop_le:21434](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py:21434) như khẳng định hành vi thất bại của test.

Phản chứng đã chạy bằng [m01_probe.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-9f3efbd6/m01_probe.py), rc **0**; [log đầy đủ](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-9f3efbd6/m01v2.log):

| Đầu vào trên bản sao | Kết quả |
|---|---|
| Mã nguyên bản | 4 ca đích và 3 đối chứng đạt |
| Chèn `TypeError` sau `_load` trong `cmd_record_review`, chỉ khi executor là DeepSeek | CLI rc **1**, có traceback; `ds1899_accept` và `ds1899_accept_connector` vẫn nhận **GIET** |
| Cùng lỗi trên `ds1899_review_0054`, `ds1899_mo_lai` | Nhận đúng **TIN_DUNG_GIA** |
| Chèn `AssertionError` trong `_ds_hop_le` | `ds1899_danh_tinh` nhận sai **GIET** |

Ba đối chứng khác họ vẫn đạt trên cả hai bản đột biến. Vì vậy bộ chấm vẫn có thể ghi nhận đột biến chết đúng chốt khi thực tế ca chưa đo tới hành vi cần kiểm.

Đề xuất vá cả lớp:

- Kiểm đủ rc/stdout/stderr tại ranh giới helper, trước khi kết quả đi qua `_doi` hoặc bị bỏ mất luồng đầu ra.
- Chỉ cấp tín dụng cho tín hiệu khẳng định do test phát ra; phân biệt ngoại lệ từ sản phẩm và dựng fixture, kể cả `AssertionError`.
- Mở rộng ca tự kiểm bằng hai phản chứng trên; thêm đột biến gỡ từng chốt. Giữ đối chứng sai ngữ nghĩa không sập vẫn nhận `GIET`, cùng các đối chứng khác họ. Tránh biến mọi ca đỏ thành tín dụng giả; giữ phép kiểm có chủ đích của `ds1899_nc_ho`.

**Đã kiểm và sạch trong phạm vi đo.**

Các lệnh, mã thoát và log được lưu trong [evidence.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-9f3efbd6/evidence.json). Python dùng `PYTHONDONTWRITEBYTECODE=1`; scratch nằm ngoài repository.

| Phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `lease_publish_test.py --chi-ca=t312_` | 0 | 1/1 ca; 50/50 đột biến đúng chốt |
| `lease_publish_test.py --chi-ca=t314_` | 0 | 1/1 ca; 13/13 đột biến đúng chốt |
| Bộ chọn `ca ds1899_` | 0 | 13/13 ca |
| Hai mảnh `db ds` | 0 mỗi mảnh | 47 đột biến sản phẩm thực sự chạy và đạt |
| `meta_probe.py` | 0 | 3/3 đột biến `t1992_*` làm ca tự kiểm đỏ đúng lý do |
| `identity_probe.py` | 0 | 770 biến thể lease bị từ chối; 176 biến thể state sai trả rc 8, không traceback/ghi state; 315 lease cũ không lệch nền |
| `deepseek_ban_va_test.py` | 0 | 17/17 ca; 166/166 đột biến |
| `doctrine-scan`, `adr-song`, `git diff --check` | 0 từng lệnh | Các cổng đạt |
| Ruff pin/probe contract | 0 | 3 phép kiểm, không lỗi |

Thứ tự kiểm bề mặt mới, ca L23 và câu sửa ADR-0071 điều f phù hợp kết quả đo. Không thấy mâu thuẫn mới tại điều f/k và hai chỗ protocol.

**Failed và phần không đo được.**

- `bien_nhan_v2_test.py`: **rc 1**, 100/104 ca đạt; 168/168 đột biến thường và 2/2 tự kiểm đạt. Bốn ca `c1`, `c14`, `c40`, `c76` vướng `origin/HEAD` trỏ ref không tồn tại. Mã/test biên nhận không đổi; CLI nền trên cùng checkout/refs cũng trả **rc 2** với đúng lỗi này. Chưa chạy toàn suite trên toàn cây nền.
- Bare Ruff: **rc 1** ở cả nền và ứng viên, cùng 16 lỗi sau khi đối chiếu dịch dòng; delta 0.
- `skipped`: không có ca nền bị bỏ qua trong các bộ đã chạy. Ba đột biến test mà bộ chọn để riêng đã được chạy bằng `meta_probe.py`.
- `not_run`: Windows, CI, `full_mutant_audit`, toàn bộ `packet_loop_test.py`, toàn bộ `lease_publish_test.py`, phép T6 nguyên bản. Giữ các giới hạn §10 của đặc tả.
- Model/effort phục vụ và toàn bộ nội dung ignored artifacts: `KHONG_DO_DUOC`. Không đọc nội dung `.codex` theo chỉ dẫn.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/9f3efbd6/ket-qua.json):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "DEEPSEEK-REVIEWER-CODEX",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "03a2d086af82c54747f43652259471429594afe2",
  "luc": "2026-12-27T14:32:17Z",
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
      "bang_chung": "Đã chạy m01_probe.py trên bản sao của 03a2d086af82c54747f43652259471429594afe2, rc=0; log: /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-9f3efbd6/m01v2.log. Nền: 4 ca đích và 3 đối chứng đạt. Gây TypeError trong cmd_record_review chỉ với executor deepseek: ds1899_accept và ds1899_accept_connector nhận rc=1 kèm traceback nhưng vẫn được phân loại GIET; ds1899_review_0054 và ds1899_mo_lai nhận TIN_DUNG_GIA, 3 đối chứng vẫn đạt. Gây AssertionError trực tiếp trong _ds_hop_le: ds1899_danh_tinh vẫn được phân loại GIET. Đường _ds_doi, TypeError trực tiếp và lỗi Git dựng fixture đã phân loại đúng; cả lớp M01 chưa đóng."
    }
  ]
}
```

KET_LUAN: changes_requested
