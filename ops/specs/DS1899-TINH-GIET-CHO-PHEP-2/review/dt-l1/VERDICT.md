VERDICT: changes_requested

Băm đặc tả tự tính: `7d472e889917a3fc7cccdc54812e5cdfe1e381d3d3330e2317a8d07da8eb8efd` — khớp chỉ dẫn.

- Reviewed SHA: `e3d75b8d85efd6b949598698ee26ccba4c968562`.
- Tree: `8a1cf7ae8c844070822f298b18c5a994389266dd`.
- Reviewer: `codex`, họ `openai`, surface `codex_service`, transport `machine`. Model/effort phục vụ: `KHONG_DO_DUOC`.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`.
- Đây là review **đặc tả r1, lượt 1**. Bản thử chạy trong clone riêng dưới `nhap`; checkout nguồn giữ nguyên HEAD/tree và sạch tracked/untracked.
- Diff bản thử đúng một tệp, `+223/-45`; classifier xác nhận `sensitive`.

**Windows: `required`.** Theo ADR-0060 M3, bước 1 không khớp; bước 2 khớp vì write set chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2. Chưa chạy Windows native.

**Bảng lớp**

[Danh sách định nghĩa đã quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/scope.json).

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `loi-phep-do-thanh-dat` | Lỗi thực thi không trở thành tín dụng giết | 39 nút định nghĩa; 4 điểm chấm; 56 lượt cài lỗi; 291 lời gọi CLI | — | Sạch trong phạm vi đo | — |
| `bang-cho-phep-tu-choi-duong-hop-le` | Đường dẫn hợp lệ không làm ca gốc đỏ | 2 hàng có đường dẫn; 7 dạng tên × 2 ca × 2 cây; 9 lượt thử sửa/hoàn nguyên | C04 | Mở | P2 |
| `so-do-khong-khop-don-vi` | Số đo đúng tập và đơn vị | 4 mảnh; 28 hàng; 213 dạng đầu ra | — | Sạch trong phạm vi đo | — |
| `bao-toan-dot-bien-ngu-nghia` | Giữ phép đo ngữ nghĩa đã định | 47 đột biến; 46 mục giữ nguyên; 4 đối chứng B4 | — | Sạch | — |
| `cach-ly-trang-thai-ca` | Sổ được khôi phục, họ khác giữ phân hạng | 56 đối chứng khác họ; suite lồng nhau; các đột biến quản lý sổ | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-luat-quan-tri` | Phạm vi, phân loại và kế thừa khớp nguồn | §3–4, §7–10; classifier; hồ sơ tiền nhiệm | — | Đã đối chiếu cục bộ; authority mạng chưa xác minh | — |

**ĐỐI CHIẾU PACKET TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo trên r1 |
|---|---|---|
| C01 | **ĐÃ VÁ THẬT** | Bản thử phân loại đúng 18/18 chuỗi lỗi rồi gọi tiếp. Đột biến xoá mọi dấu làm sai 12/18 và bị ca tự kiểm bắt. Ma trận cài lỗi không có `GIET` sai. |
| C04 | **VÁ HỜ** | Hai ca nay đạt với `a:b`, nháy đơn, chữ có dấu và LF. Tuy nhiên, CRLF và tên chứa byte không phải UTF-8 vẫn gây hồi quy dưới đây. |

Bằng chứng: [sequences.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/sequences.json), [paths.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/paths.json). JSON của packet mới giữ `doi_chieu: []` theo yêu cầu.

**C04 — P2 — `bang-cho-phep-tu-choi-duong-hop-le`: B1 so đường dẫn và đầu ra ở hai dạng biểu diễn khác nhau.**

Vị trí: [đặc tả B1:34](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r1.md:34), [§10:126](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r1.md:126), [bản thử:21765](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/candidate/.claude/dev/packet_loop_test.py:21765).

B1 yêu cầu chuẩn hoá CRLF trong đầu ra nhưng so đường dẫn đúng từng ký tự với đối số gốc. Với tên `a\r\nb`, đầu ra sau chuẩn hoá chứa `a\nb`, còn mẫu vẫn chứa CRLF. Với byte tên tệp `0xff`, Python giữ surrogate trong đối số, nhưng sản phẩm in nó bằng `backslashreplace` tại [packet_loop.py:348](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop.py:348). Hai phía tiếp tục không khớp.

Phản chứng đã chạy bằng [probe_paths.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/probe_paths.py:1), **rc=0**:

| Đường dẫn, ca | Mã nền | Bản thử r1 |
|---|---|---|
| CRLF — `ds1899_state` | Đạt | `TIN_DUNG_GIA` |
| CRLF — `ds1899_review_0054` | Đạt | `TIN_DUNG_GIA` |
| Byte `0xff` — `ds1899_state` | Đạt | `TIN_DUNG_GIA` |

Đây là **P2 của đặc tả**: triển khai đúng yêu cầu so đối số gốc tại B1 vẫn gây hành vi sai. §10 ghi “chưa đo” không loại các đường dẫn này khỏi phạm vi; B1 còn cam kết nhận mọi tên thư mục hợp lệ.

Đề xuất sửa chung tại ranh giới `run` → `_ds_ngoai_bang`: định nghĩa và so **dạng đường dẫn mà sản phẩm thực sự in ra**, áp cùng phép chuẩn hoá cho ngữ cảnh đường dẫn và đầu ra. Sửa B1 và bổ sung §6 bằng ba ca trên cùng đột biến bỏ bước chuyển dạng.

[Thử cách sửa và hoàn nguyên](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/probe_path_fix.py:5), **rc=0**: bản thử sai cả ba; cách sửa làm cả ba đạt; hoàn nguyên làm cả ba sai lại. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/path-fix.json).

Phép sửa thử vẫn bác **4.071/4.071** biến thể chèn nhiễu vào hai hàng đường dẫn. Giữ giải mã UTF-8 nghiêm và khớp trọn thông báo; không làm mất dấu byte hỏng bằng cách giải mã đầu ra theo chế độ thay thế. Thử nghiệm chỉ nằm trong bộ nhớ/scratch, chưa áp vào checkout nguồn.

**Đã kiểm và sạch**

Mọi lệnh Python đặt `PYTHONDONTWRITEBYTECODE=1`; tệp tạm nằm dưới `nhap`. [Hồ sơ lệnh, mã thoát và băm hiện vật](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-49ccd186/evidence.json).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `do_bang.py K i/4 …`, đủ bốn mảnh | 0 từng mảnh | 12 ca gốc đạt; 47/47 đột biến đúng hạng |
| `probe_meta.py` | 0 | Ca tự kiểm đạt; 39/39 đột biến làm nó đỏ bằng `ChotDs` |
| `cai_loi.py K 0/1 KIỂU functions.txt`, tám kiểu | 0 từng lệnh | 56 lượt cài lỗi, không có `GIET` sai |
| `do_hang.py K …` | 0 | 353 lời gọi khác nhau; 28 hàng; không hàng thừa |
| `do_nhieu.py K …` | 0 | 213 dạng; 180.374 biến thể; `LỌT 0`; 4.282 lượt nhận thuộc chuỗi JSON đã khai |
| `probe_routes.py` | 0 | 12/12 ca đạt; 291/291 CLI qua `run`, có sổ dấu |
| `probe_controls.py` | 0 | 56 đối chứng khác họ khớp nền; 4 đối chứng B4; 7 đầu ra JSON sai bị bác |
| `probe_scope.py`, `probe_anchors.py` | 0 | 45 đột biến DS và `r812_bo_h_check` giữ nguyên; 0 vi phạm B2b; 2/2 ca mỏ neo đạt |
| `git diff --check`, `doctrine-scan`, `adr-song` | 0 từng lệnh | Whitespace sạch; 21 tệp doctrine; 72 ADR khớp 72 dòng |

Hai lượt `SystemExit(2)` tại `_nc_hop_le` và `_ds_hop_le` dừng bộ chạy đúng giới hạn đã khai; **không tính chúng là chạy hết 12 ca**.

**Failed:** bare Ruff 0.17.8 trả rc=1 trên cả nền và bản thử, cùng 13 chẩn đoán; đối chiếu cả dòng nguồn được tham chiếu xác nhận delta=0. Hai phép đo phụ ban đầu của reviewer trả rc=1 do đếm thiếu đột biến sinh động và so thông báo Ruff chứa số dòng đã dịch; phép đo sửa lại đều rc=0.

Ca `ds1899_review_0054` với tên không phải UTF-8 vốn đã đỏ trên nền vì `UnicodeEncodeError`; không dùng ca ấy làm bằng chứng hồi quy C04.

**Skipped:** không có ca DS bị bỏ qua trong T1/T2. `BoQua` trong bộ đối chứng là kết quả dựng có chủ đích.

**Không đo được**

- T6 đầy đủ, Windows T8, đủ 18 cấu hình T10, CI, `full_mutant_audit`, Ruff pin/probe contract: `not_run`.
- Authority/lease và sổ quyết định trên GitHub chưa xác minh vì chỉ thị cấm mạng.
- Model/effort phục vụ và băm byte của ignored artifacts từ đầu phiên chưa đo độc lập.
- Giữ giới hạn §4/§10 về ngoại lệ được nuốt thành kết quả hợp bảng và các cách gọi động ngoài phép đọc cú pháp.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/49ccd186/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0, HỢP LỆ**.

KET_LUAN: changes_requested
