# REVIEW ĐẶC TẢ wp2046 — lượt 2

**Đề nghị sửa đặc tả r2.** Sáu trong mười lớp cũ đã đóng. Còn 6 finding mở, gồm **1 P1, 3 P2 và 2 P3**. Bản thử sửa đúng cơ chế lỗi ở cả S1–S4. Các vấn đề chặn duyệt nằm ở điều kiện miễn, phạm vi đột biến và phép kiểm output.

| Định danh | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2046-spec-r1` |
| `reviewed_sha` | `1bca49312332c3dd349de0c848ab9abe5e3faed1` |
| Tree | `edd3f9e242eea1523b832cf1d03ffb5dfbfa4799` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `9bfaffb4e1fb782d95bce133121ee57de6d8f182` |
| SHA-256 r2 | `b103f646aa601aeba2100af44724f5ded5302811a1029e2ff63878c01e48a788` |
| Review Class | `sensitive`, classifier xác nhận cả bốn tệp |
| Trạng thái | `proposed`, chưa đóng băng, chưa cấp generation/lease |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `ca3f322921dd4af192e73d079342a94c` |

Băm blob và bản checkout khớp. Model và effort phục vụ theo receipt hiện có là `KHONG_DO_DUOC`. Sandbox thực tế là `workspace-write`. Checkout được giữ chỉ đọc bằng kỷ luật thao tác, các phép đo cần `capsh` chạy ngoài sandbox sau khi được cấp phép.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `272bd0f4f053f0d3ca9748ff80026bf734c8d968`, băm đặc tả `acc5d4b9803b22b663e61d18c6d8bcbdc86bd8f5c4a1b3d1d475be78cb24cb74`. Đã kiểm lại băm.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| D1-F1 | **VÁ HỜ** | N8 đã có cú pháp neo M. CI master `failure` thiếu miễn hoặc neo H đều rc 12, đúng M rc 0. Điều kiện chung lại chỉ cho miễn mốc chưa chạy. D2 còn bao trùm cả nghiệm thu và trạng thái `landed`. |
| D1-F2 | **VÁ HỜ** | M1 khớp 6/6 dòng. Đã loại `b76b460`, `dd40520`, `577fe7e`. Phản chứng mới `158d02f`, `7ddbc79`, `fcc0dbb` vẫn lọt các phép kiểm diff. |
| D1-F3 | **ĐÃ VÁ THẬT** | M_S2 ra đúng ID và `cong_cu.py`. M_S3 ra đúng hai ID, rc 4 từng ca. Trên `577fe7e`, hai ca đích đều rc 0 nên bị loại. Đổi ID skip dù giữ 498/498 cũng bị loại. |
| D1-F4 | **VÁ SINH LỖI MỚI** | N6/N7 đã bổ sung nhãn, nguyên văn, ngữ cảnh và readback. Nhưng điều kiện chung mới cho xin xác nhận N8 tại M7 khi M chưa tồn tại. Cổng thực tế phân biệt H và M. |
| D1-F5 | **ĐÃ VÁ THẬT** | `0880408..70b62c3` đổi protocol +39/−11. Dựng lại `8f5b480` chỉ đổi tài liệu, idiom `rw` rc 1, 6/7. Điều kiện mọi tệp ở §7 bắt được. Đã đo lại 10 lượt tập trung trên base. |
| D1-F6 | **ĐÃ VÁ THẬT** | §6b đã phân tầng. Hai bộ chậm có thời lượng `rw` 633,3 và 369,5 giây. Mười lượt tập trung trên bản thử và năm lượt âm trên bốn đột biến đều đúng kỳ vọng. |
| D1-F7 | **ĐÃ VÁ THẬT** | TSV nền có 30 lượt/16 bộ, tám lượt quá 1.500 giây, bốn rc 124. Hai ô vắng đúng như §6a. Đối chiếu được 29/29 log được giao. |
| D1-F8 | **ĐÃ VÁ THẬT** | Audit hook ghi ba lần chép mỗi tệp S2 trên cả base và bản thử. M_S4 lỗi tại 687, phản chứng sai dòng lỗi tại 689. Mode Git của `cai_cong_cu.sh` là 100644. |
| D1-F9 | **ĐÃ VÁ THẬT** | `git diff --check` base..r1 rc 2, r1..r2 và base..r2 đều rc 0. `git apply --check` rc 0. Diff `-U1` dựng lại khớp từng byte. |
| D1-F10 | **VÁ HỜ** | Ba ca `r484_g7` trên hai phiên bản đạt 6/6 khi gốc sạch, lỗi 6/6 khi cha có `.git`, và lỗi 6/6 khi chính `$TMPDIR` có `.git`. Trường hợp cuối mọi tổ tiên đều sạch. |

Tỷ lệ đóng lớp theo §12 là **6/10 = 60%**. Chưa chạm điều kiện dừng cứng vì hội tụ hay lớp lặp của ADR-0069 Q4. Bốn lớp chưa đóng đã xuất hiện hai lượt, phải giữ lịch sử này ở lượt kế tiếp.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2046.md:206–209,212–224,277`.

N8 yêu cầu CI master vẫn chạy và có dòng miễn D2. Điều kiện chung tại dòng 223 lại giới hạn lời miễn vào mốc chưa chạy. Khi CI master đã chạy và đỏ, hai yêu cầu không thể đồng thời thỏa.

Ngoài ra, D2 là một điều kiện tổng hợp tại `.claude/dev/packet_loop.py:4413–4415`. Miễn D2 có thể che cả lỗi ngoài phạm vi CI hậu merge.

**Tự đo** bằng `_d1106_kho` và `kiem-dong-wp` thật.

| CI master | Điều kiện bổ sung | rc |
|---|---|---:|
| success | Không miễn | 0 |
| success | Miễn D2 đúng M | 0, `MIỄN-THỪA` |
| failure | Không miễn | 12 |
| failure | Miễn D2 neo H | 12 |
| failure | Miễn D2 neo M | 0 |
| failure | Miễn D2 neo M, `gate_output=owner_waived` thiếu nguồn | 12, D2b |
| failure | Miễn D2 neo M, N1 failed, checkout chưa đo, `landed=false` | **0** |
| failure | Miễn D2 neo M, sai tree H | 12, D3 |

**Đề xuất sửa** tách N8 khỏi điều kiện chỉ miễn mốc chưa chạy của N6/N7. Quy định riêng phạm vi miễn CI master, giữ kết quả gốc và nghĩa vụ xử lý đỏ. Trước khi sử dụng miễn D2, kiểm độc lập những vế D2 còn lại và giữ nghĩa vụ D2b theo giá trị `gate_output`.

Khoá bằng ma trận trên. Rủi ro cần tránh là dùng rc 0 sau miễn D2 để công nhận một nghiệm thu khác còn đỏ.

### D1-F2 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** dòng 96–108, 164–179, 192–197.

N3 và N4 đã mạnh hơn r1, nhưng bộ lọc các dòng `+/-` chưa chứng minh đầy đủ tính đồng nhất của cây Git.

**Tự đo ba biểu hiện mới.**

1. **N3 bỏ lọt tệp thứ hai.** Commit `158d02f641d93a0e3d30e0d2cd869ec59f522378` hoàn nguyên đúng S1, đồng thời lưu `CONTEXT.md` dưới dạng UTF-16.

   ```text
   1  1  .claude/dev/idiom_py_test.py
   -  -  CONTEXT.md
   ```

   Cha duy nhất đúng H, hai dòng `+/-` đúng M_S1, `--summary` rỗng. Lượt chạy rc 1, đúng `PermissionError` và hậu tố S1. Toàn bộ điều kiện N3 hiện tại đều thỏa.

2. **N4 bỏ lọt sai vị trí.** Hai câu cũ S2a/S2b xuất hiện nguyên dòng tương ứng hai và ba lần trên base. Commit `7ddbc793a0266c9ffab56cbc97ce862cebebc13a` sửa S2b tại 14292 thay cho 13747. N4 đạt, `cmp` đạt. N2 bắt được lỗi tại `bash_nen.py`, rc 1.

3. **N4 nhận nhầm dữ liệu là chú thích.** Commit `fcc0dbb7b2fa6601970a869884cd2a2555fff9fe` thêm dòng bắt đầu bằng `#` vào `_R1105_HELPER` trong chuỗi nhiều dòng. `tokenize` xác nhận token `STRING`, AST thay đổi. N4 và N5 đều đạt, ca `r886_n3` vẫn rc 0.

**Đề xuất sửa** kiểm danh sách path chính xác của mỗi mutant, kết hợp so cây kỳ vọng dựng từ H bằng một phép thay duy nhất. Với N4, ràng buộc từng phép thay vào đúng tệp và hàm. Nếu giữ quyền thêm chú thích, chỉ nhận token `COMMENT` và kiểm AST sau khi loại phần chú thích hợp lệ.

Phương án rẻ nhất là bỏ quyền thêm chú thích và so nguyên cây với bản thay sáu câu. Giữ các phản chứng cũ và ba phản chứng mới để khoá lớp. Tránh neo số dòng tuyệt đối nếu vẫn cho phép thêm dòng.

### D1-F4 — P2 — `mien-thieu-dieu-kien-ghi-ho`

**Vị trí** dòng 212–224.

Điều kiện ghi hộ mới yêu cầu chủ kho nói rõ bước và neo, nhưng lại cho xác nhận miễn N8 tại M7 cho merge commit *sẽ có*. Tại M7 chỉ có H. M chưa xác định nên agent chưa có căn cứ ghi hộ dòng miễn neo exact M theo ADR-0060 và ADR-0067.

**Tự đo** trên fixture `kiem-merge`.

| Đầu vào | rc |
|---|---:|
| Thiếu cả hai dòng N6/N7 | 12 |
| Chỉ có Windows hoặc chỉ có mutant | 12 |
| Cả hai đúng H | 0 |
| Cả hai sai H | 12 |
| Đúng H nhưng K2 đỏ | 12 |
| Đúng H nhưng M9 thực tế failure | 0 |

Cổng K7 nhận dòng miễn kể cả khi fixture cung cấp run đỏ. Dòng 223–224 chặn việc này bằng kỷ luật là cần thiết và đúng hướng.

Với `kiem-dong-wp`, `thu_mien` không chọn comment neo H cho M. Chỉ cung cấp chuỗi `.body` cho đầu vào comment cũng trả rc 12. Dòng miễn nằm trong khối rào Markdown được CLI nhận nhưng collector bỏ qua.

**Đề xuất sửa** giữ N6/N7 neo H cùng comment readback hợp lệ. Với N8, chỉ ghi hộ sau khi chủ kho xác nhận bước và M thực tế, hoặc dùng chính comment của chủ kho neo M. Ghi rõ vị trí trên Issue, dòng ngoài khối rào, và giữ JSON readback đầy đủ cho cổng. Phép so `.body` vẫn dùng để đối chiếu nội dung.

Khoá bằng các ca sai neo, sai tác giả, thiếu metadata, dòng trong khối rào và run đỏ. Tránh đồng nhất việc máy nhận cú pháp với thẩm quyền miễn.

### D2-F1 — P2 — `dong-ky-vong-duong`

**Vị trí** dòng 52, 138–139, 148.

Quy tắc đếm tiền tố `grep -c '^P'` không áp dụng trực tiếp được cho tiền tố nguyên văn `[HONG:`. Dấu `[` mở một biểu thức chính quy chưa đóng.

**Tự đo** trên ba log được giao.

| Log gate_output | `grep -c '^[HONG:'` | `grep -c '^\[HONG:'` |
|---|---|---|
| `ro` | rc 2 | 2 dòng, rc 0 |
| `thu-ro` | rc 2 | 0 dòng, rc 1 |
| `m_gate` | rc 2 | 2 dòng, rc 0 |

**Đề xuất sửa** định nghĩa đếm tiền tố bằng phép so chuỗi nguyên văn, chẳng hạn `sum(line.startswith(prefix) for line in lines)`. Nếu dùng grep, escape tiền tố và phân biệt rc 1 do không khớp với rc 2 do lỗi lệnh.

Giữ ba log trên làm đối chứng. Tránh biến lỗi của công cụ đếm thành kết quả không có ca hỏng.

### D1-F10 — P3 — `goc-tam-lam-do-gia-launcher`

**Vị trí** dòng 129–140.

Điều kiện tiên quyết chỉ xét tổ tiên của thư mục tạm. Chốt thật trong `launcher.py:4762–4769` xét cả chính thư mục ấy. `launcher_test.py:2476–2485` đã có ví dụ kiểm đủ phạm vi bằng `os.path.lexists`.

**Tự đo** ba ca `r484_g7` bằng `--lap-ca <ID> --lan 1`, mỗi lượt một clone mới.

| Cấu hình | Base | Bản thử |
|---|---:|---:|
| Gốc sạch | 3/3 đạt | 3/3 đạt |
| Cha của `$TMPDIR` có `.git` | 3/3 lỗi | 3/3 lỗi |
| Chính `$TMPDIR` có `.git` | 3/3 lỗi | 3/3 lỗi |

Cả 12 lỗi đều có `OSError: Codex home is inside a repository`. Trong nhóm cuối, `ls -d /tmp/.git` trả rc 2.

**Đề xuất sửa** kiểm gốc tạm thực tế do `tempfile.gettempdir()` chọn, chính nó và mọi tổ tiên, kể cả symlink hỏng. Ghi đường dẫn thực tế và kết quả kiểm ngay trước lượt chạy. Giữ ba cấu hình trên làm đối chứng, không xoá `.git` của tiến trình khác.

### D2-F2 — P3 — `ruff-delta`

**Vị trí** dòng 107–108, 198–201.

N5 vừa quy định `cmp` phải trả 0, vừa cho phép reviewer so thủ công khi thêm chú thích làm dịch số dòng. Chưa quy định rõ điều kiện nào quyết định nghiệm thu khi hai phép này cho kết quả khác nhau.

**Tự đo** commit `18caff21ffb24cce54d509edb55e3913644347bc` thêm một chú thích Python hợp lệ tại dòng 15.

- AST giống bản thử.
- Cả năm F841 giữ nguyên mã, cột, thông báo và câu nguồn.
- Năm số dòng cùng tăng một.
- Ruff rc 1 ở cả hai bên, `cmp` rc 1.

Đối chứng trong môi trường thiếu Ruff cho hai lệnh cùng rc 1, stdout rỗng, `cmp` rc 0. Điều kiện chung về lệnh không chạy được vẫn phải được áp dụng.

**Đề xuất sửa** chọn một quy tắc quyết định rõ ràng. Nếu cho phép chú thích, dùng `cmp` làm đường nhanh và cho phép đối chiếu chuẩn hoá vị trí khi chứng minh nguyên nhân dịch dòng. Yêu cầu phiên bản Ruff, mã thoát và output hợp lệ trên từng bên.

Khoá bằng chú thích hợp lệ, finding mới và môi trường thiếu Ruff. Tránh phép chuẩn hoá làm mất một finding mới có cùng mã lỗi.

## BẢNG LỚP

Nguồn `L1` là SHA `272bd0f4f053f0d3ca9748ff80026bf734c8d968`. Nguồn `L2` là SHA `1bca49312332c3dd349de0c848ab9abe5e3faed1`.

| `class_slug` | Finding | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | L1–L2 | Tách D2, kiểm phạm vi miễn và D2b |
| `dot-bien-khong-khoa-diem-thay` | D1-F2 | P2 | L1–L2 | So cây, path, vị trí và token |
| `tong-so-khong-chung-minh-ca-dich` | D1-F3 | Đóng | L1–L2 | ID, chữ ký lỗi, đối chứng dương/âm và skip |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F4 | P2 | L1–L2 | Quyết định đúng neo, readback và trạng thái thật |
| `doi-base-bo-sot-dau-vao` | D1-F5 | Đóng | L1–L2 | Đổi riêng tài liệu đầu vào |
| `lich-do-khong-phan-tang` | D1-F6 | Đóng | L1–L2 | Phân tầng ca đích và trọn bộ theo Q1–Q3 |
| `doi-chieu-thieu-dinh-danh-luot-do` | D1-F7 | Đóng | L1–L2 | Ma trận TSV, timeout và log |
| `mo-ta-sai-co-che-chep` | D1-F8 | Đóng | L1–L2 | Audit hook, mode Git và traceback |
| `khoang-trang-trong-diff-thu` | D1-F9 | Đóng | L1–L2 | Apply và diff-check |
| `goc-tam-lam-do-gia-launcher` | D1-F10 | P3 | L1–L2 | Gốc sạch, `.git` tại gốc và tại cha |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không | L1–L2 | Quét AST và xác nhận S1–S4 |
| `oid-land-va-tran` | — | Không | L1–L2 | Hai OID và ba phép đo hiệu lực |
| `pham-vi-va-phan-vai` | — | Không | L1–L2 | Bốn path, classifier và giới hạn authority |
| `dong-ky-vong-duong` | D2-F1 | P2 | L2 | Khớp nguyên dòng và đếm tiền tố nguyên văn |
| `ruff-delta` | D2-F2 | P3 | L2 | Kiểm delta có xét dịch dòng và lỗi công cụ |
| `phan-loai-windows-m9` | — | Không | L1–L2 | M3 bước 2, M9 kích hoạt |
| `lich-su-lop` | — | Không | L1–L2 | Giữ ID, slug và bộ đếm qua revision |

Tổng cộng **17 lớp đã xét, 6 lớp mở, 6 finding mở**. Ba biểu hiện sai phạm vi diff được gom trong D1-F2. Hai biểu hiện liên quan Ruff được gom trong D2-F2.

## TỰ ĐO

### 1. Preflight và phân loại

Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, UID 0, umask 022, `core.abbrev=7`.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp SHA và tree được giao |
| `sha256sum ops/specs/wp2046.md` | 0 | Khớp băm r2 |
| `git show HEAD:ops/specs/wp2046.md \| sha256sum` | 0 | Khớp bản checkout |
| ADR-0053 `git cat-file -e L:path` / `L^1:path` / first-parent | 0/128/0 | Đủ ba phép đo trên ref được cấp |
| ADR-0055, cùng ba phép đo | 0/128/0 | Đủ ba phép đo trên ref được cấp |
| `_tinh_lop_tu_write_set` | 0 | Cả bốn tệp `sensitive` |
| `ai-dang-giu` trên clone từ ref được giao | 0 | Bốn tệp đều `NGƯỜI_GIỮ 0` |

Clone không shallow. Phép kiểm ref sử dụng bản sao được giao, chưa xác minh toàn bộ ref GitHub hiện hành. Kết quả người giữ không thay tiền kiểm cấp lease. Đặc biệt, clone được giao thiếu ref của `wp2113`, nên không thể dùng kết quả cục bộ để kết luận về lease đó.

ADR-0069 Q2 áp trần thấp hơn ADR-0055. Đây là review đặc tả lượt hai, revision thứ hai đã qua review. Chưa tự cấp thêm lượt hay quyền thi công.

**Windows theo ADR-0060 M3**

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì diff mã chạm `.claude/dev/**`. Dừng tại bước 2.

`_phan_loai_windows` trả `required` cho cả diff mã thử và diff đặc tả. `_cham_m9` trả `True` cho cả hai. Phân loại G5 của diff mã thử là `khong_giam`.

Không yêu cầu đo Windows hoặc chạy full mutant audit. N6/N7 vẫn cần bằng chứng miễn đúng H khi H thực tế tồn tại.

### 2. Bản thử, M1 và N4

Các commit tạm của lượt 1 không còn trong clone. Tôi đã dùng hiện vật diff và metadata commit còn lưu dưới `/tmp/wp2046-d1` để dựng lại trong clone riêng, kiểm tree trước khi khôi phục từng OID.

```bash
git checkout --detach 70b62c38b9b7f78fd896bdbb399b8a793f141885
git apply --check <ban-thu.diff>
git apply <ban-thu.diff>
git diff --name-only <base> <H>
git diff --summary <base> <H>
git diff --check <base> <H>
git diff -U0 <base> <H>
```

Các lệnh trên rc 0.

- SHA thử `f2650ba24953116b28f63669e93effdc5e3e3341`
- Tree `daab5b872678514767275f2dc77d41ff7ec61cd3`
- Bốn path đúng, `--summary` rỗng, +6/−6.
- M1 khớp từng byte 6/6 câu cũ và mới, thụt lề 8/4/4/8/12/12.
- Quét AST base tìm 38 lời gọi chép kèm mode, phân bố 1/29/6/2. Bản thử còn 33 lời gọi `copy`, `copy2` hoặc `copytree`, trong đó S3 đã khai `copy_function=shutil.copyfile`.

N4 đạt trên bản thử đúng. Các phản chứng lọt N4 đã nêu tại D1-F2.

### 3. N1, N2 và đối chứng base

Mỗi invocation dùng clone mới dưới `/tmp/wp2046-d2`, gốc tạm riêng, kiểm HEAD và trạng thái sạch.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- \
  -c "PYTHONDONTWRITEBYTECODE=1 python3 <T> <ĐỐI> < /dev/null"
```

Chỉ áp dụng `chmod` cho bản `ro`.

| Bộ hoặc ca | Base rw | Base ro | H rw, N1 | H ro, N2 |
|---|---:|---:|---:|---:|
| idiom, trọn bộ | 0 | 1 | 0 | 0 |
| launcher, `r886_n3` | 0 | 1 | 0 | 0 |
| gate_output, `a123` | 0 | 4 | 0 | 0 |
| gate_output, `w14` | 0 | 4 | 0 | 0 |
| canh_do, trọn bộ | 0 | 1 | 0 | 0 |

Bản thử đạt **10/10 lượt**. Idiom 7/7, bỏ qua 0. Canh_do 55/55, 122/122 đột biến đúng lý do. Launcher 1/1 qua, không bỏ qua.

**`--mot-ca` in rỗng có đo thật.** Cả bốn output dương của hai ca gate_output đều đúng một byte LF. Tên ca không tồn tại trả rc 2. Audit hook độc lập ghi nhận `a123` mở tệp đích để ghi hai lần, `w14` bốn lần. Đột biến M_S3 làm cả hai đỏ đúng tính chất. Đây là bằng chứng đủ cho hai ca đích ở SHA thử này.

### 4. N3

Dựng bằng `python3 -B dung_m.py <tên>` trên từng trạng thái H sạch, xác minh tree, cha duy nhất, `git diff -U0 H M` và `git diff --summary H M`.

| Mutant | SHA dựng lại | rc | Bằng chứng |
|---|---|---:|---|
| M_S1 | `caf25438c15dd87b41a39e565778e5a194e6c1ea` | 1 | Đúng hậu tố `cross-review/SKILL.md` |
| M_S2 | `9d8e50be128c20c2431981556a5dfa27056ccbf5` | 1 | Đúng `r886_n3`, `cong_cu.py`, 0/1 qua |
| M_S3 | `afe08b2337d17d852ef9b3158cfba60b3fada39e` | 4/4 | Đúng `a123`, `w14`, cùng hậu tố tệp đánh giá |
| M_S4 | `4dda9e454aab14e8858d9ee2b2831250d30d8abf` | 1 | Đúng YAML, lỗi tại dòng 687 |

**Phản chứng kế thừa**

| SHA | Kết quả r2 |
|---|---|
| `b76b4605e5c60368a082bd1a43876dff7a1ffcfe` | rc 1, cùng hậu tố, lỗi tại 689. Bị N3 loại vì sai cặp thay. |
| `dd4052058c6ead57e821ed84c3c9858908fd5339` | Bị N4 loại do `--summary` báo 100644 → 100755. |
| `577fe7e263fda47754d005757e94bedecd0ae332` | Hai ca đích rc 0/0. Bị N3 loại cả theo diff và kết quả. |
| `8f5b480784ea133fd471019a03082d9860de767c` | Chỉ đổi tài liệu, idiom 6/7, rc 1. §7 bước 1 bắt được. |
| `9c068816b1b9678255b0f2faacf5d210ae9a9a24` | Hoàn nguyên S2b riêng, rc 1 tại `bash_nen.py`. Bị N3 loại. |

### 5. N5 và lịch đo

`python3 -m ruff check --select F --output-format concise <bốn tệp>` trả rc 1 trên base và H, cùng năm F841.

`cmp` hai output trả rc 0. SHA-256 chung là `4a96a8ccfaaa9e6d1ee3b1efc4a0ff6bfd8bbc705626ff4dc3472cd59327bb39`.

Probe hợp đồng Ruff của `ci_dang_ky_test.py` trả ba kiểm tra, không lỗi. Bare lint vẫn đỏ tuyệt đối với delta 0.

§6b phù hợp thứ tự Q1–Q2 trong đường review offline không dùng state `packet_loop`. Q3 áp cho ca đỏ sau approve, phải giữ yêu cầu cùng chữ ký cả ba lần mỗi bên và vẫn chặn khi đỏ sẵn. N3–N5 đã đo trước review chỉ được tái dùng khi đủ identity theo §10.1. Nếu chọn đường state thuộc ngoại lệ của ADR-0072, lịch Q1–Q2 này không áp dụng.

### 6. Tổng hợp evidence và giới hạn

- **passed** — N1/N2 tập trung 10/10, bốn mutant đúng với năm invocation âm, M1, N4 trên bản thử, N5 theo delta, đối chiếu 29/29 log được giao.
- **failed** — các phản chứng cho thấy N3/N4 còn nhận sai phạm vi, lệnh grep nguyên văn rc 2, Ruff tuyệt đối rc 1 trên cả hai phiên bản. Các ca âm kỳ vọng được giữ nguyên rc thực.
- **skipped** — không có ca đích tự chạy bị bỏ qua. Hai ca Windows bỏ qua chỉ xuất hiện trong log trọn bộ launcher được giao.
- **not_run** — Windows, full mutant audit, CI PR, CI hậu merge, selftest toàn kho và trọn bộ hai bộ chậm.
- **not_measured** — authority/readback thực tế của H và M tương lai, model/effort phục vụ theo receipt, toàn bộ ref GitHub hiện hành. Ba lượt đầu gặp `/tmp/.git` đã được loại và đo lại thành công trên clone mới.

Đã kiểm lại mã thoát và băm của **51 log tự đo**. Evidence lưu tại `/tmp/wp2046-d2/`, gồm `measured.tsv`, `shipped.tsv`, `heads.json`, `gates.log`, `trace.log`, `probes.log` và các log tương ứng.

Snapshot đầu/cuối khớp HEAD, tree, index, nội dung tracked, mode, untracked và ignored, `diff` rc 0. Đã dọn toàn bộ clone tạm. Kiểm tra cuối ngoài sandbox xác nhận `/tmp/.git` vắng mặt, `ls` rc 2.

## BẢN GHI VERDICT

`/tmp/wp2046-d2/dac_ta-2.json`

SHA-256 `597ef853a078340c0c14af9dc37a635bc4f0b4b2959f86d7913657ef889bc5c8`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2046-d2/dac_ta-2.json --truoc ops/specs/wp2046/review/verdict_lop/dac_ta-1.json

kiem-verdict HỢP LỆ: wp2046 dac_ta-2 ket_luan=changes_requested
rc=0
```

JSON giữ đủ mười finding đối chiếu, bốn ID mang sang và hai finding mới. Bảng máy gồm 12 lớp theo ADR-0069 Q5. Bảng báo cáo gồm đủ 17 lớp đã xét.

KET_LUAN: request_changes
