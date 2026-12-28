# REVIEW ĐẶC TẢ wp2046 — lượt 1

**Kết luận đề nghị sửa đặc tả r1.** Có 10 finding thuộc 10 lớp, gồm 1 P1, 5 P2 và 4 P3. Bản thử sửa đúng cơ chế lỗi ở S1–S4. Các vấn đề chặn duyệt nằm ở tiêu chí nghiệm thu, bằng chứng và điều kiện miễn.

| Định danh | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2046-spec-r1` |
| `reviewed_sha` | `272bd0f4f053f0d3ca9748ff80026bf734c8d968` |
| Tree | `9679f5eab2b43b08d8eb03117997a043ec870e15` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `085661dfc7e679bbb3eeacdc8ec01b1e7bfb347a` |
| SHA-256 r1 | `acc5d4b9803b22b663e61d18c6d8bcbdc86bd8f5c4a1b3d1d475be78cb24cb74` |
| Review Class | `sensitive`, classifier xác nhận cả bốn tệp |
| Trạng thái | `proposed`, chưa đóng băng, chưa cấp generation/lease |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `f016249ea664457aa3e2d7670766f37e` |

Model và effort thực sự phục vụ lượt chạy là `KHONG_DO_DUOC` từ receipt hiện có. Sandbox thực tế là `workspace-write`, giữ checkout chỉ đọc bằng kỷ luật thao tác. Các phép đo cần `capsh --drop` thực hiện ngoài sandbox sau khi được phép.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2046.md:158–164,224`.

Đặc tả khẳng định CI hậu merge không chặn đóng WP, nhưng chỉ quy định hai dòng miễn neo H. Cổng D2 của `kiem-dong-wp` vẫn đòi `ci_master.conclusion == success`.

**Tự đo** bằng fixture `_d1106_kho` và cổng thật của repository.

| CI master | Miễn D2 | rc |
|---|---|---:|
| success | Không | 0 |
| failure | Không | 12 |
| failure | Neo H | 12 |
| failure | Neo M | 0 |

`packet_loop.py:4413–4415,4435–4436` xác nhận cơ chế này.

**Đề xuất** bổ sung đường miễn `mien_cong: <M> D2 — <lý do>` đúng thẩm quyền khi cần, phân biệt H với merge commit M, xác định nghĩa vụ D2b nếu liên quan. Giữ nguyên kết quả CI đỏ và nghĩa vụ xử lý. Khoá bằng bốn đối chứng trên, tránh miễn rộng sang các mốc khác.

### D1-F2 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** dòng 141–151, N3 và N4.

Cha duy nhất và `numstat=1/1` không xác nhận nội dung dòng thay.

**Tự đo**

- M_S4 đúng, `4dda9e454aab14e8858d9ee2b2831250d30d8abf`, hoàn nguyên dòng 685, lỗi tại dòng 687.
- Phản chứng `b76b4605e5c60368a082bd1a43876dff7a1ffcfe`, hoàn nguyên dòng 687, lỗi tại dòng 689.
- Cả hai cùng cha, cùng `numstat`, cùng `rc=1`, cùng hậu tố `/.github/workflows/canh-do-lien-tiep.yml'`. N3 nhận cả hai.
- Phản chứng N4 `dd4052058c6ead57e821ed84c3c9858908fd5339` đổi thêm mode `100644 → 100755`. Ba phép `--name-only`, `--numstat`, `--check` đều giống bản đúng.

**Đề xuất** bắt buộc đối chiếu `git diff -U0 H M` với cặp câu nguồn/thay duy nhất, kiểm cả mode. N4 kiểm sáu phép thay theo nội dung và `git diff --summary`. Dùng các phản chứng trên để khoá. Tránh neo số dòng tuyệt đối khi còn cho phép thêm chú thích.

### D1-F3 — P2 — `tong-so-khong-chung-minh-ca-dich`

**Vị trí** dòng 124–149, đặc biệt M_S3.

M_S3 chỉ đòi `83/85`, `TONG: DO` và rc 1. Hai lỗi bất kỳ cũng thoả.

**Tự đo** trên commit con `577fe7e263fda47754d005757e94bedecd0ae332`, giữ nguyên S3 và làm sai tên hai ca `w07`, `w09`.

```text
[HONG:W07_TEP_TRONG_TEN_CHINH_XAC:KeyError: ...]
[HONG:W09_HO_SO_THU_MUC_TEN_CHINH_XAC:KeyError: ...]
CA: 83/85 dat
DOT BIEN: 247/247 bi giet dung ly do
TONG: DO
```

`rc=1`. Phép đo hiện tại cấp tín dụng sai. M_S3 thật có hai `PermissionError` ở `a123`, `w14` và chỉ 239/247 đột biến đạt.

Cùng lớp ở launcher, `dong_ket_qua()` cho đúng dòng 498/498 với hai tập ca bỏ qua khác nhau, kể cả khi thay một ca bỏ qua bằng `r886_n3`.

**Đề xuất** yêu cầu đúng hai ID lỗi S3, đúng loại lỗi và hậu tố đường dẫn, kiểm tập ca đỏ. Launcher đối chiếu hai ID bỏ qua và bằng chứng chạy `r886_n3`. Khoá bằng phản chứng trên. Tránh ghim tên thư mục tạm ngẫu nhiên.

### D1-F4 — P2 — `mien-thieu-dieu-kien-ghi-ho`

**Vị trí** dòng 154–164, 224–228.

N6/N7 đã quy định đúng hai dòng miễn neo H và bốn trường bổ sung. Tuy nhiên, cụm “hay ghi hộ, nêu nguồn” thiếu điều kiện ghi hộ của ADR-0067. Đặc tả cũng cần phân biệt rõ mốc chưa thực thi với mốc đã `failed`.

**Tự đo** trên fixture `kiem-merge` của kho.

- Thiếu hai dòng miễn, rc 12, thiếu K6/K7.
- Chỉ có hai dòng, thiếu thông tin bổ sung, rc 0.
- Có hai dòng nhưng required check K2 đỏ, rc 12.

**Đề xuất** quy định nhãn `Quyết định chủ kho — ghi hộ`, nguyên văn quyết định, ngữ cảnh, bước và neo được chủ kho cho phép, readback khớp. Ghi rõ `failed` chỉ đi đường `mien_cong:` tương ứng theo ADR-0060, không dùng hai dòng miễn thông thường để thay thế. Thử comment thiếu trường và sai SHA. Tránh biến việc máy nhận cú pháp thành bằng chứng đủ thẩm quyền.

### D1-F5 — P2 — `doi-base-bo-sot-dau-vao`

**Vị trí** dòng 10–14, 139–140, 197–201.

Điều kiện chạy lại khi một trong bốn tệp thay đổi chưa bao phủ dữ liệu đầu vào mà các bộ test đọc.

**Tự đo**

- Giữa `0880408` và `70b62c3`, bốn tệp không đổi, nhưng `docs/PROTOCOL_DA_PHIEN.md` đổi +39/−11. Tệp này thuộc `pham_vi()` của S1.
- Phản chứng `8f5b480784ea133fd471019a03082d9860de767c` chỉ đổi tài liệu đầu vào, diff bốn tệp rỗng, idiom chuyển từ 7/7 sang 6/7, rc 1.

Ngoài ra, đối chứng N2 dẫn bảng tóm tắt mục 2. Các chuỗi rút gọn `497/498 … hong 1`, `DOT BIEN: 239/247` đều có `grep -Fxc` bằng 0 trên log thật.

**Đề xuất** ghim baseline lúc cấp lease, kiểm lại đầu vào liên quan khi base đổi, ghi riêng chữ ký đối chứng `ro` đầy đủ. Khoá bằng phản chứng chỉ đổi tài liệu. Tránh dời baseline sau khi đã đóng băng mà không review lại.

### D1-F6 — P2 — `lich-do-khong-phan-tang`

**Vị trí** dòng 86–88, 119–125, 139–153, 205–208.

Phân vai Antigravity làm N4/N5 và Linux thực hiện N1–N3 là khả thi. Tuy nhiên, đặc tả chưa phân biệt phép đo trước review với phép đo sau approve theo ADR-0072 Q1–Q3. Hai bộ chậm vượt xa hai phút và có lệnh gọi ca riêng.

**Tự đo**

- `launcher_test.py --lap-ca r886_n3 --lan 1` bắt đúng M_S2, rc 1.
- `gate_output_doi_chieu_test.py --mot-ca` với `a123` và `w14` bắt đúng M_S3, mỗi lượt rc 4.

**Đề xuất** lập bảng thời điểm, người chạy, SHA, môi trường và receipt từng N. Trước approve dùng ca đích cho bộ chậm theo ADR-0072. Ghi rõ thời điểm chạy trọn bộ nghiệm thu và cách áp dụng miễn test của chủ kho. Không dùng rc của ca riêng thay rc của toàn bộ suite.

### D1-F7 — P3 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** dòng 10–14, 43–54, 68–70, 168–195 và `do/chay.sh`.

`chay.sh` hiện đặt `timeout 1500`, trong khi bảng nền có tám lượt dài hơn 1.500 giây, gồm bốn lượt timeout khoảng 5.400 giây.

**Tự đo** `nen-0880408.tsv` có 30 dòng dữ liệu cho 16 bộ. Thiếu `packet_loop_test.py` bản `ro` và `nhanh_don_duoc_test.py` bản `rw`. Không có tệp `.rc` trong hiện vật đã commit.

**Đề xuất** phân biệt script hiện tại với lệnh lịch sử, ghi ma trận lượt thực chạy, timeout, SHA và phần thiếu. Lượt mới giữ lệnh, giờ, rc và băm log. Không nội suy hai lượt vắng hoặc giờ đo cũ.

### D1-F8 — P3 — `mo-ta-sai-co-che-chep`

**Vị trí** dòng 39, 41, 72–74.

- `r886_n3` gọi `_r886_kiem` **ba lần**, tại dòng 13798, 13800, 13802. Audit hook đo được sáu lần copy vào cùng một thư mục.
- `ops/cai_cong_cu.sh` có mode Git `100644`, được gọi qua Bash. Đây không phải ví dụ cần giữ bit chạy. `.claude/hooks/session-start.sh` mới mang `100755`.
- S4 còn có thao tác chép đè YAML ở dòng 687 trước khi ghi nội dung tại 689/694.

**Đề xuất** sửa mô tả theo chuỗi thao tác thực tế. Đối chiếu `git ls-tree` và vị trí thực thi trước khi khẳng định cần bit chạy. Giữ nguyên phạm vi sáu câu đã chọn, tránh mở rộng sang các bản sao chỉ đọc.

### D1-F9 — P3 — `khoang-trang-trong-diff-thu`

**Vị trí** `ops/specs/wp2046/do/ban-thu.diff:12–13,56–57`.

`git diff --check HEAD^ HEAD` trên chính nhánh đặc tả trả rc 2 vì khoảng trắng cuối dòng và dòng trắng cuối tệp.

**Đề xuất** sinh lại diff với ngữ cảnh `-U1`. Tôi đã thử trên cây riêng, `git apply --check` và `git diff --check` đều rc 0. Giữ phép đối chiếu sáu thay đổi để tránh mất hunk khi thu ngắn ngữ cảnh.

### D1-F10 — P3 — `goc-tam-lam-do-gia-launcher`

**Vị trí** dòng 119–125 và mục 11.

N1 launcher `rw` tự đo đỏ ở ba ca `r484_g7`, cùng lỗi `OSError: Codex home is inside a repository`.

**Tự đo** từng ca trên clone mới, mỗi cấu hình lặp ba lần.

| Gốc tạm | Base | Bản thử |
|---|---:|---:|
| Không có `.git` ở tổ tiên | 9/9 đạt | 9/9 đạt |
| Fixture có `.git` ở tổ tiên | 9/9 lỗi | 9/9 lỗi |

Chín lỗi mỗi bên khớp nguyên văn ba chữ ký của lượt `rw`, mỗi chữ ký ba lần. Cơ chế nằm tại `launcher.py:4762–4769`. Không có quan sát đồng thời đủ để khẳng định trạng thái `/tmp/.git` đúng thời điểm lượt trọn bộ lỗi.

**Đề xuất** ghi và kiểm trước gốc tạm độc lập cùng tổ tiên cho N1–N3. Dùng hai đối chứng trên. Không thay đổi chốt bảo vệ của launcher, không đổi lượt đỏ thành đạt.

## BẢNG LỚP

Nguồn chung của mọi lớp là `dac_ta-1`, SHA `272bd0f4f053f0d3ca9748ff80026bf734c8d968`, băm r1 đã xác minh ở đầu báo cáo.

| `class_slug` | Finding | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | D2 phân biệt H/M, success/failure |
| `dot-bien-khong-khoa-diem-thay` | D1-F2 | P2 | So hunk, mode và từ chối sai vị trí |
| `tong-so-khong-chung-minh-ca-dich` | D1-F3 | P2 | Đúng ID, nguyên nhân, tập skip |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F4 | P2 | Đủ authority, trường miễn, trạng thái |
| `doi-base-bo-sot-dau-vao` | D1-F5 | P2 | Đổi đầu vào ngoài bốn tệp |
| `lich-do-khong-phan-tang` | D1-F6 | P2 | Lịch đo và receipt theo ADR-0072 |
| `doi-chieu-thieu-dinh-danh-luot-do` | D1-F7 | P3 | Ma trận, timeout, lệnh và hash |
| `mo-ta-sai-co-che-chep` | D1-F8 | P3 | Đếm copy, mode và consumer |
| `khoang-trang-trong-diff-thu` | D1-F9 | P3 | Apply và diff-check cùng đạt |
| `goc-tam-lam-do-gia-launcher` | D1-F10 | P3 | A/B gốc tạm trên hai phiên bản |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không | S1–S4 đúng lớp, chưa phát hiện chỗ thứ năm |
| `oid-land-va-tran` | — | Không | Hai OID đủ ba phép đo |
| `pham-vi-va-phan-vai` | — | Không | Bốn path, classifier, người giữ |
| `dong-ky-vong-duong` | — | Không | Khớp 12/12 log xanh |
| `ruff-delta` | — | Không | Hai output cùng băm |
| `phan-loai-windows-m9` | — | Không | M3 bước 2, M9 kích hoạt |
| `lich-su-lop` | — | Không | Lượt đầu, không kế thừa |

Tổng cộng 17 lớp đã xét, 10 lớp có finding, 10 finding mở. Các biểu hiện cùng cơ chế đã gom trong từng finding và có phép kiểm chung. Tỷ lệ hội tụ `N/A` vì đây là lượt đầu.

## TỰ ĐO

### 1. Dòng khai, phạm vi và Windows

| Dòng khai | `cat-file L` | `cat-file L^1` | First-parent |
|---|---:|---:|---:|
| ADR-0055 `d2e3052d479d140b7e7b91df41ec4914fab7d544` | 0 | 128 | 0 |
| ADR-0053 `8ab100793df9831505f495543a74044b91c2c9ab` | 0 | 128 | 0 |

Clone kiểm ref không shallow, đã fetch riêng, master vẫn là `70b62c38b9b7f78fd896bdbb399b8a793f141885`. Mỗi dòng khai xuất hiện đúng một lần. Không có dòng ADR-0052. `tran_dung_som: ADR-0069` hợp lệ, trần thấp hơn tại Q2 thắng.

`python3 -B ops/lease_publish.py ai-dang-giu --root <clone-đủ-ref> <path>` trả rc 0, `NGƯỜI_GIỮ 0` cho cả bốn tệp. `packet_loop_test.py` trả rc 11, người giữ `wp2113-r2-g1-claude`, hết hạn `2026-12-29T15:45:00Z`.

**Windows M3**

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì `.claude/dev/**`. Dừng tại đây.

Máy phân loại `_phan_loai_windows` trả `required` cho cả diff mã thử và diff đặc tả hiện tại. `_cham_m9` trả `True` cho cả hai. Không yêu cầu bổ sung phép đo Windows hay full mutant audit ngoài lời miễn đã nêu.

### 2. Quét lớp và bản thử

Quét AST trên base tìm được 38 lời gọi chép kèm mode thực thi trong bốn tệp, phân bố 1/29/6/2. Đã kiểm tra nguồn, đích và đường ghi tiếp theo. Sáu câu thuộc S1–S4 khớp bản thử. Chưa phát hiện thêm vị trí cùng cơ chế trong write set.

M1 đủ cụ thể về sáu câu thay. Hai ADR-0060 và ADR-0068 không tự đặt nghĩa vụ thêm bốn ca khoá CI. Có thể giữ lựa chọn thiết kế này khi khắc phục các thiếu sót N3/N4 và làm rõ cách đáp ứng yêu cầu regression test tại `CLAUDE.md:33`. Rủi ro tái phát trên checkout ghi được vẫn tồn tại.

Dựng bằng clone riêng, `git checkout --detach <base>`, `git apply ban-thu.diff`, commit tạm. Các lệnh đều rc 0.

- SHA thử `f2650ba24953116b28f63669e93effdc5e3e3341`
- Tree `daab5b872678514767275f2dc77d41ff7ec61cd3`
- Diff khớp từng byte với `ban-thu.diff`.

### 3. N1 và N2

Linux, Python 3.13.18, Git 2.43.0, UID 0, umask 022, `core.abbrev=7`. Mỗi invocation dùng clone mới.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- \
  -c "PYTHONDONTWRITEBYTECODE=1 python3 <T> < /dev/null"
```

Chỉ áp dụng `chmod` cho `ro`. Trong sandbox, `capsh --drop` ban đầu trả rc 1. Lệnh hạ quyền ngoài sandbox được cấp phép và xác minh thành công.

| Bộ | Base rw | Base ro | Thử rw N1 | Thử ro N2 |
|---|---|---|---|---|
| idiom | 0 | 1, PermissionError | 0, 7/7 | 0, 7/7 |
| launcher | Chưa tự đo trọn | Chưa tự đo trọn | **1, 495/498** | 0, 498/498 |
| gate_output | Chưa tự đo trọn | Chưa tự đo trọn | 0, 85/85, 247/247 | 0, 85/85, 247/247 |
| canh_do | 0 | 1, PermissionError | 0, 55/55, 122/122 | 0, 55/55, 122/122 |

Đã đối chiếu 20/20 log được giao với TSV. Cả 12 log xanh khớp nguyên dòng D(T). `TONG: DAT` của gate_output xuất hiện hai lần, lần đầu thuộc Wave C.

### 4. N3

Dựng bằng `python3 -B dung_m.py <tên>`, commit con độc lập, kiểm `git rev-list --parents -n1`, `git diff --numstat` và nội dung hunk.

| Mutant | SHA | Kết quả tự đo |
|---|---|---|
| M_S1 | `caf25438c15dd87b41a39e565778e5a194e6c1ea` | rc 1, đúng PermissionError |
| M_S2 | `9d8e50be128c20c2431981556a5dfa27056ccbf5` | Ca riêng rc 1, đúng `cong_cu.py` |
| M_S3 | `afe08b2337d17d852ef9b3158cfba60b3fada39e` | Hai ca riêng rc 4, đúng PermissionError |
| M_S4 | `4dda9e454aab14e8858d9ee2b2831250d30d8abf` | rc 1, đúng PermissionError |

Đối chứng hoàn nguyên riêng `bash_nen.py` tại dòng 13747 cũng đỏ đúng tệp. Ca `r886_n3` trên bản thử chạy riêng 3/3 đạt.

### 5. N4, N5 và tình trạng evidence

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --name-only <base>...<thử>` | 0 | Đúng bốn tệp |
| `git diff --numstat <base>...<thử>` | 0 | +6/−6 |
| `git diff --check <base>...<thử>` | 0 | Sạch |
| `git diff --check HEAD^ HEAD` trên đặc tả | 2 | D1-F9 |
| `python3 -m ruff check --select F --output-format concise <bốn tệp>` trên base và thử | 1/1 | Năm F841 mỗi bên |
| `cmp` hai output Ruff 0.17.8 | 0 | Delta bằng 0 |

Băm SHA-256 hai output Ruff cùng bằng `4a96a8ccfaaa9e6d1ee3b1efc4a0ff6bfd8bbc705626ff4dc3472cd59327bb39`.

- **passed** — N1 ba bộ, N2 bốn bộ, N3 S1/S4 đúng mutant, N4 trên bản thử, N5 theo delta.
- **failed** — N1 launcher `rw`, diff-check nhánh đặc tả. Ruff tuyệt đối vẫn đỏ ở cả hai phiên bản.
- **skipped** — hai ca Windows của launcher ở mỗi lượt trọn bộ Linux.
- **not_run** — Windows, full mutant audit, CI PR, CI hậu merge, selftest toàn kho, full suite M_S2/M_S3 và hai bộ nền chậm.
- **not_measured** — trạng thái gốc tạm tại đúng thời điểm ba lỗi launcher, model/effort phục vụ, receipt miễn thực tế của H và M tương lai.

Evidence còn lưu tại `/tmp/wp2046-d1/`, gồm `measurements.tsv`, `targeted.tsv`, `shipped.tsv`, `controls.txt`, `gates.log` và các log tương ứng. Đã kiểm lại mã thoát và băm của 34 log tự đo. Các clone tạm đã được dọn.

Snapshot đầu/cuối của checkout được giao khớp HEAD, tree, index, danh sách Git, nội dung và mode. Không có delta tracked, untracked hoặc ignored quan sát được tại hai mốc.

## BẢN GHI VERDICT

`/tmp/wp2046-d1/dac_ta-1.json`

SHA-256 `159adcc1d766c839e7ee36346c52c6f96168bdd38ff8f7663c363175b2306e4f`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2046-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2046 dac_ta-1 ket_luan=changes_requested
rc=0
```

JSON dùng `changes_requested` theo schema ADR-0069 Q5. Bảng máy chỉ chứa 10 lớp mở theo ràng buộc Q5, bảng trong báo cáo bao gồm cả các lớp không có finding.

KET_LUAN: request_changes
