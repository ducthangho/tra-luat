# REVIEW ĐẶC TẢ wp2206 r2 — lượt 2

**Đề nghị chưa đóng băng đặc tả.** Còn 7 finding thuộc 5 lớp mở, gồm 2 P1, 4 P2 và 1 P3.

Phép giao `P ∩ Q` đúng trên các đồ thị đã thử. M1 vẫn có trường hợp đọc sai tip và cho qua thay đổi workflow. Bộ nghiệm thu cũng chưa phát hiện được hai biến thể vi phạm hợp đồng môi trường.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đối chiếu `d7612eb` với `4942a17`, đọc báo cáo lượt 1 và chạy lại các phản chứng trên mô phỏng r2.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F26 | **VÁ HỜ** | `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_NAMESPACE` trỏ tới B đều bị r2 vô hiệu hóa đúng. Tuy nhiên, cấu hình Git chọn namespace qua danh sách cho phép vẫn khiến K2 đọc B thay M và trả rc 0. |
| F27 | **ĐÃ VÁ THẬT** | A9 ba lượt trả 12/12/12. Biến thể ưu tiên `GIT_GRAFT_FILE` thừa kế trả 12/12/0. Bỏ phép gán graft trả 0/0/12. |
| F28 | **ĐÃ VÁ THẬT** | A14 và A15 lượt thay B trả 0/12. Đổi thành `sach=(x != base_sha)` trả 12/0. Hai lượt thông thường vẫn trả 0/12. |
| F29 | **VÁ HỜ** | Ba biến được bổ sung ở r2 đã được cô lập và khôi phục đúng. Tuy nhiên, `GIT_NAMESPACE` và `GIT_SHALLOW_FILE` thừa kế vẫn làm hỏng các fixture mới. |
| F30 | **ĐÃ VÁ THẬT** | Mục 3 đã bỏ yêu cầu kiểm `--git-common-dir`. Dòng 137 là chỗ duy nhất còn tên ấy và ghi rõ đã bỏ. M1 mô phỏng đạt sáu điều kiện mà không gọi lệnh này. |
| F31 | **VÁ SINH LỖI MỚI** | Tiền tố, số đo shallow và mốc lời gọi Codex đã đúng. Bản sửa danh sách ca mô phỏng đã bổ sung `e5`, loại `e2`, nhưng làm mất `e1`, ca duy nhất bắt `bo_kiem_graft` trong mô phỏng cũ. |

## FINDINGS

### F26 — P1 — `k2-nguon-goc-nhanh-dich`

**Danh sách cho phép vẫn cho cấu hình Git chọn namespace khác trên cùng remote.**

**Vị trí** — `ops/specs/wp2206.md:73–76,116,131–136,198–203,324–326,333`.

Tôi dựng A13 bằng `_k2g_chay`, giữ nguyên H, URL `../o.git`, kho bare và dữ liệu PR. Trong kho bare, namespace `x` có cùng PR head H nhưng master tại B.

Cấu hình được truyền qua ba biến nằm trong danh sách cho phép của M1.

```text
GIT_CONFIG_COUNT=1
GIT_CONFIG_KEY_0=remote.origin.uploadpack
GIT_CONFIG_VALUE_0=git --namespace=x upload-pack
```

| Điều kiện | Tip K2 đọc | Số commit trong giao | rc `kiem-merge` |
|---|---|---:|---:|
| Bình thường | `0fb177cfb998` | 2 | 12 |
| `GIT_DIR` chọn bản sao tại B | `0fb177cfb998` | 2 | 12 |
| `GIT_COMMON_DIR` chọn bản sao tại B | `0fb177cfb998` | 2 | 12 |
| `GIT_NAMESPACE=x` | `0fb177cfb998` | 2 | 12 |
| Cấu hình trên, namespace tại M | `0fb177cfb998` | 2 | 12 |
| Cấu hình trên, namespace tại B | `d539d7892c3d` | 0 | **0** |
| Bỏ cấu hình | `0fb177cfb998` | 2 | 12 |

Tái hiện thêm trên A18 bằng cấu hình global trong HOME cô lập. M1 loại `GIT_CONFIG_GLOBAL=/dev/null` của bộ test, khiến cấu hình global được đọc lại và cũng trả rc 0.

Phản chứng giữ nguyên kho và URL, không sử dụng `url.insteadOf`. Tôi phân biệt trường hợp này với nợ đổi remote #2197.

**Đề xuất.** Sửa M1 tại lời gọi `ls-remote`, quy định rõ cách ngăn cấu hình chọn namespace. Tôi đã thử ghim `--upload-pack=git-upload-pack` trên các fixture cục bộ. Cả hai đường cấu hình trên trở lại rc 12 đúng lý do, A19 vẫn rc 0. Cần kiểm tính tương thích với transport thực tế trước khi chọn cách sửa này.

### F32 — P1 — `neo-va-ngu-nghia-dot-bien`

**A18 chưa kiểm đủ việc loại biến chọn kho.**

**Vị trí** — `ops/specs/wp2206.md:132–134,168–170,179,198–200,245`.

Tôi thay riêng điều kiện lọc của môi trường mô phỏng để giữ thêm `GIT_DIR`. Mọi biến khác và hai phép gán cuối giữ nguyên.

| Phép đo | M1 | Biến thể giữ `GIT_DIR` |
|---|---:|---:|
| 19 ca A1–A19 | 19/19 | **19/19** |
| Kho thay thế có master tại B | 12 | **0** |

A18 chỉ thay namespace. A11 chỉ thay nguồn shallow. Không ca nào phát hiện việc giữ lại đúng một biến chọn kho đã có phản chứng thực tế từ F26.

**Đề xuất.** Thêm lượt cho A18 với bản sao có master tại B và đối chứng tại M. Thêm đột biến giữ riêng `GIT_DIR`. Dựng và kiểm các ref trước khi thay môi trường để tránh làm sai chính fixture.

### F29 — P2 — `doi-chung-va-do-phu-r1`

**Các ca mới vẫn phụ thuộc biến môi trường có sẵn trước khi dựng kho.**

**Vị trí** — `ops/specs/wp2206.md:160–162,183–185,205–210,310`; `packet_loop_test.py:69–116,9381–9402`.

Chạy lại phản chứng lượt 1 bằng `packet_loop_test_manh.chay` cho A9–A11.

| Môi trường | Nền | Đột biến bị bắt | rc |
|---|---:|---:|---:|
| Bình thường | 3/3 | 2/2 | 0 |
| `GIT_GRAFT_FILE=/dev/null` | 3/3 | 2/2 | 0 |
| Thêm `GIT_REPLACE_REF_BASE` và `GIT_NO_REPLACE_OBJECTS=1` | 3/3 | 7/7 | 0 |

Các giá trị cũ được khôi phục đầy đủ.

Quét tiếp toàn bộ 23 lượt của 18 ca mới cho kết quả khác.

| Môi trường tiến trình cha | Theo r2 | Cô lập trước `_k2g_chay` |
|---|---:|---:|
| `GIT_NAMESPACE=previous` | **0/23** | 23/23 |
| `GIT_SHALLOW_FILE=/dev/null` | **16/23** | 23/23 |

Namespace thừa kế tác động ngay khi dựng và đẩy ref vào bare. Biến shallow làm K1 đỏ ở các ca cần rc 0, gồm A1, A4, A8, hai lượt A14, A16 và A19.

**Đề xuất.** Cô lập các biến nguồn đồ thị mà fixture sử dụng trước khi gọi `_k2g_chay`, đặt lại biến cần cho từng phản chứng sau khi dựng kho, khôi phục toàn bộ trong `finally`. Đo cả trạng thái có và vắng biến. Không cần sửa bộ chấm chung.

### F33 — P2 — `neo-va-ngu-nghia-dot-bien`

**A19 chỉ kiểm cặp cấu hình số 0 trong khi M1 yêu cầu giữ mọi chỉ số.**

**Vị trí** — `ops/specs/wp2206.md:132–134,170,201–203,246,324–326`.

Tôi đổi riêng biểu thức của M1 mô phỏng.

```text
GIT_CONFIG_(KEY|VALUE)_[0-9]+
→ GIT_CONFIG_(KEY|VALUE)_0
```

Biến thể này đạt **đủ sáu điều kiện nghiệm thu**, gồm 40/40 ca, 56 lượt đột biến, hai lỗi nền và ba diff rỗng.

Khi dịch cấu hình cần thiết sang vị trí khác trong A19, kết quả đảo.

| Cấu hình | M1 | Biến thể |
|---|---:|---:|
| Một cặp, URL ở chỉ số 0 | 0 | 0 |
| Hai cặp, URL ở chỉ số 1 | 0 | 12 |
| Ba cặp, URL ở chỉ số 2 | 0 | 12 |

Biên nhận `ls_remote_github.log` của chính đặc tả ghi nhận ba cặp cấu hình.

**Đề xuất.** A19 cần ít nhất hai cặp, đặt cấu hình quyết định ở chỉ số sau 0 và thêm đột biến chỉ giữ chỉ số 0.

Tôi cũng đã thử dùng đường dẫn cục bộ chưa tồn tại thay `kho-ao:o`. M1 vẫn đạt, cả biến thể trên và `bo_giu_van_chuyen` đều đỏ. Cách dựng này tránh phụ thuộc SSH khi bỏ cấu hình rewrite. Trong mô phỏng, tôi đã vô hiệu hóa transport SSH qua cấu hình của HOME tạm.

### F34 — P2 — `muc-tieu-va-pham-vi`

**Hợp đồng Packet thiếu A18 và A19.**

**Vị trí** — `ops/specs/wp2206.md:51,124–125,245–246`.

Đọc khối YAML và đối chiếu tập ID với mục 5.

| Nguồn | Số tiêu chí |
|---|---:|
| `acceptance_criteria` | 20 |
| A1–A19 và R1–R3 | 22 |
| Thiếu | A18, A19 |

Hai ca mới đều có trong ba tệp kỳ vọng và thuộc phần sửa F26.

**Đề xuất.** Bổ sung hai ID vào hợp đồng trước khi đóng băng. Kiểm hai chiều tập ID giữa YAML và mục nghiệm thu để phát hiện cả thiếu lẫn thừa khi đổi revision.

### F35 — P2 — `doi-chung-va-do-phu-r1`

**Điều kiện dựng của A9(ii) và A10(ii) chưa xác nhận đúng tính chất cần đo.**

**Vị trí** — `ops/specs/wp2206.md:187–192,205–212,310`.

| Điều kiện | Kết quả tự đo |
|---|---|
| A9(ii), `--root=wt/sub`, kiểm `wt/sub/.git` là tệp | `False`, ném `AssertionError` |
| A9(ii), kiểm `.git` ở `git rev-parse --show-toplevel` | `True`, count 1 |
| A10(ii), replace hoạt động | Có ref, cây khớp, count 1 |
| A10(ii), vô hiệu hóa replace | Vẫn có ref, cây vẫn khớp, count 2 |

A9(ii) quy định thư mục chạy là `sub`, nhưng lại yêu cầu `.git` của gốc chạy là tệp. Tôi dùng gốc worktree để chạy mô phỏng đầy đủ.

A10(ii) thay cha mà giữ nguyên cây. Phép so cây không xác nhận được việc thay cha đã có hiệu lực.

**Đề xuất.** A9(ii) kiểm `.git` tại gốc worktree liên kết và giữ `--root=wt/sub`. A10(ii) kiểm trực tiếp cha hoặc `rev-list --count B..M = 1` trong môi trường fixture. Giữ phép so cây cho các lượt thực sự thay cây. Hai kiểm tra này thực hiện được ngay trong `doi`.

### F31 — P3 — `moc-do-va-bo-dem`

**Tham chiếu mô phỏng cũ vẫn chưa đầy đủ.**

**Vị trí** — `ops/specs/wp2206.md:99–102`; `do/k2_canh.log:61,64,70,73,99,101`.

Chạy lại `k2_canh.py` cho kết quả sau.

| Ca cũ | Kỳ vọng | Đột biến kiểm chốt cũ |
|---|---|---|
| `e1_graft` | `khong_do_duoc` | `bo_kiem_graft` |
| `e2_replace` | `chan` | Không thuộc hai chốt từ chối cũ |
| `e4_bien_shallow` | `khong_do_duoc` | `bo_kiem_bien` |
| `e5_bien_graft` | `khong_do_duoc` | `bo_kiem_bien` |

R2 chỉ liệt kê hai ca `e4`, `e5`. `e1` là ca duy nhất đổi màu dưới `bo_kiem_graft`.

**Đề xuất.** Ghi đủ ba ca `e1`, `e4`, `e5` tại mục 2 và nối từng ca với đúng chốt cũ. Đối chiếu lại bằng danh sách `DOT_BIEN` của log để tránh tiếp tục bỏ sót khi sửa danh sách bằng tay.

## BẢNG LỚP

Đã tự đếm 13 bản ghi `verdict_lop` trước lượt này, mỗi lớp tối đa một lần trong một lượt. Áp dụng ADR-0069 Q3 tại từng lần chuyển packet.

Nguồn lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, hồ sơ lượt 1 tại `8f06fd5` và r2 tại `4942a17`.

| class_slug | wp2182 | wp2191 | wp2196 | wp2200 | Vào wp2206 | Lượt 1 | Lượt 2 | Finding mở |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 2 | 3 | **4** | F32, F33 · P1 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 2 | 3 | **4** | F31 · P3 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | — |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 2 | 3 | **4** | F29, F35 · P2 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | — |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 2 | 3 | **4** | F26 · P1 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | — |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 0 | 1 | **2** | F34 · P2 |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | — |

Mục 7 khai đúng tám lớp kế thừa. Hai tỷ lệ hội tụ của wp2200 là 3/6 và 2/3, khớp đặc tả.

### Phép kiểm đóng lớp

| Lớp | Điều kiện xác nhận |
|---|---|
| `k2-nguon-goc-nhanh-dich` | Cùng H, URL và bare, thay namespace qua môi trường lẫn cấu hình vẫn đọc đúng tip |
| `neo-va-ngu-nghia-dot-bien` | Bắt được cả biến thể giữ `GIT_DIR` và biến thể chỉ giữ cặp cấu hình số 0 |
| `doi-chung-va-do-phu-r1` | Fixture đạt khi biến cha có/vắng, khôi phục đầy đủ, kiểm đúng gốc worktree và cha của commit thay thế |
| `muc-tieu-va-pham-vi` | Tập tiêu chí YAML bằng tập tiêu chí nghiệm thu |
| `moc-do-va-bo-dem` | Danh sách ca, chốt và kỳ vọng khớp từng dòng log nguồn |

**Hội tụ lượt 1 → lượt 2 là 0/5 = 0%.** F27, F28 và F30 đã được vá ở cấp finding, nhưng các lớp tương ứng vẫn còn biểu hiện khác.

Bốn lớp lên lần thứ tư. Theo ADR-0069 Q4, phiên điều phối phải dừng vá, xét lại cách làm và ghi mục sổ mới neo lượt này. Chưa lớp nào chạm lần thứ năm. Đây là chuyển tiếp dưới 50% đầu tiên của wp2206.

## TỰ ĐO

### 1. Định danh và preflight

| Trường | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2206-spec-r1` |
| `reviewed_sha` | `4942a17338c8345e44617692051db1a4a27853a0` |
| Tree | `91ddcce0b42c5bff0e15aea140381e236362e406` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Blob đặc tả | `4e1f877165c8da3c3ea5df64b0a74e16f26dab43` |
| SHA-256 đặc tả | `a7baa1f82ade401f1fd047e930342bff7e311585a45f37935e99cc4caa41ca5f` |
| Revision | 2, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Session | `01a2ca33-4f55-7782-b3b7-a0b832c34de8` |
| Run | `c7e3516049b240f9bd4f93e28788bcd3` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm SHA-256 trước khi đọc đặc tả. Blob tại HEAD và bản trên đĩa khớp nhau.

Write set dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Diff từ base tới HEAD trên hai tệp này và `packet_loop_test_manh.py` rỗng, rc 0.

### 2. Nền và ba tệp kỳ vọng

Chạy trên clone sạch, detached tại base.

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

Kết quả rc 1, nền 22/22, bỏ qua 0, 34 đột biến, 34 lượt. Hai lỗi đúng tên `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Phép đo | rc | Dòng thừa | Dòng thiếu | Tổng lệch |
|---|---:|---:|---:|---:|
| Diff bản kê | 1 | 4 | 66 | 70 |
| Diff dòng đỏ | 0 | 0 | 0 | 0 |
| Diff danh sách `ok` | 1 | 2 | 24 | 26 |
| `dung_ky_vong.py` trên log tự đo | 0 | — | — | 0 |

Cả ba tệp dựng lại khớp từng byte với hiện vật r2.

### 3. Mô phỏng M1 qua `_k2g_chay`

Mô phỏng trong bản sao riêng của base, giữ bộ chấm `_legacy_main`. Tôi kiểm riêng rc và chuỗi kết luận của từng lượt.

Ký hiệu `W` là rc 12 với `phai2="tệp workflow đã đổi trên master"`.

| Ca | M1 | Đột biến | Kết quả dưới đột biến |
|---|---|---|---|
| A1 | 0 | `bo_ancestry` | W |
| A2 | W | `chi_hai_dau` | 0 |
| A3 | W | `bo_commit_gop` | 0 |
| A4 | 0 | `bo_ancestry` | W |
| A5 | W | `chi_blob` | 0 |
| A6 | W | `tha_vang` | 0 |
| A7 | W | `quay_lai_lenh_gop` | 0 |
| A8 | 0 | `chi_P` | W |
| A9 | W/W/W | `bo_graft_file` | 0/0/W |
| A9 | W/W/W | `uu_tien_graft_thua_ke` | W/W/0 |
| A9 | W/W/W | `bo_sach` | 0/0/0 |
| A10 | W/W | `bo_no_replace`, `bo_sach` | 0/0 |
| A10 | W/W | `bo_sach_ban` | 0/W |
| A10 | W/W | `bo_sach_p`, `bo_sach_q` | W/0 |
| A11 | W | `giu_bien_git`, `bo_sach_nong`, `bo_sach` | 12, kho nông |
| A12 | 12, vắng tại B | `bo_kiem_goc` | W |
| A13 | W | `bo_full_tree` | 0 |
| A14 | 0/0 | `so_voi_h` | W/W |
| A14 | 0/0 | `goc_khong_sach` | 0/W |
| A15 | W/W | `so_voi_h` | 0/0 |
| A15 | W/W | `goc_khong_sach` | W/0 |
| A16 | 0 | `bo_full_tree_tip` | 12, tip sai kiểu |
| A17 | W | `bo_cau_chan` | 0 |
| A18 | W | `bo_sach_ls_remote`, `giu_bien_git`, `bo_sach` | 12, chỉ K0 đỏ |
| A19 | 0 | `bo_giu_van_chuyen` | 12, không đọc được tip |

Đủ 24 lượt M1, 24 đột biến mới và 31 quan hệ đột biến–ca đích đổi màu trong môi trường bình thường, với cách hiểu A9(ii) đã ghi ở F35.

Ở A18, K2 cho qua dưới đột biến nhưng K0 vẫn chặn vì namespace không có PR head. Ca bắt được lỗi nhờ mất chuỗi K2. Khi bổ sung cùng PR head vào namespace như phản chứng F26, toàn lệnh trả 0.

### 4. Sáu điều kiện nghiệm thu và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2206_ < /dev/null > tt.log 2>&1
```

| Điều kiện | M1 | Biến thể F33 |
|---|---|---|
| (a) Diff kê | rc 0 | rc 0 |
| (b) Diff đỏ | rc 0 | rc 0 |
| (c) Diff `ok` | rc 0 | rc 0 |
| (d) Nền | 40/40, bỏ qua 0 | 40/40, bỏ qua 0 |
| (e) Tổng lỗi | 2 | 2 |
| (f) `rc / ca / dot_bien / luot` | 1/40/56/56 | 1/40/56/56 |

R1 khớp 22 ca cũ, 30 đột biến cũ `ok`, đủ bốn mỏ neo đã đổi và hai dòng đỏ nguyên văn.

Bản kê có 40 ca, 56 đột biến, 56 dòng đối chứng, mỗi dòng đúng ba ID và không có đối chứng vắng. Sáu điều kiện nhất quán về số đếm. F33 chứng minh giới hạn về độ phủ.

### 5. Các phép đo khác

| Phép đo | Kết quả |
|---|---|
| `bash "$DO/moi_truong_sach.sh" <tmp>` | rc 0, tái hiện cả chín dòng cơ chế |
| `k2_giao.py`, bốn cấu hình | rc 0 cả bốn, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_canh.py` | rc 0, 30/30, 16 đột biến đổi màu |
| `k2_lich_su.py . 150` | rc 0, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| R3, mô phỏng `lenh_gom` | Đủ 16 mảnh rc 0, `GOM: ĐẠT`. Thiếu A19 rc 1. `bo_qua/skipped` rc 0 nhưng `GOM: KHÔNG ĐO` |
| ADR-0053 và ADR-0055 | Cả hai OID có tệp tại commit land rc 0, vắng tại parent rc 128, có trên first-parent của ref được cấp |
| Ruff nền `--no-cache --select F` | rc 1, F841=3, F401=8, F541=2, F811=3, khớp số khai |
| `git diff --check HEAD^ HEAD` | rc 0 |
| `git diff --check origin/master HEAD` | rc 2, khoảng trắng cuối dòng tại báo cáo lịch sử `dac_ta-1-codex-stdout.md:273` |

Lỗi khoảng trắng thuộc hiện vật review lượt trước. Diff riêng đặc tả và thư mục `do/` đạt rc 0.

### 6. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3 bước 2.** Bước 1 không khớp làn lưu trữ. Diff chứa `moi_truong_sach.sh` và mã Python thuộc điều kiện bước 2. Dừng tại bước 2. Write set thi công dự kiến cũng chạm `.claude/dev/**`.

`_phan_loai_windows` trả `required`. `_cham_m9` trả `True`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, lịch sử lớp, phép giao, ba tệp kỳ vọng, mô phỏng M1 theo cách hiểu đã khai, R1, đối chứng R3 cục bộ |
| `failed` | Các phản chứng F26, F29, F31–F35, Ruff nền, hai đột biến đỏ đã khai, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong lượt tập trung |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 trên mã thi công, Ruff trên mã thi công |
| `not_measured` | `ls_remote_github.py` với credential thật, GitHub facts động, model/effort phục vụ từ receipt hoàn tất |

Không tự tạo credential, không đăng GitHub, không sửa checkout. Không tính những khoản nợ giàn test đã khai ở #2201 thành finding mới.

Đã dọn các bản sao tạm. `/tmp/.git` là thư mục chỉ đọc có sẵn trước lượt review, vẫn rỗng. Snapshot đầu cuối khớp HEAD, tree và trạng thái checkout. Không có delta quan sát được tại hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2206-d2/dac_ta-2.json`.

SHA-256 `2a0d7eabfd8b2e1d7e4f48f603358365b5853d16dfb5f7a70a9b4469c12f5b37`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2206-d2/dac_ta-2.json --truoc ops/specs/wp2206/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2206 dac_ta-2 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
