# REVIEW ĐẶC TẢ — wp2028 r3, lượt 3

**Chưa đủ điều kiện đóng băng đặc tả.** Còn 7 finding mở, gồm 0 P0, 0 P1, 6 P2 và 1 P3. Bản thử M1/M2 khắc phục được lỗi gốc trên Linux. Công cụ đo vẫn có những trường hợp báo đạt khi bằng chứng thiếu hoặc mâu thuẫn.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `639e54a819b0cc772f748646ca0bdd274a0876f0` |
| Tree | `31115ea2ab99d63ed2914ddd670667d234d696d8` |
| Base được giao | `08d1752de73dc5a79dec79973301fcf99d40b936` |
| Đặc tả | `ops/specs/wp2028.md`, revision 3, `proposed` |
| Blob | `3ecbe24a0b420bfb641ef055d62750bb888a7162` |
| SHA-256 | `1356f9d66c40298f35189ddfaf881a7846f19b5ea78b2cdbc240229f7a324f7e` |
| Review Class | `sensitive`, classifier `_tinh_lop_tu_write_set` rc 0 |
| Write set mã dự kiến | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `be113690f8ce423fa59f8609508cbc3a` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, checkout review được giữ chỉ đọc |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |

HEAD detached trùng OID nhánh `ops/wp2028-spec-r1`. Băm blob Git và bản local khớp trước khi đọc. Chưa có lease hoặc generation vì đây là review đặc tả đề xuất.

**Master đã dịch chuyển.** [GitHub master](https://github.com/ducthangho/tra-luat/commit/34c83847f1674000c1f44230870a23ccc4b1e6cf) trả `34c83847f1674000c1f44230870a23ccc4b1e6cf`, thời điểm commit 08:25:23Z. Tôi giữ nguyên base được giao cho lượt review này. Theo §7, phải đo lại trên base thực tế trước khi thi công.

### Kiểm lịch sử và dòng khai

| Phép kiểm | Kết quả |
|---|---|
| Tree `1153c6e` và `c858ece` | Cùng `aab71ce8a3237e07f47641e55f7415511ed4a874` |
| Tree `cb97701` và `3918c26` | Cùng `b1f0a123f94cb3646985bcbf1d77784f645add92` |
| Blob và SHA-256 r1, r2 | Khớp §0 ở cả hai phía |
| ADR-0055 dòng 4 | Đúng một dòng, không có ADR-0052, ba phép kiểm OID trả `0/128/0` |
| ADR-0053 dòng 5 | Đúng một dòng, ba phép kiểm OID trả `0/128/0` |
| ADR-0069 dòng 6 | Đúng một dòng nguyên văn |
| ADR-0060 | Áp mặc định theo ADR-0062 N1 |
| `kiem-verdict` lượt 1 và 2 | Đều rc 0 |

Các phép kiểm OID dùng `git cat-file -e` tại L và L^1, cùng `git rev-list --first-parent origin/master` trên clone không shallow được giao. Ref này đã cũ so với GitHub. Chưa xác minh được toàn bộ bộ đếm lời gọi Codex từ receipt.

### Phân loại Windows theo M3

**`required`, dừng tại bước 2.**

1. Bước 1 không khớp. Hồ sơ `ops/specs/**` nằm ngoài làn lưu trữ M8.
2. Bước 2 khớp. Diff hồ sơ có `do_nen-r1r2.sh` và `do_nen.py` chứa các từ khoá phụ thuộc nền. Diff mã thử chạm `.claude/dev/**`.

Tự gọi `_phan_loai_windows` cho hai diff đều trả `required`. `_cham_m9` đều trả `True`, rc 0.

Đã xác nhận [PR #2023](https://github.com/ducthangho/tra-luat/pull/2023) có `state=closed`, `merged=false`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `cb9770108e4c63967da7694466956118cda8afc0`, bản ghi `dac_ta-2.json` và stdout tương ứng.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F1 | **VÁ HỜ** | Mẫu số 95/93 và kết quả từng ID đã có. Bỏ W3 ở cả hai báo cáo Windows mô phỏng vẫn cho `so-sanh` rc 0, K6 rc 0 với 115 ID. Chỉ giữ hai ID POSIX và thêm M2 vào H cũng qua với K6 một ID. |
| D1-F2 | **ĐÃ VÁ THẬT** | Theo dõi M2 ghi nhận hai lời gọi `bang`. N4(a), N4(b) đều có đúng một `DONG_CHOT`. Ba phản chứng bỏ bit, đổi tên, mất neo đều bị bác đúng. |
| D1-F3 | **VÁ SINH LỖI MỚI** | Năm lệnh Git bị ép lỗi riêng đều trả 3. `capsh` bị từ chối trả 3. Timeout rút ngắn trả 124. Tuy nhiên lỗi cú pháp AST, lỗi đọc UTF-8 và lỗi ghi JSON/K6 thoát 1 bằng traceback. |
| D1-F4 | **VÁ HỜ** | Bốn phản chứng N4 cũ đều trả 3. Trên bản thử biến thể, AST vẫn chọn dòng 157 trong phương thức của lớp lồng, bỏ nguyên lời gọi thực sự chạy. Bộ test trả 0. |
| D2-F5 | **ĐÃ VÁ THẬT** | Trích blob Python ra scratch được mode `0644`, băm khớp. Gọi qua `python3` bằng đường dẫn tuyệt đối chạy được các nhánh rc 0, 1, 3. |
| D1-F6 | **ĐÃ VÁ THẬT** | Thực thi `k7_run` nguyên văn trên fixture. Run và jobs xanh trả 0. Cả 15 biến thể sai trả 12, gồm run đỏ/jobs xanh, job đỏ/run xanh, thiếu trang và sai attempt. |
| D2-F7 | **ĐÃ VÁ THẬT** | `git diff --check` r2→r3, base→r3 và base→bản thử đều rc 0. Áp diff, kiểm áp ngược và tái sinh diff đều thành công, khớp từng byte. |
| D2-F8 | **ĐÃ VÁ THẬT** | UID 0, `CapEff=0`, `CapBnd=0`, công cụ đo `vuot_dac=khong`. Bỏ chốt bit cho `PermissionError`, rc 1, 22/23 và 95/95 đúng nhánh đã mô tả. Nhánh `co` chỉ đối chiếu được qua hiện vật tác giả. |

**Tổng hợp** — 5 ĐÃ VÁ THẬT, 2 VÁ HỜ, 1 VÁ SINH LỖI MỚI, 0 CHƯA VÁ.

## 3. FINDINGS

### D1-F1 — P2 — `mau-so-dot-bien-theo-nen`

**Vị trí** `wp2028.md:268–278,398`, `do_nen.py:273–310`.

`so-sanh` chỉ kiểm quan hệ giữa hai tập ID được cung cấp. Hai tập cùng mất hoặc cùng đổi tên một ID bắt buộc vẫn có thể đạt M3(a).

Tôi dựng dữ liệu Windows mô phỏng từ chính cặp JSON Linux `0644` vừa đo, giữ SHA bản thử và hai ID POSIX.

| Biến thể | Base/H | `so-sanh` rc | Số ID K6 | `kiem_windows_json` rc |
|---|---:|---:|---:|---:|
| Đầy đủ | 117/118 | 0 | 116 | 0 |
| Cùng thiếu W3 | 116/117 | 0 | 115 | 0 |
| Cùng đổi tên W3 | 117/118 | 0 | 116 | 0 |
| Chỉ còn hai POSIX và M2 ở H | 2/3 | 0 | 1 | 0 |

K6 hiện chỉ xác nhận danh sách khác rỗng, ID duy nhất và tất cả `passed`. Nó không phát hiện các trường hợp trên.

**Đề xuất sửa.** Tại N8 và `lenh_so_sanh`, đối chiếu từng báo cáo với tập ID chuẩn lấy độc lập từ base đã neo, rồi kiểm H bằng base cộng đúng M2. Khóa bằng bốn biến thể trên và trường hợp chỉ H mất ID. Tránh chỉ kiểm số lượng vì trường hợp đổi tên vẫn giữ nguyên mẫu số.

### D1-F3 — P2 — `do-nen-khong-truyen-loi`

**Vị trí** `do_nen.py:87–109,239–258,273–310,341–347`, `wp2028.md:70–83,203–210`.

Tôi kích hoạt riêng đủ **33/33 vị trí `raise KhongDo`** bằng fixture và mô phỏng lỗi. Tất cả trả 3 đúng hợp đồng. Vẫn còn lỗi đi ngoài các nhánh này.

| Phản chứng | rc thực | Quan sát |
|---|---:|---|
| Lỗi cú pháp trong bản thử, chạy N4 | 1 | `SyntaxError`, chưa chạy test |
| Tệp test không giải mã được UTF-8 | 1 | `UnicodeDecodeError` |
| JSON con là `[{}]` | 1 | `KeyError: 'out'` |
| JSON con là `null` | 1 | `TypeError` |
| Thư mục cha của `--json` không tồn tại | 1 | `FileNotFoundError` |
| Thư mục cha của `--k6` không tồn tại | 1 | `FileNotFoundError` |
| Dòng tổng `0/0` và `0/0`, rc con 0 | 0 | Không đo ca nào |

Các lỗi dựng và lỗi đọc hiện vật đang có thể trùng mã với test đỏ. Trường hợp cuối trái tuyên bố công cụ không trả 0 khi chưa đo.

**Đề xuất sửa.** Chuyển lỗi parse, I/O và sai cấu trúc dữ liệu thành `KhongDo` tại từng biên đọc/ghi. Kiểm mẫu số hợp lệ trước khi chấp nhận lượt toàn tệp. Khóa bằng các ca trong bảng, giữ đối chứng rc 0, 1, 124. Tránh bắt rộng mọi ngoại lệ rồi che lỗi lập trình hoặc nuốt mã thoát thật.

### D1-F4 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** `do_nen.py:72–117`, `wp2028.md:137–143,203–210`.

`ast.walk(ham)` đi xuyên qua các phạm vi lồng. `tim_tao_ban` chỉ đếm `FunctionDef`. Công cụ cũng chỉ kiểm hai thuộc tính `copyfile` và `copy2`, trong khi M1 đòi đúng một lời gọi `shutil`.

**Bằng chứng tự đo**

- Bản thử chuẩn đổi đúng dòng 155, `+1/−1`.
- Commit thử `646826eb083ea7812d25304a054e83a2e57ff461` đặt literal M1 trong `Other.unused` lồng trong `tao_ban`, còn câu chạy thật dùng `copyfile` đã import. Công cụ thay dòng 157 trong `unused`. Toàn bộ test chạy rc 0, 23/23 và 95/95.
- Commit thử `22ceca0a80fef687dcd3efe6f5f88b9a0ad87982` thêm `shutil.copymode`. Công cụ vẫn tiến hành đột biến và trả đúng tín hiệu N4(a), dù M1 đã bị vi phạm.
- Fixture thêm `async def tao_ban` cùng tên cũng qua bước dựng.

**Đề xuất sửa.** Khóa cấu trúc câu lệnh M1 trong thân thực thi của phương thức, xác minh vị trí sau xử lý mặc định `nguon_b1`, loại phạm vi lồng và định nghĩa trùng, kiểm toàn bộ lời gọi `shutil`. Giữ kiểm literal và diff. Các phản chứng trên phải trả 3 trước khi chạy test. Tránh siết AST đến mức phụ thuộc số dòng cố định.

### D3-F9 — P2 — `ket-qua-tung-id-bo-qua-mau-thuan`

**Vị trí** `do_nen.py:172–217,253–266`, `wp2028.md:261–267`.

Nhánh phân loại đột biến bỏ qua `muc["rc"]`, không kiểm đầy đủ tử số ca và loại bỏ các dòng ngoài tiền tố `DOT BIEN`. Nhánh ca đỏ lại chấp nhận một dòng bất kỳ.

| Phản chứng qua `chay --json` | Kết quả |
|---|---|
| `main()` trả 7, tổng đột biến 1/1 | `passed`, công cụ rc 0 |
| `main()` trả 1, tổng ca và đột biến đều 1/1 | `passed`, công cụ rc 0 |
| Tổng ca 42/1, đột biến 1/1 | `passed`, công cụ rc 0 |
| Thêm dòng `unknown` | `passed`, công cụ rc 0 |
| Ca đỏ chỉ in `bogus` hoặc tên ca khác | `failed`, công cụ rc 1 |

Tôi còn dùng `main()` thật trên bản thử, cho ca bytecode qua lần đầu và làm lỗi đối chứng khi chạy lại cùng W2. `main()` trả 1, in `CA HONG`, tổng 0/1 ca và 1/1 đột biến. `phan_loai` trả W2 `passed` cùng `chi_tiet=[]`, làm mất lỗi đối chứng.

**Đề xuất sửa.** Trong `phan_loai`, xác thực toàn bộ tổ hợp rc, mẫu số, tử số, tên ID và dòng chẩn đoán. Giữ riêng kết quả đột biến và lỗi đối chứng đi kèm. Output trái hợp đồng phải trả 3. Khóa bằng các fixture trên và ca đột biến hợp lệ có đối chứng đỏ. Tránh tự động biến mọi lỗi đối chứng thành đột biến sống.

### D3-F10 — P2 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `do_nen.py:55–64,273–296`, `wp2028.md:259–273`.

Hai giá trị cùng thiếu được coi là bằng nhau qua `.get()`. SHA chỉ được kiểm khác nhau. Công cụ vì vậy có thể kết luận đạt M3(a) khi thiếu định danh lượt đo.

**Bằng chứng tự đo**

- Xóa `sha` của base, kết quả in `nen None`, `so-sanh` rc 0, K6 rc 0.
- Đặt SHA base thành `hoc`, kết quả vẫn rc 0.
- Xóa cùng trường `may`, `python`, `mode`, `che_do`, `vuot_dac` hoặc `dot_bien_copy2` ở hai báo cáo, từng phép thử đều rc 0.
- Hai báo cáo Windows mô phỏng với `0444 capsh` vẫn được in `M3(a)(b): DAT`, dù N8 yêu cầu `0644 thuong`.
- `chay --expected-head ""` bỏ qua phép so HEAD.

**Đề xuất sửa.** Yêu cầu đủ metadata, đúng kiểu, SHA 40 hex và đối chiếu với hai OID dự kiến. Ràng buộc N8 với cấu hình Windows và bằng chứng hai lượt thuộc cùng lệnh. Khóa bằng các trường hợp thiếu hoặc sai từng trường. Tránh đánh đồng mode POSIX với giá trị đọc lại trên Windows và tránh làm hỏng phép so Linux `0444` hợp lệ.

### D3-F11 — P2 — `xuat-k6-khi-doi-chieu-do`

**Vị trí** `do_nen.py:305–316`, `wp2028.md:268–280`.

Công cụ ghi K6 trước khi xét `loi`. Vì vậy một lượt bị bác vẫn sinh được hiện vật mà K6 chấp nhận.

| Biến thể Windows mô phỏng | `so-sanh` rc | K6 rc |
|---|---:|---:|
| Hợp lệ | 0 | 0 |
| R8 chuyển thành `passed` | 1 | 0 |
| Hai lượt cùng SHA | 1 | 0 |
| Hai lượt khác máy | 1 | 0 |
| H có đột biến | 1 | 0 |
| Chỉ H thiếu W3 | 1 | 0 |

Với hiện vật tác giả `wb/wh` và `wb/wh_r8pass`, hai tệp K6 sinh ra **trùng từng byte**, SHA-256 `46f1382e78de9afb6197570d5149e2321e9de015e9ccc3c72e926210314cd21c`.

**Đề xuất sửa.** Chỉ xuất K6 sau khi hoàn tất mọi kiểm tra bắt buộc. Dùng đường dẫn riêng cho từng lượt và ghi nguyên tử. Khóa bằng các trường hợp trên với đường dẫn mới lẫn đường dẫn có hiện vật cũ. Tránh để tệp cũ được dùng nhầm sau một lượt thất bại.

### D3-F12 — P3 — `thieu-doi-chung-copy2-chi-doc-tren-windows`

**Vị trí** `wp2028.md:160–161,257–260,388`.

M2 và §11 nói N8 sẽ đo hành vi thuộc tính chỉ đọc của cả `copy2` và `copyfile`. N8 đặt helper checkout thành `0644` cho cả hai lượt. Nguồn `0444` do M2 tự dựng chỉ đi vào `copyfile` của H.

Theo dõi các lời gọi trên Linux ở cấu hình `0644`, chạy ca bytecode, M2 và W2/W3 cho kết quả sau.

| Cây | Phép chép | Nguồn 0444 | Nguồn 0644 |
|---|---|---:|---:|
| Base | `copy2` | 0 | 5 |
| H thử | `copy2` | 0 | 2 |
| H thử | `copyfile` | 1 | 3 |

Đọc toàn bộ các điểm chép và `chmod` xác nhận N8 không dựng đối chứng `copy2` từ nguồn chỉ đọc.

**Đề xuất sửa.** Sửa phạm vi tuyên bố ở M2 và §11, hoặc bổ sung đối chứng Windows riêng cho hai phép chép từ cùng nguồn chỉ đọc. Kiểm mode nguồn, mode đích và khả năng mở ghi. Giữ kết quả đối chứng tách khỏi tập ID M3 để tránh làm thay đổi mẫu số.

## 4. BẢNG LỚP

Nguồn D1, D2, D3 lần lượt neo các SHA sau.

- D1 — `1153c6ef7e11c2a8043088ce9961df4f3fef732c`
- D2 — `cb9770108e4c63967da7694466956118cda8afc0`
- D3 — `639e54a819b0cc772f748646ca0bdd274a0876f0`

| `class_slug` | ID | Nguồn | Cao nhất còn mở | Cách vá và phép đóng lớp |
|---|---|---|---|---|
| `mau-so-dot-bien-theo-nen` | D1-F1 | D1→D3 | P2 | Đối chiếu tập ID chuẩn độc lập, bác mất hoặc đổi tên chung |
| `tin-hieu-khong-dung-chot-ca` | D1-F2 | D1→D3 | Đóng | Hai chốt đã phân biệt, đủ ba phản chứng |
| `do-nen-khong-truyen-loi` | D1-F3 | D1→D3 | P2 | Kiểm mọi biên parse/I/O, phân biệt lỗi dựng và test đỏ |
| `dot-bien-khong-khoa-diem-thay` | D1-F4 | D1→D3 | P2 | Khóa phạm vi AST, thân thực thi và mọi lời gọi `shutil` |
| `goi-script-sau-khi-trich-blob` | D2-F5 | D2→D3 | Đóng | Python chạy được blob trích mode 0644 |
| `thieu-ket-qua-tung-job` | D1-F6 | D1→D3 | Đóng | Run và jobs đủ điều kiện, 15 phản chứng bị bác |
| `hien-vat-diff-khong-qua-diff-check` | D2-F7 | D2→D3 | Đóng | Whitespace, áp diff, kiểm ngược và tái sinh khớp |
| `suy-quyen-ghi-tu-uid` | D2-F8 | D2→D3 | Đóng | Dò DAC trực tiếp, xác nhận UID 0 không vượt DAC |
| `ket-qua-tung-id-bo-qua-mau-thuan` | D3-F9 | D3 | P2 | Kiểm tổ hợp rc, ID, chẩn đoán và tổng |
| `doi-chieu-thieu-dinh-danh-luot-do` | D3-F10 | D3 | P2 | Kiểm metadata bắt buộc và đúng cặp SHA |
| `xuat-k6-khi-doi-chieu-do` | D3-F11 | D3 | P2 | Không xuất K6 từ phép so thất bại |
| `thieu-doi-chung-copy2-chi-doc-tren-windows` | D3-F12 | D3 | P3 | Thu hẹp lời khai hoặc đo riêng hai phép chép |

**12 lớp trong bảng, 7 lớp mở, 7 finding mở.** Ba lớp mang sang, bốn lớp mới, không có lớp tái mở từ nhóm đã đóng ở D2.

### Hội tụ và điều kiện dừng

| Chuyển tiếp | Lớp đóng thật | Tỷ lệ |
|---|---:|---:|
| D1 → D2 | 3/8 | 37,5% |
| D2 → D3 | 5/8 | 62,5% |

Không chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

Ba lớp sau xuất hiện lần thứ ba theo ADR-0069 Q4, cần checkpoint và mục sổ `xet_lai_cach_lam` mới neo đúng lượt này.

```text
lop=mau-so-dot-bien-theo-nen loai=dac_ta luot=3
lop=do-nen-khong-truyen-loi loai=dac_ta luot=3
lop=dot-bien-khong-khoa-diem-thay loai=dac_ta luot=3
```

Việc đổi sang Python trước lượt 3 chưa đáp ứng điều kiện thời điểm Q6 cho mục sổ của lượt 3.

**Đã dùng ba revision đặc tả qua review.** Nếu cần revision tiếp theo, áp Q3. Đặc tả hiện chỉ có một mục tiêu T1, nên phương án thu hẹp bằng cách bỏ mục tiêu sẽ không giữ lại mục tiêu thi công nào. Tôi đề nghị tách packet kế nhiệm và bảo toàn lịch sử lớp theo Q3.

## 5. Bằng chứng đo độc lập

### Bản thử M1/M2

Áp diff trên clone tạm của base, tạo commit thử cục bộ không ký dưới `/tmp/wp2028-d3/`.

| Thuộc tính | Kết quả |
|---|---|
| Commit thử | `681954a15544aa053787c410b2e9974b07565d5e` |
| Tree thử | `efa102f20ea6d2e1ee3146ea5fd07b555a9411f2` |
| Blob tệp test | `9b21c17af5c75ffc9d5c687d6351b665d4c0aba4` |
| Diff mã | Một tệp, +26/−3 |
| Ca riêng biệt | 22 → 23 |
| Đột biến riêng biệt | 95 → 95 |
| Neo đột biến duy nhất và ca đích tồn tại | 95/95 |
| `DB` | Giữ nguyên |
| `CHI_POSIX` | Đúng R2 và R8 |
| Diff hồ sơ base→r3 | 47 tệp, +4.512 dòng |

Bản thử nằm trong trần kích thước của ADR-0053. Phép đo đó chỉ áp cho diff mã dự kiến.

### Chạy Linux

Công cụ trích từ đúng blob r3, SHA-256 `c852f3be8399615a00d788af455c4f6a207c679054f1d9a4f6a69eb009ab32ce`.

Dạng lệnh thực thi, mỗi lượt một clone mới.

```bash
python3 /tmp/wp2028-d3/do_nen.py chay \
  --clone "$CLONE" --expected-head "$SHA" \
  --mode 0444 --che-do thuong
```

Các lượt tương ứng thay mode, thêm `--dot-bien-copy2` hoặc `--json OUT`.

| Phép đo | Ca qua | Đột biến giết | rc thực | Kết quả |
|---|---:|---:|---:|---|
| Base 0444 | 21/22 | 93/95 | 1 | Tái hiện lỗi |
| Base 0644 | 22/22 | 95/95 | 0 | Đối chứng đạt |
| H thử, chạy trực tiếp | 23/23 | 95/95 | 0 | N1 đạt |
| H thử 0444 | 23/23 | 95/95 | 0 | N2 đạt bằng vỏ thay thế |
| H thử 0644 | 23/23 | 95/95 | 0 | N2 đối chứng đạt |
| H thử + `copy2` 0644 | 22/23 | 95/95 | 1 | N4(a) đạt |
| H thử + `copy2` 0444 | 21/23 | 93/95 | 1 | N4(b) đạt bằng vỏ thay thế |
| Bỏ chốt bit | 22/23 | 95/95 | 1 | N4(a) bác đúng |
| Đổi tên trong ngoại lệ | 22/23 | 95/95 | 1 | N4(a) bác đúng |
| Xóa neo P0/O2 | 3/23 | 91/95 | 1 | N4(a) bác đúng |

`capsh` thật bị từ chối `CAP_SETPCAP`. Cả ba lượt yêu cầu `capsh` đều thoát 3 trước khi chạy test. **KHÔNG ĐO ĐƯỢC bằng `capsh`.** Các lượt thay thế đều ghi `che_do=thuong vuot_dac=khong`, phù hợp N2.

Dòng chốt tự đo khớp nguyên văn.

```text
CA HONG ragy_tao_ban_nguon_chi_doc: TinHieuChotCa: ragy_tao_ban_nguon_chi_doc: ban sao helper B1 mat quyen ghi cua chu (S_IWUSR)
```

N4(b) có thêm đúng `DONG_PERM` và hai dòng sau.

```text
DOT BIEN SONG W2_khong_tra_lai_co: PermissionError
DOT BIEN SONG W3_tra_lai_ngoai_finally: PermissionError
```

### Kết quả từng ID

| Lượt | Tổng ID | `passed` | `failed` | `skipped` | rc |
|---|---:|---:|---:|---:|---:|
| Base 0444 | 117 | 114 | 3 | 0 | 1 |
| H thử 0444 | 118 | 118 | 0 | 0 | 0 |
| Base 0644 | 117 | 117 | 0 | 0 | 0 |
| H thử 0644 | 118 | 118 | 0 | 0 | 0 |

Cả bốn bảng tự đo khớp từng ID và kết quả với hiện vật r3 tương ứng. Hai lệnh `so-sanh` đều rc 0.

```bash
python3 do_nen.py so-sanh --nen bj444.json --ung-vien hj444.json --k6 linux444-k6.json
python3 do_nen.py so-sanh --nen bj644.json --ung-vien hj644.json --k6 linux644-k6.json
```

Mô phỏng nhánh Windows của `main()` với kết quả ca được kiểm soát cho `22/22 · 93/93` và `23/23 · 93/93`, đúng hai dòng bỏ qua. Kết quả này không thay thế Windows native.

### Trạng thái kiểm tra

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | N1–N5 Linux trên bản thử theo phạm vi áp dụng, delta Ruff N6 bằng 0, `git diff --check` rc 0, Ruff pin/probe `([], 3)`, Ruff công cụ `do_nen.py` rc 0, validator verdict rc 0 |
| `failed` | Các phản chứng trong FINDINGS. Bare Ruff `--select F` trên tệp test trả 1 ở cả base và bản thử, cùng một F541 tại dòng 535 và 538 |
| `skipped` | Không có ID Linux bị bỏ qua. Hai ID POSIX chỉ được mô phỏng trên Windows |
| `not_run` | CI PR, `full_mutant_audit` thật, Windows native, selftest toàn kho |
| `KHÔNG ĐO ĐƯỢC` | `capsh`, nhánh DAC thực tế `co`, hành vi thuộc tính chỉ đọc trên Windows, timeout đủ 900 giây, model/effort và receipt terminal của run đang chạy |

Phản chứng timeout dùng tiến trình thật với hạn rút ngắn 0,25 giây, trả 124.

## 6. Bản ghi verdict

**Đường dẫn** `/tmp/wp2028-d3/dac_ta-3.json`

**SHA-256** `11908799aa3d0206d1a62b38a43f1d0ef9e655bae5577905b654fe78b022c701`

Đã chạy đúng lệnh yêu cầu.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2028-d3/dac_ta-3.json --truoc ops/specs/wp2028/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2028 dac_ta-3 ket_luan=changes_requested
rc=0
```

Log độc lập, fixture, bản thử và các diff phản chứng được giữ tại `/tmp/wp2028-d3/`, gồm `verified.log`, `branches.log`, `probes.log`, `paired.log`, `compare.log`, `paths.log`, `trees/clones.json` và `validation.log`.

Snapshot đầu và cuối trùng nhau, `cmp` rc 0. HEAD, tree, index, nội dung tracked, untracked và ignored không có delta quan sát được tại hai mốc. Không sửa tệp trong checkout review, không push, merge hoặc gọi LIVE.

**Chưa đủ điều kiện đóng băng.** Sáu P2 đang mở chặn approval. P3 còn lại phải được đóng bằng chứng hoặc xử lý theo thẩm quyền của M1.

KET_LUAN: request_changes
