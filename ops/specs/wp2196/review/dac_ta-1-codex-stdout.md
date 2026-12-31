# REVIEW ĐẶC TẢ wp2196 r1 — lượt 1

**Đề nghị sửa trước khi đóng băng.** Còn 5 finding thuộc 5 lớp mở, gồm 3 P1, 1 P2 và 1 P3. Không có P0.

Phép giao `P ∩ Q` đúng trên các đồ thị đã đo. Tuy nhiên, M1 còn trường hợp đọc sai tệp workflow, và bốn điều kiện nghiệm thu vẫn cho qua một số kết quả xanh giả.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2196-spec-r1` |
| `reviewed_sha` | `a94ae9d639777906fd87ef09b1a57ff3bc2259d7` |
| Tree | `ff8435d5189fe0fa78ddbf08979ad484e6cd62c0` |
| Base | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| Blob đặc tả | `67ea40342b905e865c533728ee0999680707cf41` |
| SHA-256 | `0885c16617e4dcb4bd363d960d130d1e7d7d5f923c43a60fe24cd87a2dd557ff` |
| Revision | 1, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Model, effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Run ID | `6b580db9047a417c89a29f91e1c323bf` |
| Sandbox | `workspace-write`, tuân thủ chỉ đọc checkout |

Đã kiểm băm trước khi đọc. Blob Git và bản trên đĩa khớp. Effective write set dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Executor dự kiến là Antigravity.

## FINDINGS

### F03 — P1 — `k2-nguon-goc-nhanh-dich`

**Vị trí** — `ops/specs/wp2196.md:59–67,105–124`, `packet_loop.py:3248–3266`.

M1 chưa bảo đảm `ls-tree` đọc đường dẫn workflow tính từ gốc kho. Git diễn giải đường dẫn theo thư mục hiện hành mà `-C` chọn. CLI `kiem-merge` mặc định lấy `--root=.`.

Tôi dựng đồ thị B → U → M, U đổi workflow thật, M khôi phục bản B. H rẽ tại B. Đồng thời có một tệp `docs/twin/.github/workflows/ci.yml` giữ nguyên suốt lịch sử.

| Nơi chạy CLI M1 mô phỏng | rc | Kết quả |
|---|---:|---|
| Gốc kho | 12 | Chặn đúng |
| Thư mục con không có workflow | 12 | Không đo được |
| `docs/twin`, truyền `--root` | **0** | Cho qua sai |
| `docs/twin`, mặc định `--root=.` | **0** | Cho qua sai |
| Gốc linked worktree | 12 | Chặn đúng |
| `docs/twin` trong linked worktree | **0** | Cho qua sai |

Cùng H `8b4b885692f0687863675ffbf08ff3cb891911fd`, B `737922ae22385e3cda5e18a1034d9042c8a6ce4d` và M `9ac4c6e938af66e39029f765a221f413986409ff`.

Thử thêm `--full-tree` ở cả hai vị trí `ls-tree` trong mô phỏng, tất cả các trường hợp trên đều chặn đúng, rc 12.

**Đề xuất** — Quy định cách cố định đường dẫn theo gốc kho cho cả kiểm tip và `ban(X)`. Khóa bằng fixture thư mục con có workflow trùng tên, cộng đối chứng linked worktree. Tránh cách sửa buộc `.git` phải là thư mục vì sẽ phá A14.

Phản chứng này độc lập với `url.insteadOf` đã tách sang #2197.

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — đặc tả dòng 141–145, 167–168, `do/tt_manh.py:10–17`, `packet_loop_test_manh.py:72–111`.

`tt_manh.py` chuyển việc chấm cho `_legacy_main` đúng như khai báo. Điểm thiếu nằm ở điều kiện đọc kết quả. Số ca kỳ vọng được suy từ danh sách đang đăng ký, còn tập đột biến được suy từ chính các đích hiện tại.

Tôi chạy ba clone riêng với M1 và bảng A mô phỏng, qua nguyên đường `tt_manh.py`.

| Biến thể | Nền | Chọn/chạy đột biến | `ok` mới | Tổng lỗi | (a)–(d) |
|---|---:|---:|---:|---:|---|
| Đối chứng | 36/36 | 45/45 | 13 | 2 | Đạt |
| Bỏ A14, một ca cũ và làm một đột biến cũ rơi khỏi tập chọn | 34/34 | 44/44 | 13 | 2 | **Đạt sai** |
| Sai neo một đột biến đỏ sẵn, đổi đích A5 sang A1, A3 chết vì lỗi nội bộ | 36/36 | 45/44 | 13 | 2 | **Đạt sai** |

Cả ba lệnh trả rc 1.

Ở biến thể thứ hai, `k2g2156_bo_lease_branch` biến mất khỏi lượt chạy. Ở biến thể thứ ba, `k2g2156_bo_schema_prs` đổi từ `VẪN XANH` thành `không tìm thấy mỏ neo`. Điều kiện (b) vẫn đạt vì chỉ so tên.

Phản chứng trùng ID của wp2191 đã được chặn trên base mới. Thêm một `k2g2196_worktree` trùng tên làm bộ chạy trả rc 1 trước lượt nền, có thông báo chỉ rõ ID.

**Đề xuất** — Ngay tại mục 5, đối chiếu tập tên ca với 22 ca nền cộng 14 ca mới, tập đột biến với danh sách nền trừ hai tên được thay và cộng 13 tên mới. Kiểm quan hệ đích, số lượt thực chạy và chữ ký đầy đủ của hai lỗi cũ. Dùng log và bảng đăng ký có sẵn. Chỉ ghim tổng số vẫn có nguy cơ mất một ca rồi bù bằng một ca khác.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — đặc tả dòng 130–134, 141–145, 221–223, `packet_loop_test.py:9308–9342,9355,22977–22982`, `packet_loop.py:3614–3624`.

Mục 4 yêu cầu thông điệp nguyên văn trên đúng luồng. `_k2g_chay` lại ghép `_txt(stderr)` với `_txt(stdout)` rồi tìm chuỗi con. `_legacy_main` cũng không xác nhận nguyên nhân chết của từng ca `k2g2196_`.

**Bằng chứng tự đo**

| Biến thể | Kết quả thực | Bộ chấm |
|---|---|---|
| A3 chuyển dòng `THIẾU K2 CI` sang stdout | Sai luồng | Ca vẫn xanh |
| A1 chuyển dòng thành công sang stderr | Sai luồng | Ca vẫn xanh |
| A3 gây `TypeError` trong `_dk` | rc 12, lỗi nội bộ | `GIET` |
| A3 thoát 2, hai luồng rỗng | rc 2 | `GIET` |
| Lỗi dựng fixture `OSError` | Chưa đo tính chất | `GIET` |
| `CliSapDo` trực tiếp hoặc lồng trong ngoại lệ | CLI sập | `TIN_DUNG_GIA` |
| Traceback có banner | CLI sập | `TIN_DUNG_GIA` |

A3 gây `TypeError` còn nhận dòng `ok` trong lượt tập trung đủ bốn điều kiện ở F05.

Một biểu hiện liên quan đến chữ ký `_git_do` mới cũng tái hiện được. `_rev_list_loi` ở dòng 9355 chưa nhận `khong_thay`. Với `git_loi=True`, K2 trả thông điệp `TypeError: ... unexpected keyword argument 'khong_thay'`, trong khi `cong_c_k1_git_loi` vẫn xanh. Khi trình giả lập chuyển tiếp tham số từ khóa, K2 báo đúng `K2 tập P lỗi`.

A12 dùng fixture mặc định còn sinh lỗi K1 cùng K2. Dùng đặc tả fixture trung tính như `k2g2156_a3_kho_nong` thì chỉ còn K2.

**Đề xuất** — Giữ đường chạy hiện có. Quy định bằng chứng đọc riêng bytes stdout/stderr từ `_c1106` cho ca mới và xác nhận từng mutant đổi đúng kết quả dự kiến. Cập nhật trình giả lập `_git_do` trong tệp test để chuyển tiếp tham số. Khóa bằng các phản chứng sai luồng, rc 2 và lỗi nội bộ trên. Tránh biến kiểm tra thành quy tắc đòi stderr chỉ có một dòng khi fixture còn điều kiện độc lập khác.

Không cần dựng helper trạng thái đóng hoặc bộ chạy riêng để thực hiện các phép đối chiếu này.

### F06 — P2 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — đặc tả dòng 118–134, 147–165, 210, `do/k2_canh.py:129–158`.

Cả 13 đột biến được chỉ định đều đổi màu đúng ca trong mô phỏng của tôi. Tuy nhiên, bảng A chưa phân biệt đầy đủ phiên bản dùng để so sánh ở bước 4.

Tôi giữ nguyên phép kiểm workflow tồn tại tại B và phép giao P ∩ Q, chỉ thay bản tham chiếu khi so từng commit bằng bản của H.

**Kết quả qua cả lượt tập trung**

```text
nền: 36/36 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=36 dot_bien=45 luot=45
```

Đủ 13 dòng `ok` mới. Sau khi chuẩn hóa SHA fixture, phần kết quả chấm khớp lượt đối chứng.

Hai đồ thị mới phân biệt được lỗi này. H và B rẽ từ một tổ tiên chung, workflow ở H khác B.

| Lịch sử sau B | M1 đúng | So với H ở bước 4 |
|---|---:|---:|
| M giữ workflow của B | 0 | **12** |
| M đổi workflow của B về bản H | 12 | **0** |

Ở ca thứ hai, blob tại B bắt đầu bằng `ecad976f2c`, tại H và M cùng bắt đầu bằng `c87443c43f`.

Tôi cũng kiểm hai biến thể rộng hơn. Đổi B thành `merge-base(H,B)` xuyên suốt phép tính và đổi luôn phép đọc ban đầu thành `ban(H)` đều làm lượt tập trung xuất hiện lỗi thứ ba nhờ đột biến cũ. Vì vậy chỉ kết luận xanh giả cho biến thể bước 4 đã đo.

Hai điểm bổ sung trong cùng lớp:

- A14 ghi rõ không có đột biến. Thử buộc `.git` là thư mục làm A14 đổi từ rc 0 sang 12.
- Dòng 210 khai mỗi đột biến đã đổi màu trong `k2_canh.py`, nhưng `BIEN` chỉ có 10 tên. `bo_cau_chan` và `bo_kiem_goc` chưa có trong mô phỏng ấy.

**Đề xuất** — Bổ sung hai chiều phân biệt B với H, có thể dùng đồ thị `d2` đã có và biến thể đổi workflow sau B. Gắn đột biến so sai bản tham chiếu vào đúng bước 4. Ghi rõ phản chứng cho A14 và phân biệt kết quả của 10 đột biến mô phỏng với 13 đột biến nghiệm thu. Giữ riêng ba mốc fixture để tránh sinh lỗi K0 khi B không là tổ tiên H.

### F11 — P3 — `moc-do-va-bo-dem`

**Vị trí** — đặc tả dòng 10–12, 73–74, 228–235, `do/k2_lich_su.log:1–4`.

Lời khai mọi số đo chạy trên `6504f71` không khớp log lịch sử. Log ghi nguyên OID `60404e6a4815962d81a3a197362996f137bd251d` và có SHA-256 giống hệt hiện vật của wp2191.

Tôi chạy lại trên hai bản sao với `origin/master` lần lượt neo đúng hai OID.

| Mốc lịch sử | Số merge | Nền chặn | Luật B chặn | Tip khác B | Lệch |
|---|---:|---:|---:|---:|---:|
| `60404e6` | 150 | 52 | 18 | 18 | 34 |
| `6504f71` | 150 | **51** | **17** | **17** | 34 |

Cả hai rc 0. Danh sách 34 trường hợp lệch giữ nguyên, gồm `8a708cf`.

`k2_giao.log` cũng được dùng lại từ wp2191. Phép đo đồ thị ngẫu nhiên độc lập với lịch sử kho và tôi tái hiện được toàn bộ số liệu của nó.

**Đề xuất** — Ghi đúng nguồn và thời điểm từng hiện vật kế thừa. Cập nhật số lịch sử tại base mới hoặc ghi rõ đó là số lịch sử tại base cũ. Khi đóng lớp, so cả ba số hạng 51/17/17 và danh sách sai khác. Chỉ đối chiếu hiệu số 34 sẽ tiếp tục bỏ sót lỗi này.

## BẢNG LỚP

Đã tự đếm sáu JSON `verdict_lop` trên hai nguồn:

- wp2182 tại `3f968075255282e67b861eda6d61583ee4398310`.
- wp2191 tại `f180b70b3ecd1dcf1e46c58fafd1316655fb5c9f`.

Mỗi slug chỉ tính một lần trong một lượt không approve. Áp Q3 khi chuyển packet.

| `class_slug` | wp2182 | wp2191 gồm kế thừa | Vào wp2196 | Sau lượt này | Finding mở | Kiểm đóng lớp |
|---|---:|---:|---:|---:|---|---|
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 2 | **3** | F03 · P1 | Đọc đúng workflow từ gốc và thư mục con |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 2 | **3** | F05 · P1 | Đủ ID, đích, lượt chạy và chữ ký đỏ |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 2 | **3** | F07 · P1 | Đúng luồng, đúng lý do chết, không tín dụng lỗi nội bộ |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 2 | **3** | F06 · P2 | Phân biệt bản B với H ở bước 4 |
| `moc-do-va-bo-dem` | 3 | 5 | 2 | **3** | F11 · P3 | Số hạng và OID nguồn khớp |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 2 | — | N4 riêng đã ra ngoài phạm vi |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | — | Giao hai lệnh và đối chiếu đồ thị |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | — | Thuộc phạm vi wp2192 |
| `ke-thua-lop` | 0 | 1 | 0 | 0 | — | Không đạt ngưỡng kế thừa Q3 |

**Tổng cộng 5 finding, 5 lớp mở.** Số lần khai ở mục 7 khớp phép đếm độc lập. Tôi giữ số kế thừa của `tuong-thich-gop-comment` dù phần thi công thuộc wp2192.

Theo ADR-0069 Q4, cả năm lớp mở đều đã xuất hiện lần thứ ba sau kế thừa. Phiên điều phối cần mục sổ `xet_lai_cach_lam` mới neo `loai=dac_ta luot=1` theo Q6 trước khi tiếp tục. Chưa chạm dừng cứng lần thứ năm của wp2196. Tỷ lệ hội tụ nội bộ wp2196 là `N/A` vì đây là lượt đầu.

### Phạm vi kế thừa từ wp2191 lượt 3

| Finding cũ | Kết quả kiểm lại |
|---|---|
| F03 | `insteadOf` thuộc #2197. M1 chặn đủ 13 biến đã khai. Còn biểu hiện mới về nguồn tệp tại F03. |
| F05 | Trùng ID đã bị chặn trên base mới. Độ phủ và chữ ký đỏ vẫn hở. |
| F06 | A12 đã ghi đúng U. Các mutant của helper cũ ra ngoài phạm vi. Còn thiếu phép phân biệt bản B tại bước 4. |
| F07 | Helper cũ đã bỏ. Sai luồng và tín dụng lỗi nội bộ vẫn tái hiện qua đường hiện hành. |
| F09 | Bộ kiểm N4 riêng đã bỏ có lý do. Không tính là đã vá các lỗi của bộ kiểm ấy. |
| F11 | Bộ kiểm mốc giờ riêng đã bỏ. Sai lệch OID và số liệu lịch sử vẫn áp dụng. |

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, root, `core.abbrev=7`. Các phép mô phỏng chạy trên bản sao tạm dưới `/tmp`.

### Mã nền và hiện vật

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check origin/master..HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease mô phỏng | 0 | 19.511 byte, `None` |
| Ba phép kiểm OID ADR-0053 và ADR-0055 | 0/128/0 | Đúng điều kiện tại ref được cấp |
| `python3 "$DO/tt_manh.py" k2g2156_` | 1 | 22/22, 34 đột biến, 32 `ok`, đúng hai lỗi đã biết |
| `python3 k2_canh.py <thư mục rỗng>` | 0 | 25/25, cả 10 đột biến đổi màu |
| `python3 k2_giao.py` với bốn cấu hình | 0 từng lượt | 2.250 bộ, giao lệch 0 |
| `python3 k2_lich_su.py <clone> 150` | 0 | Hai kết quả tại F11 |
| Ruff pin/probe contract | 0 | 3 vị trí, danh sách lỗi rỗng |
| Bare Ruff `--no-cache --select F` trên hai tệp | 1 | Đúng 16 lỗi nền đã khai |

Lượt tập trung nền mất 118,645 giây. Phần chấm từ danh sách ca đến dòng tổng khớp `tt_manh_nen.log` sau khi chuẩn hóa SHA fixture.

Bốn hạt giống `2191`, `2182`, `7`, `31` cho số bộ lệch của lệnh gộp lần lượt 76, 99, 58, 213. Tổng 446.

### Ma trận nghiệm thu trên M1 mô phỏng

| Tiêu chí | M1 | Đột biến | Kết quả sau đột biến |
|---|---:|---|---|
| A1 | 0 | `bo_ancestry` | 12 |
| A2 | 12 | `chi_hai_dau` | 0 |
| A3 | 12 | `bo_cau_chan` | 0 |
| A4 | 12 | `bo_commit_gop` | 0 |
| A5 | 0 | `bo_ancestry_c6` | 12 |
| A6 | 12 | `chi_blob` | 0 |
| A7 | 12 | `tha_vang` | 0 |
| A8 | 12 | `quay_lai_lenh_gop` | 0 |
| A9 | 0 | `chi_P` | 12 |
| A10 | 12 KDD | `bo_kiem_graft` | 0 |
| A11 | 12 | `bo_khong_thay` | 0 |
| A12 | 12 KDD | `bo_kiem_bien` | 12, lý do kho nông |
| A13 | 12 KDD | `bo_kiem_goc` | 12, chặn workflow đổi |
| A14 | 0 | Tự thử buộc `.git` là thư mục | 12 |
| R1 | Đủ (a)–(d) ở đối chứng | Ba phản chứng F05–F07 | Còn xanh giả |
| R2 | Đúng số Ruff nền | Thêm biến thừa, khoảng trắng cuối dòng, tệp thứ ba và vượt trần | F841 tăng 3→4, `diff --check` rc 2, 3 tệp, +456 dòng |

KDD là `KHÔNG ĐO ĐƯỢC`.

Trên mã nền, A1 và A5 trả 12 do workflow đổi, A9 và A10 trả 0, A12 trả 12 vì kho nông khi cô lập K1.

Đã kiểm đủ 13 biến môi trường theo thứ tự, kể cả giá trị rỗng, trước mọi lời gọi Git của M1. Đối chứng có 11 lời gọi Git đều mang `--no-replace-objects` và giữ môi trường thừa kế. Graft trong thư mục chung của linked worktree bị từ chối.

Riêng `k2_canh.py` chỉ kiểm tập `THEM`. Chạy với `GIT_PREFIX=""` thừa kế vẫn cho 25/25, nên hiện vật đó chưa chứng minh việc kiểm toàn bộ môi trường thực.

Dạng stderr đo được ở A3:

```text
  THIẾU  K2 CI: .github/workflows/ci.yml: tệp workflow đã đổi trên master (2a78ac0605a3) ngoài tổ tiên của 123c1cf66533 — cần cập nhật nhánh và chạy lại CI
CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI
```

Lỗi dựng fixture A6 ban đầu do mode ở index khác worktree đã được sửa trong scratch rồi đo lại. Không tính lỗi dựng đó là bằng chứng giết mutant.

### Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, kiểm băm, phép giao, 25 ca mô phỏng, 14 ca CLI M1 và 13 mutant chỉ định, kiểm schema verdict |
| `failed` | Các phản chứng F03, F05, F06, F07, F11. Bare Ruff nền rc 1 với số lỗi đúng khai báo. Lượt tập trung nền rc 1 |
| `skipped` | Không có ca nào bị bỏ qua trong các lượt tập trung đối chứng |
| `not_run` | Windows native, full mutant audit, selftest trọn bộ, CI PR và CI master |
| `not_measured` | Xác thực remote thật, freshness GitHub ngoài ref được cấp, model/effort phục vụ từ receipt hoàn tất, gate trên code H chưa tồn tại |

### Windows và M9

Theo ADR-0060 M3, bước 1 không khớp vì nhánh đặc tả chứa `ops/specs/**`. Bước 2 khớp vì diff thêm mã Python có `subprocess` và `pathlib`. Dừng tại bước 2.

**Windows `required`.** `_phan_loai_windows` trả `required`. `_cham_m9` trả `True` vì diff chạm `ops/**/*.py`. Hai tệp thi công dự kiến cũng thuộc `.claude/dev/**`.

Chưa có lời miễn. Hai phép chạy này nằm ngoài lượt review đặc tả hiện tại.

## Verdict và kiểm tra cuối

Đã ghi `/tmp/wp2196-d1/dac_ta-1.json`.

SHA-256 của verdict là `f9331df08dd6c9e7438ab43e1324e061334b29bffade69bff31cb15c6bc1dcd7`.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d1/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2196 dac_ta-1 ket_luan=changes_requested
rc=0
```

Đã dọn toàn bộ bản sao và script thử nghiệm. HEAD, tree, băm đặc tả và index giữ nguyên. Checkout sạch cả tracked, untracked và ignored tại hai mốc quan sát. Không đăng gì lên GitHub.

`/tmp/.git` là điểm gắn tmpfs rỗng, chỉ đọc, đã tồn tại trước lượt đo. Tôi không tạo hoặc gỡ điểm gắn này.

KET_LUAN: request_changes
