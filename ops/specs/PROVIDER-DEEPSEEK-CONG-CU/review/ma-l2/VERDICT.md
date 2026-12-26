VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/c7e50637/ket-qua.json). Cổng `kiem-verdict --truoc …/f7ba0ab9/ket-qua.json` xác nhận **HỢP LỆ**, rc=0.

SHA đã review: `6cf01a77ad4e27b19eb9833a00af49740f26619c`  
Tree: `9516540de712bb17432b06cc075024228c48ecab`  
Nền: `c404dd5c7673b923dd0a7e37f5acb8da66468a68`

Reviewer: `codex/openai`; surface `codex_service`; transport `machine`; Review Class do classifier tính: `sensitive`. Không sửa checkout; HEAD/tree và trạng thái tracked/untracked đầu–cuối khớp.

**Windows theo ADR-0060 M3:** bước 1 không khớp làn lưu trữ; bước 2 khớp vì mã mới chứa `subprocess`, `pathlib`, `encoding=` ⇒ **required**, dừng ở bước 2. Windows native chưa đo.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Phân loại | Bằng chứng tự chạy trên SHA mới |
|---|---|---|
| M01 | **ĐÃ VÁ THẬT** | Lease rút trong tag, có bản sao cùng blob khác đuôi: rc=4, API nhận 0 yêu cầu, bộ quét thấy bản rút. ID YAML biểu diễn tương đương cũng bị chặn. Đối chứng lease hợp lệ trong tree lồng: rc=0. |
| M02 | **ĐÃ VÁ THẬT** | Tệp chưa đẩy bị cả `goi/ap/kiem` chặn rc=4; đường hồ sơ là tệp thường bị chặn rc=4. UTF-16, thiếu khóa và entry chứa TAB thành `hong`, `ap` trả 11, không traceback. M06 dưới đây là lỗi mới về gốc `--ho-so`. |
| M03 | **ĐÃ VÁ THẬT** | `core.autocrlf=true`: byte áp vẫn đúng LF. Tree OID bị `kiem` chặn rc=2. Có/không `GIT_DIFF_OPTS=-u3` đều đếm đúng một dòng thêm. |
| M04 | **VÁ HỜ** | Đã giữ đúng yêu cầu cũ với `--tep/--doan`; vẫn bỏ log A của lượt HTTP 429 khi gửi lượt sửa chứa log B. |
| M05 | **VÁ HỜ** | Ngoại lệ vô can mặc định không còn được tính GIẾT; nhưng nhánh khai `noi` hoặc tên lớp ngoại lệ vẫn cấp tín dụng sai. |

Bằng chứng: [probes.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes.jsonl), [probes_more.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes_more.jsonl), [probes_final.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes_final.jsonl), [probes_boundaries.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes_boundaries.jsonl).

**Bảng lớp**

Số chỗ là số hàm, nhóm ca hoặc điều khoản đã kiểm; không phải số nhánh được phủ động.

| class_slug | Bất biến | Số chỗ | Finding hiện tại | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| lease-rc9-khong-bao-dam-hieu-luc | Đọc đủ bản lease và xác nhận hiệu lực | 7 | — | Đóng M01 | — |
| toan-ven-ho-so-va-ro-ri-ngoai-git | Hồ sơ đúng cấu trúc, nguồn và vị trí | 8 | M06 | Mở | P3 |
| ap-ban-va-khong-nguyen-van-va-eol | Byte, mode, commit và dòng thêm khớp | 5 | — | Đóng M03 | — |
| dem-luot-va-an-toan-api-call | Đếm đúng, bảo toàn hội thoại, xử lý lỗi có kiểm soát | 4 | M04, M07 | Mở | P2 |
| ca-khong-do-dau-ra-hop-dong | Ca và đột biến đo đúng thuộc tính hợp đồng | 20 | M05 | Mở | P2 |
| thieu-dong-bo-protocol-va-luat-quan-tri | ADR-0071 c/h/k và D0 khớp phạm vi | 4 | — | Sạch | — |

**M04 — P2 — `dem-luot-va-an-toan-api-call`**

Vị trí: [ops/deepseek_ban_va.py:416](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:416), cùng tệp dòng 420–426.

`ke` vẫn lấy từ tập lượt **được tính**, nên loại toàn bộ yêu cầu và log của lượt `api_tu_choi`. Dòng cảnh báo mới không thực hiện nghĩa vụ kể lại từng log của §2.3.7 trong đặc tả đóng băng.

Phản chứng: `xong → HTTP 429 kèm REVIEW-A → sửa kèm REVIEW-B`. Lệnh cuối trả 0, `luot=2`, nhưng yêu cầu gửi đi không có `REVIEW-A`. Oracle hội thoại trả `false`. Biến thể thử trong bộ nhớ kể từ `so` làm oracle trả `true`, vẫn `luot=2`. Xem [probes_closure.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes_closure.jsonl).

Vá cả lớp: tách tập đếm lượt khỏi lịch sử; giữ yêu cầu/log của mọi lượt hợp lệ, chỉ kể câu trả lời `xong`, bỏ lượt `hong`. Điều chỉnh thông báo cho đúng hành vi. Ca cần so chính xác lịch sử khi có từ chối liên tiếp, từ chối ngay lượt đầu và lượt hỏng xen giữa. Đột biến phục hồi việc lọc lịch sử bằng `_tinh` phải làm ca đỏ. Cần tránh gửi lặp đặc tả hoặc tạo tin cuối rỗng khi thử lại lượt đầu.

**M05 — P2 — `ca-khong-do-dau-ra-hop-dong`**

Vị trí: [ops/deepseek_ban_va_test.py:623](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va_test.py:623), cùng tệp dòng 549, 554–555, 567.

`dot_bien` cho phép tín dụng chỉ dựa vào `loai` được khai; ngoại lệ trần không cần là assertion mang tên ca. Với `noi`, một thay đổi câu chữ vẫn được nhận là giết đột biến.

Đã chạy và đo:

- `moi_vai`, `bo_han`: vẫn chặn bằng **rc=4**, nhưng được tính **GIẾT** vì thông báo khác.
- Chỉ đổi câu báo lỗi, khai `noi`: **credit=true**.
- Chèn `AttributeError` vô can ngay đầu `lenh_goi`, khai `AttributeError`: **credit=true**.
- `trang_lech_sap`, `cat_moi_tab`: ngoại lệ trần vẫn được tính **GIẾT**, trái yêu cầu assertion mang đúng tên ca ở §6.

Bằng chứng: [probes_r2.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c7e50637-review/probes_r2.jsonl).

Vá cả lớp: chỉ cấp tín dụng từ assertion đúng ca và đúng thuộc tính đích. Ca kiểm “không sập” phải bắt ngoại lệ tại thao tác cần đo rồi phát assertion có danh tính; không chấp nhận mọi ngoại lệ cùng lớp ở bất kỳ bước nào. Chốt dư thừa cần đột biến ghép hoặc ghi nhận tương đương; đổi câu chữ chỉ có giá trị khi chính thông báo thuộc hợp đồng. Tự kiểm phải bao phủ cả nhánh khai ngoại lệ/`noi`, với đối chứng đột biến thực sự đổi hành vi. Việc này có thể làm giảm tổng GIẾT được công bố; không nên giữ con số bằng ngoại lệ chấm điểm.

**M06 — P3 — `toan-ven-ho-so-va-ro-ri-ngoai-git`**

Vị trí: [ops/deepseek_ban_va.py:508](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:508), cùng tệp dòng 226, 430–440.

`--ho-so` chỉ được chuyển thành đường tuyệt đối, chưa xác nhận là gốc worktree:

- Truyền thư mục thường ngoài Git: `goi` trả 0, API nhận một yêu cầu và biên nhận được ghi ở đó.
- Truyền thư mục con `hs/records`: lượt đầu trả 0; sau khi commit/push đúng toàn bộ worktree, lượt kế tiếp vẫn trả 4 vì hồ sơ đã nằm sai đường trên origin.

Đề xuất kiểm gốc worktree trước mạng, rồi từ chối hoặc chuẩn hóa thư mục con nhất quán. Giữ ca đối chứng worktree hợp lệ nhưng chưa có hồ sơ cục bộ. Đây là P3 vì đầu vào đã lệch yêu cầu “worktree nhánh hồ sơ”, nhưng lỗi nhập đường dẫn chưa được phát hiện sớm.

**M07 — P3 — `dem-luot-va-an-toan-api-call`**

Vị trí: [ops/deepseek_ban_va.py:270](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:270), cùng tệp dòng 329, 345, 517.

Hai đường lỗi biên thoát bằng ngoại lệ:

- `--doan` có số dòng dài 5.000 chữ số: `ValueError`, trước API.
- SSE giả chứa JSON lồng 99.999 tầng: `RecursionError`, biên nhận còn `dang_goi`.

Bằng chứng nằm trong `probes_r2.jsonl` và `probes_boundaries.jsonl`. Đề xuất bắt lỗi chuyển số tại bộ phân tích đối số và lỗi độ sâu JSON tại bộ đọc API, trả lần lượt rc=2 và trạng thái `dut`/rc=11. Ca phải kiểm trạng thái cuối và việc không phát traceback. P3 vì đây là đầu vào cực đoan; không đo thấy vượt trần lượt.

**Đã kiểm và sạch**

C01 đã đóng với đối chứng tag, bản sao blob khác tên, ID tương đương và Git replace. Các biểu hiện C05 về `do_GET`, lỗi DNS/chứng chỉ và fixture symlink đã sửa; lớp chất lượng bộ chấm vẫn mở theo M05.

Đã kiểm dạng cụm, khớp trọn dòng, áp tuần tự, CR/NUL, write set, nguồn Git, quét log, phân loại lỗi nối/HTTP và chốt `HO_CANON`. Bốn đường mới của `ap` được đo riêng: quy `--cay` về gốc; phát hiện readback sai byte; thay symlink đích mà giữ nguyên tệp được trỏ; chặn thư mục cha symlink. Không báo thiếu đăng ký CI theo phạm vi được giao.

Bằng chứng thực thi trên Linux, Python `3.13.18`, Git `2.43.0`:

| Kiểm tra | Kết quả |
|---|---|
| `python3 -B ops/deepseek_ban_va_test.py` | **passed**, rc=0; 15/15 ca. Suite báo 130/130 GIẾT, chịu giới hạn M05 |
| Sáu script `probes*.py` trong thư mục review | Các lượt đo cuối rc=0; kết quả cụ thể như trên |
| Ruff `--no-cache --select F` trên hai tệp mã | **passed**, rc=0 |
| Ruff pin/probe contract | **passed**, rc=0; `RUFF_CONTRACT 3 []` |
| `git diff --check BASE HEAD` | **passed**, rc=0 |
| `packet_loop.py kiem-verdict … --truoc …` | **passed**, rc=0; **HỢP LỆ** |

Các phép đo dùng môi trường rỗng được cấp lại giá trị thử, origin bare và API loopback; không gọi dịch vụ ngoài mạng.

**Không đo được / not_run:** Windows native, API/GitHub thật, full CI/selftest và model/effort thực phục vụ. Chỉ được cấp trích đoạn đặc tả nên không tái băm toàn văn spec. Sandbox thực tế là `workspace-write`; checkout được giữ chỉ đọc bằng các thao tác của lượt này. Không có ca `skipped` được báo trong suite đã chạy.

JSON giữ các dòng lớp vừa đóng từ lượt trước theo Q5, ngoài các lớp đang có finding:

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-CONG-CU",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "6cf01a77ad4e27b19eb9833a00af49740f26619c",
  "luc": "2026-12-26T02:57:33Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "M04", "class_slug": "dem-luot-va-an-toan-api-call", "muc": "P2"},
    {"id": "M05", "class_slug": "ca-khong-do-dau-ra-hop-dong", "muc": "P2"},
    {"id": "M06", "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "muc": "P3"},
    {"id": "M07", "class_slug": "dem-luot-va-an-toan-api-call", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "finding_ids": ["M06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "ap-ban-va-khong-nguyen-van-va-eol", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "dem-luot-va-an-toan-api-call", "finding_ids": ["M04", "M07"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "ca-khong-do-dau-ra-hop-dong", "finding_ids": ["M05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"}
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M01",
      "class_slug": "lease-rc9-khong-bao-dam-hieu-luc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "probes_boundaries.jsonl: lease_tag_duplicate rc=4, api_calls=0, withdrawn_scanned=true; bản lease hợp lệ trong tree lồng rc=0. probes_more.jsonl: ID YAML biểu diễn tương đương bị chặn rc=4, api_calls=0."
    },
    {
      "finding_id_truoc": "M02",
      "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "probes.jsonl và probes_final.jsonl: tệp chưa đẩy bị cả goi/ap/kiem chặn rc=4; đường hồ sơ là tệp thường bị chặn rc=4; UTF-16, thiếu khóa và entry chứa TAB thành hong, ap rc=11, không traceback. M06 là lỗi mới về gốc --ho-so."
    },
    {
      "finding_id_truoc": "M03",
      "class_slug": "ap-ban-va-khong-nguyen-van-va-eol",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "probes.jsonl: ap với core.autocrlf=true rc=0, byte LF khớp. probes_more.jsonl: tree OID bị chặn rc=2; cùng commit có và không có GIT_DIFF_OPTS=-u3 đều dong_them=1, rc=0."
    },
    {
      "finding_id_truoc": "M04",
      "class_slug": "dem-luot-va-an-toan-api-call",
      "nhan": "VÁ HỜ",
      "bang_chung": "probes_more.jsonl: yêu cầu cũ giữ đúng --tep/--doan. probes_closure.jsonl: xong -> HTTP 429 kèm REVIEW-A -> sửa kèm REVIEW-B vẫn rc=0, luot=2 nhưng thiếu REVIEW-A; oracle hội thoại contract_ok=false. Thử kể từ so trong bộ nhớ cho oracle true, luot vẫn 2."
    },
    {
      "finding_id_truoc": "M05",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "nhan": "VÁ HỜ",
      "bang_chung": "probes_more.jsonl: ngoại lệ vô can mặc định không còn được tính GIẾT. probes_r2.jsonl: moi_vai và bo_han vẫn rc=4 nhưng được tính GIẾT chỉ vì thông báo đổi; đổi chữ với khai noi và AttributeError vô can với khai AttributeError đều credit=true; trang_lech_sap/cat_moi_tab được tính GIẾT bằng ngoại lệ trần."
    }
  ]
}
```

KET_LUAN: changes_requested
