VERDICT: changes_requested

Băm đặc tả tự tính: `ecea86f26a6002a90cb80d153af5f14db10d9f392e9e69983b9f66be4adade43` — khớp chỉ dẫn.

- Reviewed SHA: `95ed5364358b1fc94abed9d12e42abe2bcd789dd`.
- Tree: `2ad45197cd4712789cc52aaeb7f3eb5ba803fdf2`.
- Reviewer: `codex`, họ `openai`, execution surface `codex_service`, transport `machine`. Model/effort phục vụ: `KHONG_DO_DUOC`.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`. Checkout nguồn giữ nguyên HEAD/tree, diff/index và trạng thái tracked/untracked/ignored.
- Review đặc tả r3, chưa phải review mã. Bản thử chạy trong clone riêng dưới `nhap`; diff đúng một tệp, `+212/-45`; classifier xác nhận `sensitive`.

**Windows: `required`.** ADR-0060 M3: bước 1 không khớp; bước 2 khớp vì write set chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2. Chưa chạy Windows native.

**Bảng lớp**

[Danh sách vị trí đã quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/scan-scope.md).

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `loi-phep-do-thanh-dat` | Lỗi thực thi không trở thành tín dụng giết đột biến | 48 định nghĩa; 12 handler bắt rộng; 28 hàng; 56 cặp cài lỗi; 54 đối chứng chuỗi | C01 | Mở | P3 |
| `bang-cho-phep-tu-choi-duong-hop-le` | Đường dẫn fixture hợp lệ không làm ca gốc đỏ | Hai hàng chứa đường dẫn; hai ca, ba dạng đường dẫn; 342 biến thể nhiễu | C04 | Mở | P2 |
| `so-do-khong-khop-don-vi` | Số đo đúng đơn vị và cách khử trùng | Bốn công cụ; bốn mảnh; đầu vào thường và lặp | — | Sạch trong phạm vi đo | — |
| `bao-toan-dot-bien-ngu-nghia` | Giữ phép đo của các đột biến sản phẩm đã định | 47 đột biến; 45 mục giữ nguyên; ba đối chứng B4 | — | Sạch trong phạm vi đo | — |
| `cach-ly-trang-thai-ca` | Sổ được khôi phục; họ khác giữ phân hạng | 56 đối chứng khác họ; suite lồng nhau; đường thoát ngoại lệ | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-luat-quan-tri` | Write set, phân loại và lịch sử kế thừa đúng nguồn | §3–4, §7–10; classifier; bốn verdict tiền nhiệm | — | Đã đối chiếu; authority mạng chưa xác minh | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo trên r3 |
|---|---|---|
| C01 | **VÁ SINH LỖI MỚI** | Các lỗi trước khi lời gọi hoàn tất của lượt 2 nay giữ dấu nếu ca kết thúc sau lỗi. Tuy nhiên, lời gọi hợp lệ tiếp theo xoá dấu cũ: 8/18 đối chứng chuỗi phân hạng sai. B2 đã quy định đúng nên phần còn lại thuộc bản thử, mức P3. |
| C02 | **ĐÃ VÁ THẬT** | 41/41 đối chứng khớp kỳ vọng, gồm các lỗi newline, khoảng trắng, `NaN`/`Infinity`, UTF-8 và đuôi `accept` từng lọt. T9 độc lập: 181.462 biến thể, `LỌT 0`. |

Bằng chứng: [edges.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/edges.json), [no-result.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/no-result.json), [sequences.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/sequences.json).

**C04 — P2 — `bang-cho-phep-tu-choi-duong-hop-le`: B1 cấm ký tự hợp lệ trong đường dẫn fixture.**

Vị trí: [đặc tả B1:34](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md:34), [cam kết không đổi ca:44](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md:44), [mẫu đường dẫn của bản thử:21739](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/candidate/.claude/dev/packet_loop_test.py:21739).

B1 cấm dấu hai chấm trong đường dẫn. Trên Linux, thư mục `a:b` hợp lệ và các fixture hiện có sử dụng được. Khi sản phẩm trả câu từ chối đúng, đường dẫn ấy khiến bảng bác toàn bộ kết quả; ca gốc bị đánh thành `TIN_DUNG_GIA`.

Phản chứng đã chạy:

- `probe_paths.py`, **rc=0**: `ds1899_state` trên mã nền đạt trong cả `plain`, `a:b`, `O'Brien`. Với r3, riêng `a:b` thành `TIN_DUNG_GIA`.
- `probe_path_fix.py`, **rc=0**: cả `ds1899_state` và `ds1899_review_0054` đều đỏ trên r3 trong `a:b`. Thử đối chiếu đường dẫn đúng với ngữ cảnh lời gọi thì cả hai đạt; bỏ việc đối chiếu ấy thì cả hai đỏ lại.
- Cách thử trên vẫn bác **342/342** biến thể chèn thông báo lỗi, tab hoặc newline vào đường dẫn.

Đây là **P2 của đặc tả**: triển khai đúng lệnh cấm tại B1 vẫn gây hồi quy trên đầu vào hợp lệ. Phản chứng được đo trên Linux; không nhận nó là phép đo Windows.

Đề xuất sửa chung tại ranh giới `run` → `_ds_ngoai_bang`: truyền ngữ cảnh đường dẫn fixture và đối chiếu đường dẫn được phép theo chính lời gọi, rồi khớp trọn thông báo. Sửa B1 và §6 tương ứng. Thêm ca cho đường dẫn có dấu câu, đối chứng chèn lỗi và đột biến bỏ ràng buộc đường dẫn. Tránh chỉ nới regex, vì cách đó có thể nhận cả phần chẩn đoán lỗi.

[Phép đo và thử cách sửa](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/probe_path_fix.py:1), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/path-fix.json). Thử nghiệm chỉ chạy trong bộ nhớ, chưa áp vào checkout.

**C01 — P3 — `loi-phep-do-thanh-dat`: lời gọi sau gỡ nhầm dấu chưa hoàn tất của lời gọi trước.**

Vị trí: [đặc tả B2:36](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md:36), [nghiệm thu:75](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md:75), [bản thử `run`:194](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/candidate/.claude/dev/packet_loop_test.py:194).

Mỗi lời gọi thêm cùng chuỗi `_DS_MO`. Sau một kết quả hợp lệ, phép lọc xoá **mọi** phần tử bằng chuỗi ấy.

Trong ca tự kiểm, sau lỗi dựng đối số, cạn file descriptor khi dựng doctor hoặc tạo tiến trình, hay timeout thật:

| Ca tiếp tục thế nào | Kết quả r3 | Kết quả cần có |
|---|---|---|
| Gọi CLI hợp lệ rồi kết thúc | `SONG` | `TIN_DUNG_GIA` |
| Gọi CLI hợp lệ rồi ném `ChotDs` tổng hợp | `GIET` | `TIN_DUNG_GIA` |

`probe_sequences.py`, **rc=0**: r3 sai **8/18** đối chứng; dùng dấu riêng cho từng lời gọi thì sai **0/18**; hoàn nguyên thì sai **8/18**. Ca tự kiểm hiện hành vẫn xanh ở cả ba biến thể.

B2 đã yêu cầu giữ dấu đúng, nên đây là **P3 của bản thử**. Các phản chứng thuộc ca tự kiểm được B2b miễn; không khẳng định 12 ca hiện hữu đã đi qua đường bắt lỗi này.

Đề xuất sửa chung tại `run`: mỗi lời gọi sở hữu một dấu riêng và chỉ gỡ dấu của nó. Thêm chuỗi “lỗi → lời gọi hợp lệ → kết thúc/khẳng định”, kèm đột biến khôi phục cách xoá mọi dấu mở. Giữ đối chứng suite lồng nhau để tránh làm lệch sổ của ca ngoài.

[Script phản chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/probe_sequences.py:1), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/sequences.json).

**Đã kiểm và sạch**

Mọi lệnh Python dùng `PYTHONDONTWRITEBYTECODE=1`; tệp tạm nằm trong scratch. [Hồ sơ lệnh đầy đủ, rc và băm hiện vật](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-6803a46e/evidence.json).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `do_bang.py K i/4 …`, đủ bốn mảnh | 0 từng mảnh | 12 ca gốc đạt; 47/47 đột biến đúng hạng |
| `probe_meta.py` | 0 | Ca tự kiểm đạt; 35/35 `t2114_*` chết bằng `ChotDs` |
| `cai_loi.py K 0/1 KIỂU functions.txt`, tám kiểu | 0 từng lệnh | 56 cặp hàm/lỗi, 0 `GIET` sai |
| `do_hang.py K …`, thường và lặp đầu vào | 0 | 390 phần tử → 355 lời gọi khác nhau; 28 hàng; 0 hàng thừa |
| `do_nhieu.py K …` | 0 | 215 dạng; 181.462 biến thể; `LỌT 0`; 10.164 lượt nhận thuộc hai loại đã khai |
| `probe_routes.py` | 0 | 291/291 CLI đi qua `run`, đều có sổ; 12/12 ca đạt |
| `probe_controls.py` | 0 | 56 đối chứng khác họ khớp nền; B4: gốc `SONG`, mutant cũ `TIN_DUNG_GIA`, mutant mới `GIET` |
| `probe_scope.py` và ca kiểm mỏ neo | 0 | 45 đột biến DS cùng `r812_bo_h_check` giữ nguyên; 0 vi phạm B2b trên nguồn hiện tại; hai ca mỏ neo đạt |
| `git diff --check`; `doctrine-scan`; `adr-song` | 0 từng lệnh | Sạch whitespace; 21 tệp doctrine; 72 ADR khớp 72 dòng |

Hai lượt T4 `SystemExit(2)` tại `_nc_hop_le` và `_ds_hop_le` dừng `chay_suite`, đúng giới hạn đã khai; không tính chúng là chạy hết 12 ca.

**Failed:** bare Ruff 0.17.8 trả rc=1 ở cả nền và bản thử, cùng 13 chẩn đoán sau đối chiếu dịch dòng; delta=0. Hai lượt script đo ban đầu rc=1 vì giả định về lỗi parser và vì thông báo Ruff chứa số dòng đã dịch; đã lưu bản đầu, sửa phép đo và chạy lại rc=0.

**Skipped:** không có ca DS bị bỏ qua trong T1/T2. Đối chứng `BoQua` có nguyên nhân `OSError` giữ `BO_QUA` có chủ đích.

**Không đo được**

- T6 đầy đủ, Windows T8, CI, `full_mutant_audit` và Ruff pin/probe contract: `not_run`.
- Timeout thật trong probe dùng hạn 50 ms do probe đặt; không chứng minh `run` tự có timeout.
- Authority/lease và các mục sổ trên GitHub chưa xác minh vì chỉ thị cấm mạng.
- Model/effort phục vụ và băm toàn bộ ignored artifacts từ đầu phiên chưa đo độc lập.
- Giữ giới hạn §4/§10 về ngoại lệ được sản phẩm nuốt thành kết quả trong bảng và các cách gọi động ngoài khả năng của phép đọc cú pháp.

Tỷ lệ đóng lớp lượt 2 → 3 là **0/1**. Lớp `loi-phep-do-thanh-dat` có số đếm kế thừa 2 và tiếp tục xuất hiện ở lượt này, thành lần thứ năm. Theo ADR-0069 Q4.3, đây là **dừng cứng**, phần còn lại đi đường tách của Q3.2.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/6803a46e/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-2.json` trả **rc=0, HỢP LỆ**.

KET_LUAN: changes_requested
