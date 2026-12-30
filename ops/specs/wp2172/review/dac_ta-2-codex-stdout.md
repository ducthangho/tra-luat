# REVIEW ĐẶC TẢ wp2172 — lượt 2

**Approve đặc tả r2.** Finding P2 duy nhất của lượt trước đã được vá thật. Không phát hiện finding mới. Tỷ lệ hội tụ đạt **100%**.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2172-spec-r1` |
| `reviewed_sha` | `0acde9e8325fa0477055a4abf2878204a8f735cd` |
| Tree | `1336cd3a471065c20ac5915c01e1ec46be839db1` |
| Base | `5cba795b41b7d0503b3f068064308a2226194e4a` |
| Spec blob | `085cedbc48e5a713e1c9c5aa6a20600737223ee0` |
| SHA-256 đặc tả | `5e70d5f18bd36cc53df03cb72bd56e57fce4890599bf2fb28d722e31b2807520` |
| Revision | 2, `proposed`, chưa có generation và lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `04897785eddb4c7b90b4f314c9c36ffb` |
| Trục review | Spec, Standards/Security |

Đã kiểm băm trước khi đọc. Blob tại OID được giao và bản checkout khớp từng byte.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là commit `c0edac808a98f05c3197f6b210e7632bdf6d534b`, SHA-256 đặc tả `7f841e955ed1d148bb83baeecf08f29bacaf42a4032829c44e02ae56e7d439eb`.

| Finding | Mức cũ | `class_slug` | Phân loại |
|---|---|---|---|
| D1-F2 | P2 | `hop-dong-packet-thieu-mission` | **ĐÃ VÁ THẬT** |

### D1-F2 — Nghĩa vụ nhả lease

Đã đối chiếu `ops/specs/wp2172.md:74–80,92–99,199–200` với ADR-0060 M8, ADR-0070 D1/D10, ADR-0073 mục 4–6 và protocol §13.1.

| Nghĩa vụ | Kết quả trên r2 |
|---|---|
| M8 và CI master | Ghi đủ bốn mốc, lease cuối và dẫn biên nhận nhả sớm nếu có |
| Thứ tự hậu merge | Đọc lại M8, dọn đợt 1 hoặc ghi `chuyen_lich`, xử lý lease cuối |
| Lease cuối chưa nhả | Rút cả hai trường hạn theo điều kiện công bố mục 4, dẫn quyền M7 |
| Lease cuối đã nhả sớm | Chỉ xác minh biên nhận và commit nhả, giữ nguyên hạn |
| Đã cấp generation mới | Xử lý lease cuối cùng |
| Dọn đợt 2 | Giữ điều kiện tạo tag, xóa ref và đọc lại D10 |
| Đóng WP | `kiem-dong-wp` rc 0 trước khi đóng |

Hai mốc kích hoạt ADR-0073 đều có trên first-parent của base.

- B — `fdc876c4e25f2018ad2d054db950a2f674f50a1e`
- C — `dbc536787ff2b379b513cbe2e358e7d3b5f20bd3`

Đã xác minh nội dung sửa INV-01 tại C.

### Chạy lại năm ca D5

```bash
python3 -B /tmp/wp2172-d1/d5_cli.py
```

Script rc 0. D2b đạt cả năm lượt.

| Ca kiểm | rc CLI | Kết quả |
|---|---:|---|
| Lease còn sống, rút hạn về giờ merge | 0 | Đạt |
| Lease đã nhả sớm, dẫn commit nhả cũ | 0 | Đạt |
| Nhả sớm rồi đặt lại hạn về giờ merge | 12 | D5 bác đúng `nha_lease` |
| Đã cấp lại, dẫn commit nhả generation cuối | 0 | Đạt |
| Đã cấp lại, dẫn commit generation trước | 12 | D5 bác đúng `nha_lease` |

Tôi chạy thêm fixture `/tmp/wp2172-d2/d5_r2.py` với revision 2, đúng bytes đặc tả và `spec_ref` ghim OID trong kho thử.

| Ca bổ sung | rc CLI |
|---|---:|
| Generation 2 cũng đã nhả sớm, dẫn đúng commit | 0 |
| Generation 2 đã nhả sớm, dẫn nhầm generation 1 | 12 |
| D10 dẫn M8 của Issue khác | 12 |

Fixture mở rộng rc 0, đủ 8/8 kết quả kỳ vọng. Đã kiểm trực tiếp hai trường hạn cùng giảm, bằng nhau, không muộn hơn giờ commit và `leased_at_utc` giữ nguyên.

Đây là phản chứng trên kho Git tạm. Chưa có giao dịch nhả lease thật của wp2172.

### Phạm vi băm

Chạy `python3 -B /tmp/wp2172-d2/k1.py`, rc 0, sử dụng fixture CLI `_c1106` và kiểm nguồn ghim OID của ADR-0063.

| Phép kiểm | rc CLI |
|---|---:|
| Blob r2 và băm đúng | 0 |
| Đổi riêng từng trường phái sinh, giữ băm cũ | 12 × 5 |
| Đổi riêng `mission_issue`, giữ băm cũ | 12 |

Cả năm trường phái sinh nằm trong phạm vi băm. Thay riêng câu bảo vệ lần nhả sớm trong `land_obligations` cũng khiến K1 bác băm cũ.

### Mục sổ lượt 1 — ADR-0069 Q6

Đã đọc trực tiếp [bản chiếu verdict lượt 1](https://github.com/ducthangho/tra-luat/issues/2172#issuecomment-8197517642) và [mục sổ xét lại cách làm](https://github.com/ducthangho/tra-luat/issues/2172#issuecomment-8197527354).

| Điều kiện | Kết quả |
|---|---|
| YAML, đúng 12 khóa, kiểu dữ liệu, nháy kép hai băm | Đạt |
| Packet, revision, SHA, SHA-256 | Khớp lượt 1 |
| `can_cu` | Đúng vai `review` và URL verdict |
| `kiem_e` | Đủ E1–E5, đều `khong` |
| `phep_do` | `lop=hop-dong-packet-thieu-mission loai=dac_ta luot=1` |
| Thời điểm verdict lượt 1 | `2026-12-29T19:33:24Z` |
| `created_at` và `updated_at` mục sổ | Cùng `2026-12-29T19:37:09Z` |
| Thời điểm verdict lượt 2 | `2026-12-29T19:46:49Z` |
| Comment `bac:` | Không có trong cả hai comment trên Issue |

**Q6 đạt 5/5.** Phép kiểm độc lập bác 9/9 đối chứng sai về kiểu, neo, thời gian, nội dung và hiệu lực.

Băm stdout và JSON lượt 1 khớp bản chiếu GitHub.

### Hội tụ lượt 1 → 2

- U gồm một lớp mở `hop-dong-packet-thieu-mission`.
- F gồm chính lớp ấy, đã xác minh đóng.
- **|F| / |U| = 1/1 = 100%.**
- Lớp mới 0, tái mở 0, chưa đo được để đóng lớp 0.

## FINDINGS

Không có finding mở trên r2.

| Mức | Số finding mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 0 |

## BẢNG LỚP

Nguồn lịch sử đã kiểm bằng `kiem-verdict` gồm bốn lượt wp2046 tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`, ba lượt wp2123 tại `6c970c2da9df0935e5a61492443a5601c37cd7eb` và lượt 1 wp2172 tại `c0edac808a98f05c3197f6b210e7632bdf6d534b`.

### Chín lớp kế thừa

Mỗi lớp bắt đầu wp2172 với hai lần xuất hiện theo ADR-0069 Q3.

| `class_slug` | Số lần tại wp2172 | Xuất hiện lượt 2 | Phép kiểm đóng lớp |
|---|---:|---|---|
| `mien-ci-hau-merge-thieu-neo` | 2 | Không | §5 giữ CI master và bốn mốc M8 |
| `dot-bien-khong-khoa-diem-thay` | 2 | Không | Bốn điểm thay duy nhất, mỗi mutant +1/−1 |
| `goc-tam-lam-do-gia-launcher` | 2 | Không | Tiền kiểm phát hiện `.git` tổ tiên, 13 lượt chính có `/tmp []` |
| `mien-thieu-dieu-kien-ghi-ho` | 2 | Không | §6 giữ xác nhận mới neo H và điều kiện ghi hộ |
| `dong-ky-vong-duong` | 2 | Không | Bốn lượt riêng dương đúng một byte `0a` |
| `doi-base-bo-sot-dau-vao` | 2 | Không | Ba tệp không đổi giữa hai base, T(H) khớp |
| `doi-chieu-thieu-dinh-danh-luot-do` | 2 | Không | 24 khóa hồ sơ và 13 khóa tự đo riêng biệt |
| `lich-do-khong-phan-tang` | 2 | Không | Lịch test tập trung và bộ nặng đúng ADR-0072 |
| `hop-dong-packet-thieu-mission` | 3 | Không | D1-F2 đóng bằng D5, K1 và đối chiếu ADR |

### Các lớp khác đã xét

| `class_slug` | Nguồn | Kết quả và phép kiểm |
|---|---|---|
| `audit-ghi-ho` | wp2123 L1 | K4 đi đường model, tách khỏi M7 |
| `tong-so-khong-chung-minh-ca-dich` | wp2046 L1, wp2123 L1 | Năm chữ ký âm khớp đúng ca, không khớp chéo |
| `mo-ta-sai-co-che-chep` | wp2046 L1, wp2123 L1 | M1 giữ điều kiện umask và đích đã tồn tại |
| `lich-su-lop` | wp2046 L4, wp2123 L1 | Đếm lại tám JSON, đúng chín lớp kế thừa |
| `khoang-trang-trong-diff-thu` | wp2046 L1 | `diff --check` và so byte diff đạt |
| `ruff-delta` | wp2046 L2 | Ba tệp trên base và bản thử đều rc 0 |
| `tra-rc-tsv-khong-khop-khoa` | wp2046 L3 | 24/24 khóa, đủ 48 tệp `.rc` và `.log` |
| `muc-so-khong-dung-khuon` | wp2046 L4 | Mục sổ lượt 1 đạt Q6 |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | wp2123 L2–3 | Quét 10 câu chép, bốn điểm sửa, N2/N3 đạt |
| `oid-land-va-tran` | wp2123 L2–3 | Hai OID land hợp lệ, dòng khai ADR-0069 đúng |
| `pham-vi-va-phan-vai` | wp2123 L2–3 | Ba đường dẫn exact, classifier sensitive, AG/Codex đúng vai dự kiến |
| `phan-loai-windows-m9` | wp2123 L2–3 | Đã chạy classifier M3 và M9 trên từng phạm vi |

**Tổng cộng 21 lớp đã xét, 0 lớp mở, 0 biểu hiện mở.** Không lớp nào phát sinh lần xuất hiện mới theo Q4.

wp2172 đã qua hai revision review đặc tả, mỗi revision một lời gọi Codex theo hồ sơ hiện có. Chưa chạm điều kiện dừng của ADR-0069.

## TỰ ĐO

Môi trường Linux x86_64, UID 0, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`, umask `0022`.

Sandbox thực tế `workspace-write`. Các phép cần mạng và `capsh` chạy ngoài sandbox sau khi được cấp quyền.

### 1. Định danh và phạm vi

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối |
| `git show HEAD:ops/specs/wp2172.md \| sha256sum` | 0 | Khớp băm được giao |
| `sha256sum ops/specs/wp2172.md` | 0 | Khớp blob Git |
| `git diff c0edac8 0acde9e -- ops/specs/wp2172.md` | 0 | Chỉ đổi định danh revision, nghĩa vụ land, nguồn, lịch sử và mục 7 |
| `git diff --check 5cba795 HEAD` | 0 | Sạch |
| `git diff --exit-code dca610b 5cba795 -- <ba tệp>` | 0 | Không đổi |
| So tree hai thư mục `do` | 0 | Cùng `bb600b399f82f430259894f05aa1fdeb6891ef73` |
| `git ls-remote --heads origin` | 0 | 201/201 cặp tên và OID khớp, chưa có nhánh wp2172 |
| `ai-dang-giu` | 0 × 6 | Ba tệp và ba prefix đều `NGƯỜI_GIỮ 0` |
| `kiem-verdict` lịch sử | 0 × 8 | Tám bản ghi hợp lệ |
| OID ADR-0053 và ADR-0055 | 0/128/0 mỗi OID | Có tại commit, vắng tại parent, thuộc first-parent master |

Đã đọc [Issue #2172](https://github.com/ducthangho/tra-luat/issues/2172), [Mission #2170](https://github.com/ducthangho/tra-luat/issues/2170) và [quyết định tách wp2123](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8197053055).

### 2. Hợp đồng phái sinh

`gh api repos/ducthangho/tra-luat/rulesets/20856202` trả rc 1 trong sandbox và rc 0 khi đọc lại ngoài sandbox.

- Ruleset `bao-ve-cong-dang-lease` đang `active`.
- `updated_at` khớp `2026-11-20T10:57:33.837Z`.
- Sáu context khớp nguyên văn, cùng `integration_id=15368`.
- Policy canonical vắng trên base, phù hợp `change_policy_sha: null`.
- YAML đủ 13 khóa hợp đồng và năm trường phái sinh.
- `_tinh_lop_tu_write_set` trả `sensitive` cho từng đường dẫn và cả nhóm.

### 3. N1 — Dựng cây thử

```bash
git clone --no-hardlinks -n -c core.abbrev=7 "$SRC" n1
git checkout --detach "$B"
git apply "$DO/ban-thu.diff"
git add -A
git diff --cached --check
git diff --cached --numstat
git write-tree
```

Các phép dựng cây và so diff đều rc 0.

| Thuộc tính | Kết quả |
|---|---|
| T(H) | `c659d4329307b3150ba8de9e1617425e2ef672ca` |
| Commit thử riêng | `e4279a8c04be2870a26a5ef7a101972dcc2f87ac` |
| Diff | Ba tệp, +4/−4 |
| So byte với `ban-thu.diff` | Khớp |

Lần tạo commit thử đầu gặp lỗi dịch vụ ký, rc 128. Tôi dùng commit không ký trong clone tạm để chạy phép đo.

### 4. N2 — Tám lượt tập trung

Mỗi lượt dùng một clone mới. `$DO` là đường dẫn tuyệt đối tới hiện vật của checkout review.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test>
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test> --mot-ca <ID>
```

Chỉ áp dụng `chmod` cho bản `ro`. Đọc mã thoát test từ trường thứ ba của `.rc`.

| Bộ hoặc ca | `ro` rc / giây | `rw` rc / giây | Bằng chứng |
|---|---:|---:|---|
| idiom | 0 / 13,9 | 0 / 14,0 | 7 ca, bỏ qua 0, 9 đột biến, `TỔNG: ĐẠT` |
| canh | 0 / 18,1 | 0 / 17,5 | 55/55, 122/122, `TONG: DAT` |
| a123 | 0 / 1,4 | 0 / 1,4 | Đúng một byte `0a` |
| w14 | 0 / 1,0 | 0 / 0,9 | Đúng một byte `0a` |

Tám log trùng từng byte với hồ sơ được giao.

Hai lượt trọn bộ `gate_output_doi_chieu_test.py` chưa chạy lại. Đã kiểm log được giao có 85/85 và 247/247 trên cả hai chế độ.

### 5. N3 — Bốn đột biến

| Đột biến | rc test | Chữ ký tự đo |
|---|---:|---|
| `m_s1` | 1 | Dòng 420, `p.write_text`, đúng `cross-review/SKILL.md` |
| `m_s3` a123 | 4 | Đúng ID và hậu tố đường dẫn provenance |
| `m_s3` w14 | 4 | Đúng ID và hậu tố đường dẫn provenance |
| `m_s4a` | 1 | Dòng 687, `shutil.copyfile` trên YAML |
| `m_s4b` | 1 | Dòng 689, `write_text` trên YAML |

Cả năm lượt đều phát sinh `PermissionError` đúng vị trí. Ma trận đối chiếu cho 5/5 khớp đích, 0/20 khớp chéo.

**N3 đạt 4/4 đột biến trên bản thử.**

Bảng 13 lượt đo nằm tại `/tmp/wp2172-d2/measured.tsv`, SHA-256 `156ce877400de13280bd8598cfec185f30d8ef7f69811edebaf972043fe934b6`.

### 6. Windows theo ADR-0060 M3 và M9

Đã chạy `_phan_loai_windows` và `_cham_m9`.

| Phạm vi | Bước đầu tiên khớp M3 | Windows | M9 |
|---|---|---|---|
| Toàn nhánh đặc tả từ base | Bước 2, `chay2.sh` | `required` | Không |
| Delta r1 → r2 | Bước 3, hồ sơ thụ động | `not_required` | Không |
| Riêng commit r2 | Bước 3, Markdown | `not_required` | Không |
| Diff mã ba tệp | Bước 2, `.claude/dev/**` | `required` | Có |

Các phạm vi đều không thuộc làn lưu trữ M8 ở bước 1.

Giữ đường miễn E của mục 6 cho Windows và `full_mutant_audit` khi có xác nhận đúng H và đủ điều kiện. Không yêu cầu thực hiện hai phép đo này trong lượt review đặc tả. CI hậu merge vẫn được giữ nguyên.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | D5, K1, Q6, N1 thử, N2 tập trung 8/8, N3 4/4, lịch sử lớp, ruleset, validator |
| `passed` | Ruff pin/probe `loi_ruff_ci()` rc 0, ba phép kiểm, danh sách lỗi rỗng |
| `passed` | Bare Ruff `--no-cache --select F` trên ba tệp base và bản thử, rc 0/0 |
| `failed` | Không có phép kiểm nội dung cuối cùng thất bại |
| `skipped` | Không có lượt bị bỏ qua trong 13 lượt tập trung |
| `not_run` | Hai lượt N2 trọn gate, Windows, full mutant audit, selftest toàn kho, CI PR, CI master, merge, deploy, LIVE |
| `not_measured` | H thật của Executor, closure tại thời điểm cấp lease, model và effort thực sự phục vụ theo receipt cuối phiên |

Tiền kiểm ban đầu trong sandbox trả rc 3 vì `/tmp/.git` là mount ảo, `capsh` trả rc 1. Các lượt chính thực hiện sau khi xác nhận hạ đủ ba capability DAC và tiền kiểm `/tmp []`.

Đã dọn toàn bộ clone tạm. Kiểm cuối ngoài sandbox xác nhận `lexists(/tmp/.git) = False`.

Snapshot đầu và cuối khớp HEAD, tree, index, diff và băm nội dung 20.758 tệp quan sát được. Không phát hiện delta giữa hai mốc. Không sửa checkout, không đăng GitHub.

## BẢN GHI VERDICT_LOP

**Tệp** `/tmp/wp2172-d2/dac_ta-2.json`

**SHA-256** `3bd9276337cc110889afc35354845146ef9e7508d9caed812bc769dc9681815e`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-d2/dac_ta-2.json --truoc ops/specs/wp2172/review/verdict_lop/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2172 dac_ta-2 ket_luan=approve
rc 0
```

JSON giữ ID `D1-F2` và slug gốc trong `doi_chieu`. `bang_lop` có đúng một dòng `dong` theo ADR-0069 Q5. Bảng review đầy đủ gồm 21 lớp ở trên.

Kết luận này chỉ duyệt đặc tả r2 theo đúng băm đã giao. Mission #2170 vẫn `proposed`. Các điều kiện đóng băng, cấp lease, review mã và land tiếp tục áp dụng theo protocol.

KET_LUAN: approve
