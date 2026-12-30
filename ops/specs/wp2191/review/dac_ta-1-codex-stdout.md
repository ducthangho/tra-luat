# REVIEW ĐẶC TẢ wp2191 r1 — lượt 1

**Đề nghị sửa.** Có 8 finding thuộc 7 lớp mở, gồm 4 P1, 3 P2 và 1 P3. Không có P0.

Phép giao hai tập commit đã khắc phục hai phản chứng chính của `wp2182` r3 trên đồ thị Git thông thường. Tuy nhiên, tôi tái hiện được trường hợp K2 cho qua thay đổi workflow thực sự, fixture A11 không thể đạt như đặc tả và nhiều đường bộ chạy tập trung báo xanh giả.

## Định danh và phạm vi

| Trường | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2191-spec-r1` |
| `reviewed_sha` | `d46d8f1d7ece1badd24b7521072e35a8b72db71d` |
| Tree | `f6e269ee6389160f06000da2115bb2d34941e64c` |
| Base | `60404e6a4815962d81a3a197362996f137bd251d` |
| Revision | 1 |
| Blob đặc tả | `4ca7d15296acc1bc4ea11e20899babd03bc201ac` |
| SHA-256 đặc tả | `84bd7b3d96e9289da3ba3b6440701ccca0b9d2c84d8595c0e0a2080125fc24d6` |
| Review Class | `sensitive` |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Model family | `openai` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Run ID | `96471a7a081e41f4b1efccaaae5412b3` |
| Sandbox | `workspace-write`, tuân thủ chỉ đọc checkout |

Băm blob Git và bản trên đĩa khớp trước khi đọc. `HEAD~3` bằng base. Classifier xác nhận `sensitive` cho hai đường dẫn trong effective write set.

Đây là review đặc tả `proposed`. Chưa có generation, lease thi công hoặc H của bản vá. Mọi kết quả M1, M2 dưới đây được đo bằng mô phỏng độc lập trong scratch.

## FINDINGS

### F03 — P1 — `k2-nguon-goc-nhanh-dich`

**Vị trí** — `ops/specs/wp2191.md:92–99,147–159,259–266`. Mã nền `packet_loop.py:2666–2676,3248–3269,5399–5419`.

Phép giao đúng trên đồ thị commit nguyên bản. M1 chưa bảo đảm Git đang đọc đúng đồ thị và nội dung của các OID ấy.

`_git_do` chỉ bật `--no-replace-objects` trong phạm vi `_1174_SCOPED` hoặc khi có deadline. Đường `kiem-merge` thông thường không có điều kiện này.

**Bằng chứng tự đo**

Dựng `B → U → M`, U đổi workflow, M khôi phục workflow của B, nhánh H rẽ từ B. Remote bare cục bộ và `base.sha` đều đúng.

| Phép thử | rc CLI M1 |
|---|---:|
| Đồ thị nguyên bản | 12 |
| Có `info/grafts` làm Git đọc M với cha B | **0** |
| Giữ graft và bật `GIT_NO_REPLACE_OBJECTS=1` | **0** |
| Có replace ref khiến Git đọc nội dung U bằng phiên bản B | **0** |
| Cùng replace ref, bật `GIT_NO_REPLACE_OBJECTS=1` | 12 |

Ở ca replace, tập giao vẫn chứa U. Blob thực của U là `78981922613b2afb6025042ff6bd878ac1994e85`, nhưng `ls-tree` mặc định trả `c87443c43f5b9bcc3b4087b87d53f1785ee3a05e`, trùng B.

Cả hai phản chứng đều được `_1174_git_view` hiện hữu phát hiện khi gọi riêng. Không cần ép lùi master hoặc thay `base.sha`.

**Gợi ý vá**

- Bổ sung vào M1 điều kiện xác minh nguồn đồ thị Git trước khi đo tổ tiên và blob.
- Dùng cơ chế đọc object nguyên bản, cô lập cấu hình thay thế lịch sử và từ chối graft nếu chưa xác minh được.
- Khóa bằng hai fixture trên, thêm đối chứng kho sạch có cùng OID.
- Tránh áp nguyên xi mọi hạn chế của `_1174_git_view` nếu chúng làm mất hỗ trợ worktree hợp lệ. Kiểm riêng trường hợp `.git` là tệp.

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — đặc tả dòng 161–181, 202–209. `tap_trung.py:46–53,68–99,110–134`. `packet_loop_test.py:9300–9334,12854–12909`.

R1 vẫn có thể đạt khi đột biến không được thực thi đúng, ca đích chết vì lỗi fixture hoặc đối chứng không chạy.

**Bằng chứng tự đo trên bản sao đầy đủ của base**

| Phản chứng | Kết quả thực |
|---|---|
| `k2g2156_a3_kho_nong` ném `RuntimeError` trước CLI, chỉ dưới mutant | `GIET`, in `ok` |
| `k2g2156_a3_wf_duong_dan_la` ném `BoQua` không có `OSError` | `GIET`, in `ok` |
| Neo của `k2g2156_bo_loc_event` biến mất, khai báo mutant giữ nguyên | Dòng `ĐỎ` bị chấp nhận |
| `k2g2156_bo_schema_prs` giết thêm đối chứng `ac18_nfkc_hai_cham_toan_rong` | Dòng `ĐỎ` bị chấp nhận |

Kết quả khi kết hợp cả bốn thay đổi:

```text
nền: 25/25 đạt · BỎ QUA: 0
TAP_TRUNG: ca_dich=22 doi_chung=3 dot_bien=34 ok=32 do_san=2 loi=0 rc_goc=1 rc=0
```

Tôi chạy riêng từng phản chứng trên nhóm nhỏ nhất tương ứng. Cả bốn lượt vẫn trả rc 0.

Có thêm ba biểu hiện cùng lớp.

1. Với mutant sửa chính harness, tôi cho module test vừa nạp thiếu một ID đối chứng. Runner vẫn in `giết 1 ca đích · 3 đối chứng khác họ còn sống`, rc 0. `_legacy_main` dùng `ket_mut.get(t)`, nên đối chứng vắng có cùng giá trị với đối chứng xanh. Wrapper không chạy trên module mới.
2. `--ky-vong` nhận `{}` cùng tiền tố không khớp ca nào và trả `0/0`, `loi=0 rc=0`.
3. Sau khi mô phỏng thay `k2g2156_bo_rev_list_wf` bằng mutant A3 nhắm ca mới, phản chứng `pc2` giữ nguyên ca đích cũ trả **0**. Chuyển phản chứng sang ca đích mới trả 1. Log `phan_chung_pc2.log` hiện tại cũng chứa cả lỗi lệch `thay` và lỗi đối chứng, nên chưa cô lập nguyên nhân.

**Gợi ý vá**

- Tại M2 và R1, yêu cầu tín hiệu chết đúng lý do cho mọi ca được nhận tín dụng, kể cả ca cũ còn sử dụng.
- Trong runner, khóa tập ID, tập mutant, ánh xạ thay thế và kết quả từng invocation. Kiểm đủ ID cả với module test đột biến.
- `do_san` chỉ được dung nạp đúng chữ ký mutant sống đã đo. Mất neo, lỗi fixture, chết đối chứng, thiếu ID và bỏ qua vẫn phải đỏ.
- Viết lại `pc2` theo mutant A3 mới. Mỗi phản chứng chỉ thay một yếu tố.
- Giữ đối chứng cho trường hợp mutant đỏ sẵn được sửa thật, tránh biến một cải thiện thành lỗi hồi quy.

### F12 — P1 — `k2-nguon-goc-nhanh-dich`

**Vị trí** — đặc tả dòng 183–186, 200, 204. `k2_canh4.py` ca `d2_lay_thua_z`. `packet_loop.py:4122–4125`, `packet_loop_test.py:9390–9401,9434`.

A11 đòi rc 0 nhưng đồng thời buộc `x["base"]` bằng B của run.

Đồ thị `d2` có A là tổ tiên chung, H và B rẽ từ A. Vì vậy B không phải tổ tiên H. `_c1106` truyền `x["base"]` thành `--base`, trong khi K0 đòi `--base` là tổ tiên H.

**Bằng chứng tự đo**

| Fixture A11 | Mã nền | M1 | Lệnh gộp | Bỏ ancestry |
|---|---:|---:|---:|---:|
| `--base=B`, theo đặc tả | 12 | 12 | 12 | 12 |
| `--base=B`, bổ sung bằng chứng Windows giả lập hợp lệ | 12 | 12 | 12 | 12 |
| `--base=A`, `run.base.sha=B` | 12 | **0** | 12 | 12 |

Sau khi cô lập K6, dòng còn lại là:

```text
  THIẾU  K0 đầu vào neo: base không phải tổ tiên của head và của origin/master, hoặc base = head
```

**Gợi ý vá**

Ghi riêng cho A11 ba mốc Git. Dùng A cho `--base`, B cho `runs[0].pull_requests[0].base.sha`, M cho base hiện hành của PR. Kiểm K0 và K6 đạt trước khi nhận bằng chứng K2. Giữ cả hai mutant của A11 để tránh mất khả năng bắt lỗi lấy thừa Z.

F03 và F12 cần hai thay đổi riêng vì một lỗi nằm ở nguồn đồ thị sản phẩm, lỗi còn lại nằm ở cách dựng fixture.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — đặc tả dòng 161–164, 183–186, 201. `packet_loop_test.py:268–274,22968–22973`.

Giữ slug lịch sử của cơ chế kiểm đầu ra CLI đã tái mở ở `wp2182` r3. Biểu hiện lần này nằm ở ca K2.

Đặc tả đòi đúng luồng, hai khoảng trắng đầu dòng và ngoại lệ `ChotWp2191`. Helper `_k2g_chay` hiện tại không cung cấp các tính chất đó.

**Bằng chứng tự đo**

| Phép thử helper | Kết quả |
|---|---|
| Truyền stderr thật của A3, đòi `  THIẾU  K2 CI` | `AssertionError` |
| Chuyển thông báo K2 sang stdout và kiểm chuỗi đã bỏ khoảng trắng đầu | Vẫn đạt |
| Đưa `ĐỦ ĐIỀU KIỆN MERGE` sang stderr với rc 0 | Vẫn đạt |
| Sai rc | `AssertionError` thông thường |
| Có banner traceback | `CliSapDo` |

Dòng stderr nguyên bản đúng dạng:

```text
  THIẾU  K2 CI: .github/workflows/ci.yml: tệp workflow đã đổi trên master (…) ngoài tổ tiên của … — cần cập nhật nhánh và chạy lại CI
```

`_txt(e)` gọi `.strip()`, sau đó `_k2g_chay` ghép stderr với stdout và không trả dữ liệu thô cho bên gọi. Theo M2, `AssertionError` thông thường còn bị xếp `TIN_DUNG_GIA`.

**Gợi ý vá**

Tách helper kiểm kết quả của nhóm mới hoặc bổ sung đường trả `(rc, stdout, stderr)` nguyên bản. Phân tích từng dòng và đúng luồng, nhận diện trọn mã `K2 CI`, kiểm đúng lý do rồi mới ném `ChotWp2191`. Khóa bằng phản chứng đổi luồng và lỗi CLI. Giữ nguyên hành vi của ca cũ nếu dùng chung helper.

### F06 — P2 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — đặc tả dòng 150–155, 188–202. `packet_loop_test.py:9340–9346,5577–5594`.

Có ba khoảng trống trong phép đo đột biến.

**1. Chưa bắt được việc bỏ Q**

Tôi thay `ds=P∩Q` bằng `ds=P`, giữ nguyên cả hai lời gọi Git. A1–A11, sau khi sửa riêng fixture A11 để đo, đều giữ nguyên màu.

Phản chứng mới:

```text
B → V (đổi workflow) → R (khôi phục) → H
                       └──────────────→ M
```

V và R đã là tổ tiên H. M không đổi workflow.

| Cách tính | rc |
|---|---:|
| M1 | 0 |
| Chỉ dùng P | 12 |

**2. A12 chưa cô lập đủ lời gọi**

`_rev_list_loi` kiểm `lenh in x[:3]`. Chọn `rev-list` gây lỗi cả K1, P và Q. Chọn `ls-tree` gây lỗi ở phép kiểm M_tip đứng trước M1.

Tôi đo được cả bốn vị trí P, Q, `ban(B)`, `ban(C)` đều cho 12 → 0 khi ép riêng đúng lời gọi trả `-15` và bỏ kiểm rc tương ứng. Chọn rộng `ls-tree` cho 12 → 12, nên không phân biệt được mutant.

Một `TypeError` mô phỏng cũng được `_dk` chuyển thành `rc 12` và `KHÔNG ĐO ĐƯỢC`, thỏa điều kiện chữ hiện tại của A12.

**3. A13 chưa kiểm đủ M2**

| Biến thể classifier | Bốn vế A13 hiện có |
|---|---|
| Đúng M2 | Đạt |
| Nhận mọi `AssertionError` | Bị bắt |
| Đặt sau `except BoQua` | Bị bắt |
| Nhận `AssertionError` bất kỳ nhưng vẫn kiểm đúng tên | **Lọt** |
| Bỏ `_co_sap_do` | **Lọt** |

Hai vế bổ sung `AssertionError(ten)` và `ChotWp2191(ten)` có nguyên nhân `CliSapDo` phân biệt được hai biến thể cuối.

**Gợi ý vá**

Bổ sung ca loại tổ tiên H và mutant chỉ dùng P. Tham số hóa A12 theo bốn vị trí, kiểm số lần tiêm lỗi và đúng lý do, thêm dòng OID hỏng ở P/Q. Mở rộng A13 với hai ngoại lệ nêu trên. Kiểm riêng mutant thay harness để tránh thiếu đối chứng như F05.

### F09 — P2 — `phan-chung-kiem-tra-chung`

**Vị trí** — đặc tả dòng 210–225. `packet_loop.py:3283–3325`, `.github/workflows/lease-pr.yml`.

N4 đã bổ sung lọc PR và kiểm ID trùng. Tuy nhiên, hai nguồn JSON được chỉ định chưa đủ chứng minh check-run thuộc đúng attempt mới nhất.

**Bằng chứng tự đo**

Tôi dựng sáu context đúng danh sách, hai workflow và bản ghi jobs theo cấu trúc `_kiem_ci`.

| Dữ liệu | Chỉ đối chiếu run và suite | Thêm liên kết job |
|---|---|---|
| Đủ dữ liệu hợp lệ | Đạt | Đạt |
| Job `kiem-lease-pr` thuộc attempt cũ | **Đạt** | Đỏ |
| Job thuộc run khác | **Đạt** | Đỏ |
| Job trỏ check-run khác | **Đạt** | Đỏ |
| Thiếu trang, ID trùng, sai app, sai suite | Đỏ | Đỏ |
| PR đúng đỏ, PR khác cùng H xanh | Đỏ | Đỏ |
| PR đúng xanh, thêm PR khác cùng H xanh | Đạt | Đạt |

Ba biến thể sai đầu tiên giữ nguyên hai JSON mà N4 yêu cầu đọc. Phản chứng chỉ thêm check xanh của PR khác vào bộ đã xanh cũng không buộc phép lọc đúng đổi màu.

R2 còn ghi `git diff --numstat` thiếu hai đầu. Trên checkout sạch hiện tại, lệnh này trả rỗng, trong khi `git diff --numstat origin/master..HEAD` trả 13 tệp, 1.550 dòng thêm của nhánh hồ sơ. Đây là phép chứng minh khác biệt giữa hai lệnh, không dùng kích thước nhánh hồ sơ để kết luận vượt trần mã.

**Gợi ý vá**

- Đọc đủ jobs của đúng run/attempt. Khớp `run_id`, `run_attempt`, H, tên job, trạng thái và `check_run_url` với check-run thuộc đúng suite.
- Phân trang cả ba nguồn. Với phản chứng hai PR, cho context của PR đúng đỏ hoặc vắng trước khi thêm check xanh ngoại lai. Giữ đối chứng PR đúng xanh.
- Dẫn riêng bốn mốc CI PR theo §10.2.2 và M6.
- R2 dùng `git diff --numstat <base>..H`. Tránh lấy diff chưa commit làm kích thước Packet.

### F13 — P2 — `ke-thua-lop`

**Vị trí** — đặc tả dòng 253–256. ADR-0069 Q3, Q4.

Đếm độc lập theo từng lượt không approve của ba JSON tiền nhiệm cho kết quả bảy lớp xuất hiện từ hai lượt trở lên. Đặc tả chép năm lớp.

| Lớp | Lượt xuất hiện ở wp2182 | Có ở mục 7 |
|---|---|---|
| `k2-nguon-goc-nhanh-dich` | 1, 2, 3 | Có |
| `k2-lich-su-theo-duong-dan` | 1, 2 | Có |
| `doi-chung-va-do-phu-r1` | 1, 2, 3 | Có |
| `phan-chung-kiem-tra-chung` | 1, 2, 3 | Có |
| `moc-do-va-bo-dem` | 1, 2, 3 | Có |
| `dieu-kien-va-dau-ra-ca-comment` | 1, 3 | **Thiếu** |
| `tuong-thich-gop-comment` | 1, 2, 3 | **Thiếu** |

Q3 quy định kế thừa mỗi lớp đã xuất hiện từ hai lần. Không có ngoại lệ tự động loại lớp vì công việc được chia sang packet khác. F07 lần này còn cho thấy cơ chế kiểm chuỗi cũ có thể tái diễn ở phần K2.

**Gợi ý vá**

Sinh bảng kế thừa từ hợp lịch sử ba verdict, ghi đủ bảy slug và phân biệt phạm vi thi công `wp2191`/`wp2192`. Kiểm tập slug bằng phép so tập hợp hai chiều. Không đưa việc sửa parser comment trở lại write set của packet này.

### F11 — P3 — `moc-do-va-bo-dem`

**Vị trí** — đặc tả dòng 14–17, 107–110, 125–127, 257. `k2_giao.log` và ba `phan_chung_pc*.log`.

Lời khai mốc đo đã cải thiện nhưng còn sai lệch theo L5.

- Cả 7 log đều có giờ UTC. Chỉ 6/7 log có giờ ở dòng cuối. `k2_giao.log` ghi `18:21:14Z` ở dòng 4, dòng 5 là `git version 2.43.0`.
- Ba log phản chứng kết thúc lần lượt lúc `18:27:15Z`, `18:27:14Z`, `18:27:16Z`. Đặc tả ghi chung `18:26Z` mà không phân biệt lúc bắt đầu và lúc kết thúc.
- Bảng mô tả được dẫn về `wp2182` r3 mục 2 chỉ có 17 ca cũ. Hai ca `d1`, `d2` cần dẫn thêm nguồn.
- Bộ đếm lượt gọi ghi `0 lúc soạn` thiếu giờ đo và nguồn ngay cạnh số.

**Gợi ý vá**

Đối chiếu mốc với từng log trước công bố, ghi riêng giờ bắt đầu và kết thúc khi có đủ nguồn. Dẫn hai ca mới về đúng script hoặc verdict tiền nhiệm. Đếm lại lời gọi từ receipt trước mỗi lượt, tách review mã và review đặc tả.

## BẢNG LỚP

Nguồn lịch sử là ba verdict tại `origin/ops/wp2182-spec-r1`, OID `3f968075255282e67b861eda6d61583ee4398310`. Nguồn lượt hiện tại là `reviewed_sha` đã ghi đầu báo cáo.

Đã xét 17 lớp. Có 7 lớp mở, 8 finding. Nhiều phản chứng của cùng cơ chế được ghi chung trong finding tương ứng.

| `class_slug` | Finding | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `k2-nguon-goc-nhanh-dich` | F03, F12 | P1 | Đồ thị nguyên bản, graft, replace, A11 tách A/B |
| `doi-chung-va-do-phu-r1` | F05 | P1 | Đúng nguyên nhân chết, đủ ID và đối chứng, đúng chữ ký đỏ sẵn |
| `neo-va-ngu-nghia-dot-bien` | F06 | P2 | Bỏ Q, lỗi Git từng vị trí, classifier đúng kiểu và chuỗi nguyên nhân |
| `dieu-kien-va-dau-ra-ca-comment` | F07 | P1 | Đúng luồng, nguyên dòng K2 và đúng lớp ngoại lệ |
| `phan-chung-kiem-tra-chung` | F09 | P2 | Job thuộc đúng attempt, phân trang, diff đủ hai đầu |
| `ke-thua-lop` | F13 | P2 | Đủ tập bảy slug từ ba verdict |
| `moc-do-va-bo-dem` | F11 | P3 | Mốc UTC, nguồn và bộ đếm khớp |
| `k2-lich-su-theo-duong-dan` | — | Không mở | Merge thường, đảo cha, mode, xóa và khôi phục |
| `tham-quyen-cong-merge` | — | Không mở | E5, duyệt hash, lease, audit và M7 tách riêng |
| `mien-sai-moc-va-neo` | — | Không mở | Không có miễn hiện hành, giữ H/M và phụ thuộc |
| `tuong-thich-gop-comment` | — | Ngoài scope mã | Giữ lịch sử, chuyển phần thi công sang wp2192 |
| `muc-tieu-va-pham-vi` | — | Không mở | Hai mục tiêu chiếu vào hai tệp |
| `dinh-danh-dac-ta` | — | Không mở | Blob, SHA-256, revision, K1 |
| `phan-loai-write-set` | — | Không mở | Classifier, closure và giao lease |
| `hieu-luc-tran` | — | Không mở | OID land ADR-0053, ADR-0055, dòng ADR-0069 |
| `chu-dich-ours` | — | Không mở | Phân biệt nhánh rẽ trước B và từ B |
| `phan-loai-windows-m9` | — | Không mở | M3 bước 2, M9 áp dụng |

### Kiểm lại hồ sơ wp2182 r3

| Finding tiền nhiệm | Kết quả kiểm độc lập |
|---|---|
| F03 | Hai lỗi tập hợp cũ đã được xử lý trên đồ thị nguyên bản. Còn phản chứng nguồn Git tại F03 và fixture F12. |
| F05 | Đã khóa phần tìm/thay và bắt một số trường hợp bỏ qua. Các đường xanh giả tại F05 vẫn tồn tại. |
| F09 | Đã bắt sai PR và trùng ID. Thiếu chứng cứ nối job với attempt. |
| F11 | Đã có UTC trong cả bảy log. Còn sai lệch về vị trí và thời điểm. |

Đây là lượt 1 của `wp2191`, nên `doi_chieu=[]` và tỷ lệ hội tụ hiện tại là `N/A`.

Theo ADR-0069 Q3–Q6, các lớp kế thừa xuất hiện ở lượt này cần mục sổ `xet_lai_cach_lam` mới, neo `loai=dac_ta luot=1`. Nghĩa vụ này thuộc phiên điều phối. Tôi không đăng sổ hoặc thao tác GitHub.

### Base và lease wp2188

Đã đọc lease tại `7c88c79dc87e92f1d12ae2e2dc868b03c582efdb`. Lease r3/g1 giữ `packet_loop_test.py` và `packet_loop_test_manh.py`, hạn `2026-12-31T18:22:34Z`.

Mục đầu, §1.1, §6 và §7 của đặc tả đã đặt điều kiện đo lại, ra revision mới và review lại khi write set hoặc trường phái sinh thay đổi. Khi thực hiện cần so từng đường dẫn. Chỉ riêng `packet_loop_test.py` đổi cũng đủ kích hoạt điều kiện này. Nhả lease không tự hoàn thành `depends_on: [wp2188]`.

Không báo quyết định review đặc tả trên `60404e6` là finding.

### Windows và M9

Áp đúng thứ tự ADR-0060 M3.

1. Không thuộc làn lưu trữ M8.
2. Khớp **`required`** vì write set dự kiến chạm `.claude/dev/**`. Diff hồ sơ hiện tại cũng thêm mã Python sử dụng `subprocess` và `pathlib`.
3. Dừng tại bước 2.

Đã gọi `_phan_loai_windows` trên `origin/master..HEAD`, nhận `required`. `_cham_m9` trả `True`.

Windows và `full_mutant_audit` chưa chạy trong review đặc tả. Không có miễn áp dụng cho `wp2191`.

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, quyền root, ngày 30-12-2026 UTC.

`$DO` là đường dẫn tuyệt đối tới `ops/specs/wp2191/do`. `$R` là `/tmp/rv-wp2191-d1.6gN0vDu1`, đã dọn sau phép đo. Clone nền detached tại exact base, `core.abbrev=7`.

### Định danh và đồ thị

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD~3 origin/master` | 0 | Khớp toàn bộ OID |
| `sha256sum ops/specs/wp2191.md` | 0 | Khớp băm được giao |
| `git show HEAD:ops/specs/wp2191.md \| sha256sum` | 0 | Khớp bản trên đĩa |
| `git diff --check origin/master..HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease giả lập | 0 | 22.655 byte, `None` |
| Ba phép kiểm OID land của mỗi ADR-0053, ADR-0055 | 0/128/0 | Đúng điều kiện hiệu lực |
| `python3 "$DO/k2_giao.py" "$R/graph1" 96471` | 0 | 450 bộ, r3 lệch 72, giao lệch 0 |
| `python3 "$DO/k2_giao.py" "$R/graph2" 43175 120 1500` | 0 | 1.500 bộ, r3 lệch 388, giao lệch 0 |
| Chạy lại hạt 2191, 2182, 7 | 0 mỗi lượt | r3 lệch 76, 99, 58. Giao đều lệch 0 |
| `python3 "$DO/k2_canh4.py" "$R/cases"` | 0 | `LUAT_B: 19/19`, sáu mutant đổi màu đúng log |
| `python3 "$DO/k2_lich_su.py" "$SRC"` | 0 | 150 merge, 52/18/18, lệch 34, dài nhất 673, 8,7 giây |

Tổng cộng **3.300 bộ** trên năm đồ thị, không có sai lệch của phép giao với bộ đối chiếu tổ tiên.

Lịch sử thật `05df836..9dbca27` trả `06cc85ab324a6752bdba2467fb2cee4ec64f2c79` theo lệnh cũ. Phép giao chứa hai commit, cùng blob workflow `64e0011f120243be97f0da6f644a642c5b4da625` với B.

### Ma trận A1–A11 qua CLI

Lệnh `python3 "$R/matrix.py"` sau khi hoàn chỉnh fixture trả rc 0. Các số trong bảng là rc của CLI con.

| Ca | Nền | M1 | Mutant tiêu chí | Chỉ dùng P |
|---|---:|---:|---:|---:|
| A1 | 12 | 0 | 12 | 0 |
| A2 | 12 | 12 | 0 | 12 |
| A3 | 12 | 12 | 0 | 12 |
| A4 | 12 | 12 | 0 | 12 |
| A5 | 12 | 0 | 12 | 0 |
| A6 | 12 | 0 | 12 | 0 |
| A7 | 12 | 12 | 0 | 12 |
| A8 | 12 | 12 | 0 | 12 |
| A9, cả hai hình dạng | 12 | 12 | 0 | 12 |
| A10 | 12 | 12 | 0 | 12 |
| A11 theo đặc tả | 12 | 12 | 12, 12 | 12 |
| A11 tách A/B | 12 | 0 | 12, 12 | 0 |

Phản chứng bổ sung của reviewer đã chạy trên kho Git thật trong scratch.

| Đồ thị | M1 | Biến thể sai |
|---|---:|---:|
| Qua V rồi đổi và khôi phục workflow | 12 | Lệnh gộp 0, chỉ hai đầu 0 |
| Thay đổi nằm hoàn toàn trong tổ tiên H | 0 | Chỉ dùng P 12 |
| Merge ba cha chứa symlink trung gian | 12 | Chỉ hai đầu 0 |
| Symlink rồi khôi phục | 12 | Chỉ hai đầu 0 |
| Graft cục bộ | 0 | Đồ thị nguyên bản 12 |
| Replace ref cục bộ | 0 | Đọc object nguyên bản 12 |

### A12, A13, R1, R2 và N4

| Lệnh | rc | Bằng chứng |
|---|---:|---|
| `python3 "$R/io_probe.py"` | 0 | Bốn vị trí lỗi Git cô lập đều 12 → 0. OID hỏng P/Q đều 12 → 0 |
| `python3 "$R/chot.py"` | 0 | Năm biến thể classifier, kiểm đầu ra helper và ngoại lệ |
| `python3 "$R/audit2191.py"` | 0 | 34 neo K duy nhất trên base. Chỉ hai neo dự kiến mất khi mô phỏng M1 |
| `python3 "$R/more.py"` | 0 | Graft, replace, lịch sử ba verdict, bảy log và commit thật |
| `python3 "$R/isolated.py"` | 0 | Tái hiện riêng các lỗi nhận tín dụng và `do_san` |
| `python3 "$R/harness.py"` | 0 | Mutant harness thiếu đối chứng vẫn được runner trả 0 |
| `python3 "$R/pc.py"` | 0 | Ba phản chứng nền trả 1. `pc2` giữ đích cũ sau thay thế trả 0 |
| `python3 "$R/n4.py"` | 0 | Sáu context, hai workflow, sai PR, attempt, suite, app, ID và trang |

Các script mô phỏng trả rc 0 khi hoàn thành phép đo. Các kết quả sai của đối tượng được đo đã ghi riêng trong FINDINGS.

**Lượt tập trung trên clone sạch của base**

```bash
python3 "$DO/tap_trung.py" --ky-vong "$DO/ky_vong_k.json" \
  .claude/dev/packet_loop_test.py k2g2156_ < /dev/null
```

rc 0.

```text
nền: 25/25 đạt · BỎ QUA: 0
TAP_TRUNG: ca_dich=22 doi_chung=3 dot_bien=34 ok=32 do_san=2 loi=0 rc_goc=1 rc=0
```

Đối chiếu với `nen-k.log` bằng `diff` trả 0 sau khi loại cảnh báo Python, hai dòng metadata cuối log và chuẩn hóa SHA động của fixture.

Giữ nguyên kết quả gốc `rc_goc=1` với hai mutant sống `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

**Ruff**

```bash
python3 -m ruff check --no-cache --select F --output-format concise \
  .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py
```

rc 1, đúng 16 lỗi nền.

| Tệp | F841 | F401 | F541 | F811 |
|---|---:|---:|---:|---:|
| `packet_loop.py` | 3 | 0 | 0 | 0 |
| `packet_loop_test.py` | 0 | 8 | 2 | 3 |

Thêm biến cục bộ không dùng trong bản sao riêng làm F841 tăng 3 → 4, Ruff rc 1. Phép so delta phân biệt được.

### Trạng thái và giới hạn

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, classifier, đồ thị ngẫu nhiên, 19 ca luật B, lịch sử 150 merge, tái lập log nền và validator |
| `failed` | Hai mutant sống của nền ở kết quả thô, Ruff nền, các phản chứng nghiệm thu nêu trong FINDINGS |
| `skipped` | Không có ca bị bỏ qua trong lượt tập trung nền thực tế |
| `not_run` | Windows, full mutant audit, selftest trọn bộ, CI PR/master và gate trên H thi công |
| `not_measured` | GitHub readback trực tiếp, checkout và workflow-definition của run thực, model/effort phục vụ, chi phí bộ nhớ của bản thi công |

Một số lượt dựng thử ban đầu lỗi setup vì bản sao thiếu tài liệu đối chứng, fixture workflow vắng và cách thêm phần tử vào `frozenset`. Đã sửa riêng công cụ đo trong scratch rồi chạy lại. Không dùng những lỗi setup đó làm bằng chứng nghiệp vụ.

Checkout cuối lượt sạch cả tracked, untracked và ignored. HEAD, tree, băm index và băm tổng nội dung tracked không đổi giữa hai mốc quan sát. Đã dọn toàn bộ scratch thử nghiệm. `/tmp/.git` là mount trống, chỉ đọc, có sẵn trước lượt review và vẫn trống. Không đăng gì lên GitHub.

## Bản ghi verdict_lop

Đã ghi `/tmp/wp2191-d1/dac_ta-1.json`.

SHA-256 `dd6c0615ccc4bc514bad0c7b8a25dcc9de06ae47511852e37523d0d85689f884`.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2191-d1/dac_ta-1.json
```

**rc 0**

```text
kiem-verdict HỢP LỆ: wp2191 dac_ta-1 ket_luan=changes_requested
```

KET_LUAN: request_changes
