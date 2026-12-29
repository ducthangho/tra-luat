# REVIEW ĐẶC TẢ wp2123 — lượt 3

**Đề nghị sửa trước khi đóng băng.** Còn một finding P2 thuộc lớp `hop-dong-packet-thieu-mission`. Tỷ lệ hội tụ lượt 2 → 3 là **50%**.

Bản thử đạt 10/10 lượt N2. Cả bốn đột biến N3 đều bị bắt đúng nguyên nhân. Bảng kết quả ở §5 đã giải quyết D1-F6.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2123-spec-r1` |
| `reviewed_sha` | `aeff0807fe2068ac58edb535ee97baa1476eac5f` |
| Tree | `2a999598ede90eebdebdd13edbe99dc31d8325b9` |
| Base nghiệm thu | `dca610b493d14eb56a55e90ce6ac8d00e0b03112` |
| Spec blob | `5b1e7c1f1fd0669877196e8545d335f9f12d7c05` |
| SHA-256 đặc tả | `44a023d18aeee41042d32a45bb5e232e1e27756fb8bf066e331622fc3ba0065b` |
| Revision | 3, `proposed`, chưa có generation và lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `e3f8e3abc081496b950257f1a6a7d7f0` |
| Trục review | Spec, Standards/Security |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản checkout khớp.

`origin/master` thực tế là `5cba795b41b7d0503b3f068064308a2226194e4a`. `HEAD~5` và merge-base vẫn đúng base được giao. Tôi giữ nguyên đối tượng review và đo riêng ảnh hưởng của master mới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `8c1ab30f9c3a894854848c733db8adb45ac1976f`, SHA-256 đặc tả `76562a963deb42e49d8bb04944b3615edc5ec06695d57449c81b258285c7ff6d`.

Đã kiểm băm stdout, JSON, bản chiếu GitHub và chạy lại `kiem-verdict` cho lượt 2.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F2 | **VÁ HỜ** | §6 bước 2 đã đúng ADR-0067 QĐ2. YAML đủ 13 khóa, Mission #2170 có thật. Tuy nhiên §1 vẫn loại giá trị năm trường phái sinh khỏi `spec_hash`. Thay riêng từng trường trong lease thử, K1 đều nhận cùng băm. |
| D1-F6 | **ĐÃ VÁ THẬT** | Bốn lượt `--mot-ca` dương đều rc 0 và đúng một byte `0a`. Hai lượt S3 âm đều rc 4, đúng ID và đường dẫn. Trọn bộ đạt 85/85 và 247/247. Wave C và S3 trọn bộ đỏ đều bị loại đúng theo §5. |

### Hội tụ theo protocol §12

- U gồm hai lớp mở ở lượt 2.
- F gồm `dong-ky-vong-duong`.
- `|F| / |U| = 1/2 = 50%`.
- Không có lớp mới hoặc lớp đã đóng bị mở lại.

Hai chuyển tiếp gần nhất là 75% và 50%. Chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

### Kiểm mục sổ lượt 2 theo ADR-0069 Q6

Đã đọc trực tiếp [bản chiếu verdict lượt 2](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8196585109) và [mục sổ xét lại cách làm lượt 2](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8196593509).

| Điều kiện | Kết quả |
|---|---|
| Thân YAML, đúng 12 khóa, kiểu dữ liệu và nháy kép hai băm | Đạt |
| Packet, revision, SHA và spec SHA-256 | Khớp lượt 2 |
| `can_cu` có vai `review` | Đúng URL verdict |
| `kiem_e` | Đủ E1–E5, đều `khong` |
| `phep_do` | `lop=dong-ky-vong-duong loai=dac_ta luot=2` |
| Thời gian verdict lượt 2 | `2026-12-29T18:59:35Z` |
| Thời gian tạo và cập nhật mục sổ | Cùng `2026-12-29T19:03:19Z` |
| Thời gian verdict lượt 3 | `2026-12-29T19:15:21Z` |
| Comment bác quyết định | Không có trong cả bốn comment trên Issue |

Băm stdout lượt 2 khớp `b465914a05ac8fe636fce98b3888fb2996c8b700404b7459ae3e974c58bd468e`. Băm JSON khớp `57955274f2c3790a4c104542a0dce8a8486f0ab98760fb0ff67192fd1bc472a1`.

Bảy đối chứng sửa thời gian, sửa comment, bỏ nháy kép, đổi lượt, thêm `bac:` và đổi rc thành boolean đều bị phép kiểm độc lập bác.

**Mục sổ lượt 2 hợp lệ theo Q6**, neo đúng lần xuất hiện thứ tư của `dong-ky-vong-duong`.

## FINDINGS

### D1-F2 — P2 — `hop-dong-packet-thieu-mission`

**Vị trí** `ops/specs/wp2123.md:20–50,157–160,178–179`, đối chiếu `docs/PROTOCOL_DA_PHIEN.md:248–261,495–503` và `.claude/dev/packet_loop.py:3619–3670,3994–4006`.

R3 đã sửa đúng thứ tự đóng băng tại §6. Khi Mission đã được duyệt hướng và review độc lập approve, người soạn đóng băng, ghi mục sổ `dong_bang_dac_ta`. Hàng *Duyệt băm đặc tả* của ADR-0067 có hiệu lực từ khi ADR này land. Không cần xin duyệt băm riêng khi đủ điều kiện QĐ2 và không chạm E3–E5.

Điểm còn mở là phạm vi của băm đóng băng.

R3 quy định `spec_hash` bằng SHA-256 của blob đặc tả đã được review, đồng thời quy định năm trường phái sinh chỉ được ghi vào lease, không chép vào blob ấy.

Protocol §3.2 yêu cầu năm trường này cùng nằm trong `spec_hash`.

| Trường phái sinh | Giá trị có trong blob r3 | Đổi riêng trong lease thử |
|---|---|---|
| `change_policy_sha` | Không | K1 nhận |
| `effective_write_set` | Không | K1 nhận |
| `required_checks` | Không | K1 nhận |
| `land_obligations` | Không | K1 nhận |
| `effective_review_class` | Không | K1 nhận |

Việc quy định lease mất hiệu lực khi tính lại thấy khác giúp phát hiện sai lệch nếu phép đối chiếu ấy được thực hiện. Tuy nhiên, cùng một `spec_hash` hiện vẫn có thể đi với nhiều bộ giá trị phái sinh khác nhau.

#### Bằng chứng tự đo

Đã chạy lại bảy nhóm phép thử hợp đồng của D1-F2, dùng `_spec_merge`, `_kiem_spec_ref` và fixture `_c1106` chạy CLI `kiem-merge` trên kho Git tạm.

| Phép thử | Kết quả |
|---|---|
| 1. Parse YAML §1 | 13 khóa, đủ tập khóa tối thiểu |
| 2. Mission Issue | [#2170](https://github.com/ducthangho/tra-luat/issues/2170) đang `proposed`, chưa có `plan_hash` |
| 3. `spec_ref` ghim OID r3, băm đúng | rc 0 |
| 4. `spec_hash` trong lease bằng null | rc 12, K1 |
| 5. Băm sai hoặc revision sai | rc 12 / 12, K1 |
| 6. Thay riêng `effective_write_set` | rc 0 |
| 7. Thay riêng `mission_issue` | rc 0 |

Đo bổ sung bốn trường phái sinh còn lại đều cho rc 0 khi thay riêng trong lease. Sai `spec_sha256_required` hoặc dùng OID r2 với băm r3 đều bị `_spec_merge` bác.

Đối chứng A/B trên blob giả lập chứa giá trị năm trường phái sinh, với cùng mã K1 hiện hành, cho kết quả sau.

- Blob ban đầu và băm đúng được nhận.
- Đổi riêng từng trường rồi giữ băm cũ bị bác 5/5.
- Băm của từng blob mới khác băm ban đầu.

Đây là phép thử khả năng ràng buộc bằng byte của K1. Các giá trị giả lập không phải closure có thẩm quyền của Dispatcher.

#### Đề xuất sửa

1. Sửa §1 và phần liên quan đến đổi base tại §7, nơi định nghĩa phạm vi đóng băng.
2. Dispatcher tính năm trường phái sinh từ policy và phạm vi thực, ghi các giá trị vào nguồn đặc tả sẽ được review và đóng băng. Giữ băm của toàn bộ blob ở bên ngoài để tránh tự tham chiếu.
3. So khớp đặc tả, lease và kết quả tính lại từ policy trước khi cấp quyền ghi. Closure thay đổi thì xử lý revision, generation và review theo §3.2, §5.
4. Giữ đường QĐ2 đã sửa đúng tại §6.

**Phép kiểm đóng lớp** phải bao gồm thay riêng từng giá trị phái sinh, đổi Mission, đổi policy làm closure thay đổi, sai revision và sai băm. Bản đóng băng phải phát hiện được từng sai lệch theo đúng cơ chế tương ứng.

**Rủi ro khi vá** là vô tình tạo vòng băm tự tham chiếu, cho người soạn tự khai trường thuộc quyền Dispatcher, hoặc dùng lại verdict của blob trước khi bổ sung trường phái sinh.

Không đề xuất sửa mã cổng K1 trong packet ba tệp test này.

### Kết quả kiểm riêng D1-F6

Không còn finding mở ở lớp này.

Bảng §5 dòng 114–119 xác định được kết quả khi áp cùng lệnh thực tế và các điều kiện cụ thể của N2, N3.

| Loại lượt | Điều kiện đã xác minh |
|---|---|
| Trọn bộ trên H | rc 0, dòng tổng cuối đúng, thêm hai dòng số đếm bắt buộc đối với `gate_output` |
| `--mot-ca` trên H | rc 0 và đúng một byte `0a` |
| `--mot-ca` trên S3 | rc 4, đúng ID, `PermissionError` và hậu tố đường dẫn |
| Trọn bộ trên S1, S4a, S4b | rc khác 0 và đúng chữ ký riêng của từng đột biến |

Điều kiện rc 4 của S3 là trường hợp cụ thể của yêu cầu rc khác 0 trong N3. Các dòng số đếm N2 vẫn bắt buộc khi đọc bảng chung.

Bốn log một byte không tự chứng minh ID ca đã chạy. Việc đối chiếu lệnh thực với ID và cặp `.rc`/`.log` của chính lượt đó vẫn cần thiết. R3 đã quy định các dữ kiện tương ứng.

## BẢNG LỚP

Nguồn kế thừa là bốn verdict tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Nguồn wp2123 lượt 1, 2, 3 lần lượt là `22aff5d`, `8c1ab30`, `aeff080`, với OID đầy đủ đã xác minh ở trên hoặc trong lịch sử Git.

### Tám lớp kế thừa

| `class_slug` | Lượt wp2046 | Tái diễn lượt 3 | Finding, cách xử lý và phép kiểm |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | 1,2,3,4 | Không | §5 giữ CI master, không dùng miễn hậu merge. |
| `dot-bien-khong-khoa-diem-thay` | 1,2,3 | Không | Bốn điểm thay duy nhất, mỗi mutant +1/−1. |
| `goc-tam-lam-do-gia-launcher` | 1,2 | Không | Tiền kiểm phát hiện `.git` ở tổ tiên và trả `KHONG_DO_DUOC`. |
| `mien-thieu-dieu-kien-ghi-ho` | 1,2 | Không | D1-F1 vẫn đóng. §6 giữ xác nhận mới neo H, điều kiện ghi hộ, đọc ngược và phân biệt `failed`. |
| `dong-ky-vong-duong` | 2,3 | **Không** | D1-F6 đóng. Bốn loại lượt, N2/N3 và đối chứng log đều phân biệt đúng. |
| `doi-base-bo-sot-dau-vao` | 1,4 | Không | Dựng lại T(H) trên hai base. Ba tệp đầu vào không đổi. |
| `doi-chieu-thieu-dinh-danh-luot-do` | 1,4 | Không | 24/24 khóa hiện vật khớp. 17 lượt tự đo có lệnh, tree, rc, thời lượng và băm. |
| `lich-do-khong-phan-tang` | 1,4 | Không | D1-F4 vẫn đóng. Lịch trước và sau approve mã không đổi, đúng đường thường ADR-0072. |

### Các lớp khác đã xét

| `class_slug` | Nguồn | Trạng thái, cách xử lý và phép kiểm |
|---|---|---|
| `hop-dong-packet-thieu-mission` | wp2123 L1,2,3 | **D1-F2, P2 mở.** Đưa giá trị phái sinh vào phạm vi băm. Đối chứng thay riêng 5/5 trường. |
| `audit-ghi-ho` | wp2123 L1 | D1-F3 vẫn đóng. K4 model và M7 tách riêng, không dùng ghi hộ thay audit. |
| `tong-so-khong-chung-minh-ca-dich` | wp2046 L1, wp2123 L1 | D1-F5 vẫn đóng. Ma trận năm chữ ký chỉ nhận đúng từng lượt. |
| `mo-ta-sai-co-che-chep` | wp2046 L1, wp2123 L1 | D1-F8 vẫn đóng. M1 giữ điều kiện umask và đích tồn tại. |
| `lich-su-lop` | wp2046 L4, wp2123 L1 | D1-F7 vẫn đóng. Đếm lại sáu JSON lịch sử và chuỗi kế thừa. |
| `khoang-trang-trong-diff-thu` | wp2046 L1 | `diff --check` và so byte diff đạt. |
| `ruff-delta` | wp2046 L2 | Ruff base và bản thử cùng rc 0 trên ba tệp. |
| `tra-rc-tsv-khong-khop-khoa` | wp2046 L3 | 24 khóa duy nhất, đủ 24 cặp `.rc`/`.log`. |
| `muc-so-khong-dung-khuon` | wp2046 L4 | Hai mục sổ wp2123 đều đạt Q6 tại thời điểm đọc. |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | wp2123 L2,3 | Không finding trong M1. Quét 10 câu chép, tự đo N2/N3. |
| `oid-land-va-tran` | wp2123 L2,3 | OID ADR-0053, ADR-0055 hợp lệ. Có dòng khai ADR-0069. |
| `pham-vi-va-phan-vai` | wp2123 L2,3 | Ba đường dẫn, classifier sensitive, giữ phân vai AG/Codex. |
| `phan-loai-windows-m9` | wp2123 L2,3 | Phân loại theo M3, M9 trên cả hai cây thử. |

**Tổng cộng 21 lớp đã xét, một lớp mở, một finding P2.** Không có P0, P1 hoặc P3 mở.

### Điểm dừng theo ADR-0069

`hop-dong-packet-thieu-mission` xuất hiện lần thứ ba trong wp2123. Theo Q4 và Q6, cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt này.

```text
lop=hop-dong-packet-thieu-mission loai=dac_ta luot=3
```

`dong-ky-vong-duong` giữ lịch sử bốn lần xuất hiện, không phát sinh lần thứ năm.

R3 đã sử dụng revision thứ ba được review theo Q2. Finding P2 còn mở đòi đổi nội dung đặc tả, nên không tiếp tục bằng một revision thông thường.

Áp Q3:

- Chỉ dùng revision thứ tư nếu thật sự thu hẹp, bỏ ít nhất một mục tiêu và không thêm mục tiêu.
- Nếu giữ nguyên toàn bộ mục tiêu hiện tại thì tách sang packet kế nhiệm.
- Giữ lịch sử lớp, ghi quyết định lựa chọn đường ra theo ADR-0067. Không tự nâng trần.

Tôi không đăng mục sổ hoặc thực hiện chuyển trạng thái.

## TỰ ĐO

### 1. Định danh và phạm vi

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD~5` | 0 | Khớp head, tree và base |
| `git merge-base HEAD origin/master` | 0 | `dca610b…` |
| `git show HEAD:ops/specs/wp2123.md \| sha256sum` | 0 | Khớp băm được giao |
| `sha256sum ops/specs/wp2123.md` | 0 | Khớp blob Git |
| `git diff --check HEAD~5 HEAD` | 0 | Sạch |
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git ls-remote --heads origin` | 128 rồi 0 | Sandbox chặn mạng lần đầu, đo lại được 199 ref |
| Bare clone riêng và so toàn bộ ref với máy chủ | 0 | 199/199 khớp |
| `ops/lease_publish.py ai-dang-giu` | 12 rồi 0 × 3 | Ba tệp đều `NGƯỜI_GIỮ 0` sau khi tiền kiểm mạng chạy được |
| `_tinh_lop_tu_write_set` | 0 | Từng đường dẫn và cả nhóm đều `sensitive` |
| OID ADR-0053 và ADR-0055 | 0/128/0 mỗi OID | Có tại commit, vắng ở parent, thuộc first-parent master |
| `kiem-verdict` lịch sử | 0 × 6 | Bốn JSON wp2046 và hai JSON wp2123 hợp lệ |

Cache ban đầu có 298 ref. Bản sao riêng được dùng để đối chiếu 199 ref hiện hành, giữ nguyên checkout review.

### 2. N1 — dựng cây thử

Môi trường Linux, UID 0, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, umask `0022`.

```bash
git clone --no-hardlinks -n "$SRC" "$CLONE"
git config core.abbrev 7
git checkout --detach "$BASE"
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
git diff --cached --check
git diff --cached --numstat
git diff --cached -U1 | cmp - "$DO/ban-thu.diff"
```

Các lệnh dựng cây và đối chiếu byte đều rc 0.

| Base | T(H) | Diff |
|---|---|---|
| `dca610b…` | `921ebaa80583f0b73be51b6b72767b648fdd5f2d` | Ba tệp, +4/−4 |
| `5cba795…` | `c659d4329307b3150ba8de9e1617425e2ef672ca` | Ba tệp, +4/−4 |

Hai base chỉ khác `ops/don_rac.py` và `ops/don_rac_test.py`.

Quét AST cho kết quả 10 câu chép, đúng bốn câu thay tại các dòng 340, 485, 685 và 687.

Chưa có H thật của Executor để xác nhận đẳng thức N1 chính thức.

### 3. N2 — mười lượt dương

Mỗi lượt sử dụng clone mới dưới `/tmp/wp2123-d3`. `$DO` trỏ tuyệt đối tới thư mục hiện vật của checkout review.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test>
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test> --mot-ca <ID>
```

Chỉ áp dụng `chmod` cho bản `ro`. Đọc rc test từ trường thứ ba của `.rc`.

| Bộ hoặc ca | `ro` rc / giây | `rw` rc / giây | Kết quả |
|---|---:|---:|---|
| idiom | 0 / 16,5 | 0 / 16,8 | 7/7, bỏ qua 0, 9 đột biến, `TỔNG: ĐẠT` |
| canh | 0 / 24,1 | 0 / 25,4 | 55/55, 122/122, `TONG: DAT` |
| a123 | 0 / 1,7 | 0 / 2,1 | Một byte `0a` |
| w14 | 0 / 1,2 | 0 / 1,3 | Một byte `0a` |
| gate trọn bộ | 0 / 453,6 | 0 / 458,3 | 85/85, 247/247, `TONG: DAT` |

Cả 10 log khớp từng byte với hiện vật tương ứng được giao.

SHA-256 chung của bốn log một byte là `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b`.

SHA-256 chung của hai log gate trọn bộ là `095d0af1103a7e304dcbdd7689f3e83039d7debcecafca64326663e91d1b6cc3`.

**N2 đạt 10/10 trên bản thử.**

### 4. N3 — bốn đột biến

Từng mutant hoàn nguyên đúng một câu, khớp duy nhất, diff +1/−1 so với cây thử.

| Đột biến | Tree | rc test | Chữ ký tự đo |
|---|---|---:|---|
| S1 | `18a57d3e77fbde4efcc7e85721b20a9851d8617b` | 1 | Dòng 420, `p.write_text` trên `cross-review/SKILL.md` |
| S3 | `b24059753b5969ff603d973980e74d3c0c8eca36` | 4 / 4 | Đúng hai ID, `PermissionError`, đúng hậu tố tệp provenance |
| S4a | `deef5efc57bed2758c90ae7c4e8d0e5f84a70705` | 1 | Dòng 687, `shutil.copyfile` trên YAML |
| S4b | `852576dde4fe93b066c025e3e5370bdef473b4bb` | 1 | Dòng 689, `write_text` trên YAML |

Đối chiếu chéo ma trận 5 × 5 chữ ký. Mỗi lượt âm chỉ khớp chữ ký của chính nó.

Các đối chứng đổi rc, tráo ID, thiếu tệp, sai bản, sai nhãn và sai định dạng log đều bị bác.

**N3 đạt 4/4 đột biến, tương ứng năm lượt âm.**

### 5. Ba đối chứng log D1-F6

| Lượt | rc wrapper | rc test | Dòng tổng cuối | Đạt N2 trọn bộ |
|---|---:|---:|---|---|
| Bản thử trọn bộ | 0 | 0 | `TONG: DAT` | Có |
| `--wave-c` | 0 | 0 | `TONG: DAT` | Không, chỉ 16/16 và 17/17 |
| S3 trọn bộ | 0 | 1 | `TONG: DO` | Không, 83/85 và 239/247 |

Wave C mất 31,0 giây. S3 trọn bộ mất 441,7 giây, có `TONG: DAT` trung gian.

Thử bỏ riêng từng dòng số đếm bắt buộc khỏi log trọn bộ hoặc thêm dòng tổng đỏ ở cuối đều bị phép kiểm bác.

Tiền kiểm trong sandbox có `/tmp/.git` trả wrapper rc 3 và `KHONG_DO_DUOC`. Các lượt chính chạy trong môi trường đã được cấp quyền, hạ đủ ba capability DAC và có kết quả tiền kiểm `/tmp []`.

### 6. Hợp đồng, lịch sử và kiểm tra bổ sung

| Phép đo | rc | Kết quả |
|---|---:|---|
| `python3 -B /tmp/wp2123-d3/contract.py` | 0 | Tái hiện D1-F2, kiểm classifier và OID |
| `python3 -B /tmp/wp2123-d3/testcli.py` | 0 | Fixture CLI xác nhận các kết quả K1 nêu trên |
| `python3 -B /tmp/wp2123-d3/closure.py` | 0 | Năm đối chứng đổi byte đều làm băm cũ bị bác |
| `python3 -B /tmp/wp2123-d3/history.py` | 0 | Lịch sử lớp, bản chiếu GitHub và Q6 hợp lệ |
| `python3 -B /tmp/wp2123-d3/logcheck.py final` | 0 | N2 10 lượt, N3 5 lượt, hai đối chứng bổ sung |
| `loi_ruff_ci()` | 0 | Ba phép kiểm hợp đồng, danh sách lỗi rỗng |
| `python3 -B -m ruff check --no-cache --select F` | 0 / 0 | Ruff 0.17.8, ba tệp trên base và bản thử |

Các script trong `/tmp` là phép đo độc lập của reviewer. Không bổ sung chúng vào tiêu chí nghiệm thu của packet.

### 7. Windows — chốt theo đúng thứ tự ADR-0060 M3

| Phạm vi | Bước đầu tiên khớp | Kết luận |
|---|---|---|
| Diff mã ba tệp | Bước 2, `.claude/dev/**` | `required` |
| Toàn nhánh đặc tả từ base | Bước 2, `chay2.sh` | `required` |
| Riêng delta r3 so với `5bd2429` | Bước 3, chỉ Markdown | `not_required` |

Cả ba phạm vi đều không thuộc làn lưu trữ M8 ở bước 1. `_phan_loai_windows` trả đúng các kết quả trên.

`_cham_m9` trả `True` cho diff mã và `False` cho nhánh đặc tả. Phân loại G5 trên cả hai cây thử đều là `khong_giam`.

Giữ nguyên đường miễn Windows và `full_mutant_audit` của §6, khi có xác nhận đúng H và đủ điều kiện. Không mở rộng sang K2, bảo vệ nhánh hoặc CI hậu merge.

### 8. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Dựng N1 thử, N2 10/10, N3 4/4, kiểm chéo chữ ký, đối chứng log, 24/24 khóa hiện vật, Q6, lịch sử lớp, Ruff và validator |
| `failed` | Đối chiếu phạm vi `spec_hash` với protocol §3.2 tại D1-F2 |
| `skipped` | Không bỏ qua lượt N2/N3 nào trong phạm vi yêu cầu |
| `not_run` | Windows, full mutant audit, selftest toàn kho, CI PR thật, CI master thật, merge, deploy, LIVE |
| `not_measured` | H thật của Executor, closure cuối của Dispatcher, model và effort thực sự phục vụ theo receipt cuối phiên |

Sandbox thực tế là `workspace-write`. Các phép cần `capsh` và đọc remote được thực hiện ngoài sandbox sau khi cấp quyền.

Bảng 17 lượt đo lưu tại `/tmp/wp2123-d3/measured.tsv`, SHA-256 `8a83fa68f1a69b674c1643dad7006f98612954494dc04233322587090686db3c`.

Đã dọn toàn bộ clone tạm. Kiểm ngoài sandbox xác nhận `lexists(/tmp/.git) = False`.

Snapshot đầu và cuối khớp HEAD, tree, diff, index và băm nội dung checkout quan sát được. Snapshot chỉ chứng minh không có delta tại hai mốc. Không sửa repository, không đăng GitHub.

## BẢN GHI VERDICT_LOP

Tệp `/tmp/wp2123-d3/dac_ta-3.json`

SHA-256 `18553d3c48bb8d086b89760e3d78afbe4644b5a07fd2291b30957a9e7b3d3628`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d3/dac_ta-3.json --truoc ops/specs/wp2123/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2123 dac_ta-3 ket_luan=changes_requested
rc 0
```

Bản ghi giữ nguyên ID và `class_slug` của hai finding lượt trước. `bang_lop` trong JSON có đúng hai lớp theo ràng buộc Q5. Bảng review đầy đủ gồm 21 lớp đã trình bày ở trên.

KET_LUAN: request_changes
