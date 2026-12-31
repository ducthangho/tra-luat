# REVIEW ĐẶC TẢ — wp2232 r1, lượt 1

**Đề nghị `request_changes`.** Có một finding P2 và một finding P3. M1, A1–A20 và cả tám điều kiện nghiệm thu tập trung đều đạt trên bản mô phỏng tại base được giao.

## FINDINGS

### F47 — P2 — `doi-chung-va-do-phu-r1`

**Phép đo lại trước khi cấp lease có thể bỏ sót thay đổi làm mất hiệu lực của tệp kỳ vọng.**

Vị trí trong `ops/specs/wp2232.md` tại dòng 23–27, 309–312, 342–352 và 442–444. Mã liên quan ở `ops/specs/wp2232/do/dung_ky_vong.py` dòng 4–5, 20–36.

Đặc tả yêu cầu chạy lại `tt_manh.py` và `dung_ky_vong.py` khi mã nền thay đổi, rồi ra revision mới nếu số ở mục 5 thay đổi.

Tôi đo được hai biểu hiện cùng cơ chế.

1. `dung_ky_vong.py` đọc `tt_manh_nen.log` cạnh chính script và ghi ba tệp kỳ vọng vào cùng thư mục. Chạy script từ `$DO` tại clone base mới vẫn đọc log cũ nếu chưa bố trí lại đầu vào.
2. Ngay cả khi bố trí đúng log mới bên cạnh bản sao script, các số `NEN_LECH` được tính với kỳ vọng vừa dựng từ chính log ấy. Chúng không xác nhận kỳ vọng mới còn khớp kỳ vọng đã review.

**Phản chứng tự đo.** Trên bản sao sạch của `a1d97f0`, tôi chỉ đổi tên `bo_loc_event_push` thành `bo_loc_event_push_v2` tại `packet_loop_test.py:23231`, giữ nguyên phép biến đổi và ca đích. `git diff --numstat` cho 1 thêm, 1 xoá.

| Phép đo | Base gốc | Base đổi một tên |
|---|---:|---:|
| `tt_manh.py` rc | 0 | 0 |
| Ca nền đạt | 22/22 | 22/22 |
| Đột biến và lượt chạy | 37/37 | 37/37 |
| Dòng ĐỎ | 0 | 0 |
| `dung_ky_vong.py` rc | 0 | 0 |
| KE_CA / KE_DOT_BIEN / KE_DOI_CHUNG / OK | 41/67/67/67 | 41/67/67/67 |
| `NEN_LECH` kê / đỏ / ok | 87/0/34 | 87/0/34 |
| `cmp` ba tệp với bản đã review | 0/0/0 | **1/0/1** |
| Ba diff trực tiếp với kỳ vọng đã review | 87/0/34 | **91/0/36** |

Tên khác xuất hiện tại dòng 60 và 127 của `ky_vong_ke.txt`, dòng 19 của `ky_vong_ok.txt`.

Như vậy điều kiện đo lại hiện tại có thể cho phép đi tiếp với kỳ vọng đã hết khớp. Lượt tập trung sau thi công mới phát hiện qua (a) và (c), trong khi mục 4 yêu cầu giữ nguyên các đột biến ngoài danh sách được phép sửa.

Đây là điều kiện mới của `wp2232`, phát sinh khi xử lý base có thể tiếp tục thay đổi trước lease.

**Đề xuất và phép kiểm đóng lớp**

- Dựng log mới trong thư mục tạm cùng bản sao `dung_ky_vong.py`.
- So từng byte của cả ba tệp sinh ra với ba tệp tại commit đặc tả đã kiểm băm. Khác bất kỳ tệp nào thì xem xét lại revision trước lease.
- Tính cả `packet_loop_test_manh.py` trong tập phụ thuộc của phép đo.
- Kiểm đóng bằng hai chiều. Base gốc và bản mô phỏng `wp2195` phải khớp cả ba tệp. Phản chứng đổi một tên phải bị phát hiện.

### F48 — P3 — `moc-do-va-bo-dem`

**Ba lời khai về nguồn và khả năng đo chưa chính xác.**

| Vị trí | Bằng chứng tự đo |
|---|---|
| Mục 8 điểm 8, dòng 442–444 | Khai chưa đo được tác động của `wp2195` vì chưa có mã. Lease đã trỏ tới đặc tả chứa bản vá đóng băng, có thể áp và đo trực tiếp. |
| Mục 7, dòng 379 | Khai mỗi log phụ thuộc mã test hoặc lịch sử đều ghi base và giờ. `tt_manh_nen.log` có giờ nhưng không có SHA base. SHA 40 hex tại dòng 123 là SHA của fixture. Base được ghi ở bảng mục 9. |
| Đầu tệp, dòng 13–14 | Xếp `don_g.log` vào nhóm chỉ đo Git hoặc đọc `packet_loop.py`. `don_g.sh` thực tế đo việc dọn thư mục và bảo toàn rc bằng lệnh shell giả. |

**Đo tác động của `wp2195`**

Tôi lần theo lease tại `bd4d08b9e1da7b32b40455c1a8b14a596939de20` đến đặc tả `ops/specs/wp2195-r3.md` tại `23f1ef859b5e37f5b5ce0f87a6f3f64a63aa0656`, dòng 152, 242 và 252.

- SHA256 bản vá `1a59e19e6b9b70a5efde1139271e9b6813eb1cc7078976f642e0fa049a53aeb3` khớp.
- `git patch-id --stable` cho `6655eca33a3094992c4576f7cea4fdc49a349cd2`, khớp điều kiện M-2 của lease.
- `git apply --check` và `git apply` trên bản sao `a1d97f0` cùng rc 0. Diff đúng 282 thêm, 7 xoá.
- Bản vá có đổi `chay_suite`. Chạy lại nhóm K2 cho 22/22 ca, 37/37 đột biến, 0 ĐỎ, rc 0. Ba tệp kỳ vọng dựng lại đều `cmp` rc 0.

Kết quả này xác nhận khả năng mô phỏng tác động hiện tại. SHA thực tế sau khi `wp2195` land vẫn cần đo lại.

**Đề xuất và phép kiểm đóng lớp**

Sửa đồng bộ lời khai nguồn đo tại đầu tệp, mục 7–9. Phân biệt mã đã đóng băng với SHA chưa land, ghi rõ base nằm trong log nào hoặc được quy nguồn qua bảng nào, và mô tả đúng phép đo của `don_g.sh`. Đối chiếu lại từng lời khai với blob, băm, đầu vào và đầu ra thực tế.

## BẢNG LỚP

Nguồn đếm là mục 7 của `wp2217` r3 và ba JSON verdict tại `545aa182bbfcbad125c62a2ca881fdfc21cfa8cf`.

Lượt 1 của `wp2217` có F46 và F39. Lượt 2 có F39. Lượt 3 approve, không có finding. Đếm lại khớp cả 10 dòng mục 7 của `wp2232`.

| `class_slug` | Sau wp2217 | Vào wp2232 | Sau lượt này | Trạng thái |
|---|---:|---:|---:|---|
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | Không phát sinh |
| `moc-do-va-bo-dem` | 4 | 2 | **3** | F48 P3 mở, 3 biểu hiện |
| `doi-chung-va-do-phu-r1` | 2 | 2 | **3** | F47 P2 mở, 2 biểu hiện |
| `don-thu-muc-tam` | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 3 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | Không phát sinh |

**Tổng cộng 2 lớp mở, 2 finding, 5 biểu hiện.** Cách vá chung và phép kiểm đóng từng lớp đã ghi tại F47 và F48.

Theo ADR-0069 Q3–Q4, cả hai lớp mở đều đạt lần xuất hiện thứ ba. Phiên điều phối cần dừng vá để xét lại cách làm và ghi mục sổ mới theo Q6, neo đúng hai lớp.

```text
lop=doi-chung-va-do-phu-r1 loai=dac_ta luot=1
lop=moc-do-va-bo-dem loai=dac_ta luot=1
```

Chưa chạm dừng cứng. Lượt đầu chưa có tỷ lệ hội tụ giữa hai verdict của `wp2232`. Đã dùng 1/2 lời gọi review đặc tả trên r1 và 1/3 revision được review.

## TỰ ĐO

### 1. Định danh và phạm vi

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2232-spec-r1` |
| `reviewed_sha` | `fb2a4551354843ae3634cd4eb58404464fb883e5` |
| Tree | `84dbdbfa7c9d1349b06ff2e7bc9e5bc5ac52cda1` |
| Cha | `545aa182bbfcbad125c62a2ca881fdfc21cfa8cf` |
| Base sản phẩm | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| Tree base | `d2c0d2d1b6704c5560d6b778009780ca23e4dfb0` |
| SHA256 wp2232 r1 | `694ade2b31b5aa3880dedc47e74c8a7b4d193577f455cc564cab4f2681bf23c9` |
| SHA256 wp2217 r3 | `c710ed5c230e1824eeb8e8dcf3e35359437c22d5e9a3c7ab94234adad11ca689` |
| Review Class | `sensitive`, E5 |
| Generation wp2232 | Chưa cấp lease |
| Reviewer | `openai_codex`, họ `openai` |
| Execution surface | `codex_cli` 0.180.0 |
| Transport | `machine/local` |
| Run | `67f6f589` |
| Session | `01a2cd2e-51d3-7033-ad93-d205ed2e19e7` |
| Model và effort thực sự phục vụ | `KHONG_DO_DUOC` |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, mạng hạn chế, thực hiện review chỉ đọc |

Hai băm đặc tả đã được kiểm trước khi đọc. Định danh H1, header, YAML và `packet_issue` thống nhất. Write set dự kiến gồm đúng `packet_loop.py` và `packet_loop_test.py` trong `.claude/dev/`.

Nhánh đặc tả kế thừa lịch sử metadata của `wp2217`. Mọi phép đo sản phẩm dùng trực tiếp OID base `a1d97f0`.

### 2. Đối chiếu lời khai chỉ đổi theo base

Đã chạy hai lệnh được giao.

```bash
git diff --no-index <(git show HEAD:ops/specs/wp2217.md) <(git show HEAD:ops/specs/wp2232.md)
git diff --name-status 545aa18:ops/specs/wp2217/do HEAD:ops/specs/wp2232/do
```

- Lệnh đầu rc 1, có khác biệt đúng như dự kiến.
- Lệnh sau rc 0, đúng 11 dòng gồm 3 D, 1 A và 7 M.
- `git diff --check 545aa18 HEAD` rc 0.
- `packet_loop.py` và `packet_loop_test_manh.py` không đổi giữa hai base. `packet_loop_test.py` đổi 286 thêm, 37 xoá.
- Không còn số 64 đột biến, 62 tên `ok` hoặc yêu cầu hai dòng ĐỎ của nền cũ trong tiêu chí hiện hành.
- M1, bảng A1–A20, phạm vi bảo đảm, R3 thu hẹp và luật hội tụ giữ nguyên về nội dung.

Lời khai “chỉ đổi theo base” đúng với thiết kế sản phẩm và cập nhật số nghiệm thu. Nếu hiểu cho toàn văn thì còn có thay đổi về Mission, kế nhiệm, lịch sử lớp và quy trình trước lease. F47 và F48 nằm tại các đoạn mới này.

### 3. Nền và ba tệp kỳ vọng

Trên clone sạch của base, `core.abbrev=7`, chạy `python3 "$DO/tt_manh.py" k2g2156_` cùng ba lệnh diff mục 5.

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=22 dot_bien=37 luot=37
```

| Kiểm tra | Rc thực | Kết quả |
|---|---:|---|
| `tt_manh.py` | 0 | 37 tên `ok`, 0 ĐỎ |
| Diff kê | 1 | 87 dòng khác |
| Diff ĐỎ | 0 | Rỗng, `ky_vong_do.txt` 0 byte |
| Diff ok | 1 | 34 dòng khác, 2 thừa và 32 thiếu |
| `dung_ky_vong.py` trên log tự đo | 0 | 41/67/67/67, 32 đột biến mới |
| `cmp` ba tệp sinh lại | 0/0/0 | Khớp từng byte |

Hai diff rc 1 là kết quả mong đợi trên nền chưa áp M1. `grep` tìm dòng ĐỎ trả rc 1 vì không có dòng khớp, còn chính `diff` trả rc 0.

### 4. Mô phỏng M1 và A1–A20

Tôi dựng M1, 19 ca mới, A17 sửa `phai2`, 32 đột biến mới và bốn đột biến đổi mỏ neo trên bản sao tạm. Dùng `_k2g_chay`, `_c1106`, `chay_suite` và bộ chấm hiện hành. Kiểm riêng từng lượt con để tránh một lượt dừng sớm che kết quả lượt sau.

| Ca | Lượt con | Kết quả M1 |
|---|---:|---|
| A1, A4, A8, A14, A16, A19, A20 | 9 | rc 0, đủ chuỗi đạt |
| A2, A3, A5–A7, A9–A11, A13, A15, A17, A18 | 18 | rc 12, có `K2 CI` và `tệp workflow đã đổi trên master` |
| A12 | 1 | rc 12, có `vắng tại base.sha` |

**28/28 lượt con đạt. 42/42 cặp đột biến–ca đích đổi màu**, qua 70 lượt con dưới đột biến, không có lỗi setup.

Các phân biệt quan trọng đã đo riêng gồm A9 với ba vị trí graft, A10 với từng lời gọi P/Q, A11 và A13(ii) mất đúng `phai2` dù vẫn rc 12, A18 mất dòng K2 dù cổng khác vẫn chặn, A19 chết ở `ls-remote` và A20 sống dưới đột biến chỉ giữ chỉ số 0.

Ba đột biến mới của PR #2221 đều giữ được mỏ neo và giết đúng ca đích. Bốn đột biến điều chỉnh mỏ neo đều đạt. Thay đổi mặc định `_k2g_copy_run` không xung đột với M1 hoặc các ca mới đã đo.

### 5. Tám điều kiện mục 5 và R1

| Điều kiện | Kết quả tự đo trên mô phỏng |
|---|---|
| (a) | Diff kê rc 0, 41 ca, 67 đột biến, 67 dòng đối chứng, không có đối chứng vắng |
| (b) | Diff ĐỎ rc 0, rỗng |
| (c) | Diff `ok` rc 0, đúng 67 tên |
| (d) | `nền: 41/41 đạt · BỎ QUA: 0` |
| (e) | `TỔNG: ĐẠT` |
| (f) | `TT_MANH: rc=0 ca=41 dot_bien=67 luot=67` |
| (g) | Môi trường có ba biến thừa kế như đặc tả, rc 0, 19/19 ca, 31/31 đột biến, diff tên rc 0 |
| (h) | `DOI_CHUNG: rc=0 nen=SONG,SONG dot_bien=SONG,GIET` |

**R1 đạt trên mô phỏng.** Đủ 22 ca cũ và 35 tên `ok` cũ, gồm ba đột biến PR #2221 và bốn đột biến thay mỏ neo. Cả 67 đột biến đều có ba đối chứng khác họ còn sống.

### 6. Đo lại hiện vật và lease

| Phép đo | Rc | Bằng chứng |
|---|---:|---|
| `doi_chung.py --tu-kiem` | 0 | 8/8, hai chiều thực tế rc 0 và 1 như mong đợi |
| `k2_lich_su.py .` | 0 | 150 commit, 49/15/15, 34 lệch, khoảng dài nhất 673 |
| `k2_giao.py` | 0 | 2.250 bộ, phép giao lệch 0, cách cũ lệch 446 |
| `k2_canh.py` | 0 | 30/30 ca, 16 đột biến đều đổi màu |
| `moi_truong_sach.sh` | 0 khi chạy lại | Khớp chín cơ chế, trừ OID fixture và giờ |
| `don_g.sh` | 0 | Bảo toàn rc 0/1/12, không còn thư mục tạm theo cách mới |

Log lịch sử khớp toàn bộ danh sách 34 commit lệch sau khi bỏ thời lượng chạy và metadata. Log tự kiểm đối chứng khớp sau khi bỏ giờ và chú thích.

Lượt đầu của `moi_truong_sach.sh` gặp rc 128 do dịch vụ ký commit của môi trường không khả dụng. Tôi chạy lại fixture Git riêng với `GIT_CONFIG_GLOBAL=/dev/null` và thu được kết quả trên.

Tập 211 nhánh được dựng lại cục bộ từ các nhánh đã cung cấp, loại nhánh `wp2232` chưa push. So ref với bản sao remote cục bộ cho rc 0.

- `ai-dang-giu` với `packet_loop.py` trả rc 0, `NGƯỜI_GIỮ 0`.
- `ai-dang-giu` với `packet_loop_test.py` trả rc 11, `NGƯỜI_GIỮ 1: wp2195-r3-g1-google_antigravity`.

Không xác minh độc lập được tập ref GitHub lịch sử tại 17:15Z. Không gọi LIVE, không cấp lease và không đăng GitHub.

### 7. Gate và Windows

**Windows — `required` theo ADR-0060 M3.**

1. M3 bước 1 không khớp vì diff không thuộc làn lưu trữ M8.
2. M3 bước 2 khớp vì diff có `*.sh`, đồng thời write set sản phẩm thuộc `.claude/dev/**`. Dừng phân loại tại đây.

`full_mutant_audit` thuộc diện bắt buộc theo M9.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Kiểm định danh, băm, đếm lớp, đo nền, mô phỏng M1, tám điều kiện tập trung, R1 mô phỏng, các phép đo lại nêu trên, `kiem-verdict` |
| `failed` | Ruff nền rc 1, đúng 16 lỗi đã khai. Phép kiểm trước lease có phản chứng F47 |
| `skipped` | 0 ca nền trong các lượt tập trung đã đo |
| `not_run` | Windows, `full_mutant_audit`, selftest đầy đủ, CI thực, R2 và R3 trên head sản phẩm, Ruff delta trên mã thi công |
| `not_measured` | Ref GitHub lịch sử, SHA tương lai sau land `wp2195`, model/effort phục vụ, rc launcher và băm stdout cuối của launcher |

Ruff 0.17.8 chạy với `python3 -m ruff check --no-cache --select F --output-format concise` trên hai tệp base. Kết quả F841 = 3, F401 = 8, F541 = 2, F811 = 3.

Các khoản nợ #2197 và #2201 cùng giới hạn R3 đã được giữ theo quyết định chủ kho. Không yêu cầu miễn hoặc chạy gate của giai đoạn thi công trong lượt review đặc tả này.

### 8. Tính toàn vẹn checkout

HEAD, tree, SHA256 đặc tả, băm index và băm nội dung `.ruff_cache/` đầu/cuối khớp. `git diff --quiet` và `git diff --cached --quiet` đều rc 0. Không có tệp untracked mới.

Đã dọn toàn bộ bản sao và script tạm của lượt review. `/tmp/.git` là mount tmpfs chỉ đọc có sẵn trong sandbox, vẫn rỗng. Không tạo kho Git tại `/tmp`.

Các phép kiểm này xác nhận không có delta quan sát được giữa hai mốc.

## VERDICT

Đã ghi `/tmp/wp2232-d1/dac_ta-1.json`, schema `verdict_lop.v1`, 944 byte.

SHA256 `f404dcd44417eb225787a27e9c44f90ae0b08a4fba2095ee58cd3b0a7ac50741`

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2232-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2232 dac_ta-1 ket_luan=changes_requested
rc=0
```

F47 P2 còn mở nên chưa đủ điều kiện approve theo ADR-0060 M1. F48 P3 cần sửa và xác nhận lại cùng lớp nguồn đo.

KET_LUAN: request_changes
