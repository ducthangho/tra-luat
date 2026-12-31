# Review đặc tả wp2181 r1 — lượt 1

**Yêu cầu sửa.** Còn 2 finding mở thuộc 2 lớp, gồm 1 P1 và 1 P2. Bản vá xử lý đúng các phản chứng trực tiếp của G1 và G2, nhưng còn đường cấp tín dụng giả qua ca lồng và lỗ hổng trong phép nghiệm thu A2.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv81/runs/5a250fa0/ket-qua.json). Chạy `python3 .claude/dev/packet_loop.py kiem-verdict` với tệp này cho **HỢP LỆ**, rc 0.

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2181-r1.md`, `Test` là `.claude/dev/packet_loop_test.py` trên cây T.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F01 | P1 | `acceptance-observation` | Spec:98,104,110–116 · Test:23392–23405,23454,23519–23543 | `cham2181_dau_cuoi` biến lỗi giàn của ca lồng thành `Chot2181`. Tôi lần lượt làm ca đích sản phẩm lồng ném `BoQua` trần, ném `CliSapDo` và mất khỏi sổ. Cả ba đều được vòng ngoài báo `ok … giết 1 ca đích`, rc 0. Cần phân biệt lỗi giàn, tín dụng giả, ca mất ngoài dự kiến với sai hành vi đang kiểm, rồi truyền lỗi giàn ra ngoài. |
| F02 | P2 | `nghiem-thu-ket-qua-chay` | Spec:119–137 · `.claude/dev/packet_loop_test_manh.py`:63–71,111–114 | A2 chỉ đếm tổng 56 dòng. Tôi thay lượt `t2181_vang_bo_doi_chung` bằng lượt thứ hai của `t2181_vang_bo_dich`. Phép thử thu nhỏ chạy thật trả rc 0, đủ ba dòng nhưng chỉ hai ID. Áp cùng phép thay lên log A2 thật vẫn đủ 56 dòng, chỉ còn 55 ID. Cần so đa tập ID thực chạy với tập kỳ vọng, mỗi ID đúng một lần, giữ kiểm rc và kết quả nền. |

### Phản chứng F01

Tôi thêm đột biến nhắm test trong bộ nhớ, chọn `cham2181_dau_cuoi` làm ca đích và giữ một đột biến sản phẩm hợp lệ cho bộ chia mảnh.

| Thay đổi trong module đột biến | Kết quả vòng trong | Kết quả vòng ngoài |
|---|---|---|
| Thêm `raise BoQua("bare")` đầu thân `case_bien_nhan_sha256_full64_va_tien_to40_dem_MOT` | `TÍN DỤNG GIẢ`, thiếu OSError | `ok`, rc 0 |
| Thêm `raise CliSapDo("synthetic crash")` vào cùng vị trí | Lỗi giàn | `ok`, rc 0 |
| Xóa tên ca trên khỏi `CASES` | `KHÔNG CÓ trong kết quả` | `ok`, rc 0 |
| Cho thân ca do `_nem2181` tạo ném `CliSapDo` | Sai kết quả của ca lồng | `cham2181_boqua` được tính giết, rc 0 |

Ở phản chứng `BoQua`, tôi quan sát trực tiếp `cham_dot_bien` trả một lỗi cho `bien_nhan_lanh` và hai lỗi cho `bien_nhan_thieu_dich`. Phép so tổng hợp tại dòng 23543 chuyển sai lệch thành `Chot2181`, khiến vòng ngoài cấp tín dụng.

Đây là biểu hiện mới của cơ chế F01 ở wp2176. Mục Giới hạn chưa nêu đường này, và lời cam kết tại Spec:98 loại trừ chính kết quả vừa đo được. Cách vá chỉ cần tác động tới các ca tự kiểm mới, giữ phạm vi #2065 nguyên vẹn.

## B. Bảng lớp

Nguồn lượt này là `dac_ta-1`, reviewed SHA `81ef06ebfe6b213b0c702d277591a5bac809db85`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F01 | P1 | Mở | Bác cả bốn phản chứng lỗi lồng, đồng thời giữ 17 đột biến mới bị giết đúng nguyên nhân. |
| `nghiem-thu-ket-qua-chay` | F02 | P2 | Mở | A2 thật đạt, thiếu một ID, lặp một ID hay tráo ID đều bị bác, kể cả khi tổng dòng không đổi. |

Hai lớp đều kế thừa hai lần xuất hiện từ wp2176 theo ADR-0069 Q3. Lượt này là **lần thứ ba** của từng lớp. Cần ghi `xet_lai_cach_lam` mới neo lượt này theo Q4 và Q6 trước khi tiếp tục vá. Chưa chạm lần thứ năm.

`doi_chieu` rỗng đúng yêu cầu lượt đầu. Tỷ lệ hội tụ của wp2181 chưa xác định.

### Chạy lại phản chứng wp2176

Đã đọc ba verdict và ba JSON nguồn tại `27a5c7ac3bf3a6b91d76968452ca9ef0dde08229`.

| Finding cũ | Kết quả tự đo trên bản mới |
|---|---|
| F01 | Ba phản chứng cũ đã hết. Trùng tên root gây `SystemExit`, `CliSapDo` và `RuntimeError` thành tín dụng giả. Còn biểu hiện mới ở F01 lượt này. |
| F02 | Hết. Đổi đối chứng sang CLI hoặc trả `()` vẫn chạy đủ ba đối chứng gốc. |
| F04 | Hết. Ba tên trùng, chỉ kiểm bộ lọc một tên và nhận `not ex.__suppress_context__` đều bị bắt. |
| F09 | Hết. Bỏ kiểm nhiều đích bị bắt. Chuyển hai hàm đối chứng bổ sung sang module đột biến bị khóa nguyên văn bắt. |
| F11 | Hết. Trùng ca Windows bị chặn ở cả hai cửa. Chỉ tính ca vắng với đột biến sản phẩm bị cả `cham2181_dau_cuoi` và `cham2181_khoa` bắt. |
| F12 | Hết. Chỉ thị mới miễn rõ cả CI Windows và phép đo tại máy Windows. |
| F13 | Hết. Fixture D2 với CI master thất bại cho rc 12 khi chỉ miễn K6/K7 hoặc miễn D2 neo H, rc 0 khi miễn D2 neo M. |
| F14 | Hết. `chia(ten,16)` trả 2117/2119 tên Linux, thiếu chính xác hai `CA_DAI` như đặc tả mới. |

## C. Đã đo và giới hạn

### Định danh và tính toàn vẹn

| Đối tượng | Git OID |
|---|---|
| Reviewed SHA | `81ef06ebfe6b213b0c702d277591a5bac809db85` |
| Reviewed tree | `d8520066c3bd8e4f4f65c0281ee4d28aaffadde0` |
| B | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| T commit trong scratch | `d2b5d6d7b16639ec7d73aef1612ca9923f4513cb` |
| T tree | `3018532dabcc4e143e6e122a2491e464e7aca918` |

Hai SHA-256 khớp cả blob Git và bản tại checkout.

- Spec `d2dd256e1c6a59f7db407a1b4e235ba46c8a719a46cca7e92d9ef3d6d8a02f42`
- Patch `cd4f2fbd309376f5014ee2550ddecdbb2ebb6fabe028432f0326ade0973243ba`

`git apply --index` trên B thành công. Đúng một tệp, +245/−32, blob B `ba54545388589a7665eac8d19b59bfffec3cd701`, blob T `54a460c33d5123705be06a3f3a41bb359ca66dde`.

### Trạng thái phép kiểm

| Trạng thái | Phép kiểm | Bằng chứng |
|---|---|---|
| `passed` | `git diff --check B T` | rc 0, đúng write set và blob. |
| `passed` | A2 nguyên văn | rc 0, 87/87 đạt, bỏ qua 0, 56 dòng giết với 56 ID đúng tập. |
| `passed` | A3 nguyên văn trên B và T | Hai khối shell rc 0, bộ chấm in `rc 1` ở cả hai. B có hai lỗi, T có bốn lỗi đúng chữ ký. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100–t103 | Bốn lệnh rc 0. |
| `passed` | `.claude/dev/idiom_py_test.py` | rc 0, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | Kiểm cấu trúc bảng đột biến | 2418 mục, 129 mục nhắm test nạp được, không thấy thiếu tên đích hay đối chứng. |
| `failed` | Phản chứng F01, F02 | Tái hiện được cấp tín dụng giả và thiếu ID vẫn đủ tổng dòng. |
| `failed` | Hai đột biến #2177 | `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs` cùng `VẪN XANH`, rc 1, ba lượt mỗi bên B và T. |
| `skipped` | Ca root trên nền giả từ chối tên chứa xuống dòng | `BO_QUA` có OSError, hai ca tự kiểm liên quan vẫn xanh. |
| `not_run` | Windows thật, full mutant audit, trọn sổ ca, trọn bảng đột biến, launcher_test, selftest | Theo phạm vi chỉ thị. |
| `not_measured` | CI PR, CI hậu merge, GitHub trực tuyến, PR #1726 và lời miễn neo SHA thật | Review offline trước thi công. |

`git diff --check B HEAD` trên nhánh đặc tả trả rc 2 tại bốn dòng ngữ cảnh trống của patch, dòng 43, 44, 113 và 128. Với cấu hình whitespace của `ci_duong_nhanh.py`, rc 0. Diff mã B–T sạch.

### Ba đột biến đổi màu

Tôi dựng bản trung gian chỉ áp G1 và G2, giữ ca và mỏ neo cũ. Cả ba tên đạt trên B, đỏ trên bản trung gian, đạt trên T.

| Đột biến | Bản trung gian | Ý định đo trên T |
|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | Tín dụng giả | Ca mới phân biệt `BoQua` trần với OSError và lỗi giàn của root. |
| `t822_m6_boqua_rua_sap` | `VẪN XANH` | `skip_oserror` bắt đúng việc rửa crash thành bỏ qua. |
| `t2114_bo_boqua` | Mất mỏ neo | Mỏ neo mới vẫn biến tín dụng giả thành chuỗi thường, `ChotDs` bắt đúng sai hạng. |

Cả ba giữ được ý định đo ban đầu. Tôi chưa xác minh bằng thực thi toàn bảng việc **chỉ** ba đột biến đổi màu.

### Răng của năm ca mới

Đã kiểm 14.736 tổ hợp so sánh của `cham2181_cham`. Các đột biến tự dựng vào bốn hàm khóa và đường truyền `chi_chay` đều bị bắt.

Hai cách hỏng sau sống sót qua cả năm ca và đã thuộc Giới hạn của đặc tả.

- Đổi `main()` thành luôn trả 0 sau khi bộ chấm đã đếm lỗi.
- Cho `_doi_chung_khac_ho` trả rỗng khi có trên hai ca đích.

Không mở finding riêng cho hai trường hợp này. F01 khác hai trường hợp trên vì vi phạm lời cam kết về lỗi giàn của chính năm ca mới.

### Quy trình

- Classifier thật trả `sensitive`. H1 qua `_spec_merge` với metadata thử nghiệm. YAML đọc `mission_issue` thành số nguyên 2181.
- OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên mirror không shallow. Dòng ADR-0069 hợp lệ. Lượt này dùng 1/2 lời gọi review đặc tả r1.
- `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` và `chua_do_duoc` phù hợp phạm vi đã giao.
- K6 và K7 cô lập trả rc 12 khi miễn sai SHA, rc 0 khi miễn đúng H. D2 đúng neo M. Khi ghi miễn thật vẫn phải bổ sung lý do, phạm vi, hạn, điều kiện thay thế và nội dung ghi hộ theo §10.2.3, ADR-0067.
- Snapshot 579 ref của mirror ban đầu còn một lease wp2188 cũ. Tag lưu trữ `96e183d` chứng minh đã rút hạn lúc `00:24:47Z`. Quét lại trong scratch với bản rút hạn cho `NGƯỜI_GIỮ 0`, rc 0. Cần đo lại trước cấp lease như đặc tả yêu cầu.

Môi trường Linux, Git 2.43.0, Python thực thi ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `5a250fa0e1174985a0ae7cba74b5898f`, sandbox `workspace-write`. Model phục vụ và effort `KHONG_DO_DUOC` từ receipt hiện có.

Checkout được giao giữ nguyên HEAD, tree, index và trạng thái tracked/untracked/ignored tại hai mốc quan sát. Không push, không sửa kho, không cấp lease.

## D. Windows theo ADR-0060 M3

1. Packet không thuộc làn lưu trữ M8.
2. Diff mã B–T chạm `.claude/dev/**`, do đó **Windows `required`**. Dừng tại bước này.

Classifier trên diff mã trả `required`, M9 trả `True`. Riêng diff nhánh đặc tả chỉ chứa hai tệp dưới `ops/specs/`, classifier máy trả `not_required` và M9 `False`. Phân loại áp cho packet mã vẫn là `required`.

Chủ kho đã miễn CI Windows, phép đo trên máy Windows và full mutant audit theo chỉ thị. Chưa có SHA ứng viên thật để lập dòng miễn.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn P1/P2 mở và chưa có phê duyệt E5.

KET_LUAN: changes_requested
