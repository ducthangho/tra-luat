# Review mã wp2269 — lượt 2

**Kết luận: approve.** Phép gộp master không làm thay đổi kết luận chuyên môn của lượt 1. Không có finding mới. Còn 5 P3, không có P0–P2 mở.

Đã ghi [ket-qua.json](../runs/28c3126a/ket-qua.json) đúng 12 khóa của `verdict_lop.v1`. Bộ kiểm `kiem-verdict` với `--truoc verdict-1.json` trả **rc 0, HỢP LỆ**.

## 1. Neo review

| Thuộc tính | Giá trị |
|---|---|
| Packet | #2269, revision 1, generation 1 |
| Lease được giao | `wp2269-r1-g1-claude` |
| Reviewed SHA | `499fa5dc8ed2902aaea987155dcd2b838b7469f9` |
| Tree | `4a3f7683eb8b2983341fdf2f76c8d7bbc6525e48` |
| Cha 1 | `01f4f0064c6db7b7f82cffe6edf53444d91ffbef` |
| Cha 2 — origin/master | `00e216565654515ce00e8fbd8f8046323ea84d82` |
| SHA-256 đặc tả | `537d2df2beb35fcdb70e2ae7c08ec82aeacba0322b89921227a082aa235b7e0e` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine`, họ `openai` |
| Run ID | `28c3126acdd84ef3bf328b037cc99389` |
| UTC verdict | `2027-01-02T04:22:12Z` |

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Tôi đã tự kiểm bằng `git ls-tree`, `git hash-object` và `git diff --exit-code`. Hai tệp giữ nguyên blob và mode `100644` giữa lượt 1 và HEAD.

| Tệp | Blob chung của hai lượt |
|---|---|
| `agy_route.py` | `155a75873b16c118df7158dcbf2e5ba5582fa44f` |
| `agy_route_test.py` | `792bc2e1af37ae2ba96376d9200a9339018df061` |

| Finding | Phân loại | Bằng chứng tự kiểm tại `agy_route_test.py` |
|---|---|---|
| F01 | **CHƯA VÁ** | Dòng 738–740 vẫn có thể kế thừa đỉnh `tracemalloc` cũ. |
| F02 | **CHƯA VÁ** | Dòng 747, 918–928, 961–965 vẫn có thể tính lỗi khởi tạo tiến trình con thành tín hiệu giết đột biến. |
| F03 | **CHƯA VÁ** | Dòng 721–752, 903–906 chưa kiểm đối số kích thước của từng lần `read()`. |
| F04 | **CHƯA VÁ** | Dòng 733–752, 905 chỉ gây `MemoryError` tại khởi tạo SHA-256 và chưa kiểm đầy đủ thông báo. |
| F05 | **CHƯA VÁ** | Dòng 193, 967 vẫn dọn thư mục bằng `ignore_errors=True`. |

Cả năm finding giữ nguyên mức P3. Theo chỉ thị đã nhận, chủ kho đã miễn và ghi nợ tại #2272. Việc miễn không làm thay đổi trạng thái kỹ thuật của finding.

## 3. Finding mới và tác động của phép gộp

**Không phát hiện finding mới.**

`git merge-tree --write-tree` trên hai cha trả rc 0 và đúng tree `4a3f7683eb8b2983341fdf2f76c8d7bbc6525e48`. Không có chênh lệch nội dung so với kết quả gộp tự động.

Hai thay đổi từ master gồm:

- `.github/workflows/ci.yml` (`+10/-3`) bổ sung bước tự cài `actionlint` trong `gate-ops` và cập nhật thông báo đường nhanh.
- `ops/ci_duong_nhanh_test.py` (`+10/-2`) cập nhật kiểm tra cấu trúc workflow và bổ sung hai đột biến kiểm việc cài `actionlint`.

Tôi đã so cấu trúc YAML và chạy bộ phân loại trên diff thực tế trước và sau gộp. Cả hai đều chọn `day_du` và cùng ba bộ `agy_route_test.py`, `launcher_agy_test.py`, `launcher_agy_api_test.py`. Chế độ chọn đột biến của agy giữ nguyên.

Ca `y17_buoc_nghi_khop_bang_hai_chieu` đạt. Không thấy thay đổi tác động tới `_bam_tep`, hai nơi gọi hoặc cơ chế kiểm thử của packet.

## 4. Bảng lớp

Nguồn chung là lượt mã 1 tại cha 1, đối chiếu với SHA ứng viên lượt 2.

| class_slug | ID | Mức mở | Hướng vá và phép kiểm đóng lớp |
|---|---|---|---|
| `agy-tracemalloc-ke-thua-dinh` | F01 | P3 | Khởi tạo lại tracing trong tiến trình con. Kiểm tracing bật sẵn, HEAD xanh và M1 đỏ. |
| `agy-loi-gian-tinh-la-giet` | F02 | P3 | Tách lỗi khởi tạo khỏi tín hiệu giết. Kiểm bản nguyên vẹn sống và M1–M4 chết đúng lý do. |
| `agy-thieu-kiem-co-khoi` | F03 | P3 | Ghi nhận đối số `read()`. Bắt được cả 512 KiB và 2 MiB, kể cả lần đọc EOF. |
| `agy-thieu-kiem-loi-doc-bam` | F04 | P3 | Gây lỗi riêng tại mở, đọc, `update`, `hexdigest`. Kiểm nguyên nhân và thông báo đầy đủ. |
| `agy-don-tep-tam-im-lang` | F05 | P3 | Dọn có giới hạn và báo tệp sót. Kiểm khóa được nhả và khóa kéo dài, tách lỗi dọn khỏi tín hiệu giết. |

**5 lớp, 5 biểu hiện, 0 lớp đóng, 0 lớp mới, 0 lớp tái mở.** Tỷ lệ đóng lớp là `0/5 = 0%`. Đây là một chuyển tiếp chỉ gộp master. Chưa có hai chuyển tiếp liên tiếp dưới 50% theo ADR-0069 Q4.

## 5. Bằng chứng tự đo

Windows build 26300, Python 3.12.10, `-B`, `PYTHONUTF8=1`, thư mục chạy và `TEMP`/`TMP` đều là `rv`.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git merge-base HEAD^1 HEAD^2` | 0 | Khớp baseline `9fa3d8521efab83263d13ea6df6efa799e5373a3` |
| `git merge-tree --write-tree` | 0 | Tree khớp HEAD |
| `git diff --numstat HEAD^2 HEAD` | 0 | Đúng hai tệp, `+5/-2` và `+41/-1` |
| `git diff --check` so với hai cha và baseline | 0 | Không lỗi |
| `chay_ca(ragy_bam_tep_theo_khoi, MODUN_GOC)` | 0 | 1/1 ca đạt, tiến trình con rc 0 |
| So lịch chạy CI và ca `y17` | 0 | Lịch agy không đổi, ca đạt |
| `packet_loop.py kiem-verdict` với `--truoc` | 0 | HỢP LỆ |

### Ca `ragy_bam_tep_theo_khoi`

| Tiêu chí | Kết quả tự đo |
|---|---|
| A1 | Tệp 67.108.868 byte, SHA-256 khớp `hashlib.file_digest` độc lập |
| A2 | Đỉnh **2.106.932 byte**, dưới 8 MiB |
| A3 | Đúng `LoiCauHinh`, đủ đường dẫn và `(MemoryError)` |
| A4 | Tệp vắng trả đúng `LoiCauHinh: binary agy khong hop le` |

SHA-256 của tệp thử là `ce2a4bc85ac022015bd8ea84413b20d27104936abb208be1e05719ab7bcec8a4`.

Thư mục tạm của ca đã được dọn. HEAD, tree, index, tracked, untracked và ignored sạch tại hai mốc kiểm tra thành công. Lần dò Git ban đầu gặp lỗi nhận dạng chủ sở hữu; kiểm tra lại bằng cấu hình sandbox được cấp đã thành công, không sửa cấu hình Git.

## 6. Giới hạn bằng chứng

- **Passed** — các phép tự đo trong mục 5.
- **Failed** — không có phép kiểm nội dung nào thất bại.
- **Skipped** — `win2.log` ghi hai đột biến chỉ POSIX được bỏ qua.
- **Not run** — không chạy lại toàn bộ bộ test, bảng đột biến, A6–A8, CI Ubuntu, connector hoặc `kiem-merge`.
- **Miễn theo chỉ thị** — CI Windows và `full_mutant_audit`.
- **Không đo được** — trạng thái lease và lời miễn trên GitHub, model/effort phục vụ từ biên nhận launcher hoàn tất, phép đo Windows M3 đầy đủ theo cặp baseline/HEAD.

Sandbox thực tế là `workspace-write`. Checkout được đối xử chỉ đọc. Không commit, không truy cập mạng, không gọi agent khác.

## 7. Chốt Windows

**Windows = `required` theo ADR-0060 M3, bước 2.**

1. Packet không thuộc làn lưu trữ M8.
2. Diff chạm `.claude/dev/**` và đặc tả khai `windows: required`. Dừng phân loại tại đây.

`win2.log` được cung cấp ghi rc 0, **24/24 ca QUA, 97/97 đột biến GIẾT**. Tôi đã xác minh mã có 99 đột biến, trong đó hai mục chỉ POSIX. Ca đích do tôi chạy riêng đạt.

Chưa đủ bằng chứng để xác nhận toàn bộ M3 hoặc cấp quyền merge. Verdict này phê duyệt mã trên đúng SHA ứng viên được giao.

KET_LUAN: approve
