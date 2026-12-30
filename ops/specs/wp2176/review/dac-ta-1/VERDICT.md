# Review đặc tả wp2176 r1 — lượt 1

**Yêu cầu sửa.** Có 7 finding thuộc 4 lớp, gồm 3 P1 và 4 P2. Hai phản chứng quan trọng nhất là ca trùng tên trong lời gọi lồng vẫn được tính giết và đột biến tự loại hết đối chứng vẫn báo đạt.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv76/runs/851517d6/ket-qua.json) và kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict`. Kết quả **HỢP LỆ**, rc 0.

## A. Bảng finding

Các dòng mã dưới đây tính trên cây T đã áp bản vá. `Spec` là `ops/specs/wp2176-r1.md`, `Test` là `.claude/dev/packet_loop_test.py`, `Mảnh` là `.claude/dev/packet_loop_test_manh.py`.

| ID | Mức | class_slug | Tệp:dòng | Sai gì và phép đo tái hiện | Cách vá |
|---|---|---|---|---|---|
| F01 | P1 | `acceptance-observation` | Test:23310–23313, Spec:82,98 | `cham2176_khong_tha_vo_dieu_kien` biến mọi kết quả ngoài `SONG`, `BO_QUA` thành `Chot2176`. Đăng ký trùng ca root trong harness đột biến, hoặc thay `goc.mkdir()` bằng `raise CliSapDo("synthetic crash")` hay `raise RuntimeError("fixture")`, cả ba đều in `ok`. Chạy cùng một đột biến sản phẩm hợp lệ cho rc 0. | Phân biệt đúng kết quả G3 cần bắt với trùng tên, sập và lỗi giàn. Truyền tín dụng giả của ca lồng ra ngoài. Khóa riêng ba phản chứng, đồng thời giữ đột biến `BoQua` trần bị giết đúng lý do. |
| F02 | P1 | `acceptance-observation` | Test:12885–12889,4451–4458,22211 | Bộ chấm lấy danh sách đối chứng từ chính module đã bị đột biến. `t2114_doi_chung_ve_cli` thay cả ba đối chứng gốc mà vẫn `ok`. Đổi `return DOI_CHUNG_KHONG_CLI` thành `return ()` cho `ok … 0 đối chứng khác họ còn sống`, rc 0. G2 không thấy ba tên vắng vì tập kỳ vọng đã bị thay. | Xác lập tập đích và đối chứng từ harness gốc trước khi nạp module đột biến. Tôi đã thử cách này trong bộ nhớ, cả hai phản chứng đều chạy đủ ba đối chứng gốc và ca đích vẫn bắt được lỗi. Giữ ngoại lệ hợp lệ của đột biến bắc qua hai họ. |
| F03 | P2 | `boqua-thieu-nguon` | Test:9311–9313,9323–9325, Spec:85 | Nhánh `WINDOWS_ONLY` trực tiếp tạo `BoQua` không có nguyên nhân. Đo trên Linux được `BoQua`, `__cause__ = None`, phân loại `BO_QUA`. Lời khai G3 áp cho mọi ca rộng hơn mã thực tế. | Phân biệt bỏ qua do nền không áp dụng với `BoQua` do ca ném, hoặc ghi rõ ngoại lệ và bằng chứng nền. Giữ ca Windows không áp dụng được bỏ qua, tránh làm đỏ oan Linux. |
| F04 | P2 | `acceptance-observation` | Test:23251–23268,23299–23307, Spec:102–105 | Ba đột biến tự dựng đều sống sót qua cả năm ca mới. Đổi `> 1` thành `== 2` làm ba tên trùng xanh. Chỉ kiểm khi bộ lọc có một tên làm lọt bộ lọc nhiều tên. Cho phép `not ex.__suppress_context__` làm `raise BoQua("bare")` thành bỏ qua vì ca mới chỉ thử `raise … from None`. | Thêm bộ ba trùng, bộ lọc nhiều tên và `raise BoQua(...)` trần thật. Khóa cả số lần trùng và việc không chạy thân ca. Giữ đối chứng `OSError`, `PermissionError` và chuỗi có sập. |
| F05 | P2 | `nghiem-thu-ket-qua-chay` | Spec:108–112,120, Mảnh:83,111 | Chạy riêng đúng 13 đột biến A3 bằng `chay.py` cho 13 dòng `ok`, sau `TỔNG: ĐẠT` lại in lỗi vòng đột biến và trả rc 1. Cả 13 nhắm harness riêng nên bộ đếm `dem[1]` không tăng. | Chốt lệnh nghiệm thu có rc 0 và đếm đúng từng tên. Tôi đã đo được rc 0 khi thêm `bien_nhan_root_xuong_dong_tach_tu_trai` làm đối chứng sản phẩm. Ghi riêng đối chứng này và thời điểm chạy A1–A5 theo ADR-0072. |
| F06 | P1 | `nghiem-thu-ket-qua-chay` | Spec:65,111–124,152 | A4 chỉ so tập tên đỏ. Cùng tên đột biến, tôi tạo được ba kết quả rc 1 với ba chữ ký khác nhau gồm `VẪN XANH`, thiếu ca và tín dụng giả. Tiêu chí hiện tại chấp nhận cả ba nếu tên đã đỏ trên B. Hai `k2g2156_*` thật đều đỏ cùng chữ ký qua ba lượt mỗi bên. Nợ nền vẫn chặn theo ADR-0072 Q3 và protocol §4. | So từng ID, trạng thái, chữ ký lỗi, số dòng, rc mảnh và kết quả `CA_DAI`. Tách báo cáo không hồi quy khỏi điều kiện qua cổng. Ghi đường xử lý #2177 hoặc miễn đúng thẩm quyền trước khi coi A4 đạt. |
| F07 | P2 | `lien-ket-mission` | Spec:7–27,29–33 | Đọc YAML và đối chiếu trường tối thiểu tại protocol §3.2 cho kết quả thiếu `mission_issue`. `packet_issue: 2176` xác định packet, chưa xác định Mission. | Bổ sung Mission có thẩm quyền và liên kết nguồn giao việc tương ứng. Kiểm lại revision, generation và băm trước đóng băng, không tự suy số Mission từ số packet. |

## B. Bảng lớp

Nguồn chung là lượt `dac_ta-1`, SHA `4244950d685ef8267fbc0c54c00da9d6c1d90ce0`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F01, F02, F04 | P1 | Mở | Đo lại từng kết quả lồng, đối chứng gốc và ba đột biến sống sót. |
| `boqua-thieu-nguon` | F03 | P2 | Mở | Tách bỏ qua theo nền, bỏ qua có nguyên nhân và bỏ qua trần. |
| `nghiem-thu-ket-qua-chay` | F05, F06 | P1 | Mở | Lệnh A3 kết thúc rc 0, A4 phát hiện đổi chữ ký và giữ nguyên trạng thái nợ nền. |
| `lien-ket-mission` | F07 | P2 | Mở | Hợp đồng đủ trường và đối chiếu được authority của Mission. |

Lượt đầu, `doi_chieu` rỗng. Giữ slug `acceptance-observation` theo nguồn H05/H06. Chưa có tỷ lệ hội tụ để tính.

## C. Đã đo và giới hạn

### Định danh và tính toàn vẹn

| Hạng mục | Kết quả |
|---|---|
| Reviewed HEAD | `4244950d685ef8267fbc0c54c00da9d6c1d90ce0` |
| Reviewed tree | `4a04953ba6ec0128028cd4f97b2e2afd9a6db3d1` |
| B dùng phản chứng | `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` |
| Tree T dựng trong scratch | `6de1b6800f901d3b001adcf69da7e2f3716e443d` |
| SHA-256 đặc tả | `d1cdc9611b971a93e81a3c304a717947c9070cf255f766751db6b37549f40fd1` |
| SHA-256 bản vá | `b8572ac310548d8e13c685e5bfa85ac933dbefce10c9ee492b2a7eed2a28a18e` |

Hai băm khớp cả blob Git và bản đọc tại checkout. `origin/master` cục bộ là `9dbca2751c5aef61d3ad2f127313a064a1f289ab`. Diff từ B tới đó không đổi `.claude/dev/**`.

### Danh sách đổi màu

Chạy `chay.py` trên B, B cộng riêng phần sửa G1–G3 và T, giữ nguyên sáu tên cần đối chiếu.

| Đột biến | B | B + phần sửa | T |
|---|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | ok | Tín dụng giả | ok |
| `t822_m6_boqua_rua_sap` | ok | Vẫn xanh | ok |
| `t2114_bo_boqua` | ok | Mất mỏ neo | ok |
| `k2g2156_bo_loc_event` | Đỏ | Đỏ | Đỏ |
| `k2g2156_bo_schema_prs` | Đỏ | Đỏ | Đỏ |
| `luong_canonical_chay_that_dao_os_name` | Bỏ qua | Bỏ qua | Bỏ qua |

**Tái hiện đủ ba tên đã khai.** Quét cấu trúc 103 đột biến nhắm test của B cộng phần sửa cho 102 bản nạp được, một bản mất neo đúng như khai. T nạp được 113/113. Phát hiện riêng việc thay đối chứng ở F02.

Chưa thể xác nhận độc lập tính đầy đủ trên toàn bộ 2392 đột biến do giới hạn lượt review. Không có bằng chứng từ phép đo này để khẳng định tồn tại tên đổi màu thứ tư.

### Trạng thái phép kiểm

| Trạng thái | Lệnh/phạm vi | Bằng chứng |
|---|---|---|
| `passed` | `git apply --check`, `git apply`, `git diff --check B T` | rc 0. Hai blob T đúng bảng, mode `100644`, đúng hai tệp, +161/−14. |
| `passed` | `chay.py T cham2176_` và đo đối chứng B chỉ thêm ca | T đạt 5/5, bỏ qua 0. B đạt 1/5 và đỏ đúng bốn ca dự kiến, rc 1. |
| `passed` | `chay.py` với 13 đột biến A3 và thêm một đối chứng sản phẩm | rc 0. Ghi nhận nguyên nhân chết của từng ca đích, gồm `skip_oserror` và `ChotDs`. |
| `passed` | Phản chứng `--manh`, `--gom`, `chay_suite`, `_cham_mot2176` | Tên trùng xuất hiện đầy đủ. Thiếu một, ba hoặc bốn khóa cho đúng số lỗi. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` từ t100 đến t103 | 4/4 lệnh rc 0. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `failed` | Chạy riêng 13 đột biến A3 | rc 1, F05. |
| `failed` | Hai đột biến `k2g2156_*` trên B và T | Ba lượt mỗi bên đều rc 1, cùng chữ ký `VẪN XANH`. |
| `skipped` | Nhóm Windows đo trên Linux | 37 ca `wp1342_native_*` và một ca `WINDOWS_ONLY` bỏ qua. Ba ca liên quan khác đạt. |
| `not_run` | Trọn sổ, trọn bảng đột biến, launcher, selftest, toàn bộ `ci_duong_nhanh_test.py`, Windows thật, `full_mutant_audit` | Theo giới hạn review và ADR-0072. |

`git diff --check B HEAD` trên **nhánh đặc tả** trả rc 2 tại năm dòng ngữ cảnh trống của tệp patch. Phép kiểm với cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

**Quy trình.** H1 qua `_spec_merge`. Hai OID khai trần qua kiểm tra introduction, parent và first-parent trên mirror không shallow. ADR-0069 áp trần thấp hơn. Classifier trả `sensitive`. Đếm lại được 54 blob lease liên quan, không thấy blob còn hạn trong các ref cục bộ. Khai E5 thận trọng là phù hợp. Chưa xác minh trực tuyến PR #1726, #2177 và receipt cấp quyền.

**Môi trường.** Linux x86_64, Python đo ca 3.12.3, Python validator 3.13.18, Git 2.43.0. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `851517d668f744b0a4a64e8395cc102b`. Model phục vụ và effort chưa đo được từ receipt. Sandbox `workspace-write` có giới hạn đường dẫn. Snapshot đầu/cuối khớp HEAD, tree, index, nội dung tracked và tệp ignored đã tồn tại. Không quan sát thấy thay đổi checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì đặc tả khai `windows: required` và bản vá mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows: `required`.** Đã gọi classifier thật trên cả nhánh đặc tả và tree T, cùng trả `required`. M9 trả `True` cho diff mã B–T. Chưa có bằng chứng Windows thật hoặc `full_mutant_audit`.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: còn finding P1/P2, thiếu nghiệm thu đầy đủ, Windows, M9 và các phê duyệt theo E5.

KET_LUAN: changes_requested
