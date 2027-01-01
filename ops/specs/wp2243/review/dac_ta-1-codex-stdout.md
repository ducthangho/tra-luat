# FINDINGS

**wp2243 r1, review đặc tả lượt 1 — 0 P0, 0 P1, 2 P2, 1 P3.** Ba lớp còn mở. Hai phản chứng độc lập cho thấy cả tám điều kiện nghiệm thu trên H có thể xanh dù tính chất cần kiểm đã sai.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2243-spec-r1` |
| `reviewed_sha` | `910e6c001ded7c8e59c53300aa6ba842c1244315` |
| Tree | `10969f1acd38f8c368304970231583b2e01715ab` |
| Spec SHA-256 | `b8cf6e378358d77d752f0cb8b0a6bf644e44a3a62f52310169afacfd344384d2` |
| Base đã review | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| Base lúc soạn | `b890a24b26be7a3602904ea2f1eb4107c1aed50e` |

Đã kiểm băm đặc tả trước khi đọc, khớp cả blob và checkout. Băm wp2232 r3 cũng khớp. Diff hai đặc tả cho thấy mục 2–5 giữ nguyên.

## F49 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí:** `ops/specs/wp2243.md` dòng 49–51, 121–124, 263–266, 355–375, 487–490.

Lời bảo đảm mới dựa trên kết quả mục 5 chưa đủ để kết luận rằng các tiêu chí vẫn đo đúng tính chất trên H khi base thay đổi. Tôi dựng được hai thay đổi base độc lập đều qua Bước 0 và toàn bộ tám điều kiện trên H mô phỏng.

### Biểu hiện 1 — K2 dùng nhầm B của run khác nhưng nghiệm thu xanh

Trên bản sao `b890a24`, tôi chỉ đổi đối số truyền B tại `packet_loop.py:3303` trong `_kiem_ci`, từ `run["pull_requests"][0]["base"]["sha"]` sang `ung[-1]["pull_requests"][0]["base"]["sha"]`. Việc chọn run có ID lớn nhất và kiểm job vẫn giữ nguyên.

- Base giả lập `04b86aaa4f1acf11805c1520e8bd680694702784`.
- H mô phỏng M1 `23688059b1b2e4322a63062d36fad54c7e44f608`, tree `280e57bdb1ea290f9a4d58b918795ab95503bcaa`.
- Bước 0 có sáu rc 0. Cả (a)–(h) và R1 đạt.

Tôi dùng `_c1106` và `_k2g_copy_run` dựng hai run hợp lệ cùng PR, cùng H, khác B. Đồ thị có B100 mang workflow v1, B101 mang v2, M khôi phục v1. H rẽ từ B101. Giao P và Q chỉ chứa M. Run được chọn là 101 nên K2 phải chặn.

| Thứ tự run đầu vào | H đối chứng | H trên base giả lập |
|---|---:|---:|
| `[101,100]` | 12 | **0 — cho qua sai** |
| `[100,101]` | 12 | 12 |
| `[101]` | 12 | 12 |
| `[100]` | 0 | 0 |

Đây là lỗi chọn B khi hai run đều hợp lệ. Phản chứng không cần kênh cấu hình Git hoặc dữ liệu `base.sha` giả.

### Biểu hiện 2 — Điều kiện (g) mất khả năng phân biệt thời điểm cô lập

Trên bản sao khác, tôi thêm `os.environ.pop("GIT_INDEX_FILE", None)` ngay sau `_ep_git_co_lap(os.environ)` tại `packet_loop_test.py:116`. Đây là thay đổi khởi tạo module, ngoài `_k2g_chay` và `chay_suite`.

Sau đó tôi cố ý thực hiện sai yêu cầu mục 4 trên H mô phỏng, chuyển riêng việc xoá `GIT_INDEX_FILE` từ trước `_k2g_chay` vào đầu `doi`.

| Phép đo | Base gốc | Base đã thay đổi |
|---|---|---|
| `GIT_INDEX_FILE` sau import | Còn đường dẫn | `None` |
| (g) khi cô lập muộn | rc 1, 0/19 đạt | **rc 0, 19/19 đạt** |
| Lỗi `git add -A` rc 128 | 19 | 0 |

Base giả lập `11570cf210c59cd2fd180534c30663d4b0540121`, H có lỗi thời điểm `82d0ea688545ee8aa819faa9685773324a66997e`, tree `3b6e200be551981a16540f795dd42702881c964f`. Cả tám điều kiện và R1 đều xanh. H đối chứng có cùng lỗi trên base gốc là `50bf95e35f6727e268be8ae3ff61c8d7086383ed`.

Hai phản chứng đều cho ba diff `0/0/0`, nền 41/41, 67/67 lượt đột biến, (g) đủ 31 ID và (h) đúng `SONG,SONG → SONG,GIET`.

**Ảnh hưởng.** Đầu ra giống nhau vẫn có thể đi cùng kết luận K2 sai hoặc phép thử mất khả năng phát hiện lỗi. Ba lượt wp2232 tập trung bác phép đo trước lease. Cách làm mới chuyển bảo đảm sang mục 5 nên hai phản chứng này trực tiếp kiểm lời bảo đảm mới.

**Đề xuất.** Thu hẹp lời khai ở đầu tệp và mục 8.8 đến đúng những gì đầu ra chứng minh. Khi review mã trên H, kiểm lại các thay đổi base ảnh hưởng nguồn B và môi trường trước khi chạy ca. Dùng đối chứng hai thứ tự run và cô lập muộn để xác nhận tính phân biệt. Nếu phải sửa ngoài mục 4 thì áp dụng đường dừng của mục 6. Không cần khôi phục phép đo trước lease hay dựng trình chạy mới.

## F50 — P2 — `muc-tieu-va-pham-vi`

**Vị trí:** `ops/specs/wp2243.md` dòng 62, 190–191, 310–316, 409–411.

Bảng đầu tệp cho phép đi tiếp khi base đã xoá `bo_full_history`, trong khi mục 4 vẫn yêu cầu “Xoá đúng hai”. Mục 6 không xử lý trường hợp thao tác bắt buộc ấy đã trở thành bất khả thi nhưng nghiệm thu vẫn xanh.

**Tự đo.** Xoá riêng đăng ký tại `packet_loop_test.py:23218` trên base giả lập `f4f62b9f93fcc92ee43d691f144682a04a7466a3`.

- Bước 0 có sáu rc 0 vì `dung_ky_vong.py` đã loại hai ID khi dựng kỳ vọng.
- H mô phỏng `7d065ea74bcdb5984bfbc36625cf9d2cc59e22f4` có ba blob mã giống H đối chứng.
- Diff `packet_loop_test.py` là `+213/-7`, so với `+213/-8` trên base đủ hai đăng ký. Chỉ còn một đăng ký để xoá.

Vậy dự đoán ở dòng 62 đúng về nội dung H, nhưng mâu thuẫn với nghĩa vụ thao tác mục 4. R2 chỉ kiểm trần kích thước.

**Đề xuất.** Định nghĩa hậu điều kiện là hai ID phải vắng trên H, chỉ xoá những ID còn hiện diện trên base. Kiểm cả ba tình huống thiếu 0, 1 hoặc 2 ID và xác nhận mất ID khác vẫn làm R1 đỏ. Đồng bộ câu “ĐỎ là dừng” với mục 6, phân biệt lỗi còn sửa được trong mục 4 và lỗi buộc chuyển packet kế nhiệm.

## F51 — P3 — `moc-do-va-bo-dem`

**Vị trí:** `ops/specs/wp2243.md` dòng 12–13, 422, 487–490, 508–511.

Có hai khai báo vượt quá bằng chứng thực tế.

1. Mục 7 ghi `$DO` chép nguyên byte trừ hai log và “không con số nào mới”. Mục 8.8 ghi đặc tả chỉ đo trên `a1d97f0`. Diff hiện vật thực tế cho 21 tệp giữ nguyên, hai tệp bị xoá và **một tệp mới** `buoc0_b890a24.log`, đo lúc 03:10:47Z và 03:12:47Z ngày 01-01-2027. Mục 9 đã liệt kê đúng ngoại lệ này.
2. Mục 8.8 nói review mã thấy thay đổi base qua `--stat`. Lệnh Bước 0 chỉ xét năm đường dẫn. Tôi đo `git diff --name-only a1d97f0 b890a24` có 97 tệp thay đổi, gồm 7 dưới `.agents/skills` và 90 dưới `ops/land`, trong khi `--stat` của Bước 0 rỗng.

**Đề xuất.** Phân biệt số nền kế thừa trên `a1d97f0`, phép đo mới trên `b890a24` và phạm vi năm đường dẫn mà Bước 0 quan sát. Đối chiếu lại toàn bộ khai báo nguồn bằng diff hiện vật A/D/M.

# BẢNG LỚP

Đã đếm lại từ mục 7 wp2232 r3 và ba JSON verdict tại `a628956a9b50771b124ebc04d82018e4aa9db0e8`. Ba verdict cũ đều qua `kiem-verdict`, rc 0.

| `class_slug` | Sau wp2232 | Vào wp2243 | Sau lượt này | Finding / mức mở |
|---|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 5 | 2 | **3** | F49 · P2 |
| `muc-tieu-va-pham-vi` | 2 | 2 | **3** | F50 · P2 |
| `moc-do-va-bo-dem` | 4 | 2 | **3** | F51 · P3 |
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | — |
| `don-thu-muc-tam` | 2 | 2 | 2 | — |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | — |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | — |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | — |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | — |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | — |

Ba lớp `neo-so-xet-lai-cach-lam`, `dieu-kien-dung-som`, `ke-thua-lop` không kế thừa. Không có finding mới thuộc ba lớp ấy.

**Tổng cộng 3 lớp mở, 3 finding, 5 biểu hiện.** Phép kiểm đóng lớp lần lượt là hai đối chứng F49, ba trạng thái đăng ký F50 và đối chiếu nguồn cùng phạm vi phép đo F51. Các lớp không có finding mới không được suy thành đã đóng.

Đã đối chiếu [sổ lượt 1](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8261532139), [sổ lượt 2](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8262074572) và [sổ dừng wp2232](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8262438689). F47 xuất hiện ba lượt, F48 hai lượt. Tỷ lệ hội tụ cũ là 0/2 rồi 1/2, khớp đặc tả.

**ADR-0069 Q4/Q6 yêu cầu dừng vá để xét lại cách làm** vì cả ba lớp mở đều đạt lần thứ ba. Phiên điều phối cần mục sổ mới neo `loai=dac_ta luot=1` cho đủ ba slug. Có thể dùng chung một mục sổ. Chưa chạm dừng cứng lần năm. Lượt đầu wp2243 chưa có tỷ lệ hội tụ. Đã dùng 1/2 lời gọi Codex của r1 và 1/3 revision thông thường.

# TỰ ĐO

## 1. Bước 0 và bảy thay đổi base

Chạy nguyên văn dòng 35–40 bằng Bash trong các clone tạm riêng, `core.abbrev=7`. Thứ tự sáu mã thoát là `tt_manh`, `dung_ky_vong`, ba `cmp` theo thứ tự kê/đỏ/ok, `git diff`.

| Thay đổi base | Sáu rc tự đo | Nơi dừng và đối chiếu nguồn wp2232 |
|---|---|---|
| `a1d97f0` sạch | `0/0/0/0/0/0` | Đi tiếp |
| `b890a24` sạch | `0/0/0/0/0/0` | Khớp log mới |
| Đổi tên `bo_loc_event_push` | `0/0/1/0/1/0` | Bước 0, lượt 1, khớp chiều đỏ |
| Đổi thụt `return ket` trên bản vá wp2195 | `1/0/0/0/1/0` | Bước 0, lượt 3 biểu hiện 1 |
| Đổi cụm chữ protocol §8.3 | `1/0/0/1/1/0` | Bước 0, lượt 3 biểu hiện 2 |
| Nối mỏ neo qua dòng M1 sửa | `0/0/0/0/0/0` | Mục 5, lượt 2 biểu hiện 1 |
| CI 16 → 15 mảnh | `0/0/0/0/0/0` | R3(iii), lượt 3 biểu hiện 3 |
| Xoá đăng ký `bo_full_history` | `0/0/0/0/0/0` | H có thể giống đối chứng, lượt 2 biểu hiện 2, xem F50 |
| Chỉ đổi mode | `0/0/0/0/0/0` | Đi tiếp, lượt 3 biểu hiện 4 |
| Bản vá wp2195 nguyên bản | `0/0/0/0/0/0` | Đi tiếp, `+282/-7` |
| F49, thay nguồn B | `0/0/0/0/0/0` | Xanh giả trên H |
| F49, thay khởi tạo môi trường | `0/0/0/0/0/0` | Xanh giả trên H |

Đã đối chiếu nguồn của cả bảy dòng với `dac_ta-{1,2,3}-codex-stdout.md` của wp2232. Các tham chiếu đúng. Con số 111 lỗi ở hàng protocol lấy từ hồ sơ lượt 3, khối nguyên văn tự xoá log trước khi kết thúc nên lần chạy lại chỉ xác nhận các rc.

Phản chứng nối mỏ neo trên H mô phỏng cho `41/41`, `dot_bien=67 luot=66`, rc 1, ba diff `0/1/1`, thiếu đúng `k2g2156_bo_kiem_duong_dan_wf`. Với CI, kiểm tại máy cho thấy cả cách chia 15 và 16 mảnh đều chứa 41 ID K2. Chưa chạy CI thật.

Shell tổng của Bước 0 trả 0 cả khi phép đo bên trong đỏ vì lệnh cuối dọn thư mục. Kết luận trên dùng sáu dòng rc riêng.

## 2. Mô phỏng M1 trên base đã review

H đối chứng `e803ccba1927180872e4dd458b7ee94ca2212a75`, tree `fbeb55924ff535a6c005a504706bf1b854925230`.

| Phép đo | Kết quả |
|---|---|
| `python3 "$DO/tt_manh.py" k2g2156_ k2g2210_` | rc 0, A1–A20 đạt |
| (a)–(c) | Ba diff rỗng, rc `0/0/0` |
| (d)–(f) | 41/41, bỏ qua 0, `TỔNG: ĐẠT`, 67/67 |
| (g) | rc 0, 19/19, 31/31, diff ID rc 0 |
| (h) | rc 0, `nen=SONG,SONG dot_bien=SONG,GIET` |
| R1 | 22 ca cũ, 35 đột biến cũ và 32 mới, 0 dòng đỏ |
| R2 | Hai tệp `+31/-11`, `+213/-8`, trong trần |
| `git diff --check` | rc 0 |
| `doi_chung.py --tu-kiem` | rc 0, 8/8 |
| `k2_giao.py` | 0 lệch trên 2.250 bộ |
| `k2_canh.py` | 30/30 ca, 16 đột biến |
| `k2_lich_su.py` | rc 0, 150 commit gộp, 49/15/15, lệch 34 |

Đã kiểm 67 mỏ neo duy nhất và các lượt con của A9–A20. A9 cho hai mẫu `GIET,GIET,SONG` và `SONG,SONG,GIET` bổ sung nhau. A10 phân biệt `bo_sach_ban` với `bo_sach_p/q`. A18 phân biệt `GIT_NAMESPACE` với `GIT_DIR`. `moi_truong_sach.sh` kiểm chín cơ chế. `don_g.sh` giữ rc 0, 1, 12 và dọn hết thư mục thử.

## 3. Lease, phân loại và giới hạn bằng chứng

- **Lease.** [Issue #2243](https://github.com/ducthangho/tra-luat/issues/2243) khớp quyết định bỏ phép đo trước lease. `ai-dang-giu` trên bản sao có 213 nhánh trả rc 11 cho `packet_loop_test.py`, đúng một holder [wp2195-r3-g1-google_antigravity](https://github.com/ducthangho/tra-luat/issues/2195#issuecomment-8260665384), và rc 0 cho `packet_loop.py`. Chưa cấp lease wp2243. Cần chờ nhả và kiểm lại lúc cấp. Không tái dựng được đúng 180 nhánh tại 03:07Z.
- **Phạm vi.** E5, `sensitive`, hai đường dẫn exact đã khai. Executor dự kiến Google Antigravity. Chưa có generation thi công.
- **Windows M3.** Bước 1 không khớp làn lưu trữ. Bước 2 khớp `*.sh` trong diff đặc tả và `.claude/dev/**` trong write set sản phẩm. Chốt `required` tại bước 2. M9 cũng áp dụng khi đến giai đoạn tương ứng.
- **Môi trường.** Linux 6.18.44, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Các commit mô phỏng dùng cấu hình Git cô lập sau khi cơ chế ký mặc định của môi trường trả rc 128.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Kiểm băm, mô phỏng M1 đối chứng, tám điều kiện, R1, R2, đối chiếu lịch sử và validator |
| `failed` | Hai phản chứng F49 và mâu thuẫn F50. Ruff `--select F` trả rc 1 ở cả base và H với cùng 16 lỗi có sẵn, delta 0 |
| `skipped` | 0 ca nền trong lượt tập trung |
| `not_run` | CI R3 thật, Windows, full mutant audit, full selftest, LIVE |
| `not_measured` | Base thực tế sau khi wp2195 land, tập refs lịch sử 03:07Z, model phục vụ cụ thể, effort và rc launcher |

Reviewer `openai_codex`, model family `openai`, execution surface `codex_cli` 0.180.0, transport `machine`, local. Session `01a2cf3d-ac62-75d0-8777-873c0cf4b262`, run `a19eceeb`.

Checkout giữ nguyên HEAD, tree, index, diff và băm các tệp ignored trước/sau review. Đã dọn toàn bộ bản sao tạm. `/tmp/.git` là mount tmpfs chỉ đọc có sẵn của môi trường, `git -C /tmp rev-parse --is-inside-work-tree` trả 128. Không tạo kho tại `/tmp`, không đăng GitHub.

# VERDICT

Tệp `/tmp/wp2243-d1/dac_ta-1.json` đã ghi theo `verdict_lop.v1`, 1.199 byte.

SHA-256 `0ad83b08dff0e5b3810b83a9e5912cab5804cfbd18a562f5b181ab8c80f8a981`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2243-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2243 dac_ta-1 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
