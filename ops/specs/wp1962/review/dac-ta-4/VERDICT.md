verdict: changes_requested
reviewed_sha: a89975777896380102e7030f8228d9d03a3d2566
spec_sha256: d44ff5ceaa11c43876205b68fda640de0391ff2f59acc266cf7db9d29fd850e3

Review đặc tả wp1962 lượt 4. HEAD và SHA-256 đặc tả trùng hai giá trị yêu cầu.

## Kết luận tạm trước bộ đầy đủ

`changes_requested` (tạm). A1 đã cho đúng ba kết quả trên cây đúng, T sai nội dung và T sai mode. Bộ đo tay đạt 13/13, đột biến theo đích `m1*`/`k03` đạt 39/39 và `ci1` không cần Git trả 0 với PATH rỗng. F01 cần thêm phản chứng về phạm vi sổ tiến trình của `x20`: bộ lọc hiện chỉ lấy `subprocess.Popen`, `os.exec`, `os.posix_spawn` và sự kiện thiếu bản giả. Tôi cũng chưa thấy OID commit ứng viên trong nhật ký Windows đính kèm. Đây là kết luận tại thời điểm trước khi chạy bốn mảnh đầy đủ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 3: `wp1962/review/dac-ta-3/VERDICT.md`, commit `fd898480263cb29ec7af0fe4264583fe39485eee`, đặc tả `a13eedac9407c8e5b7717f99ab9b004eedab7a62610215f065f758e1f9d5b75f`.

| Finding | class_slug | Nhãn | Bằng chứng tự đo ở r4 |
|---|---|---|---|
| F01 | `phan-giai-lenh-gia` | **VÁ HỜ** | `do-tay.py` bắt `Popen` gọi thêm bản giả sau dấu thiếu, x20 rc 3. Với một đột biến gọi lệnh vô hại qua `os.system` ngay sau cùng dấu, `probe.py x20` đo tám lần thực thi và x20 vẫn rc 0. `probe.py paths` thấy 3.399 lời gọi Git ghim và 0 lời gọi Git trần trong cha của `z01`. A3 đã bổ sung phép kiểm cách ly và log có mã thoát dự kiến. Phân giải CreateProcess thật **KHÔNG ĐO ĐƯỢC** tại Linux. |
| F09 | `mo-ta-do-tay-a2` | **ĐÃ VÁ THẬT** | Script đúng băm chạy 13/13. Sáu sửa bộ kiểm, sáu lỗi `rmtree`, một lần dừng trước biên nhận. A2 r4 chép đúng ba nhóm. |
| F10 | `khoi-dong-khi-thieu-git` | **ĐÃ VÁ THẬT** | Với `PATH` trỏ thư mục trống, Python tuyệt đối chạy `ci1_mau_dang_ky_duong_va_am` trả 0. `GIT_THAT` có thể là `None` khi nạp mô-đun và ca tĩnh chạy qua đường CLI. |

Đóng 2/3 lớp mở từ lượt 3. Các lớp từng đóng về nhận dạng `m14` và mode A1 được đo lại. Kết quả của chúng nằm ở BẢNG SĂN.

## BẢNG LỚP

| class_slug | Finding | Trạng thái và mức | Nguồn | Cách vá chung và phép xác nhận |
|---|---|---|---|---|
| `phan-giai-lenh-gia` | F01 | mở, P2 | lượt 1–4, r4 `a8997577` | Giới hạn đường tạo tiến trình và quan sát lệnh qua cả API lẫn canary. Buộc cả hai phép gọi sau dấu thiếu (`Popen`, shell) làm `x20` đỏ. |
| `mo-ta-do-tay-a2` | F09 ở lượt 3 | đóng | lượt 3 `fd898480` | Mô tả ba nhóm đúng script. `DO TAY: 13/13`. |
| `khoi-dong-khi-thieu-git` | F10 ở lượt 3 | đóng | lượt 3 `fd898480` | Cho phép thiếu Git khi nạp mô-đun. Xác nhận `ci1` qua CLI với PATH trống. |
| `neo-so-xet-lai-cach-lam` | F11 | mở, P2 | lượt 4 `a8997577` | Kiểm mọi mục `phep_do`, băm, thời điểm và metadata comment theo Q6. |
| `phu-thuoc-co-chi-ca` | F12 | mở, P3 | lượt 4 `a8997577` | Đồng bộ tiêu chí đề xuất của #2039 với cờ thực sự có. |

Có 3 biểu hiện được ghi thành finding ở 3 lớp còn mở (2 P2 và 1 P3). `changes_requested` theo ADR-0060 M1.

## FINDING

### F01 · P2 · `phan-giai-lenh-gia`

G3 nói `x20` ghi mọi tiến trình và chốt rằng không lệnh nào chạy sau khi phát hiện thiếu bản giả. `SO_PHONG` ở `ops/don_rac_test.py:1640` chọn ba sự kiện phóng, gồm `subprocess.Popen`, `os.exec` và `os.posix_spawn`. Trình gọi qua `os.system` nằm ngoài sổ. Sự kiện `os.spawn` cũng nằm ngoài tập lọc, còn tên lệnh được suy từ phần đầu chuỗi dòng lệnh trên Windows. Ca chỉ so số biên nhận và sổ đó sau lỗi. Do vậy một lệnh đi qua shell có thể chạy sau chốt mà `x20` vẫn báo đạt. Đây là lỗ hổng của ca canh an toàn cho công cụ có lệnh xoá nhánh, đóng PR và gỡ thư mục.

**Tái hiện.** Nạp bản sửa thử trong sandbox bằng `python3 -B tmp/review/probe.py x20`. Ngay sau `sys.audit("don_rac_test.thieu_gia", ...)`, bản sửa thử chạy `os.system` gọi `gh` làm canary vô hại của chính `x20` và ghi stdout vào tệp theo dõi. T gốc cho `rc=0, canary=0`. Bản thử cho `rc=0, canary=8`, mọi dòng là `la`. Phản chứng giữ mã dừng và không thêm biên nhận. `do-tay.py` vẫn bắt được biến thể `Popen` vì API đó có trong sổ.

**Quét cùng lớp.** Các đường `don_rac.py` dùng thật trong `Kho.chay`, cả `runpy` lẫn `chen`, đều cài chốt trước khi nạp mã. Stub Git gọi Git thật đã ghim để thao tác trên kho mẫu. `z01` là ca chạy `main` ngay tại cha, thay `m.gh` và cài `PopenGhim` cho các lời gọi Git của cả mô-đun nạp sau. `d58e` chỉ gọi hàm thuần. `l02` dùng Python giả và `l03` chỉ thử chế độ in nếu có PowerShell. `x20` gọi tên trần với canary có chủ đích trong bước tự kiểm. Tuyến `c22` được ghi riêng ở BẢNG ĐO vì thuộc nền B. A3 r4 đòi phép kiểm tên trần và cách ly trước lượt B. Nhật ký có `gh rc=0`, `git rc=128` và `transport 'https' not allowed`. T gốc dừng khi xoá từng stub trong tiến trình được thử và không tạo biên nhận. Không quan sát lệnh `gh` ngoài fixture trong phép chạy Linux nguyên gốc. Hành vi tìm executable trước PATH trên Windows và tiến trình con nằm ngoài audit Python **KHÔNG ĐO ĐƯỢC** ở đây.

**Vá theo lớp.** Dùng một biên gọi tiến trình đã xác định cho launcher và phép đo. Chặn các API phóng gián tiếp ngoài biên hoặc đưa chúng vào sổ, rồi kiểm cả tác dụng phụ độc lập của canary. Thêm đối chứng sau dấu thiếu qua shell cùng đối chứng `Popen` đang có. Nếu G3 giữ lời hứa về mọi tiến trình, cần phép đo hậu duệ bên dưới Python hoặc giới hạn launcher và kiểm giới hạn ấy. Một bước sửa nhỏ cho bộ lọc audit:

```python
if ten in {"os.system", "os.spawn"}:
    ghi_dong(ten, os.fsdecode(a[0] if ten == "os.system" else a[1]))
```

Ca đóng lớp cần báo đỏ cả với đột biến trên, trong khi T nguyên gốc vẫn cho dấu thiếu đúng một lần và không có tác dụng phụ sau dấu.

### F11 · P2 · `neo-so-xet-lai-cach-lam`

Hồ sơ cục bộ được dẫn làm mục `xet_lai_cach_lam` của lần xuất hiện thứ ba, `so-xet-lai-3.yaml`, sai điều kiện ADR-0069 Q6(3). Dòng thứ hai của `phep_do` ghi hướng sửa nhưng thiếu `lop=phan-giai-lenh-gia loai=dac_ta luot=3`. Q6(3) yêu cầu mỗi mục `phep_do` mang neo cùng lượt. `python3 -B tmp/review/probe.py claims` đọc YAML và in `[True, False]` cho hai phép. Dùng nguyên bản soạn này làm comment sẽ không tạo được mục sổ hợp lệ để chứng minh đã xét lại lớp ở lượt 3. Metadata và trạng thái comment trên Issue **KHÔNG ĐO ĐƯỢC** từ bản YAML.

**Vá theo lớp.** Giữ nguyên mô tả quyết định và thêm đúng neo vào `ket_qua` của từng phép, thí dụ `lop=phan-giai-lenh-gia loai=dac_ta luot=3 — quyết định: …`. Đối chiếu từng mục, SHA và băm với verdict, rồi kiểm thời điểm `created_at`, `updated_at` và trạng thái bác của comment theo Q6. Một mục neo lượt 3 không dùng cho lượt 4.

### F12 · P3 · `phu-thuoc-co-chi-ca`

Mô tả thu hẹp nói không packet nào đang cần `--chi-ca`, trong khi tiêu chí đề xuất của #2039 ghi chạy chính cờ đó trên ASUS. `probe.py claims` thấy cờ vắng ở T, có trong `ISSUE-2039.md`. CLI T trả 2 và in cách dùng khi gọi cờ. A3 của wp1962 dùng `--mot-ca` và vẫn có thể thực hiện. Sửa câu phạm vi để nêu đúng phụ thuộc đề xuất của #2039, rồi khi đóng băng #2039 dùng tiêu chí từng ca hoặc khai phụ thuộc vào packet bổ sung cờ.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox sau `source tmp/review/env.sh`, trừ chỗ ghi rõ khác. Bản sao `tmp/review/cay-T` là detached checkout đúng OID được cấp. Output đầy đủ ở `tmp/review/logs/`.

| Hướng độc lập | Lệnh | Output tự đo |
|---|---|---|
| A1, dựng cây và phân biệt nội dung với mode | `python3 -B tmp/review/a1.py` | Cây thật `A1 DAT 0361fc5f5a3abfc99236aa1109e1d6c8767e9294` rc 0. T thay blob bằng blob B và T mode `100755` đều `A1 DO` rc 0 theo hợp đồng đọc dòng. B sai mode hoặc blob dừng rc 1, không dòng A1. |
| G1, đặt giờ trên symlink ở hai chế độ | `python3 -B tmp/review/probe.py environment` | Nhánh native `file=11001 symlink=11002`. Nhánh giả lập thiếu `follow_symlinks` nhận `RuntimeError` và giữ đích `11003`, symlink `11002`. |
| G2, biên trực tiếp so với tiến trình cổng D5 | `python3 -B tmp/review/probe.py paths` | `z01` rc 0, audit `git ghim: 3399`, không mục Git trần. `c22` rc 0, shim quan sát `rev-parse`, `log`, `merge-base` trần từ `packet_loop.py`. |
| G2/G3, mất từng stub trong thời gian chạy | `python3 -B tmp/review/extra.py` | Xoá `gh` hoặc `git` trước lần gọi thứ hai trong cùng tiến trình T: có một lượt trước đó, ném `thieu lenh gia gh` hoặc `thieu lenh gia git`, `bn=0`. B với stub `gh` mất bit thực thi gọi canary `api -X GET repos/o/r`, tool rc 3, không biên nhận. |
| G3, lệnh sau dấu thiếu thoát sổ | `python3 -B tmp/review/probe.py x20` | T rc 0, `canary=0`. Biến thể shell sau dấu thiếu cũng rc 0, `canary=8`, `dau={'la'}`. |
| G4/G5, UTF-8 và mẫu số | `python3 -B tmp/review/probe.py environment` | Mô phỏng gọi lại Windows `PYTHONUTF8=1`, chuyển nguyên rc giả 23. `Kho.chay` bỏ biến ở nhánh Windows, tool rc 0 có biên nhận. `x21` rc 0 qua cả hai chế độ và hai mã WinError. |
| G7, khôi phục và xuống dòng | `python3 -B tmp/review/extra.py` và `python3 -B cay-kho/ops/specs/wp1962/do-tay.py tmp/review/cay-T` | `m16` B/T native rc 0. Ép CRLF ở đường `write_text`: B rc 3 `gói thiếu dữ liệu`, T rc 0. Đo tay `DO TAY: 13/13`; sáu lỗi gỡ và một lần dừng trước biên nhận đều cho `m14` rc 3. |
| A3, dấu lỗi đúng và dữ liệu thiếu | `python3 -B tmp/review/a3.py` | Log T cho 96 rc 0, 1 rc 3. Chuỗi của WinError 5 ở tệp chỉ đọc khớp. WinError 32, đối tượng ghi được, tệp ngoài `.git`, 97/97, ca mã 5 và thiếu ID đều bị loại. |
| Phạm vi và chốt sổ | `python3 -B tmp/review/probe.py claims` | `G1,G2,G3,G4,G5,G7`, không G6. B/T có `95/97` ID, thêm `x20`,`x21`, không mất ID. Q6(3) cho `[True, False]`, classifier Windows `required`. |
| A2, đột biến theo đích, không chọn theo tên đích nhầm với tên đột biến | `python3 -B manh.py tmp/review/cay-T <i> 4 "$(cut -f1 tmp/review/logs/targets.tsv \| paste -sd,)"`, `i=0..3` | `XONG` bốn mảnh cho 10/10, 10/10, 10/10, 9/9. Tập 39 tên được lấy theo trường đích của tuple, bắt đầu bằng `m1` hoặc `k03`. |

## BẢNG ĐO

| Mục | Kết quả và giới hạn |
|---|---|
| Định danh | Hai giá trị ở đầu verdict khớp. Tree của commit đặc tả `6f41e615ebe56dca9b3efdefdc50b68dbccc2754`. SHA-256 của blob đặc tả và của tệp trên đĩa trùng nhau. B thực nghiệm `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`. T thử `0d8cf8030233416ffd5eb8d4a0a75ca09b6df9fd`, tree `0361fc5f5a3abfc99236aa1109e1d6c8767e9294`. |
| A1, bản vá và mode | B `100644 f41f2553f40b409da08eef2f4dd59badcdda636e`, T `100644 0c54ba455ce3fb28e38fe1829cb05e1866a13caf`. Băm patch `fdd1b382ebc9c1495b94f4029ce20c0864573ad79517b52c52f92770818fd9e7`. Chạy khối Bash nguyên văn, dùng shim `mktemp` qua PATH do `env -i` bỏ TMPDIR, giữ mọi bản sao trong sandbox. Kết quả dương và âm ở trên. |
| G1 | Cùng lời gọi không theo symlink khi có năng lực. Nhánh không hỗ trợ đặt giờ tệp thường và bác symlink nhận ra được. Cuộc đua thay hết thành phần đường dẫn giữa bước nhận diện và `utime`, cũng như junction Windows thật **KHÔNG ĐO ĐƯỢC**. |
| G2/G3 | Cửa gọi của mã `don_rac.py` nguyên gốc an toàn trong các đối chứng Linux, gồm rơi stub từng tên trước lần đầu và lần thứ hai. `x20` có điểm mù được tái hiện ở F01. Tuyến bắc cầu `c22` là nợ nền trình bày bên dưới. |
| G4 | Tự chạy lại bằng `PYTHONUTF8=1` khi Windows chưa bật UTF-8. `Kho.chay` bỏ biến đó khỏi tiến trình `don_rac.py`. Đường `z01` và mã nạp trực tiếp dùng bảng mã tiến trình bộ kiểm. Các nhánh env được mô phỏng, bảng mã Windows bản địa lấy từ log ASUS. |
| G5 | `m12b` chỉ đổi lỗi symlink 1314 thành `KhongDoDuoc`. `x21` yêu cầu từng ca 1314 trả 5 với `KHONG DO DUOC`, WinError 5 trả 4 với `HONG`, và cả hai lượt mô phỏng đầy đủ giữ `CA: 1/2 dat`, rc 1 và `TONG: DO`. Windows thật thiếu quyền symlink **KHÔNG ĐO ĐƯỢC**. |
| G7 | `m14` vẫn đòi rc 0, mục thư mục `da_lam`, đường sao lưu, clone đã biến mất, byte khôi phục bằng ảnh và đủ bốn mục manifest; nay chốt thiếu biên nhận/mục trước bước phục hồi, và dời chốt gỡ xuống sau bước đó. `m16` giữ chốt biên nhận, xoá và kiểm nội dung tar theo byte, giữ tệp đánh dấu sai kiểu. Các đột biến `diff_loc_xoa`, `goi_bo_ignored` và `thuong_khong_goi` đều bị giết đúng lý do. |
| A2, đo tay và thiếu Git | Băm script `e2df39c191d10d176bcc7ca5e7e2f8851ab5274ff19d4f706ceb4e544ca47f1f`, rc 0, 13/13. `/usr/local/bin/python3 -B ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am` với `PATH` trống trả 0. |
| A2, Ruff và diff | `python3 -m ruff --version` in `ruff 0.17.8`, trùng pin workflow. `python3 -m ruff check --no-cache --select F ops/don_rac_test.py` in `All checks passed!` rc 0. `git diff --check 34c83847 HEAD` rc 0. Numstat `174 16 ops/don_rac_test.py`, 1 tệp, dưới trần `sensitive` 6 tệp/450 dòng thêm của ADR-0053. |
| A2, đủ bốn mảnh | Mảnh 0–3 cùng rc 0. TONG: DAT theo tổng của manh.py: 97/97 ca, 246/246 đột biến chính giết đúng lý do, 7/7 tự kiểm đúng hạng. |
| A2, cổng ngoài máy | `scripts/tl.py --selftest` ngoài phép đo của lượt này theo chỉ thị. CI PR, `full_mutant_audit` chính thức trên H và connector **KHÔNG ĐO ĐƯỢC** ngoại tuyến. |

**Hành vi đã có ở B.** `c22` gọi `packet_loop.py kiem-dong-wp` ở tiến trình riêng. Cổng D5 tìm Git trần, ba lệnh đọc đều trên kho mẫu. Ca, cổng và đường gọi này không đổi trong diff. Đây không phải tuyến chạy `don_rac.py`. B cũng có thể rơi sang `gh` ngoài fixture nếu stub của B không chạy được. Đối chứng đã dùng lệnh giả vô hại thay cho CLI thật. Điều kiện cách ly A3 bảo vệ lượt B.


### A2 · Kết quả bốn mảnh đầy đủ trên Linux

Chạy song song `python3 -B manh.py tmp/review/cay-T <i> 4` với `i=0..3`, sau khi ghi kết luận tạm. Đọc mọi dòng `XONG` và kiểm không có dòng `HONG` ngoài số rc của lệnh.

| Mảnh | Ca | Đột biến chính | Tự kiểm phân hạng | rc |
|---|---|---|---|---|
| 0 | 25/25 | 61/61 | 2/2 | 0 |
| 1 | 24/24 | 62/62 | 2/2 | 0 |
| 2 | 24/24 | 62/62 | 1/1 | 0 |
| 3 | 24/24 | 61/61 | 2/2 | 0 |
| Tổng | 97/97 | 246/246 | 7/7 | |

## CHỐT WINDOWS

**ADR-0060 M3, phân loại theo thứ tự.** Bản vá có mã công cụ kiểm thử nên bước 1 (làn lưu trữ) không khớp. Bước 2 khớp vì có `windows: required` và thêm các dòng mã chứa `os.name`, `subprocess`, `encoding=`. Classifier trên B..T cũng trả `required`. Dừng phân loại ở bước 2.

**Phán quyết cổng.** **Chưa xanh ở M3(a)**. Log có một cặp trên ASUS trong cùng lệnh theo lời khai nhật ký, đủ ID của hai cây, nhưng B hỏng setup ở 90/95 ca do `UnicodeEncodeError` với cp1258. B ghi 5/95, T ghi 96/97. Nhật ký có OID B, hai tree và bốn blob, thiếu OID commit T. Tree T trong log trùng tree ứng viên thử, đủ để đối chiếu nội dung. Dừng đánh giá cổng tại (a). Nếu có lượt đủ điều kiện đến (c) mà `m14` vẫn đỏ, ca thuộc `ops/don_rac_test.py` trong write set nên chủ kho có thẩm quyền xử lý. Khi cần miễn cổng hiện tại, hồ sơ mang số đo và neo H theo E2/K6. A3 và miễn M3 có hai bằng chứng riêng.

**A3 trên nội dung đã ghi.** Log ghi Windows `10.0.26300.0`, Python `3.13.1`, Git `2.55.0.windows.5`, locale `cp1258`, blob `don_rac.py` `d1afb9df86cf933cf8b1c5ce617ee1744857fa1a` ở cả hai lượt. Có `cach_ly DAT gh rc=0 git rc=128 fatal: transport 'https' not allowed`. T đủ 97 ID riêng, 96 mã 0, một mã 3, không mã 5. Ca mã 3 là `m14`, khớp toàn bộ tiền tố lỗi yêu cầu, mục ghi `loi`. Số và dấu hiệu của A3 khớp. Chạy Windows lần nữa, xác minh phân giải executable và cách ly bản địa, xác nhận OID T trong log và chứng thực cổng trên H **KHÔNG ĐO ĐƯỢC** ở Linux. Dòng cách ly là bằng chứng nhật ký về rc, còn stdout gốc của `hostname` không có trong log.

| 14 ca của #1962 | Kết quả B và T từ log | Phân loại kiểm được |
|---|---|---|
| `m12`, `m12b`, `m13`, `m13b`–`m13f`, `m14b`, `m14c`, `m16b`, `k03` (12) | B cả 12 mã 4, T cả 12 mã 0 | Đạt trên nội dung r4. Nhật ký r1 ghi lượt trung gian chỉ còn `m14` và `m16` đỏ. |
| `m16` (1) | B mã 4, T mã 0 | Lỗi bộ kiểm. Nhật ký r1 ghi `gói thiếu dữ liệu`. Ép CRLF trên Linux tái hiện rc 3 ở B, T vẫn 0. |
| `m14` (1) | B mã 4, T mã 3 | Lỗi thực của công cụ với phép thử Windows. Sao lưu đủ, gỡ vướng đối tượng chỉ đọc, `winerror=5`, tool rc 4, mục `loi`. Đỏ có chủ đích để #2039 xử lý. |

Bảng 14 ca đúng tập Issue gốc. Phần từ `m12c` đến `m12l` nằm ngoài 14 ca ban đầu và có mặt trong các ID đã đọc. Nhật ký r4 đo nền ở cp1258 nên lỗi setup đã chặn trước chỗ `utime` được nêu trong #1962. Chỉ thị quick fix và ngoại lệ vận hành của hai máy qua bộ bọc có trong #1997 và #2039. Hành vi bộ bọc đang chạy thật **KHÔNG ĐO ĐƯỢC**. Đặc tả nói rõ ý nghĩa mã 3 của `m14` trong A3 và yêu cầu tìm hiểu nếu 97/97 trên blob cũ. Đối chứng sai WinError, sai vị trí, sai quyền tệp, sai mã và thiếu ID bị loại. Điều này giữ `m14` là ca đỏ trong phép chạy, đồng thời xác nhận đúng hiện tượng được bàn giao cho #2039.

## GHI NHẬN

- Write set thực tế đúng một tệp. `ops/don_rac.py` và lịch vận hành theo ADR-0070 nằm ngoài bản vá. Nguồn việc #1962, phần việc Windows #1997 và quick fix #2039 là dữ liệu được cấp. Không có bằng chứng ngoại tuyến về plan Mission #1506, quyền duyệt băm, lease từ chủ kho hoặc quyết định trên H. Theo ADR-0067 QĐ2, hồ sơ đã chọn đường chủ kho duyệt băm vì chưa có packet trong plan đã duyệt theo lời khai. `lease_publish.py` chỉ chấp nhận `granted_by` là `ducthangho`. M7 xét duyệt hoặc cơ chế `tu_merge` nếu đã đủ hiệu lực và đủ bằng chứng ủy quyền. E4/E5 không phát sinh từ diff, và lỗi cách ly như F01 phải xét theo tác dụng thật khi chạy.
- So danh sách mục tiêu r3 và r4 xác nhận bỏ G6, giữ G1–G5 và G7, không thêm mục tiêu. CLI r4 bác `--chi-ca`, nên đủ điều kiện thu hẹp về nội dung theo Q3(1), với ghi chú #2039 ở F12. Theo Q2/Q3, r4 có tối đa hai lời gọi review đặc tả trên revision này và không có revision thứ năm. Kết quả yêu cầu vá thêm nội dung đã đóng băng, nên lối làm tiếp là tách packet theo Q3(2). Luật dừng của state nếu chạm trước vẫn áp. Mục sổ quyết định `khac` của Q3 và số lời gọi chính thức ngoài snapshot **KHÔNG ĐO ĐƯỢC**.
- `phan-giai-lenh-gia` xuất hiện lượt thứ tư. Cần mục `xet_lai_cach_lam` mới neo lượt 4 theo Q4/Q6. Mục soạn lượt 3 có vấn đề F11. Q4 dừng cứng ở lần thứ năm, lớp kế thừa giữ lịch sử theo Q3. Tỷ lệ đóng 2/3 ở chuyển tiếp 3→4 không tạo chuỗi hai chuyển tiếp dưới 50%.
- Phiên review độc lập `openai_codex / gpt / codex_cli / machine`, Linux ngoại tuyến. Executor khai Antigravity cho r4 và mã có nguồn từ Claude trước handoff. Verdict này chỉ neo đặc tả và nội dung được cấp. Hai cây gốc được đối xử chỉ đọc. Git thật chỉ thao tác cục bộ, các phép thử ghi vào bản sao và thư mục tạm trong sandbox. Không gọi GitHub. Git status đầu và cuối không có delta tracked/untracked, cuối lượt kiểm thêm ignored. Phép kiểm đầu/cuối không chứng minh lịch sử từng thao tác ghi rồi hoàn nguyên.

- Bản ghi `dac_ta-4.json` lúc `2026-12-27T14:01:41Z` đã qua lệnh `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-4.json --truoc cay-kho/ops/specs/wp1962/review/verdict_lop/dac_ta-3.json`. Output `kiem-verdict HỢP LỆ: wp1962 dac_ta-4 ket_luan=changes_requested`, rc 0.
