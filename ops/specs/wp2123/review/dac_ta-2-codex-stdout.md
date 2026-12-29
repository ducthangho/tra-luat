# REVIEW ĐẶC TẢ wp2123 — lượt 2

**Đề nghị sửa trước khi đóng băng.** Còn 2 finding P2 thuộc 2 lớp. Đã xác minh đóng 6/8 lớp của lượt trước, tỷ lệ hội tụ **75%**.

Bốn thay đổi M1 sửa đúng lỗi trong phạm vi thử nghiệm. Cả 10 lượt N2 chạy thành công. Bốn đột biến N3 đều bị bắt đúng nguyên nhân.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2123-spec-r1` |
| `reviewed_sha` | `8c1ab30f9c3a894854848c733db8adb45ac1976f` |
| Tree | `a29f4d0fb733b2e632308153104fad0289927d32` |
| Base | `dca610b493d14eb56a55e90ce6ac8d00e0b03112` |
| Spec blob | `78572ee1b04899d28bced69ea68b6b0ed712a3da` |
| SHA-256 đặc tả | `76562a963deb42e49d8bb04944b3615edc5ec06695d57449c81b258285c7ff6d` |
| Revision | 2, `proposed`, chưa có generation và lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `c9c3fac28c7c4176b75143e65750e2cd` |
| Trục review | Spec, Standards/Security |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản checkout khớp.

`origin/master` thực tế đã tiến tới `5cba795b41b7d0503b3f068064308a2226194e4a`. `HEAD~3` và merge-base vẫn đúng base được giao. Tôi giữ nguyên đối tượng review và đo riêng ảnh hưởng của master mới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `22aff5df315e9e319d79418772e6f2fb807ad9e5`, SHA-256 đặc tả `a62613c16532a922da4a277746f4ca07da7afdd6424d236cf69d8ede5ec2191f`.

Đã kiểm băm stdout, JSON, bản chiếu GitHub và chạy lại `kiem-verdict` cho lượt 1.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F1 | **ĐÃ VÁ THẬT** | Chạy lại sáu nhóm phản chứng K6/K7. Hai dòng miễn trần vẫn có thể qua cổng, nhưng r2 đã bổ sung điều kiện ngoài cổng, phân biệt `failed` và ghi `owner_waived`. |
| D1-F2 | **VÁ HỜ** | YAML đủ 13 khóa, Mission #2170 có thật. K1 nhận băm ngoài blob đúng và bác băm sai. Tuy nhiên, §6 vẫn đặt thêm điểm xin duyệt băm sau khi Mission đã được duyệt hướng. |
| D1-F3 | **ĐÃ VÁ THẬT** | Năm ca K4 cũ cho rc `0/12/12/12/12`. Đường model hợp lệ rc 0. Sai H, sai băm hoặc thiếu bằng chứng model đều rc 12. |
| D1-F4 | **ĐÃ VÁ THẬT** | Hai ca riêng mất 1,0–1,4 giây. Trọn bộ mất 475,8 và 477,2 giây. Lịch mới đặt đúng hai ca riêng trước approve mã và bộ nặng sau approve. |
| D1-F5 | **ĐÃ VÁ THẬT** | `umask 0300` làm cả bản thử và S4a đỏ tại dòng 684. Chữ ký mới bác cả hai. Năm lượt âm hợp lệ phân biệt được từng đột biến và ID ca. |
| D1-F6 | **VÁ SINH LỖI MỚI** | Đã phân biệt wrapper rc, Wave C và dòng tổng cuối. Bốn lượt `--mot-ca` dương mới đều rc 0 nhưng log chỉ gồm byte `0a`, không có dòng tổng theo câu chung ở §4–5. |
| D1-F7 | **ĐÃ VÁ THẬT** | Bốn JSON wp2046 hợp lệ. Đếm được 26 finding, 15 lớp, đúng tám lớp thừa kế. Chuỗi 3 → 4 → 5 đúng Q4. Mục sổ lượt 1 đạt Q6. |
| D1-F8 | **ĐÃ VÁ THẬT** | Nguồn `0444/0555` cho đích mới `0644/0600/0444` với ba umask tương ứng. Chép đè giữ mode `0640` của đích cũ. |

**Hội tụ theo protocol §12**

- U gồm 8 lớp mở ở lượt 1.
- F gồm 6 lớp đã xác minh đóng.
- `|F| / |U| = 6/8 = 75%`.
- Không có lớp mới hoặc lớp đã đóng ở lượt 1 bị mở lại.
- Hai lớp còn mở giữ nguyên ID và slug.

### Kiểm mục sổ theo ADR-0069 Q6

Đã đọc trực tiếp [bản chiếu verdict lượt 1](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8196032810) và [mục sổ xét lại cách làm](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8196048580).

| Điều kiện | Kết quả |
|---|---|
| Đúng 12 khóa, kiểu dữ liệu, dạng YAML và nháy kép của hai băm | Đạt |
| Packet, revision, SHA và spec SHA-256 | Khớp lượt 1 |
| `can_cu` có vai `review` | Đúng URL verdict |
| `kiem_e` | Đủ E1–E5, đều `khong` |
| `phep_do` | Đúng ba slug, cùng `dac_ta-1` |
| Thời gian verdict | `2026-12-29T18:37:18Z` |
| Thời gian tạo và cập nhật mục sổ | Cùng `2026-12-29T18:43:19Z` |
| Comment bác quyết định | Không có trong hai comment đọc được |

Bốn đối chứng sửa timestamp, thêm `bac:`, đổi lượt và bỏ nháy kép đều bị phép kiểm độc lập bác.

**Kết luận Q6 — mục sổ lượt 1 hợp lệ cho cả ba lớp.**

## FINDINGS

### D1-F2 — P2 — `hop-dong-packet-thieu-mission`

**Vị trí** `ops/specs/wp2123.md:20–29,140–145`.

[Mission #2170](https://github.com/ducthangho/tra-luat/issues/2170) đã tồn tại và ghi rõ `proposed`, chưa có `plan_hash`, chưa được duyệt và chưa cấp lease. Việc điền `mission_issue: 2170` có căn cứ.

Điểm còn mở nằm ở thứ tự đóng băng.

Bước 1 yêu cầu Mission đã được chủ kho duyệt hướng và chuyển `running`. Bước 2 lại quy định “gói này vẫn xin chủ kho duyệt băm”.

Theo ADR-0067 QĐ2 và hàng *Duyệt băm đặc tả* của bảng chuyển tiếp, khi Mission đã được duyệt hướng và review độc lập approve, người soạn đóng băng và ghi sổ. Điểm hỏi chủ kho còn lại thuộc E3, E4 hoặc E5. R2 loại trừ E4, E5 và chưa đưa ra căn cứ E3.

Protocol §12 cấm đặc tả tự thêm điểm hỏi ngoài danh sách đóng.

**Bằng chứng tự đo**

| Phép thử | Kết quả |
|---|---|
| Parse YAML §1 | 13 khóa, đủ tập khóa tối thiểu |
| Mission Issue | #2170, `proposed` |
| K1 với `spec_ref` ghim OID r2 và băm đúng | Nhận |
| `spec_hash` trong lease bằng null | Bác |
| Băm sai hoặc revision sai | Bác |
| Thay riêng `effective_write_set` trong lease | K1 vẫn nhận |
| Thay riêng `mission_issue` trong lease | K1 vẫn nhận |

`spec_hash: null` chấp nhận được ở bản nháp khi băm byte được giữ bên ngoài. Tuy nhiên, §3.2 yêu cầu năm trường phái sinh của Dispatcher cùng nằm trong hợp đồng đã băm. Phải phân biệt băm bản nháp được review với băm cuối nếu Dispatcher thay đổi bytes khi đóng băng.

**Gợi ý vá**

- Sửa §1 và §6 tại nơi quy định thứ tự đóng băng.
- Dẫn đường QĐ2 sau khi Mission được duyệt hướng và review độc lập approve. Ghi mục sổ `dong_bang_dac_ta`. Chỉ xin duyệt băm riêng khi có căn cứ E tương ứng.
- Khóa bằng hai ca đối chứng có và không có E3–E5. Đối chiếu hash, revision, closure và policy khi đóng băng.
- Tránh tạo vòng băm tự tham chiếu hoặc dùng lại verdict cho blob đã đổi sau review.

### D1-F6 — P2 — `dong-ky-vong-duong`

**Vị trí** `ops/specs/wp2123.md:91,100–104,109–113`, `ops/gate_output_doi_chieu_test.py:2514–2523,2895–2901`.

R2 đã giải quyết đúng ba vấn đề cũ về wrapper, Wave C và dòng tổng trung gian.

Tuy nhiên, dòng 91 vẫn khẳng định mỗi tiêu chí có kết quả gồm `rc` và một dòng tổng. Dòng 102–103 định nghĩa dòng tổng là dòng không rỗng cuối cùng của log. Bốn lượt N2 `--mot-ca` dương mới bổ sung không sinh ra dòng như vậy.

**Bằng chứng tự đo**

| Bản | Ca | rc test | Bytes log | Dòng không rỗng cuối |
|---|---|---:|---|---|
| `ro` | `a123` | 0 | `0a` | Không có |
| `ro` | `w14` | 0 | `0a` | Không có |
| `rw` | `a123` | 0 | `0a` | Không có |
| `rw` | `w14` | 0 | `0a` | Không có |

Bốn log tự đo khớp từng byte với bốn log tương ứng được giao. SHA-256 chung là `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b`.

Hành vi này xuất phát trực tiếp từ mã nguồn.

```python
return 0, ""
```

Sau đó `main()` gọi `print(dong)`. Ca đạt chỉ in ký tự xuống dòng.

Điều này tạo hai cách nhận kết quả trái nhau. Đọc riêng dòng 112 thì bốn lượt đạt bằng rc 0. Áp câu chung về dòng tổng thì cả bốn thiếu dấu dương được mô tả.

**Gợi ý vá**

- Sửa câu chung ở §4 và phần định nghĩa kết quả §5.
- Quy định riêng lượt `--mot-ca` dương bằng lệnh thực có đúng ID, trường rc thứ ba bằng 0 và log đúng hành vi của lệnh. Chỉ yêu cầu dòng tổng ở những lượt trọn bộ có in dòng tổng.
- Khóa bằng bốn log một byte, hai log S3 đỏ, Wave C và trọn bộ.
- Tránh chấp nhận log vắng, thiếu `.rc`, sai ID hoặc một lượt khác được gắn lại nhãn. Không cần dựng bộ tổng hợp mới.

## BẢNG LỚP

Nguồn kế thừa là bốn verdict tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Nguồn wp2123 lượt 1 và lượt 2 lần lượt là `22aff5df315e9e319d79418772e6f2fb807ad9e5` và `8c1ab30f9c3a894854848c733db8adb45ac1976f`.

### Tám lớp kế thừa

| `class_slug` | Lượt wp2046 | Tái diễn lượt này | Trạng thái, phép kiểm |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | 1,2,3,4 | Không | Không dùng miễn hậu merge. D2 bác CI đỏ, skipped và chưa đo. |
| `dot-bien-khong-khoa-diem-thay` | 1,2,3 | Không | Bốn điểm thay duy nhất, từng mutant +1/−1. |
| `goc-tam-lam-do-gia-launcher` | 1,2 | Không | Tiền kiểm phát hiện `.git` ở tổ tiên và trả `KHONG_DO_DUOC`. |
| `mien-thieu-dieu-kien-ghi-ho` | 1,2 | Không | D1-F1 đóng. Kiểm cả sáu nhóm waiver và readback fixture. |
| `dong-ky-vong-duong` | 2,3 | **Có, 3→4** | D1-F6, P2. Phân định đầu ra ca riêng và trọn bộ. |
| `doi-base-bo-sot-dau-vao` | 1,4 | Không | Dựng lại T(H) trên hai base. Write set không đổi. |
| `doi-chieu-thieu-dinh-danh-luot-do` | 1,4 | Không | 24/24 khóa `.rc` và log khớp. 19 lượt tự đo có lệnh và băm. |
| `lich-do-khong-phan-tang` | 1,4 | Không | D1-F4 đóng. Ca riêng trước approve mã, trọn bộ sau approve. |

### Các lớp khác đã xét

| `class_slug` | Lượt wp2046 | Trạng thái và phép kiểm |
|---|---|---|
| `hop-dong-packet-thieu-mission` | — | D1-F2, P2. Sửa đường đóng băng theo QĐ2 và xác minh hợp đồng cuối. |
| `audit-ghi-ho` | — | D1-F3 đóng. Năm ca K4 cũ và bốn ca model. |
| `tong-so-khong-chung-minh-ca-dich` | 1 | D1-F5 đóng. Đối chứng setup và tráo chữ ký đều bị bác. |
| `mo-ta-sai-co-che-chep` | 1 | D1-F8 đóng. Kiểm ba umask và chép đè đích hiện hữu. |
| `lich-su-lop` | 4 | D1-F7 đóng. Kiểm Q3–Q6, chuỗi 3/4/5 và comment GitHub. |
| `khoang-trang-trong-diff-thu` | 1 | Không finding. `diff --check` và so byte diff đạt. |
| `ruff-delta` | 2 | Không finding. Ruff base và bản thử cùng rc 0. |
| `tra-rc-tsv-khong-khop-khoa` | 3 | Không finding. 24 khóa duy nhất, đủ 24 cặp hiện vật. |
| `muc-so-khong-dung-khuon` | 4 | Không finding. Mục sổ đúng khuôn và thời gian Q6. |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không finding trong M1. Quét 10 câu chép, chạy N2/N3. |
| `oid-land-va-tran` | — | Không finding. Hai OID land hợp lệ, có dòng khai ADR-0069. |
| `pham-vi-va-phan-vai` | — | Không finding. Ba đường dẫn, phân công AG/Codex và giới hạn assurance. |
| `phan-loai-windows-m9` | — | Không finding. Windows required, M9 áp cho diff mã. |

**Tổng cộng 21 lớp đã xét, 2 lớp mở, 2 finding P2.**

### Điểm dừng và lịch sử lớp

`dong-ky-vong-duong` có hai lần kế thừa từ wp2046, thêm một lần tại wp2123 lượt 1 và một lần tại lượt 2.

Đây là lần thứ tư theo ADR-0069 Q4. Phiên điều phối cần dừng vá, xét lại cách làm và ghi mục sổ mới neo lượt này trước khi tiếp tục.

```text
lop=dong-ky-vong-duong loai=dac_ta luot=2
```

Mục sổ lượt 1 không thay được mục sổ lượt 2. Nếu lớp này xuất hiện thêm một lần, áp dụng dừng cứng và tách theo Q3 mục 2.

Chưa chạm ngưỡng dừng cứng theo tỷ lệ hội tụ. Theo hồ sơ quan sát được, r2 đã dùng 1/2 lời gọi review đặc tả và packet đã có 2/3 revision qua review.

## TỰ ĐO

### 1. Định danh và phạm vi

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD~3` | 0 | Khớp SHA, tree và base |
| `git merge-base HEAD origin/master` | 0 | Đúng `dca610b…` |
| `git show HEAD:ops/specs/wp2123.md \| sha256sum` | 0 | Khớp băm được giao |
| `sha256sum ops/specs/wp2123.md` | 0 | Khớp blob Git |
| `git diff --check HEAD~3 HEAD` | 0 | Sạch |
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git ls-remote --heads origin` | 128 rồi 0 | Sandbox chặn lần đầu, đo lại được 199 ref |
| Bare clone riêng đối chiếu ref máy chủ | 0 | `CACHE_TUOI 199` |
| `lease_publish.py ai-dang-giu` ba tệp | 0 × 3 | Cả ba `NGƯỜI_GIỮ 0` |
| Cùng lệnh với launcher và packet_loop test | 11 × 2 | Người giữ tương ứng wp2159 và wp2156 |
| `_tinh_lop_tu_write_set` | 0 | Từng đường dẫn và cả nhóm đều `sensitive` |
| OID ADR-0053 và ADR-0055 | 0/128/0 mỗi OID | Có tại commit, vắng ở parent, thuộc first-parent master |
| `kiem-verdict` bốn JSON wp2046 và JSON wp2123 lượt 1 | 0 × 5 | Hợp lệ |

Cache ban đầu có 298 ref, khác máy chủ. Tôi dựng bare clone độc lập để đo lại, giữ nguyên cache checkout review.

### 2. N1 — dựng cây thử

Môi trường Linux, UID 0, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, umask mặc định `0022`.

Mỗi lượt sử dụng clone riêng dưới `/tmp/wp2123-d2`. `$DO` trỏ tuyệt đối tới thư mục hiện vật của checkout review.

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

Các lệnh dựng cây và so byte đều rc 0.

| Base | T(H) | Diff |
|---|---|---|
| `dca610b…` | `921ebaa80583f0b73be51b6b72767b648fdd5f2d` | 3 tệp, +4/−4 |
| `5cba795…` | `c659d4329307b3150ba8de9e1617425e2ef672ca` | 3 tệp, +4/−4 |

Hai base chỉ khác `ops/don_rac.py` và `ops/don_rac_test.py`. Ba tệp write set giữ nguyên.

Đây là phép dựng cây thử. Chưa có H của Executor để xác nhận đẳng thức N1 chính thức.

### 3. M1 — hành vi chép tệp

Quét AST trên ba tệp cho 10 câu chép, trong đó đúng bốn câu thay đổi.

| Tệp | Số câu chép | Dòng thay |
|---|---:|---|
| `idiom_py_test.py` | 1 | 340 |
| `gate_output_doi_chieu_test.py` | 7 | 485 |
| `canh_do_lien_tiep_test.py` | 2 | 685, 687 |

Thử `copyfile` với hai mode nguồn và ba umask.

| Mode nguồn | Umask | Mode đích mới | Ghi tiếp |
|---|---|---|---|
| `0444`, `0555` | `0022` | `0644` | Được |
| `0444`, `0555` | `0077` | `0600` | Được |
| `0444`, `0555` | `0222` | `0444` | Bị từ chối |

Đích đã tồn tại mang mode `0640` giữ nguyên mode sau chép đè. Đối chứng `copytree` giữ đủ ba loại symlink đã thử và ghi vào bản sao không làm đổi nội dung nguồn.

### 4. N2 — mười lượt dương

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test>
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test> --mot-ca <ID>
```

Chỉ áp dụng `chmod` cho clone `ro`. Đọc rc test từ trường thứ ba của `.rc`.

| Bộ hoặc ca | `ro` rc / giây | `rw` rc / giây | Kết quả |
|---|---|---|---|
| idiom | 0 / 12,1 | 0 / 13,1 | 7/7, bỏ qua 0, 9 đột biến, `TỔNG: ĐẠT` |
| canh | 0 / 16,0 | 0 / 18,3 | 55/55, 122/122, 15 tự kiểm, `TONG: DAT` |
| a123 | 0 / 1,4 | 0 / 1,4 | Log một byte `0a` |
| w14 | 0 / 1,0 | 0 / 1,0 | Log một byte `0a` |
| gate trọn bộ | 0 / 475,8 | 0 / 477,2 | 85/85, 247/247, `TONG: DAT` |

Sáu log trọn bộ khớp từng byte với hiện vật được giao. Bốn ca riêng thực thi thành công, còn vấn đề diễn đạt nghiệm thu D1-F6.

### 5. N3 — bốn đột biến

Mỗi mutant hoàn nguyên đúng một câu M1, khớp duy nhất, diff +1/−1 so với cây thử.

| Mutant | Tree | rc test | Chữ ký tự đo |
|---|---|---:|---|
| S1 | `18a57d3e77fbde4efcc7e85721b20a9851d8617b` | 1 | Dòng 420, ghi `cross-review/SKILL.md` |
| S3 | `b24059753b5969ff603d973980e74d3c0c8eca36` | 4 và 4 | Hai ID đích, đúng hậu tố tệp provenance |
| S4a | `deef5efc57bed2758c90ae7c4e8d0e5f84a70705` | 1 | Dòng 687, `shutil.copyfile` |
| S4b | `852576dde4fe93b066c025e3e5370bdef473b4bb` | 1 | Dòng 689, `write_text` |

Năm chữ ký được kiểm chéo với cả năm lượt âm. Mỗi lượt chỉ khớp chữ ký của chính nó.

**Đối chứng setup**

| Cây, `umask 0300` | rc | Vị trí lỗi | N3 r2 |
|---|---:|---|---|
| Bản thử | 1 | `mkdir`, dòng 684 | Bác |
| S4a | 1 | `mkdir`, dòng 684 | Bác |

Các đối chứng đổi ID và đổi rc S3 cũng bị bác.

**N3 đạt 4/4 phép phản chứng trên bản thử.**

### 6. Ba đối chứng log D1-F6

| Lượt | rc wrapper | rc test | Dòng cuối | Đạt điều kiện trọn bộ |
|---|---:|---:|---|---|
| Bản thử trọn bộ | 0 | 0 | `TONG: DAT` | Có |
| `--wave-c` | 0 | 0 | `TONG: DAT` | Không, chỉ 16/16 và 17/17 |
| S3 trọn bộ | 0 | 1 | `TONG: DO` | Không, 83/85 và 239/247 |

S3 trọn bộ mất 469,5 giây và có một dòng `TONG: DAT` trung gian. Phép đọc dòng cuối của r2 loại đúng trường hợp này.

Gọi trực tiếp `chay2.sh` trả 126 do mode `100644`. Gọi qua Bash đúng như r2 hoạt động.

### 7. Sáu nhóm phản chứng miễn cổng D1-F1

Dùng fixture `_c1106` của `.claude/dev/packet_loop_test.py` trên các kho Git tạm.

| Tình huống | rc |
|---|---:|
| Thiếu dòng Windows hoặc dòng full mutant | 12 / 12 |
| Hai dòng miễn, thiếu thông tin bổ sung | 0 |
| Sai H hoặc sai người đăng | 12 / 12 |
| Hai dòng miễn, Windows đã failed | 0 |
| Hai dòng miễn, full mutant đã failed | 0 |
| Hai dòng miễn, K2 failed | 12 |

Đo thêm comment đủ trường cho rc 0. `mien_cong:` riêng K6, K7 hoặc cả hai cho rc 0 và in `MIỄN`. K2 skipped, vắng job hoặc sai SHA đều trả 12.

R2 đã bổ sung đúng phần đối chiếu thủ công của §10.2.3 đường E, ADR-0060 và ADR-0067. Lời miễn chung ngày 28-12 chưa đủ để tự áp cho H tương lai.

### 8. K4, M7 và hậu merge

| Fixture | rc |
|---|---:|
| Human audit hợp lệ | 0 |
| Thêm lời ghi hộ trước YAML audit | 12 |
| Chỉ có câu nguyên văn | 12 |
| Audit muộn trên candidate mới | 12 |
| Thiếu cả hai đường | 12 |
| Model run và stdout hợp lệ | 0 |
| Model thiếu kết quả | 12 |
| Model sai H | 12 |
| Model sai băm stdout | 12 |

`kiem-dong-wp` cho rc 0 với CI master success, rc 12 với failure, skipped, `not_measured` và thiếu lần duyệt M7.

Đường K4 model và M7 của r2 phù hợp với ADR-0063 và bảng chuyển tiếp ADR-0067. Khi thi công thật vẫn phải xác minh họ model của Executor Antigravity để xác định assurance `sensitive`.

### 9. Windows — chốt đúng thứ tự ADR-0060 M3

| Phạm vi | Bước đầu tiên khớp | Kết luận |
|---|---|---|
| Diff mã ba tệp | Bước 2, `.claude/dev/**` | `required` |
| Toàn nhánh đặc tả từ base | Bước 2, `chay2.sh` | `required` |
| Riêng delta revision 2 so với `41dec96` | Bước 3, hồ sơ thụ động | `not_required` |

Cả ba phạm vi đều không thuộc làn lưu trữ M8 ở bước 1. Classifier thực tế trả đúng ba kết quả trên.

`_cham_m9` trả `True` cho diff mã và `False` cho nhánh đặc tả. Phân loại G5 trên hai cây thử đều là `khong_giam`.

Giữ nguyên đường miễn Windows và full mutant theo §6. Không mở rộng sang K2, K2b, bảo vệ nhánh hoặc CI hậu merge.

### 10. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Dựng N1 thử, 10 lượt N2 ở mức thực thi, N3 4/4, kiểm chéo chữ ký, 24/24 khóa hiện vật, Q6, kiểm lịch sử, kiểm verdict |
| `failed` | Đối chiếu hợp đồng tại D1-F2 và D1-F6. Các mutant đỏ đúng kỳ vọng đã được tính riêng |
| `skipped` | Không có phép đo N2/N3 theo yêu cầu bị bỏ qua |
| `not_run` | Windows, full mutant audit, selftest toàn kho, CI PR thật, CI master thật, merge, deploy, LIVE |
| `not_measured` | H thật của Executor, closure cuối của Dispatcher, model và effort thực phục vụ theo receipt cuối phiên |

Ruff 0.17.8 chạy `python3 -B -m ruff check --no-cache --select F` trên cả ba tệp của base và bản thử đều rc 0. Hợp đồng `loi_ruff_ci` trả 3 phép kiểm, danh sách lỗi rỗng.

Sandbox thực tế `workspace-write`. Các phép cần `capsh` và đọc remote được chạy ngoài sandbox sau khi cấp quyền. Ba lượt đầu bị tiền kiểm `.git` ở tổ tiên chặn, đã giữ dấu `KHONG_DO_DUOC` và chạy lại trên clone mới khi điều kiện môi trường đạt.

Bảng 19 lượt đo độc lập lưu tại `/tmp/wp2123-d2/measured.tsv`, gồm lệnh, tree, rc, thời lượng và băm log.

Đã dọn toàn bộ clone tạm. Kiểm ngoài sandbox xác nhận `lexists(/tmp/.git) = False`. Snapshot đầu và cuối khớp HEAD, tree, diff, index và băm nội dung checkout, kể cả phần ignored quan sát được. Không sửa repository, không đăng GitHub.

## BẢN GHI VERDICT_LOP

Tệp `/tmp/wp2123-d2/dac_ta-2.json`

SHA-256 `57955274f2c3790a4c104542a0dce8a8486f0ab98760fb0ff67192fd1bc472a1`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d2/dac_ta-2.json --truoc ops/specs/wp2123/review/verdict_lop/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2123 dac_ta-2 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
