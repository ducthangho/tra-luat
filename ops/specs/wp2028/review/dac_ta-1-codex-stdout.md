# REVIEW ĐẶC TẢ — wp2028 r1, lượt 1

**8 findings còn mở, gồm 0 P0, 1 P1, 5 P2 và 2 P3.** Thiết kế M1 khắc phục đúng lỗi đã tái hiện. Đặc tả cần sửa trước khi đóng băng, đặc biệt là nghiệm thu Windows và cách xác nhận đột biến N4.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `1153c6ef7e11c2a8043088ce9961df4f3fef732c` |
| Tree | `aab71ce8a3237e07f47641e55f7415511ed4a874` |
| Base, đồng thời là cha của HEAD | `08d1752de73dc5a79dec79973301fcf99d40b936` |
| Đặc tả | `ops/specs/wp2028.md`, revision 1, `proposed` |
| Blob | `3b45bf31eab0318ed247c091b2839f3907997e19` |
| SHA-256 | `5a0a151e9cb1afd20a9710e16682ca8f10044d4ce0d2f8ac8e6e7b39b2ad8f65` |
| Review Class | `sensitive`, xác nhận bằng `_tinh_lop_tu_write_set`, rc 0 |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `27f94192c51c4264955a2f5583a5e0d2` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, tự giữ checkout được giao chỉ đọc |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |

HEAD đang detached, cùng OID với `ops/wp2028-spec-r1`. Blob Git và bản local khớp băm trước khi đọc và sau khi review. Chưa có lease/generation vì đây là lượt review đặc tả đề xuất.

### Kiểm dòng khai

| Dòng | Phép đo | Kết quả |
|---|---|---|
| 4, ADR-0055 | Một dòng hợp lệ, không có ADR-0052. `cat-file` tại L, L^1 và kiểm first-parent lần lượt rc `0/128/0` | Đạt |
| 5, ADR-0053 | Một dòng hợp lệ. Ba phép đo tương ứng rc `0/128/0` | Đạt |
| 6, ADR-0069 | Đúng một dòng nguyên văn, không mang OID | Đạt |
| ADR-0060 | Không khai `dieu_kien_merge`, áp mặc định theo ADR-0062 N1 | Đạt |

Clone không shallow. Đã đối chiếu với `origin/master` được bàn giao, chưa xác minh độ mới của ref bằng fetch trực tiếp.

ADR-0069 Q2 giới hạn 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex review đặc tả mỗi revision và 3 revision đã qua review. ADR-0055 không nâng các trần này.

**Windows `required`** theo M3, dừng ở bước 2. Diff đặc tả hiện tại chứa `do_nen.sh`. Diff mã dự kiến chứa `.claude/dev/agy_route_test.py`. Cả hai đều không thuộc làn lưu trữ M8. Đã gọi `_phan_loai_windows` cho diff hiện tại, kết quả `required`, rc 0.

## 2. FINDINGS

### D1-F1 — P1 — `mau-so-dot-bien-theo-nen`

**Vị trí** `ops/specs/wp2028.md:109–115,120–132,166–168`.

N8 yêu cầu chạy N1 trên Windows, trong khi N1 bắt buộc đúng `95/95`. Bộ chạy hiện hành chủ động loại hai đột biến trên Windows. N3 cũng yêu cầu mọi đột biến giữ `GIET`.

**Bằng chứng tự đo**

- `agy_route_test.py:854,884–886,906–909` loại `R2_loc_phan_biet_hoa_thuong` và `R8_bo_kill_truc_tiep`.
- `len(DB)=95`, `len(CHI_POSIX ∩ DB)=2`.
- Mô phỏng riêng nhánh chọn nền của `main()` với kết quả ca được kiểm soát cho tổng `22/22 · 93/93` trên nền và `23/23 · 93/93` sau khi thêm ca.
- Regex CI chấp nhận `23/23 · 93/93`.

**Đề xuất sửa** Tách kỳ vọng theo nền trong N1, N3, N4(a) nếu chạy Windows và N8. Linux giữ 95/95. Windows giữ 93/93 cùng đúng hai ID bỏ qua. N8 phải yêu cầu cặp base/head, cùng máy, danh sách ID và kết quả từng ca theo M3(a)–(c), cộng Windows CI.

Khóa bằng phản chứng thêm hoặc bỏ một ID khỏi `CHI_POSIX`. Mọi sai lệch phải đỏ. Tránh chỉ kiểm hai số bằng nhau vì sẽ lọt trường hợp giảm mẫu số.

### D1-F2 — P2 — `tin-hieu-khong-dung-chot-ca`

**Vị trí** `ops/specs/wp2028.md:87–94,116–125`.

N4 nhận diện ca đỏ bằng tên ca bên ngoài và kiểu `TinHieuChotCa`. Điều kiện này chưa xác minh tên ca nằm trong ngoại lệ và chưa xác minh chính phép kiểm `S_IWUSR` đã bắt đột biến.

**Bằng chứng tự đo**

`main()` dòng 878 lấy tên ngoài từ `ca.__name__`. `TinHieuChotCa` dòng 98–101 giữ một tên khác độc lập.

Trên bản thử riêng, tôi tạo được cả hai dòng sau:

```text
CA HONG ragy_tao_ban_nguon_chi_doc: TinHieuChotCa: sai_ten: append refused
CA HONG ragy_tao_ban_nguon_chi_doc: TinHieuChotCa: ragy_tao_ban_nguon_chi_doc: mat neo hang P0/O2: 0
```

Cả hai khớp tiền tố N4. Mô phỏng bộ tổng hợp với hai ca liên quan chạy thật còn cho đúng tổng N4(a) và N4(b) khi ca mới chỉ bắt lỗi mở append, bỏ hoàn toàn phép đo bit.

**Đề xuất sửa** M2 kiểm nguồn đã thực sự chỉ đọc, kiểm bit đích trước khi mở append, dùng thông điệp riêng cố định cho chốt này. N4 phải xác nhận đúng tên trong ngoại lệ, đúng thông điệp chốt mode, rc 1 và đúng tập ca đỏ. N4(b) kiểm cả hai ID W2, W3.

Giữ lỗi dựng fixture, mất neo và lỗi I/O ngoài dự kiến ở dạng lỗi giàn. Phản chứng bỏ phép kiểm bit hoặc đổi tên trong ngoại lệ phải làm N4 không đạt. Tránh chuyển mọi ngoại lệ thành `TinHieuChotCa` theo cách hiểu rộng của dòng 94.

### D1-F3 — P2 — `do-nen-khong-truyen-loi`

**Vị trí** `ops/specs/wp2028.md:39–49,112–114,123–125` và `do-nen/do_nen.sh:6–18`.

Script làm mất mã thoát của bộ test và tiếp tục sau lỗi thiết lập.

**Bằng chứng tự đo**

Chạy đúng lệnh được giao trên clone tạm của base:

```bash
bash ops/specs/wp2028/do-nen/do_nen.sh /tmp/wp2028-d1-7D36mci7/base 0444
```

Kết quả thực:

```text
CA HONG ragy_b1_tra_lai_co_bytecode: PermissionError: ...
DOT BIEN SONG W2_khong_tra_lai_co: PermissionError
DOT BIEN SONG W3_tra_lai_ngoai_finally: PermissionError
agy_route tests: 21/22 ca QUA · 93/95 dot bien GIET
rc=1
```

**Mã thoát tiến trình Bash là 0.** Lệnh cuối `echo "rc=$?"` đã che rc 1 của tiến trình con.

Thử riêng phần thiết lập với mode không hợp lệ cũng cho `chmod` thất bại nhưng phần thiết lập trả 0 và in mode thực tế 644.

**Đề xuất sửa** Người soạn đặc tả sửa script đo, kiểm lỗi từng bước thiết lập, xác nhận mode đọc lại, lưu rc của `timeout capsh`, in và trả lại đúng rc đó. Nêu rõ rc kỳ vọng cho cả N2 và N4.

Khóa bằng ca `chmod` thất bại, bộ test trả 1 và timeout. Tránh dùng `set -e` đơn thuần làm mất dòng ghi rc khi đột biến đỏ đúng dự kiến.

### D1-F4 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** `ops/specs/wp2028.md:84–85,116–124` và `do_nen.sh:10–14`.

N4 yêu cầu thay đúng một vị trí nhưng script đếm dòng với regex, đồng thời chưa quy định rõ trạng thái đầu vào riêng của hai lượt.

**Bằng chứng tự đo**

| Phản chứng trên bản sao | Kết quả |
|---|---|
| Hai chuỗi neo trên cùng dòng | `grep -c` trả 1, đếm literal trả 2, bước thay vẫn rc 0 |
| Lời gọi thật có khoảng trắng, chuỗi neo chỉ nằm trong comment | Script sửa comment, rc 0 |
| Dùng lại clone đã đột biến ở (a) cho (b) | Không còn neo, `KHONG_DO_DUOC`, rc 3 |

**Đề xuất sửa** Dùng hai clone mới từ cùng H hoặc phục hồi có xác minh giữa hai phép đo. Khớp literal nguyên câu lệnh M1, đếm từng lần xuất hiện và kiểm diff sau đột biến chỉ thay đúng lời gọi trong `Ban.tao_ban`.

Khóa bằng ba phản chứng trên và trường hợp neo vắng. Dòng 896 phải giữ nguyên. Tránh regex mà dấu `.` khớp ký tự bất kỳ.

### D1-F5 — P2 — `bang-chung-ngoai-write-set`

**Vị trí** `ops/specs/wp2028.md:70–77,126–128,138–139,147`.

N4 giao Executor ghi output vào `ops/specs/wp2028/do-nen/` hoặc vào verdict review. Write set chỉ cho phép sửa `.claude/dev/agy_route_test.py`. Verdict thuộc Reviewer độc lập.

**Bằng chứng tự đo**

- `git diff --numstat HEAD^ HEAD` cho 5 tệp hồ sơ, +199 dòng.
- `git cat-file -e 08d1752…:ops/specs/wp2028/do-nen/do_nen.sh` trả 128. Script không tồn tại trong base hiện tại.
- Bản thử M1/M2 chỉ cần một tệp, +20/−3 dòng. Write set mã hiện có đủ để thực hiện phương án.

**Đề xuất sửa** Executor lưu lệnh và output trong scratch/handoff neo exact H. Reviewer tự đo và ghi verdict. Phiên điều phối quản lý hồ sơ, bao gồm bản ghi Q5. Chỉ rõ nguồn OID/blob của script đo khi chạy trên clone mã.

Khóa bằng N5 yêu cầu tập diff mã bằng chính xác một đường dẫn đã khai. Tránh đưa hồ sơ vào commit mã khiến H thay đổi và evidence cũ mất hiệu lực.

### D1-F6 — P2 — `thieu-ket-qua-tung-job`

**Vị trí** `ops/specs/wp2028.md:130,144–145,166`.

N7 chỉ yêu cầu một run `success` đúng head. Điều kiện này thiếu kết quả từng job của đúng run và attempt mà K7 cưỡng chế.

**Bằng chứng tự đo**

Đã chạy phần `k7_run()` nguyên văn từ `packet_loop.py:4027–4045` trên fixture có run đúng head và `success`.

| Trạng thái job thứ hai | K7 |
|---|---|
| `success` | Đạt |
| `skipped` | rc 12 |
| `failure` | rc 12 |

**Đề xuất sửa** N7 đòi readback đủ run và jobs cùng `run_id`, `run_attempt`, đúng H, mọi job `completed/success`, theo M9/M11. Thiếu trang, sai attempt hoặc job skipped phải đỏ.

Không dùng trạng thái tổng của workflow để suy ra việc thực thi từng job.

### D1-F7 — P3 — `duong-di-cua-ca-dich`

**Vị trí** `ops/specs/wp2028.md:58–64`.

Khẳng định mọi ca đích của đột biến đều tự dựng bàn mới qua `tao_ban` là sai. Kết luận giữ nguyên dòng 896 vẫn có cơ sở.

**Bằng chứng tự đo**

- Quét AST đủ 22 ca cho 8 ca không gọi `tao_ban` hoặc `chay_o2`, tương ứng 19 đột biến.
- Theo dõi lời gọi thực tế trên bản thử đủ 95 đột biến cho 27 lượt không qua `tao_ban`.
- Đo lại riêng 32 đột biến liên quan trên mã base chưa sửa xác nhận 27 lượt ấy, 32/32 bị giết đúng ca đích.

Ví dụ `ragy_tep_hong_rc2` gọi `b.chay` trực tiếp. Một số ca khác kết thúc tại chốt sớm trước khi dựng bàn.

**Đề xuất sửa** Bỏ lượng từ “mọi”. Chứng minh dòng 896 ngoài lớp bằng việc bản sao ở đó không bị mở ghi và W2/W3 đi qua dòng 152. Giữ phản chứng chỉ đổi dòng 152 trên nguồn 0444.

Tránh suy diễn rằng mọi helper được chép đều thực sự được nạp.

### D1-F8 — P3 — `dem-lop-ke-thua`

**Vị trí** `ops/specs/wp2028.md:159–162`.

Mục này cần tách số lần ghi nhận finding trong lịch sử với số lần xuất hiện theo ADR-0069 Q4.

**Bằng chứng tự đo**

[Issue #2028](https://github.com/ducthangho/tra-luat/issues/2028) và [comment miễn P3 của #2022](https://github.com/ducthangho/tra-luat/issues/2022#issuecomment-8113240391) đều xác nhận lượt review mã đầu tiên kết luận `approve`, có một P3 `R1-F1`.

Q4 chỉ tính lượt có `ket_luan` khác `approve`. Q3 còn quy định kế thừa có giới hạn đối với lớp đã xuất hiện từ hai lần.

**Đề xuất sửa** Ghi rõ lịch sử có một finding P3, số lần xuất hiện theo Q4 của lượt đó bằng 0, số kế thừa vào wp2028 bằng 0. Giữ slug gốc.

Khóa bằng đối chứng một lượt `approve` có P3 và một lượt `changes_requested` có cùng P3. Tránh diễn giải đổi `packet_id` luôn xóa lịch sử lớp.

## 3. BẢNG LỚP

Nguồn chung là `dac_ta-1`, SHA `1153c6ef7e11c2a8043088ce9961df4f3fef732c`.

| `class_slug` | Finding | Số | Cao nhất | Phạm vi đã quét và phép đóng |
|---|---|---:|---|---|
| `mau-so-dot-bien-theo-nen` | D1-F1 | 1 | P1 | N1–N4, N8, `DB`, `CHI_POSIX`, regex CI. Đóng khi số và ID đúng từng nền |
| `tin-hieu-khong-dung-chot-ca` | D1-F2 | 1 | P2 | M2, N4, `bang`, `chay_ca`, `main`. Đóng khi sai tên, sai chốt và lỗi giàn bị loại |
| `do-nen-khong-truyen-loi` | D1-F3 | 1 | P2 | Toàn script, N2, N4. Đóng khi lỗi thiết lập và rc con truyền đúng |
| `dot-bien-khong-khoa-diem-thay` | D1-F4 | 1 | P2 | M1, hai lượt N4, toàn bộ neo và lệnh thay. Đóng khi chỉ thay đúng một vị trí |
| `bang-chung-ngoai-write-set` | D1-F5 | 1 | P2 | Mục 4–8, N4, N5, Q5. Đóng khi từng vai có nguồn và nơi ghi hợp lệ |
| `thieu-ket-qua-tung-job` | D1-F6 | 1 | P2 | N7, M9/M11, K7. Đóng khi job thiếu, skipped, sai attempt đều bị bác |
| `duong-di-cua-ca-dich` | D1-F7 | 1 | P3 | 22 ca, 95 đột biến, hai điểm `copy2`. Đóng khi mô tả đúng đường đọc/ghi thực tế |
| `dem-lop-ke-thua` | D1-F8 | 1 | P3 | Mục 10, hồ sơ #2022/#2028, Q3–Q4. Đóng khi tách đúng hai cách đếm |

Tổng cộng **8 lớp, 8 findings**, tất cả đang mở. Tỷ lệ hội tụ chưa áp dụng ở lượt đầu.

## 4. Bằng chứng đo độc lập

### Mã nền và đăng ký CI

`wc -l .claude/dev/agy_route_test.py` cho **913 dòng**. `Ban.tao_ban` ở 142–153, ca cũ ở 667, `main()` bắt đầu tại **870**. Vòng đột biến ở 883–903.

Hai câu lệnh đo được nguyên văn:

```python
# 152
shutil.copy2(GOC.parents[1] / "ops" / "cloud_agent_creds.py", goc / "ops" / "cloud_agent_creds.py")

# 896
shutil.copy2(GOC.parents[1] / "ops" / "cloud_agent_creds.py", d / "ops" / "cloud_agent_creds.py")
```

Không có `copytree`, `copymode`, `copystat` trong tệp. Có 22 tên ca riêng biệt, 95 tên đột biến riêng biệt, 95 neo xuất hiện đúng một lần.

Regex đăng ký tại `ci_dang_ky_test.py:59`:

```regex
^agy_route tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$
```

Đã gọi `bang_chung_xanh` trực tiếp. Regex chấp nhận cả `1/1 · 1/1`, `22/22 · 95/95` và `23/23 · 93/93`. Vì vậy N1 cần giữ kiểm số lượng tuyệt đối riêng theo từng nền.

### Kết quả chạy Linux

Các bản thử đều nằm ngoài checkout review, dưới `/tmp/wp2028-d1-7D36mci7/`.

| Phép đo | Ca qua | Đột biến giết | rc bộ test | Đánh giá |
|---|---:|---:|---:|---|
| Base 0444, đúng `do_nen.sh`, `capsh` | 21/22 | 93/95 | 1 | Tái hiện đúng lỗi |
| Base 0644, không có capability ghi đè | 22/22 | 95/95 | 0 | passed |
| Chỉ đổi dòng 152 sang `copyfile`, 0444 | 22/22 | 95/95 | 0 | passed |
| Bản thử M1/M2, 0444 | 23/23 | 95/95 | 0 | passed |
| Bản thử đổi lại `copy2`, 0644 | 22/23 | 95/95 | 1 | Đỏ đúng N4(a) |
| Bản thử đổi lại `copy2`, 0444 | 21/23 | 93/95 | 1 | Đỏ đúng N4(b) |

Các lượt đối chứng và bản thử dùng `python3 .claude/dev/agy_route_test.py` hoặc gọi `main()` có theo dõi lời gọi trong sandbox với `CapEff=0`. N4(b) được đo trực tiếp dưới điều kiện này. Lượt nền 0444 chạy lại bằng đúng script với `capsh` ngoài sandbox sau khi sandbox từ chối `CAP_SETPCAP`.

Đo riêng dưới root có quyền ghi đè DAC:

| Phép chép | Mode đích | `S_IWUSR` | Mở append |
|---|---|---|---|
| `copy2` | 0444 | Tắt | Thành công |
| `copyfile` | 0644 | Bật | Thành công |

Phép kiểm bit của M2 có răng dưới root. Bản thử M1/M2 chỉ thay một tệp, +20/−3 dòng.

### Trạng thái các kiểm tra

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | `git diff --check HEAD^ HEAD`, rc 0. Ruff pin/probe `loi_ruff_ci()`, rc 0, `RUFF_CONTRACT 3 []` |
| `failed` | `python3 -B -m ruff check --no-cache --select F .claude/dev/agy_route_test.py`, rc 1, một F541 dòng 535 trên cả base và HEAD. Bản thử giữ một F541 ở dòng 538, delta 0 theo N6 |
| `skipped` | Không có ca Linux bị bỏ qua trong các lượt đầy đủ |
| `not_run` | CI PR, `full_mutant_audit`, selftest toàn kho và Windows native, ngoài phạm vi chạy của lượt review đặc tả này |
| `KHÔNG ĐO ĐƯỢC` | Hành vi thực tế của thuộc tính chỉ đọc trên Windows. Phép mô phỏng nhánh Windows chỉ xác minh cách tính mẫu số |

Bản ghi `verdict_lop.v1` tạm tại `/tmp/wp2028-d1-7D36mci7/ops/specs/wp2028/review/verdict_lop/dac_ta-1.json` đã qua `packet_loop.py kiem-verdict`, rc 0, `ket_luan=changes_requested`.

Snapshot đầu và cuối giữ nguyên HEAD, tree, băm đặc tả và bốn hiện vật đo nền. Diff working tree và index đều rỗng, không có untracked mới, thư mục ignored `.codex/` rỗng vẫn như ban đầu. Hai snapshot chỉ chứng minh không có delta quan sát được tại hai mốc.

**Chưa đủ điều kiện đóng băng đặc tả.** Cần xử lý các lớp P1/P2 và đối chiếu từng finding ở lượt tiếp theo.

KET_LUAN: request_changes
