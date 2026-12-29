# REVIEW ĐẶC TẢ wp2123 — lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Có 8 finding thuộc 8 lớp, gồm 0 P0, 1 P1, 6 P2 và 1 P3.

Bốn thay đổi M1 đúng và đủ trong phạm vi đã đo. Cả sáu lượt N2 đạt. Bốn đột biến N3 đều đỏ đúng nguyên nhân dự kiến. Các vấn đề còn mở tập trung vào hợp đồng nghiệm thu, thẩm quyền và lịch đo.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2123-spec-r1` |
| `reviewed_sha` | `22aff5df315e9e319d79418772e6f2fb807ad9e5` |
| Tree | `075558d141e542aad9c4d5b707e262a3449a6baa` |
| Base | `dca610b493d14eb56a55e90ce6ac8d00e0b03112` |
| Revision | `1`, proposed, chưa có lease/generation |
| SHA256 đặc tả | `a62613c16532a922da4a277746f4ca07da7afdd6424d236cf69d8ede5ec2191f` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `35cece1b0b274a4cb8341ca1582dffa2` |
| Review Class | `sensitive` |

Đã kiểm băm trước khi đọc đặc tả. `origin/master` hiện ở `5cba795b41b7d0503b3f068064308a2226194e4a`, khác thông tin trong assignment. HEAD và parent vẫn đúng SHA được giao. Tôi giữ nguyên đối tượng review.

## FINDINGS

Các vị trí dưới đây thuộc `ops/specs/wp2123.md`.

### D1-F1 — P1 — `mien-thieu-dieu-kien-ghi-ho`

**Vị trí** dòng 109–119, đặc biệt câu “gói không thêm điều kiện nào ngoài cổng ấy”.

Hai dòng miễn neo H chưa đủ điều kiện của protocol §10.2.3 đường E. Lý do, phạm vi, hạn và điều kiện thay thế phải nằm ở dòng riêng trong cùng comment. ADR-0060 còn yêu cầu phân biệt miễn mục chưa chạy với miễn cổng đã `failed`.

**Tự đo** bằng fixture `kiem-merge` của kho.

| Comment và kết quả giả lập | rc |
|---|---:|
| Thiếu một trong hai dòng miễn | 12 |
| Có hai dòng, thiếu bốn trường bổ sung | 0 |
| Sai H hoặc sai tác giả | 12 |
| Có hai dòng, Windows đã failed | 0 |
| Có hai dòng, full mutant đã failed | 0 |
| Có hai dòng, K2 failed | 12 |

Cổng nhận được cả trường hợp chưa đủ bằng chứng thẩm quyền. Câu miễn chung ngày 28-12 chưa chứa H để agent tự ghi hộ cho một ứng viên cụ thể.

**Đề xuất sửa** ngay §6, bỏ câu loại bỏ điều kiện ngoài cổng. Dẫn chính xác §10.2.3 đường E, ADR-0060 *Quyền miễn của chủ kho* và ADR-0067 *Comment ghi hộ*. Giữ nguyên quyết định miễn trong phạm vi được xác nhận. Ghi `owner_waived` trong M8. Trường hợp `failed` phải có `mien_cong:` tương ứng.

**Phép kiểm đóng lớp** dùng lại sáu trường hợp trên, bổ sung comment đủ trường và readback đúng H. Tránh mở rộng lời miễn sang K2, branch protection hoặc CI hậu merge.

### D1-F2 — P2 — `hop-dong-packet-thieu-mission`

**Vị trí** dòng 14–40, 109–113.

Khối YAML thiếu `mission_issue` và `spec_hash` trong hợp đồng tối thiểu §3.2. Việc thiếu Mission còn làm căn cứ áp QĐ2 chưa xác định được.

**Tự đo** parse YAML ra 10 khóa, thiếu đúng hai khóa trên. [Issue #2123](https://github.com/ducthangho/tra-luat/issues/2123) ghi nhận nợ, chưa cấp việc. Hồ sơ wp2046 r4 dòng 344 ghi packet cũ nằm ngoài Mission đã duyệt hướng. Fixture K1 với metadata giả lập vẫn nhận đặc tả hiện tại.

**Đề xuất sửa** xác định Mission và bằng chứng `plan_hash` được duyệt, hoặc ghi rõ trường hợp ngoài Mission cùng căn cứ thẩm quyền tương ứng. Chỉ rõ nguồn `spec_hash` bên ngoài blob và việc Dispatcher đóng băng các trường phái sinh theo §3.2. Chưa giải quyết được hợp đồng thì chưa chuyển `ready`.

**Phép kiểm đóng lớp** đối chiếu đủ trường giữa Issue, đặc tả, policy và lease khi đóng băng. Thử thiếu Mission và sai hash. Tránh tạo vòng băm tự tham chiếu hoặc mặc định mọi packet đều cần chủ kho duyệt băm ngay cả khi đủ QĐ2.

### D1-F3 — P2 — `audit-ghi-ho`

**Vị trí** dòng 109–114.

Câu “mỗi mốc ... ghi hộ” bao gồm cả audit exact H. ADR-0063 K4 quy định riêng bằng chứng human audit. Agent đăng lại lời chủ kho không tạo ra human audit hợp lệ.

**Tự đo** bằng fixture K4.

| Bằng chứng | rc |
|---|---:|
| `human_exact_head_audit.v1` hợp lệ | 0 |
| Agent thêm lời ghi hộ trước YAML | 12 |
| Chỉ có câu nguyên văn | 12 |
| Audit muộn trên candidate mới | 12 |
| Thiếu cả model review và human audit | 12 |

**Đề xuất sửa** tách ba việc tại §6. Ghi rõ đường review model độc lập phù hợp assurance `sensitive`, đường human audit theo ADR-0063 nếu sử dụng, và lần duyệt merge M7 neo H. Áp bảng chuyển tiếp ADR-0067 cho QĐ3–QĐ5. Cổng lease hiện vẫn giữ danh sách người cấp được phép.

**Phép kiểm đóng lớp** thử từng đường bằng chứng hợp lệ, sau đó thay human record bằng ghi hộ hoặc đổi thời điểm. Tránh tạo thêm yêu cầu human K4 bắt buộc khi đường model đã đủ điều kiện.

### D1-F4 — P2 — `lich-do-khong-phan-tang`

**Vị trí** dòng 95–104.

N2 và N3 yêu cầu chạy trọn `gate_output_doi_chieu_test.py` lúc review mã. Bộ này vượt hai phút và hai ca liên quan đều gọi riêng được. Lịch đó trái ADR-0072 Q1–Q2 trên đường review mặc định.

**Tự đo**

- Trọn bộ `ro` mất 451,8 giây, `rw` mất 451,2 giây.
- M_S3 trọn bộ mất 443,0 giây.
- Hai ca `--mot-ca` trên bản thử đều đạt ở cả `ro` và `rw`, mỗi lượt 0,9–1,3 giây.
- Hai ca trên M_S3 đều rc 4 với đúng `PermissionError`.

**Đề xuất sửa** phân tầng ngay §5. Trước approve mã chạy hai ca S3 riêng và hai bộ nhanh. Sau approve chạy đầy đủ những phép nghiệm thu còn thiếu trên đúng H trước push. Giữ ngoại lệ đường state nếu thực sự áp dụng.

**Phép kiểm đóng lớp** đối chiếu danh sách lệnh từng giai đoạn với Q1–Q2. Không dùng kết quả hai ca riêng để thay nghiệm thu trọn bộ.

### D1-F5 — P2 — `tong-so-khong-chung-minh-ca-dich`

**Vị trí** dòng 98–101.

N3 khóa được câu hoàn nguyên khi đối chiếu đủ bảng M1 và `ban-thu.diff`. Tuy nhiên, điều kiện nhận kết quả `rc ≠ 0` cùng `PermissionError` hoặc `TONG: DO` có thể nhận lỗi setup.

**Tự đo** chạy riêng bản thử và M_S4a với `umask 0300`. Cả hai đều rc 1, tiền kiểm thư mục tạm sạch, cùng `PermissionError` tại `canh_do_lien_tiep_test.py:684`, trước câu thay ở dòng 685. Điều kiện N3 hiện tại nhận kết quả này.

Bốn đột biến đúng có chữ ký phân biệt được.

| Đột biến | Chữ ký thực đo |
|---|---|
| S1 | Dòng 420, ghi `cross-review/SKILL.md` |
| S3 | Đúng hai ID `a123_thu_tu_va_dinh_dang`, `w14_dung_muc_kiem_ho_so_thu_muc`, lỗi ghi tệp provenance |
| S4a | Dòng 687, mở đích lần chép thứ hai |
| S4b | Dòng 689, `write_text` trên cùng đích YAML |

**Đề xuất sửa** ghi chữ ký mong đợi từng đột biến tại N3, yêu cầu đối chứng H xanh cùng môi trường. Giữ phép đối chiếu đúng một câu thay và mode.

**Phép kiểm đóng lớp** từ chối lỗi setup ở dòng 684, tráo S4a/S4b và hai ID đỏ khác của S3. Tránh ghim tiền tố đường dẫn tạm ngẫu nhiên.

### D1-F6 — P2 — `dong-ky-vong-duong`

**Vị trí** dòng 48–57, 85, 95–97 và `do/chay2.sh:1–11`.

N2 chưa định nghĩa đủ cách nhận diện một lượt trọn bộ và lấy mã thoát thực.

**Tự đo**

- Gọi trực tiếp `chay2.sh` trả rc 126 do mode Git `100644`.
- Gọi qua Bash trên các đột biến trả rc wrapper 0, trường thứ ba của `.rc` mới là 1.
- Chạy thêm `--wave-c` trên bản thử `rw` trả rc 0 và `TONG: DAT`, chỉ chạy 16/16 ca và 17/17 đột biến. Hai ca S3 chưa chạy.
- Log M_S3 trọn bộ có cả `TONG: DAT` ở đầu và `TONG: DO` ở cuối.

**Đề xuất sửa** quy định lệnh `bash "$DO/chay2.sh" …` cho lượt đầy đủ, không truyền đối số giới hạn ca. Đọc đúng khóa và trường rc của lượt hiện tại. Kiểm dòng tổng cuối cùng cùng số ca, đột biến và dấu dương từng bộ.

**Phép kiểm đóng lớp** dùng log trọn bộ, Wave C và M_S3 làm ba đối chứng. Tránh nhận nhầm dòng tổng trung gian hoặc log của lượt khác. Không cần dựng lại bộ tổng hợp riêng của wp2046.

### D1-F7 — P2 — `lich-su-lop`

**Vị trí** dòng 126–131.

Danh sách và số lần xuất hiện của tám lớp kế thừa đều đúng. Câu “lần sau nữa là dừng cứng” tính sai một lượt theo ADR-0069 Q3–Q4.

**Tự đo** đọc bốn JSON hợp lệ của wp2046, thu được 26 finding, 15 lớp, 8 lớp đạt ngưỡng kế thừa. Mỗi lớp kế thừa bắt đầu wp2123 ở mức 2.

| Lần xuất hiện trong wp2123 | Tổng theo Q4 | Xử lý |
|---:|---:|---|
| 1 | 3 | Xét lại cách làm, ghi sổ mới |
| 2 | 4 | Xét lại cách làm, ghi sổ mới |
| 3 | 5 | Dừng cứng, tách |

**Đề xuất sửa** giữ danh sách lớp, dẫn trực tiếp Q3–Q4 thay cho câu diễn giải sai. Kiểm chuỗi ba lượt kế tiếp như bảng trên, kể cả khi đổi revision hoặc loại review. Tránh dừng sớm hoặc xóa lịch sử khi tách.

### D1-F8 — P3 — `mo-ta-sai-co-che-chep`

**Vị trí** dòng 65–66, 80.

Câu `copyfile` tạo tệp theo `umask` nên luôn ghi được có phạm vi rộng hơn kết quả đo. `copyfile` cũng không đặt lại mode của đích đã tồn tại.

**Tự đo** tệp nguồn `0444` và `0555` cho đích `0644` với `umask 0022`, `0600` với `0077`, đều ghi được. Thử trực tiếp với `umask 0222` cho đích `0444`, không ghi được.

**Đề xuất sửa** giới hạn kết luận vào tệp mới, môi trường cho phép chủ sở hữu ghi và ba bộ đã kiểm. Ghi rõ trường hợp S4a/S4b cùng chép một đích. Giữ đối chứng `0022`, `0077`, `0222` để tránh biến giới hạn môi trường thành yêu cầu mở rộng bản vá sản phẩm.

## BẢNG LỚP

Nguồn lịch sử là bốn verdict `dac_ta-1` đến `dac_ta-4` tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Nguồn lượt hiện tại là `reviewed_sha` ở đầu báo cáo. Cột lượt cũ ghi những lượt có finding thuộc lớp.

### Tám lớp kế thừa

| `class_slug` | Lượt cũ | Tái diễn | Finding và phép kiểm |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | 1,2,3,4 | Không | §5 bỏ miễn hậu merge. D2 bác failure, skipped, not_measured |
| `dot-bien-khong-khoa-diem-thay` | 1,2,3 | Không | Bốn cặp câu đầy đủ khớp duy nhất, diff từng mutant đúng 1/1 |
| `goc-tam-lam-do-gia-launcher` | 1,2 | Không | Probe xét chính gốc và tổ tiên. Launcher thuộc #2121 |
| `mien-thieu-dieu-kien-ghi-ho` | 1,2 | **Có, 2→3** | D1-F1, P1. Kiểm đủ điều kiện waiver |
| `dong-ky-vong-duong` | 2,3 | **Có, 2→3** | D1-F6, P2. Phân biệt Wave C, trọn bộ, rc thật |
| `doi-base-bo-sot-dau-vao` | 1,4 | Không | Dựng lại cây trên base mới, N2/N3 vẫn gắn H |
| `doi-chieu-thieu-dinh-danh-luot-do` | 1,4 | Không | 16/16 khóa log và rc khớp. Tiền kiểm lịch sử chưa lưu trong Git |
| `lich-do-khong-phan-tang` | 1,4 | **Có, 2→3** | D1-F4, P2. Kiểm lịch ca riêng và trọn bộ |

### Các lớp khác đã xét

| `class_slug` | Lượt cũ | Kết quả lượt này |
|---|---|---|
| `tong-so-khong-chung-minh-ca-dich` | 1 | D1-F5, P2. Loại lỗi setup và sai ID |
| `mo-ta-sai-co-che-chep` | 1 | D1-F8, P3. Kiểm mode, umask, đích tồn tại |
| `khoang-trang-trong-diff-thu` | 1 | Không finding. `diff --check` và `cmp` đạt |
| `ruff-delta` | 2 | Không finding. Hai bên rc 0, không lỗi |
| `tra-rc-tsv-khong-khop-khoa` | 3 | Không finding. Đối chiếu đủ 16 khóa |
| `muc-so-khong-dung-khuon` | 4 | Không finding. Đã đối chiếu quy tắc chữ ký tự nối |
| `lich-su-lop` | 4 | D1-F7, P2. Kiểm chuỗi 3, 4, 5 |
| `hop-dong-packet-thieu-mission` | — | D1-F2, P2. Kiểm hợp đồng §3.2 và QĐ2 |
| `audit-ghi-ho` | — | D1-F3, P2. Kiểm K4 và M7 độc lập |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không finding. Quét 10 câu chép và đo N2/N3 |
| `oid-land-va-tran` | — | Không finding. Hai OID khai báo hợp lệ, ADR-0069 áp dụng |
| `pham-vi-va-phan-vai` | — | Không finding về ba đường dẫn mã và phân công provider |
| `phan-loai-windows-m9` | — | Không finding. Windows required, M9 áp cho diff mã |

**Tổng cộng 21 lớp đã xét, 8 lớp mở, 8 finding.** Việc chuyển phạm vi sang [#2121](https://github.com/ducthangho/tra-luat/issues/2121) không chứng minh các ca ngoài phạm vi đã được sửa.

### Điểm dừng theo lớp

Ba lớp kế thừa đã chạm lần xuất hiện thứ ba. Theo ADR-0068 Q1 và ADR-0069 Q4–Q6, phiên điều phối cần dừng vá, xét lại cách làm và ghi mục sổ mới neo lượt này trước lượt tiếp theo.

```text
lop=mien-thieu-dieu-kien-ghi-ho loai=dac_ta luot=1
lop=dong-ky-vong-duong loai=dac_ta luot=1
lop=lich-do-khong-phan-tang loai=dac_ta luot=1
```

Chưa chạm dừng cứng theo lớp. Đây là lượt đầu của wp2123 nên chưa có tỷ lệ hội tụ hoặc đối chiếu finding lượt trước cùng packet. Lời gọi Codex review đặc tả r1 đã dùng 1/2.

## TỰ ĐO

### 1. Định danh, phạm vi và thẩm quyền

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^` | 0 | Khớp ba OID đầu báo cáo |
| `git show HEAD:ops/specs/wp2123.md \| sha256sum` | 0 | Khớp hash assignment |
| `sha256sum ops/specs/wp2123.md` | 0 | Khớp blob Git |
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git ls-remote --heads origin` | 128 rồi 0 | Lần đầu bị sandbox chặn, đo lại được 298 ref |
| `python3 -B ops/lease_publish.py ai-dang-giu --root <bare> <path>` | 0 × 3 | `NGƯỜI_GIỮ 0` trên cả ba tệp |
| Cùng lệnh cho `launcher_test.py`, `packet_loop_test.py` | 11 × 2 | Có người giữ, lần lượt wp2159 và wp2156 |
| `_tinh_lop_tu_write_set` | 0 | Từng tệp và cả nhóm đều `sensitive` |
| Kiểm OID ADR-0053, ADR-0055 | 0/128/0 mỗi OID | Có tệp tại commit, vắng ở parent, thuộc first-parent master |
| `kiem-verdict` bốn bản ghi wp2046 | 0 × 4 | Hợp lệ, băm từng revision cũ khớp |

Đã đối chiếu [quyết định tách wp2046](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158902559) và năm comment sổ liên quan.

Chưa có lease và closure cuối của Dispatcher. Phạm vi xác minh được là ba đường dẫn khai báo. Chưa có căn cứ cấp quyền thi công.

### 2. N1 — dựng cây thử

Mỗi lượt sử dụng clone sạch riêng dưới `/tmp`. `$DO` là đường dẫn tuyệt đối đến hiện vật trên checkout review.

```bash
git clone --no-hardlinks -n "$SRC" "$CLONE"
git config core.abbrev 7
git checkout -q --detach "$BASE"
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
git diff --cached --check
git diff --cached --numstat
git diff --cached -U1 | cmp - "$DO/ban-thu.diff"
```

Tất cả rc 0.

- Cây thử `921ebaa80583f0b73be51b6b72767b648fdd5f2d`.
- Đúng ba tệp, +4/−4. Diff dựng lại khớp từng byte.
- Trên `origin/master` mới, ba tệp không đổi, patch áp được, cây dựng lại `c659d4329307b3150ba8de9e1617425e2ef672ca`.

Đây là cây thử từ index. Chưa có commit H của Executor để nghiệm thu N1 chính thức.

### 3. Quét M1 và hành vi `copyfile`

AST cho thấy tổng cộng 10 câu chép trong ba tệp.

| Tệp | Số câu | Điểm đổi |
|---|---:|---|
| `idiom_py_test.py` | 1 | 340 |
| `gate_output_doi_chieu_test.py` | 7 | 485 |
| `canh_do_lien_tiep_test.py` | 2 | 685, 687 |

Năm câu `shutil.copy` còn lại ở gate dòng 305, 437, 731, 1857, 2124 tạo bản sao phục vụ kiểm tra cấu trúc hoặc đọc. Không phát hiện thao tác ghi tiếp vào các đích mang mode checkout. Dòng 816 đã dùng `copyfile`.

Đã kiểm tập nguồn S1/S3/S4a/S4b lần lượt 8/258/4/17 tệp. Không có tệp cần bit thực thi hoặc symlink trong các tập thực tế. S4a và S4b cùng chép `canh-do-lien-tiep.yml`, giải thích vì sao cần đổi cả hai câu.

Thử trực tiếp `ho_so_tam` với symlink tệp, symlink thư mục và symlink hỏng cho thấy cả ba được giữ nguyên với `symlinks=True`. Nội dung nguồn không đổi sau khi ghi vào bản sao. Không phát hiện ca đọc lại bit quyền đã mất.

### 4. N2 — sáu lượt dương

Môi trường Linux, UID 0, Python 3.13.18, Git 2.43.0, `umask 0022`.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
bash "$DO/chay2.sh" <clone> <nhan> <tep-test>
```

Chỉ áp dụng `chmod` cho clone `ro`. Script chạy `capsh` bỏ ba capability DAC, `timeout 1500`, stdin `/dev/null`. Mã dưới đây lấy từ trường thứ ba của `.rc`.

| Bộ | `ro` rc / giây | `rw` rc / giây | Bằng chứng dương |
|---|---|---|---|
| idiom | 0 / 21,6 | 0 / 23,7 | 7/7, bỏ qua 0, 9 đột biến, `TỔNG: ĐẠT` |
| gate | 0 / 451,8 | 0 / 451,2 | 85/85, 247/247, `TONG: DAT` |
| canh | 0 / 27,1 | 0 / 28,1 | 55/55, 122/122, 15 tự kiểm, `TONG: DAT` |

**Passed 6/6.** Sáu log mới khớp từng byte với sáu log bản thử được giao.

### 5. N3 — bốn đột biến

Dựng từng mutant bằng hoàn nguyên đúng một dòng đầy đủ của diff. Mỗi cặp câu nguồn/thay khớp duy nhất, mỗi cây chỉ khác bản thử +1/−1.

| Mutant | Tree | rc | Kết quả |
|---|---|---:|---|
| S1 | `18a57d3e77fbde4efcc7e85721b20a9851d8617b` | 1 | PermissionError tại 420 |
| S3 | `b24059753b5969ff603d973980e74d3c0c8eca36` | 1 | 83/85, 239/247, đúng hai ID, `TONG: DO` |
| S4a | `deef5efc57bed2758c90ae7c4e8d0e5f84a70705` | 1 | PermissionError tại 687 |
| S4b | `852576dde4fe93b066c025e3e5370bdef473b4bb` | 1 | PermissionError tại 689 |

**Passed 4/4 phép phản chứng.** Bốn tiến trình test đều failed đúng kỳ vọng.

Chạy thêm `bash "$DO/chay2.sh" <clone> focus ops/gate_output_doi_chieu_test.py --mot-ca <ID>` cho hai ID S3.

| Ca | Bản thử `ro` | Bản thử `rw` | M_S3 `ro` |
|---|---:|---:|---:|
| `a123_thu_tu_va_dinh_dang` | 0 | 0 | 4 |
| `w14_dung_muc_kiem_ho_so_thu_muc` | 0 | 0 | 4 |

Hai ca đỏ cùng báo `PermissionError` trên `pr9001-thu-provenance/danh-gia-gate-output-44669622916.txt`.

### 6. Windows, CI và hậu merge

**Windows M3 chốt `required`.**

1. Bước 1 không khớp làn lưu trữ M8.
2. Bước 2 khớp `.claude/dev/**` của diff mã. Diff đặc tả riêng cũng khớp qua `chay2.sh`. Dừng tại bước 2.

Classifier thực tế trả `required` cho cả hai diff. `_cham_m9` trả `True` cho diff mã và `False` cho diff đặc tả. Áp dụng lời miễn Windows và full mutant theo điều kiện D1-F1.

N4 đúng giai đoạn sau push. Fixture K2 với `failed`, `skipped`, vắng job hoặc sai SHA đều rc 12.

Dẫn nguồn hậu merge ở dòng 104–105 phù hợp ADR-0060 M8–M9, ADR-0073 mục 6 và protocol §10.2.3. Fixture `kiem-dong-wp` trả rc 0 với CI master success, rc 12 với failure, skipped, not_measured hoặc thiếu lần duyệt chủ kho. Không sử dụng miễn CI hậu merge.

### 7. Tình trạng bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | N1 dựng thử, N2 6/6, N3 4/4, sáu lượt ca riêng đúng kỳ vọng, Ruff, kiểm lịch sử, kiểm verdict |
| `failed` | Phản chứng D1-F5 và D1-F6 chứng minh tiêu chí nhận sai kết quả. Các lần thử ban đầu trong sandbox bị chặn bởi capability hoặc tiền kiểm |
| `skipped` | Không có lượt N2/N3 yêu cầu nào bị bỏ qua |
| `not_run` | Windows, full mutant audit, selftest toàn kho, CI PR thật, CI master thật, merge, deploy, LIVE |
| `not_measured` | Model và effort thực phục vụ chưa có kết quả launcher cuối phiên, effective write set cuối của lease, kiểm nghiệm trên H thật, tiền kiểm `.tmp` lịch sử không có trong Git |

Ruff 0.17.8, `python3 -B -m ruff check --no-cache --select F` trên ba tệp của base và bản thử đều rc 0, `cmp` rc 0. Hợp đồng `loi_ruff_ci` trả 3 phép kiểm, danh sách lỗi rỗng.

Đã dùng quyền ngoài sandbox được phép để đo `capsh` và đối chiếu remote. Tổng cộng 19 lượt đo độc lập có lệnh, tree, rc, thời lượng và băm log trong `/tmp/wp2123-d1/measured.tsv`.

Đã dọn 22 clone tạm và 164 thư mục fixture xác định thuộc lượt này. Kiểm cuối `lexists(/tmp/.git) = False`. HEAD, tree, băm index và băm nội dung checkout không đổi. Không sửa repository, không đăng GitHub.

## BẢN GHI VERDICT_LOP

Tệp `/tmp/wp2123-d1/dac_ta-1.json`

SHA256 `c913d4fa288567c96fea5fd941637412353fe58c8382c08b1568807f2a292bf8`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d1/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2123 dac_ta-1 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
