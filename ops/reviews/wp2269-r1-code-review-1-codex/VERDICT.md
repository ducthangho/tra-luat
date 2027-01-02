# Review mã wp2269 — lượt 1

**Kết luận: approve.** Không có P0, P1 hoặc P2. Có 5 finding P3 về độ tin cậy và độ phủ của bộ kiểm thử. Mã sản phẩm tại HEAD đáp ứng L1–L4 trong các phép thử tôi đã chạy.

Đã ghi [ket-qua.json](../runs/54c6f6f5/ket-qua.json) đúng 12 khóa của `verdict_lop.v1`. Lệnh `packet_loop.py kiem-verdict` trả **rc 0, HỢP LỆ**.

## 1. Neo review

| Thuộc tính | Giá trị |
|---|---|
| Packet | #2269, revision 1, generation 1 |
| Lease được giao | `wp2269-r1-g1-claude` |
| Reviewed SHA | `01f4f0064c6db7b7f82cffe6edf53444d91ffbef` |
| Tree | `0f52b80ff57dcc34d30bc60bbd25e34af8e3fcb4` |
| Base | `9fa3d8521efab83263d13ea6df6efa799e5373a3` |
| SHA-256 đặc tả | `537d2df2beb35fcdb70e2ae7c08ec82aeacba0322b89921227a082aa235b7e0e` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine`, họ `openai` |
| Run ID | `54c6f6f5591e49caa5674384d5985b31` |
| UTC verdict | `2027-01-01T18:18:00Z` |

Đã kiểm tra toàn bộ diff, đúng hai tệp với số dòng `+5/-2` và `+41/-1`. HEAD, tree, index, tracked, untracked và ignored sạch ở cả hai mốc quan sát.

Lược đồ `verdict_lop.v1` không có khóa neo đặc tả riêng. Tôi giữ nguyên 12 khóa theo mẫu và ghi neo đặc tả trong báo cáo này.

## 2. Findings

### F01 — P3 — Đỉnh cấp phát có thể chứa dữ liệu trước phép đo

**Vị trí** `.claude/dev/agy_route_test.py:738–740`.

`tracemalloc.start()` không xóa đỉnh cũ khi tracing đã bật.

- **Tái hiện** bằng `rv/do_lop.py`. Bật `PYTHONTRACEMALLOC=1`, cấp phát rồi giải phóng 9 MiB khi Python khởi động. HEAD băm đúng nhưng ca báo đỏ với đỉnh 9.989.796 byte.
- **Cách sửa** là khởi tạo lại tracing ngay trước phép đo trong tiến trình con riêng.
- **Phép kiểm** đã chạy với `stop()` rồi `start()`. HEAD trở về 2.106.932 byte, M1 vẫn đỏ ở 67.118.075 byte.
- **Rủi ro** khi sửa là làm mất dữ liệu tracing của tác vụ khác nếu đưa cách này ra ngoài tiến trình con chuyên dụng.

### F02 — P3 — Lỗi khởi tạo tiến trình con có thể được tính là giết đột biến

**Vị trí** `.claude/dev/agy_route_test.py:747, 918–928, 961–965`.

`bang(t, p.returncode == 0, ...)` biến lỗi khởi tạo thành `TinHieuChotCa` đúng tên ca, đủ điều kiện tăng bộ đếm giết.

- **Tái hiện** bằng `rv/do_tin_hieu.py`. Bản sao nguyên vẹn cho `0/1` đột biến bị giết. Chỉ gây `ImportError` trước khi nạp chính bản sao ấy thì bộ thử báo `1/1`, rc 0. Với bốn đột biến mới, lỗi khởi tạo tương tự cũng cho `4/4`.
- **Cách sửa** là tách lỗi khởi tạo, lỗi nhập mô-đun và lỗi giao thức JSON khỏi tín hiệu sai tính chất đang kiểm.
- **Phép kiểm** phải giữ bản sao nguyên vẹn sống khi khởi tạo lỗi, đồng thời M1–M4 vẫn chết đúng lý do.
- **Rủi ro** là bỏ sót lỗi thực thi thực sự của đột biến nếu phân loại mọi lỗi tiến trình con thành lỗi giàn.

### F03 — P3 — Chưa khóa kích thước khối chính xác theo L1

**Vị trí** `.claude/dev/agy_route_test.py:721–752, 903–906`.

Ca kiểm đúng băm và giới hạn RAM nhưng chưa quan sát đối số `read()`.

- **Tái hiện** bằng `rv/do_lop.py`. Đổi kích thước đọc thành 512 KiB hoặc 2 MiB đều xanh, với đỉnh lần lượt 1.058.356 và 4.204.084 byte.
- **Cách sửa** là bổ sung đầu đọc ghi nhận kích thước yêu cầu cho từng lần gọi.
- **Phép kiểm** yêu cầu mọi lần đọc, kể cả lần nhận EOF, đều yêu cầu 1.048.576 byte. Hai đột biến trên phải đỏ.
- **Rủi ro** là nhầm kích thước yêu cầu với số byte thực sự trả về khi đọc ngắn.

### F04 — P3 — Chưa khóa đủ các nhánh lỗi đọc và băm

**Vị trí** `.claude/dev/agy_route_test.py:733–752, 905`.

A3 chỉ gây `MemoryError` tại hàm khởi tạo SHA-256. Kiểm thông báo cũng chưa bắt buộc đường dẫn xuất hiện.

- **Tái hiện** bằng `rv/do_lop.py`. Ba biến thể bỏ bắt `OSError`, để lọt `MemoryError` sau khi đã tạo đối tượng băm, hoặc bỏ đường dẫn khỏi thông báo đều xanh.
- **Cách sửa** là bổ sung lỗi tại `open`, lần đọc thứ hai, `update`, `hexdigest` và so thông báo đầy đủ.
- **Phép kiểm** dùng các tình huống đã chạy trong `rv/do_luat.py`, yêu cầu đúng `LoiCauHinh`, nguyên nhân gốc và đóng tệp.
- **Rủi ro** là mock quá rộng khiến lỗi phát sinh sai vị trí cần kiểm.

### F05 — P3 — Dọn tệp tạm thất bại âm thầm trên Windows

**Vị trí** `.claude/dev/agy_route_test.py:193, 724–729, 927–928, 967`.

Giàn hiện có dùng `shutil.rmtree(..., ignore_errors=True)`. Ca mới làm tăng hậu quả của việc dọn thất bại vì tạo tệp 64 MiB cộng 4 byte.

- **Tái hiện** bằng `rv/do_don.py`. Giữ một handle đọc sau khi con hoàn tất. Ca vẫn xanh và để lại tệp **67.108.868 byte**. Đối chứng đóng handle trước khi dọn không để lại tệp.
- **Cách sửa** là thử dọn lại có giới hạn khi Windows đang giữ tệp, sau đó báo rõ đường dẫn còn sót nếu thất bại.
- **Phép kiểm** gồm dọn bình thường, khóa được nhả và khóa tồn tại quá thời hạn.
- **Rủi ro** là chờ vô hạn hoặc biến lỗi dọn thành tín hiệu giết đột biến. Cần giữ riêng hai loại lỗi.

Tôi đã dọn tệp của phép phản chứng và xác nhận không còn thư mục tạm của các ca thử.

## 3. Bảng lớp

Nguồn chung là lượt mã 1 trên `reviewed_sha` nêu trên.

| class_slug | Finding | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `agy-tracemalloc-ke-thua-dinh` | F01 | P3 | Tracing bật sẵn, HEAD xanh và M1 đỏ |
| `agy-loi-gian-tinh-la-giet` | F02 | P3 | Lỗi khởi tạo không được tính giết |
| `agy-thieu-kiem-co-khoi` | F03 | P3 | Bắt được cả 512 KiB và 2 MiB |
| `agy-thieu-kiem-loi-doc-bam` | F04 | P3 | Đủ các điểm lỗi và thông báo chính xác |
| `agy-don-tep-tam-im-lang` | F05 | P3 | Dọn có kiểm chứng khi tệp bị giữ |

Tổng cộng **5 lớp, 5 finding**, đều mở ở P3. Lượt đầu nên `doi_chieu=[]`, tỷ lệ hội tụ chưa áp dụng. Không có lớp kế thừa theo đặc tả.

## 4. Bằng chứng tự đo

Môi trường Windows, Python 3.12.10, `-B`, `PYTHONUTF8=1`, `TEMP` và `TMP` trong `rv`. Các lệnh chạy tuần tự.

### L1–L4 và đường gọi

| Phép kiểm | Kết quả |
|---|---|
| L1 — 13 kích thước, gồm rỗng, đúng bội MiB và có dư | PASS |
| L1 — đọc ngắn 161 lần kể cả EOF | PASS |
| L2 — SHA-256 đầy đủ, chữ thường, so độc lập | PASS |
| L3 — MemoryError tại kiểm tệp, mở, đọc, khởi tạo, update, hexdigest | PASS |
| L4 — tệp vắng, thư mục, OSError giữa chừng, PermissionError | PASS |
| `exec` và `thu-agy-api`, thiếu bộ nhớ ở cả hai lần băm | PASS, rc 2 |
| Đổi byte cuối giữa hai lần băm | PASS, bị chặn |
| Thay đổi môi trường sau khi lập biên nhận | PASS, bị chặn |

Đã đối chiếu hai nơi gọi tại `agy_route.py:389,398`, đường `exec` tại `507,527`, và `launcher.py:7838,7844,7855,7866`. Chữ ký, thứ tự kiểm và cơ chế kiểm lại biên nhận được giữ nguyên.

### Bốn đột biến mới

| Đối tượng | Đỉnh cấp phát | Kết quả |
|---|---:|---|
| HEAD, ba lượt | 2.106.932 byte | Xanh cả ba |
| Base | 67.118.004 byte | Đỏ A2, để lọt MemoryError |
| M1 đọc trọn | 67.118.075 byte | Đỏ đúng A2 |
| M2 chỉ khối đầu | 1.058.011 byte | Đỏ đúng A1 |
| M3 bỏ bắt MemoryError | 2.106.932 byte | Đỏ đúng A3 |
| M4 bỏ kiểm tệp vắng | 2.106.932 byte | Đỏ đúng A4 |

Cả bốn tiến trình con của đột biến thật đều trả rc 0. Từng ca phát đúng `TinHieuChotCa` cho tính chất bị phá.

### A6–A8

| Lệnh | rc | Bằng chứng |
|---|---:|---|
| `python -B launcher_agy_test.py` | 0 | 19/19 ca, 88/88 đột biến |
| `python -B launcher_agy_api_test.py` | 0 | 9/9 ca, 22/22 đột biến |
| `python -B launcher_agy_run_test.py` | 0 | 11/11 ca, 44/44 đột biến |
| `python -B do_agy.py` | 0 | Băm tệp thật khớp `sha256sum` và `file_digest` |
| `python -B do_ruff.py` | 0 | A8, hiệu đa tập rỗng hai chiều |
| `git diff --check HEAD^ HEAD` | 0 | Không lỗi |
| `packet_loop.py kiem-verdict` | 0 | HỢP LỆ |

Tệp `agy.exe` thật trên Windows có **336.719.392 byte**, đỉnh cấp phát **2.106.792 byte**.

SHA-256 đo được là `f18b9a1d03728bf95d69d9ad133a7588ef48f631b4a7920f25c8e96e7bb10d67`.

Ruff 0.17.8 lấy từ cache cục bộ, đã kiểm băm theo `RECORD`. Bare lint trả rc 1 trên cả hai phiên bản do cùng một F541 có sẵn. A8 đạt theo tiêu chí delta. Hợp đồng pin/probe kiểm được ba mục, không lỗi.

Các script phản chứng nằm trong thư mục `rv` ngoài checkout, đều trả rc 0 ở lượt xác minh cuối.

## 5. Chốt Windows

**Windows = `required` theo ADR-0060 M3, bước 2.**

1. Không thuộc làn lưu trữ M8.
2. Diff chạm `.claude/dev/**` và đặc tả khai `windows: required`. Dừng phân loại tại đây.

Đường dẫn có dấu và Unicode băm đúng. Tệp được tiến trình khác mở chia sẻ đọc vẫn băm đúng. Khóa độc quyền cho `PermissionError`, `exec` trả rc 2, không traceback. Thông báo UTF-8 bảo toàn đường dẫn khi thử cả `cp1252` và `cp437`.

`win.log` ghi rc 0, 24/24 ca và 97/97 đột biến. Tôi đã xác minh bảng đột biến tăng từ 95 lên 99, trong đó hai mục `R2_loc_phan_biet_hoa_thuong` và `R8_bo_kill_truc_tiep` chỉ chạy POSIX. Vì vậy 97/97 là mẫu số Windows đúng theo mã hiện hành. Con số 99/99 của A5 áp dụng cho lượt Linux đầy đủ.

## 6. Giới hạn bằng chứng

- **Skipped** — hai đột biến chỉ POSIX trong log Windows.
- **Not run** — không chạy lại toàn bộ bảng 99 đột biến, CI Ubuntu, connector, `kiem-merge` hoặc `full_mutant_audit`.
- **KHÔNG ĐO ĐƯỢC** — lượt Windows M3 đầy đủ theo cặp base/HEAD và danh sách từng test ID trong cùng lệnh, trạng thái lease trên GitHub, readback lời miễn, model/effort phục vụ từ biên nhận launcher hoàn tất.
- **Miễn theo chỉ thị nhận được** — Windows CI và `full_mutant_audit`. Không ghi hai mục này thành `passed`.
- Sandbox thực tế là `workspace-write`. Checkout ứng viên được đối xử chỉ đọc và không có delta quan sát được ở hai mốc.

Không commit, không truy cập mạng, không gọi agent khác, không sửa checkout.

Verdict này phê duyệt mã trên đúng SHA đã giao. Năm P3 vẫn cần được xử lý theo M1 và quy trình miễn hiện hành trước khi merge.

KET_LUAN: approve
