VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/f7ba0ab9/ket-qua.json). Cổng `kiem-verdict` xác nhận **HỢP LỆ**, mã thoát `0`.

SHA đã review: `bc9d1cd788f066b85bf26cb2a1d5fac0a9df586d`  
Tree: `bb50a3a506a0bebee31eb115a5c085cc38c7343f`  
Nền: `c404dd5c7673b923dd0a7e37f5acb8da66468a68`

Reviewer: `codex/openai`; execution surface `codex_service`; transport `machine`. Review Class do classifier tính: `sensitive`. HEAD/tree và trạng thái Git đầu–cuối khớp; không sửa checkout.

**Windows theo ADR-0060 M3:** bước 1 không khớp làn lưu trữ; bước 2 khớp vì mã mới có `subprocess`, `pathlib`, `encoding=` ⇒ **required**, dừng ở bước 2. Chưa đo Windows.

Bảng lớp dưới đây đếm điểm kiểm theo hàm, nhóm ca hoặc điều khoản; không phải số nhánh đã phủ động.

| class_slug | Bất biến | Điểm đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| lease-rc9-khong-bao-dam-hieu-luc | Đọc đủ mọi bản lease, chỉ dùng bản còn hiệu lực | 5 | M01 | Mở | P2 |
| toan-ven-ho-so-va-ro-ri-ngoai-git | Hồ sơ tuân thủ cấu trúc, nguồn và mã hóa đã chốt | 7 | M02 | Mở | P2 |
| ap-ban-va-khong-nguyen-van-va-eol | Byte, mode, đối tượng commit và số dòng được kiểm chính xác | 4 | M03 | Mở | P2 |
| dem-luot-va-an-toan-api-call | Đếm lượt đúng và kể lại đầy đủ hội thoại | 5 | M04 | Mở | P2 |
| ca-khong-do-dau-ra-hop-dong | Ca và đột biến đo đúng hành vi hợp đồng | 8 | M05 | Mở | P2 |
| thieu-dong-bo-protocol-va-luat-quan-tri | ADR-0071 c/h/k và D0 khớp đặc tả | 4 | — | Sạch trong phạm vi review | — |

**M01 — P2 — `lease-rc9-khong-bao-dam-hieu-luc`**

Vị trí: [ops/deepseek_ban_va.py:99](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:99), cùng tệp dòng 100–106.

`rev-list --objects` khử trùng theo OID trước khi mã lọc đuôi YAML. Vì thế, một blob có nhiều tên có thể chỉ xuất hiện dưới tên không phải YAML. Bộ lọc `lease_id.encode() in than` còn bỏ qua cách biểu diễn YAML/JSON tương đương.

Phản chứng đã chạy:

- Tag lưu trữ chứa lease `L1` đã `withdrawn` ở `l.yaml`, đồng thời chứa bản sao cùng byte ở `archive.txt`: `_ban_lease` không thấy bản rút; `goi` trả **0**, API giả nhận **1** yêu cầu.
- Biểu diễn ID bằng `"L\u0031"` trong bản rút ở tag cũng cho `goi` trả **0**.

Vá cả lớp bằng cách liệt kê entry của từng tree trước khi khử trùng blob; so ID sau khi parse. Ca bổ sung cần có bản sao khác đuôi và ID biểu diễn tương đương, cùng đối chứng lease hợp lệ. Đột biến phải khôi phục lần lượt việc lọc sau khử trùng và lọc ID bằng byte thô.

**M02 — P2 — `toan-ven-ho-so-va-ro-ri-ngoai-git`**

Vị trí: [ops/deepseek_ban_va.py:174](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:174), đặc biệt dòng 176, 193–206.

Việc duyệt hồ sơ cục bộ bằng `goi-*/*` bỏ sót entry khác; kiểm JSON và đường dẫn cũng chưa bao phủ hợp đồng. Đã đo:

- Thêm `unpublished.txt` ngay dưới thư mục lease: cả `goi`, `ap`, `kiem` vẫn trả **0**.
- Thay thư mục hồ sơ cục bộ bằng tệp thường: `ap` vẫn trả **0**.
- Đổi `bien_nhan.json` sang UTF-16: `ap` vẫn trả **0**, thay vì coi lượt là `hong`.
- Bỏ các trường như `luot`, `nguon`, provider và dấu thời gian: biên nhận vẫn được dùng.
- Entry `extra<TAB>file.txt` trên origin làm `_cay` ném **ValueError** thoát khỏi `main`.

Cần một bộ kiểm chung cho cấu trúc entry, loại tệp, UTF-8 và các trường bắt buộc; phân tách metadata/tên ở TAB đầu tiên. Giữ khả năng hồ sơ cục bộ rỗng nhưng sổ origin vẫn được đếm. Ca đóng lớp phải chạy qua cả ba lệnh; đột biến gồm bỏ duyệt entry lạ, tự nhận UTF-16, bỏ trường bắt buộc và tách mọi TAB.

**M03 — P2 — `ap-ban-va-khong-nguyen-van-va-eol`**

Vị trí: [ops/deepseek_ban_va.py:429](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:429), cùng tệp dòng 441–449.

Ba cửa Git chưa kiểm trực tiếp điều công cụ khẳng định:

- Với `core.autocrlf=true`, `ap` trả **0** nhưng ghi `MOT\r\nhai\r\nba\r\nhai\r\n`, khác byte LF của bản vá.
- Truyền OID của **tree** vào `kiem --commit` vẫn trả **0**, `"khop": true`.
- Với biến thử nghiệm `GIT_DIFF_OPTS=-u3`, cùng commit thêm một dòng bị báo `dong_them: 4`; khi bỏ biến này, kết quả là **1**.

Cần ghi/readback byte nguyên văn, xác nhận object thực sự là commit, và đếm dòng thêm độc lập với context của diff. Ba cửa có cơ chế Git khác nhau nên cần chốt riêng, cùng bộ ca đóng lớp. Đột biến tương ứng: bật lại chuyển đổi checkout, bỏ kiểm object type, và đếm cả context từ hunk header.

**M04 — P2 — `dem-luot-va-an-toan-api-call`**

Vị trí: [ops/deepseek_ban_va.py:386](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:386).

Lượt sửa dựng lại yêu cầu đầu bằng đối số hiện tại, thay vì phục hồi yêu cầu đã gửi. Đã chạy lượt đầu với `--tep b.txt --doan a.txt:2-3`, rồi lượt sửa chỉ có `--log`: cả hai trả **0**, nhưng yêu cầu đầu trong hội thoại mới mất `b.txt` và mất đoạn đã chọn.

Ngoài ra, chuỗi thành công → HTTP 429 kèm log A → sửa kèm log B bỏ hoàn toàn log A, vì vòng kể lại chỉ duyệt `_tinh(so)`.

Cần tách bộ đếm khỏi bộ dựng hội thoại, phục hồi yêu cầu cũ từ nguồn đã neo trên origin và bảo toàn log hợp lệ theo hợp đồng. Ca bổ sung phải so chính xác lịch sử khi đổi/bỏ `--tep`, `--doan` và khi xen lượt bị từ chối; đột biến là dựng lại từ argv mới hoặc lọc lịch sử bằng tập lượt tính.

**M05 — P2 — `ca-khong-do-dau-ra-hop-dong`**

Vị trí: [ops/deepseek_ban_va_test.py:133](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va_test.py:133), cùng tệp dòng 135 và 602–605.

`Ca.chay` đổi ngoại lệ bất kỳ thành kết quả sai rồi phát `TinHieuChotCa`; bộ chấm coi đó là đột biến bị giết đúng ca.

Đã chèn `AttributeError` không liên quan vào đầu `lenh_goi`, gắn ca đích `ba_luot`: `dot_bien` trả **None**, tức ghi nhận **GIẾT**.

Đã kiểm thêm các đột biến hiện có:

- `moi_provider`, `moi_vai`, `ws_chuoi` vẫn từ chối đầu vào sai bằng **rc=4**, nhưng bị tính GIẾT vì câu báo lỗi khác.
- `nhan_symlink` chết tại lỗi hệ điều hành “File name too long”; kết quả này không chứng minh oracle đo đúng chốt mode.

Cần giữ riêng lỗi bất ngờ, assertion về mã thoát và assertion về hành vi; chỉ cấp tín dụng khi đúng thuộc tính đích bị vi phạm. Bổ sung ca tự kiểm với ngoại lệ không liên quan, thay đổi thông báo nhưng giữ hành vi, và đột biến thực sự đổi hành vi. Các chốt dư thừa cần đột biến ghép hoặc ghi nhận tương đương.

**Đối chiếu C01/C05:** các ca tag thông thường, Git replace, `do_GET`, DNS và chứng chỉ đã được bổ sung và chạy đạt. Tuy nhiên C01 còn biểu hiện M01; lớp C05 còn vấn đề M05. Chưa đủ cơ sở đóng hai lớp.

**Đã kiểm và sạch:** dạng cụm, khớp trọn dòng, áp tuần tự, chặn CR/NUL, write set, mode commit, nguồn Git, quét log, các trạng thái HTTP/lỗi nối đã có trong suite và chốt `HO_CANON`. Không báo thiếu đăng ký CI theo phạm vi được giao.

Bằng chứng thực thi trên Linux, Python `3.13.18`, Git `2.43.0`:

| Kiểm tra | Kết quả |
|---|---|
| `python3 -B ops/deepseek_ban_va_test.py` | rc=0; **15/15 ca QUA**; suite báo **110/110 GIẾT**, có giới hạn M05 |
| `python3 -B probes.py`, `probes_more.py`, `probes_final.py` | Mỗi script rc=0; ghi các vi phạm cụ thể ở trên |
| `git diff --check c404dd5c7673b923dd0a7e37f5acb8da66468a68 HEAD` | rc=0 |
| `packet_loop.py kiem-verdict …/ket-qua.json` | rc=0; **HỢP LỆ** |

Các phép đo dùng môi trường `env -i`, dữ liệu giả, origin bare và API loopback. Script và kết quả: [probes.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes.py), [probes.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes.jsonl), [probes_more.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes_more.jsonl), [probes_final.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes_final.jsonl).

**Không đo được / not_run:** Windows native, API/GitHub thật, full CI/selftest, model/effort phục vụ độc lập. Chỉ được cấp trích đoạn đặc tả nên không tái băm toàn văn spec. Không có ca bị `skipped` trong suite đã chạy.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-CONG-CU",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "bc9d1cd788f066b85bf26cb2a1d5fac0a9df586d",
  "luc": "2026-12-26T02:25:40Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M01",
      "class_slug": "lease-rc9-khong-bao-dam-hieu-luc",
      "muc": "P2"
    },
    {
      "id": "M02",
      "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git",
      "muc": "P2"
    },
    {
      "id": "M03",
      "class_slug": "ap-ban-va-khong-nguyen-van-va-eol",
      "muc": "P2"
    },
    {
      "id": "M04",
      "class_slug": "dem-luot-va-an-toan-api-call",
      "muc": "P2"
    },
    {
      "id": "M05",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "lease-rc9-khong-bao-dam-hieu-luc",
      "finding_ids": [
        "M01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git",
      "finding_ids": [
        "M02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ap-ban-va-khong-nguyen-van-va-eol",
      "finding_ids": [
        "M03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "dem-luot-va-an-toan-api-call",
      "finding_ids": [
        "M04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "finding_ids": [
        "M05"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
