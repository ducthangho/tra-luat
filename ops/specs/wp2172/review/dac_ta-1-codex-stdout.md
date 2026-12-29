# REVIEW ĐẶC TẢ wp2172 — lượt 1

**Đề nghị sửa trước khi đóng băng.** Còn một finding P2 thuộc lớp `hop-dong-packet-thieu-mission`.

Mục 1.1 đã đưa đủ năm trường phái sinh vào phạm vi băm. Tuy nhiên, giá trị mới của `land_obligations` có một nghĩa vụ không khớp ADR-0073 khi lease cuối đã nhả sớm.

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2172-spec-r1` |
| `reviewed_sha` | `c0edac808a98f05c3197f6b210e7632bdf6d534b` |
| Tree | `d444e736e8ed45d4dad9598068a4ae2d07dffc56` |
| Base | `5cba795b41b7d0503b3f068064308a2226194e4a` |
| Spec blob | `5ea32fe627a4447b1eb2e42f7267a5c348e7bb54` |
| SHA-256 đặc tả | `7f841e955ed1d148bb83baeecf08f29bacaf42a4032829c44e02ae56e7d439eb` |
| Revision | 1, `proposed`, chưa có generation và lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `efc2a9a59c4844dd915028a3c5b0397c` |
| Trục review | Spec, Standards/Security |

Đã kiểm băm trước khi đọc. Blob Git và bản checkout khớp nhau.

## FINDINGS

### D1-F2 — P2 — `hop-dong-packet-thieu-mission`

**Vị trí** `ops/specs/wp2172.md:74–78,90,94–96,196–197`. Đối chiếu `docs/adr/0073-lease-24-gio.md:91–104,120–134`, protocol §13.1 và `.claude/dev/packet_loop.py:4345–4365,4397–4409`.

**Phân loại so với wp2123 lượt 3 — VÁ SINH LỖI MỚI.**

Nghĩa vụ băm của finding cũ đã được sửa. Phản chứng thay riêng từng trường phái sinh trong blob khiến K1 bác băm cũ 5/5.

Biểu hiện mới nằm trong chính giá trị được bổ sung tại dòng 76.

> nhả lease bằng cách rút hạn về merged_at trên nhánh lease, không viết bia mộ vào lease đã hết hạn

Dòng này quy định vô điều kiện cách nhả lease sau merge. Trong khi đó, ADR-0073 mục 6 quy định rằng nếu lease cuối đã nhả sớm, tại bước nhả chỉ kiểm lại biên nhận và commit nhả trước đó.

Cả hai mốc kích hoạt cơ chế nhả sớm đã có trên first-parent của base.

- B — `fdc876c4e25f2018ad2d054db950a2f674f50a1e`
- C — `dbc536787ff2b379b513cbe2e358e7d3b5f20bd3`

Đã kiểm nội dung sửa `INV-01` tại C.

Nếu lease đã nhả lúc 13:00 UTC và merge lúc 14:00 UTC, đặt lại hạn về `merged_at` sẽ làm hạn tăng thêm một giờ. D5 từ chối commit đó. Mục 5 dẫn ADR-0073 mục 6 đúng, nhưng giá trị được đóng băng tại mục 1.1 lại thiếu ngoại lệ tương ứng.

#### Bằng chứng tự đo

Chạy `python3 -B /tmp/wp2172-d1/d5_cli.py` trên kho Git tạm, sử dụng CLI `kiem-dong-wp` hiện hành, biên nhận hai đợt và fixture D2b dương.

| Phản chứng | rc CLI | Kết quả |
|---|---:|---|
| Lease còn sống, rút hạn về giờ merge | 0 | D5 đạt |
| Lease cuối đã nhả sớm, dẫn lại commit nhả | 0 | D5 đạt |
| Lease đã nhả sớm, đổi lại hạn về giờ merge | 12 | D5 bác `nha_lease` |
| Đã cấp generation mới, dẫn commit nhả lease cuối | 0 | D5 đạt |
| Đã cấp generation mới, dẫn commit nhả lease trước | 12 | D5 bác `nha_lease` |

Cả năm lượt đều đạt D2b. Script kiểm năm kết quả kỳ vọng trả rc 0. Đây là fixture độc lập, không phải bằng chứng đóng WP thật.

#### Gợi ý vá

1. **Vá ở đâu** — `land_obligations` tại mục 1.1 và phần giải thích nguồn của trường này.
2. **Vá thế nào** — dẫn trực tiếp ADR-0073 mục 6, phân biệt nhả theo đường thường, xác minh lần nhả sớm và xử lý lease cuối khi đã cấp lại. Giữ đúng thứ tự hai đợt dọn của ADR-0070.
3. **Phép kiểm đóng lớp** — chạy lại năm trường hợp trên, đối chiếu cả hai trường hạn và commit `nha_lease`. Thay riêng `land_obligations` trong blob mới phải làm băm cũ mất hiệu lực.
4. **Rủi ro khi vá** — tránh biến xác minh nhả sớm thành quyền sửa lại lease đã nhả, hoặc dùng biên nhận generation cũ thay generation cuối.

Không cần mở rộng write set mã để sửa finding này.

## ĐỐI CHIẾU wp2123 LƯỢT 3

Nguồn là verdict D1-F2 tại `6c970c2da9df0935e5a61492443a5601c37cd7eb`, đặc tả r3 được review trên `aeff0807fe2068ac58edb535ee97baa1476eac5f`.

| Nội dung | Kết quả tự đo |
|---|---|
| YAML hợp đồng tối thiểu | Đủ 13 khóa |
| `mission_issue` | #2170 có thật, đang `proposed` |
| `change_policy_sha` | `null` khớp tình trạng policy vắng trên base |
| `effective_write_set` | Đúng ba đường dẫn `exact`, bằng `write_set` |
| `required_checks` | Khớp 6/6 context của ruleset |
| `land_obligations` | Có trong blob, còn P2 về nhả sớm |
| `effective_review_class` | `sensitive`, khớp classifier |
| Đổi policy hoặc closure | Mục 1.1 yêu cầu dừng cấp lease và review revision mới |
| Nguồn băm | Đúng blob, băm đóng băng ở ngoài tệp |

Đã đọc trực tiếp [Issue #2172](https://github.com/ducthangho/tra-luat/issues/2172), [Mission #2170](https://github.com/ducthangho/tra-luat/issues/2170), [verdict wp2123 lượt 3](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8197036018), [mục sổ xét lại cách làm](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8197049737) và [quyết định tách packet](https://github.com/ducthangho/tra-luat/issues/2123#issuecomment-8197053055).

Hội tụ nội bộ wp2172 là `N/A` vì đây là lượt đầu. `doi_chieu` trong JSON để rỗng theo ADR-0069 Q5.

## BẢNG LỚP

### Chín lớp kế thừa

Mỗi lớp bắt đầu wp2172 với hai lần xuất hiện theo ADR-0069 Q3.

| `class_slug` | Số lần cuối wp2123 | Xuất hiện lượt này | Finding và phép kiểm |
|---|---:|---|---|
| `mien-ci-hau-merge-thieu-neo` | 2 | Không | §5 giữ CI master, không dùng miễn hậu merge |
| `dot-bien-khong-khoa-diem-thay` | 2 | Không | Bốn điểm thay duy nhất, mỗi mutant +1/−1 |
| `goc-tam-lam-do-gia-launcher` | 2 | Không | Tiền kiểm phát hiện `.git` tổ tiên, trả `KHONG_DO_DUOC` |
| `mien-thieu-dieu-kien-ghi-ho` | 3 | Không | §6 giữ xác nhận mới neo H và điều kiện ghi hộ |
| `dong-ky-vong-duong` | 4 | Không | Bốn lượt ca riêng dương đúng một byte `0a` |
| `doi-base-bo-sot-dau-vao` | 2 | Không | Ba tệp không đổi giữa hai base, dựng đúng T(H) mới |
| `doi-chieu-thieu-dinh-danh-luot-do` | 2 | Không | 24/24 khóa hiện vật khớp, 13 lượt tự đo phân biệt được |
| `lich-do-khong-phan-tang` | 3 | Không | Lịch trước và sau approve đúng ADR-0072 |
| `hop-dong-packet-thieu-mission` | 3 | **Có** | **D1-F2, P2 mở** — sửa nghĩa vụ nhả lease, kiểm bằng năm ca D5 |

### Các lớp khác đã xét

| `class_slug` | Nguồn | Kết quả và phép kiểm |
|---|---|---|
| `audit-ghi-ho` | wp2123 L1 | K4 đi đường model, tách khỏi M7 |
| `tong-so-khong-chung-minh-ca-dich` | wp2046 L1, wp2123 L1 | Năm chữ ký âm chỉ nhận đúng ca tương ứng |
| `mo-ta-sai-co-che-chep` | wp2046 L1, wp2123 L1 | M1 giữ điều kiện umask và đích tồn tại |
| `lich-su-lop` | wp2046 L4, wp2123 L1 | Đếm lại bảy JSON, đúng chín lớp chuyển tiếp |
| `khoang-trang-trong-diff-thu` | wp2046 L1 | `diff --check` và so byte diff đạt |
| `ruff-delta` | wp2046 L2 | Ba tệp trên base và bản thử đều rc 0 |
| `tra-rc-tsv-khong-khop-khoa` | wp2046 L3 | 24 khóa duy nhất, đủ 24 cặp hiện vật |
| `muc-so-khong-dung-khuon` | wp2046 L4 | Ba mục xét lại và quyết định tách wp2123 khớp lịch sử |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | wp2123 L2–3 | Quét 10 câu chép, bốn điểm sửa, N2/N3 tập trung đạt |
| `oid-land-va-tran` | wp2123 L2–3 | Hai OID land hợp lệ, có dòng khai ADR-0069 |
| `pham-vi-va-phan-vai` | wp2123 L2–3 | Ba đường dẫn, classifier sensitive, AG/Codex đúng vai dự kiến |
| `phan-loai-windows-m9` | wp2123 L2–3 | Đã chạy classifier M3, M9 và G5 |

**Tổng cộng 21 lớp đã xét, một lớp mở, một finding P2.** Không có P0, P1 hoặc P3 mở.

### Điểm dừng ADR-0069

`hop-dong-packet-thieu-mission` có hai lần kế thừa và một lần xuất hiện ở lượt này. Theo Q4 và Q6, cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt.

```text
lop=hop-dong-packet-thieu-mission loai=dac_ta luot=1
```

Chưa chạm lần thứ năm. wp2172 đã sử dụng một lời gọi Codex review đặc tả trên r1, một revision đã qua review. Ba lời gọi của wp2123 thuộc `packet_id` khác.

Tôi không đăng mục sổ hoặc thực hiện chuyển trạng thái.

## TỰ ĐO

Môi trường Linux x86_64, UID 0, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`, umask `0022`.

Sandbox thực tế `workspace-write`. Các phép cần mạng và `capsh` thực hiện ngoài sandbox sau khi được cấp quyền.

### 1. Định danh, nguồn và phạm vi

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^` | 0 | Khớp head, tree và base |
| `git show HEAD:ops/specs/wp2172.md \| sha256sum` | 0 | Khớp băm được giao |
| `sha256sum ops/specs/wp2172.md` | 0 | Khớp blob Git |
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git diff 6c970c2:ops/specs/wp2123.md HEAD:ops/specs/wp2172.md` | 0 | Xác nhận phần đổi |
| So tree hai thư mục `do` | 0 | Cùng `bb600b399f82f430259894f05aa1fdeb6891ef73` |
| `git diff --exit-code dca610b 5cba795 -- <ba tệp>` | 0 | Không đổi |
| `git ls-remote --heads origin` | 128 rồi 0 | 201 ref máy chủ khớp 201 ref cache sau loại symbolic HEAD |
| `ai-dang-giu` | 12 rồi 0 | Ba tệp và ba prefix đều `NGƯỜI_GIỮ 0` |
| `kiem-verdict` lịch sử | 0 × 7 | Bốn JSON wp2046, ba JSON wp2123 hợp lệ |
| OID ADR-0053, ADR-0055 | 0/128/0 mỗi OID | Có tại commit, vắng tại parent, thuộc first-parent master |

Số 128 và 12 ban đầu của phép đọc remote do sandbox chặn kết nối. Đã đo lại thành công.

### 2. Ruleset và hợp đồng phái sinh

```bash
gh api repos/ducthangho/tra-luat/rulesets/20856202
```

Rc 1 trong sandbox, rc 0 khi đọc lại ngoài sandbox. Ruleset `bao-ve-cong-dang-lease`, `active`, áp `~DEFAULT_BRANCH`, `updated_at` đúng `2026-11-20T10:57:33.837Z`.

Cả sáu context đều khớp nguyên văn mục 1.1, cùng `integration_id=15368`.

`git ls-tree 5cba795 -- .github/coordination/change-impact.v1.json` trả rc 0, không có entry. `_tinh_lop_tu_write_set` trả `sensitive` cho từng đường dẫn và cả nhóm.

Đã chạy 19 phép thử CLI `kiem-merge` bằng fixture `_c1106`, với nguồn đặc tả ghim OID theo ADR-0063.

| Phép thử | rc CLI |
|---|---:|
| Blob r1 và băm đúng | 0 |
| Đổi riêng từng trường phái sinh trong blob, giữ băm cũ | 12 × 5 |
| Đổi Mission trong blob, giữ băm cũ | 12 |
| Đổi riêng năm trường trong lease | 0 × 5 |
| Đổi riêng Mission trong lease | 0 |
| Băm null, băm sai, sai `spec_sha256_required` | 12 × 3 |
| Sai revision, sai packet, sai OID nguồn | 12 × 3 |

Hai policy thử cho thấy policy xuất hiện làm thay đổi `change_policy_sha`. Khi thêm rule có companion và check, cả `effective_write_set` và `required_checks` cũng thay đổi.

K1 kiểm được phạm vi băm mới. Nó vẫn không tự so từng giá trị trong lease. Nghĩa vụ Dispatcher tính lại và đối chiếu tại mục 1.1 vì thế vẫn cần thiết.

### 3. N1 — dựng cây thử

```bash
git clone --no-hardlinks -n -c core.abbrev=7 "$SRC" n1
git checkout --detach "$B"
git apply "$DO/ban-thu.diff"
git add -A
git diff --cached --check
git diff --cached --numstat
git write-tree
git diff -U1 HEAD^ HEAD | cmp - "$DO/ban-thu.diff"
```

Các phép dựng cây và đối chiếu byte đều rc 0. Lệnh cuối chạy sau khi tạo commit thử riêng trong clone tạm.

- T(H) đo được `c659d4329307b3150ba8de9e1617425e2ef672ca`.
- Commit thử `3fc1668d52734a10bfc0c0c873b0aa9c0f64c57a`.
- Ba tệp, +4/−4.
- G5 trả `khong_giam`.

Chưa có H thật của Executor để nghiệm thu N1 chính thức.

### 4. N2 — tám lượt tập trung

Mỗi lượt dùng clone mới, `$DO` là đường dẫn tuyệt đối tới hiện vật của checkout review.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test>
bash "$DO/chay2.sh" <clone> <nhãn> <tệp-test> --mot-ca <ID>
```

Chỉ áp dụng `chmod` cho bản `ro`. Đọc rc test từ trường thứ ba của `.rc`.

| Bộ hoặc ca | `ro` rc / giây | `rw` rc / giây | Bằng chứng |
|---|---:|---:|---|
| idiom | 0 / 13,6 | 0 / 14,3 | 7/7, bỏ qua 0, 9 đột biến, `TỔNG: ĐẠT` |
| canh | 0 / 18,5 | 0 / 18,6 | 55/55, 122/122, `TONG: DAT` |
| a123 | 0 / 1,5 | 0 / 1,6 | Đúng một byte `0a` |
| w14 | 0 / 1,0 | 0 / 1,0 | Đúng một byte `0a` |

Tám log khớp từng byte với hiện vật tương ứng của wp2123.

Hai lượt trọn bộ `gate_output_doi_chieu_test.py` chưa chạy lại. Đã kiểm log được giao có 85/85 và 247/247 trên cả `ro`, `rw`.

### 5. N3 — bốn đột biến

| Đột biến | rc test | Chữ ký tự đo |
|---|---:|---|
| `m_s1` | 1 | Dòng 420, `p.write_text`, đúng `cross-review/SKILL.md` |
| `m_s3` a123 | 4 | Đúng ID, `PermissionError`, đúng hậu tố provenance |
| `m_s3` w14 | 4 | Đúng ID, `PermissionError`, đúng hậu tố provenance |
| `m_s4a` | 1 | Dòng 687, `shutil.copyfile` trên YAML |
| `m_s4b` | 1 | Dòng 689, `write_text` trên YAML |

Bốn mutant đều hoàn nguyên đúng một câu, diff +1/−1. Ma trận đối chiếu năm chữ ký cho 5/5 khớp đúng và 0/20 khớp chéo.

**N3 đạt 4/4 đột biến trên bản thử.**

Bảng 13 lượt đo nằm tại `/tmp/wp2172-d1/measured.tsv`, SHA-256 `0790a89be8869ecdb3a787f35121c416307c4e8a5865098e9a0a26cf4edf9a11`.

### 6. Windows theo ADR-0060 M3 và M9

| Phạm vi | Bước đầu tiên khớp | Windows | M9 |
|---|---|---|---|
| Nhánh đặc tả từ base | Bước 2, `chay2.sh` | `required` | Không |
| Diff mã ba tệp | Bước 2, `.claude/dev/**` | `required` | Có |

Cả hai phạm vi đều không thuộc làn lưu trữ M8 ở bước 1. `_phan_loai_windows` và `_cham_m9` xác nhận các kết quả trên.

Giữ đường miễn E của mục 6 khi có xác nhận đúng H và đủ điều kiện. Không yêu cầu chạy Windows hoặc full mutant audit trong lượt này. Không mở rộng lời miễn sang CI hậu merge.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1 thử, N2 tập trung 8/8, N3 4/4, lịch sử lớp, ruleset, phản chứng phạm vi băm, validator |
| `passed` | Ruff pin/probe `loi_ruff_ci()` rc 0, 3 phép kiểm, danh sách lỗi rỗng |
| `passed` | Bare Ruff `--no-cache --select F` trên ba tệp base và bản thử, rc 0/0 |
| `failed` | Nghĩa vụ nhả sớm trong `land_obligations`, D1-F2 |
| `skipped` | Không có lượt bị bỏ qua trong 13 lượt tập trung |
| `not_run` | Hai lượt N2 trọn gate, Windows, full mutant audit, selftest toàn kho, CI PR, CI master, merge, deploy, LIVE |
| `not_measured` | H thật, closure lúc cấp lease, model và effort thực sự phục vụ theo receipt cuối phiên |

Tiền kiểm ban đầu gặp `/tmp/.git` ảo trong sandbox, wrapper rc 3 và `KHONG_DO_DUOC`. Các lượt chính thực hiện sau khi xác nhận hạ đủ ba capability DAC, với tiền kiểm `/tmp []`.

Đã dọn toàn bộ clone tạm. Kiểm cuối ngoài sandbox xác nhận `lexists(/tmp/.git) = False`.

Snapshot đầu và cuối khớp HEAD, tree, diff, index, danh sách untracked và ignored quan sát được. Kết quả này chỉ chứng minh không có delta tại hai mốc. Không sửa checkout, không đăng GitHub.

## BẢN GHI VERDICT_LOP

Tệp `/tmp/wp2172-d1/dac_ta-1.json`

SHA-256 `e47caedc6bcaacf03ec78548f7b15b13c0f4a0087c8687fc88da2523cfd7afbe`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-d1/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2172 dac_ta-1 ket_luan=changes_requested
rc 0
```

JSON giữ ID `D1-F2` và slug kế thừa. `bang_lop` có đúng một lớp mở theo ADR-0069 Q5. Bảng review đầy đủ gồm 21 lớp ở trên.

Phản chứng D5 có thể chạy lại từ thư mục gốc kho bằng `python3 -B /tmp/wp2172-d1/d5_cli.py`.

KET_LUAN: request_changes
