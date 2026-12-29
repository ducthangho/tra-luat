tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-CHI-TIN-MAY-CHU r1 — công cụ dọn chỉ tin máy chủ, và luôn đọc đúng kho

- packet_id: DON-RAC-CHI-TIN-MAY-CHU
- revision: 1
- `packet_issue`: 2146
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `82cec991191d436ff5d2133abd31df8851af2cf5`, ngày 29-12-2026 UTC. Nền của packet là commit ghi trong lease.
- Kế nhiệm #2140 và #2145 (đều đã dừng, đóng). Hồ sơ: tag `luu-tru/ops/don-rac-neo-tag-tree-spec` và `luu-tru/ops/don-rac-neo-tag-tree-2-spec`.

## 1. nguon_cap_viec

#2146, Mission #1506, `ADR-0070` D5, D8, D9. Chủ kho nói trong chat ngày 29-12-2026: "Soạn đặc tả #2146, cho Codex review, đạt thì trình tôi mã băm. Chưa thi công."

**Lỗi.** `ops/don_rac.py` gỡ clone, worktree, nhánh và đóng PR dựa vào câu trả lời của `git`. Có năm cách làm câu trả lời ấy sai theo hướng gỡ nhầm; mọi hàng đã tái hiện trên mã nền bằng kho git thật:

| Nguyên nhân | Hậu quả trên mã nền |
|---|---|
| **Sai kho:** `.git` của clone hỏng nên git leo lên kho chứa nó; biến môi trường `GIT_DIR` | gỡ clone có commit riêng, vì chốt đã xét một kho khác |
| **Sai kho:** thư mục gương hỏng nằm trong một kho khác | `fetch --prune --force` ghi đè và xoá nhánh của kho ấy |
| **Sai index:** `GIT_INDEX_FILE` trỏ index của kho khác | clone có thay đổi đã `git add` bị coi là sạch, gỡ không sao lưu |
| **Sai lịch sử:** gương hay kho cục bộ có `refs/replace`, `info/grafts` | gỡ clone, xoá nhánh chưa gộp mà không có tag lưu trữ, đóng PR chưa gộp |
| **Sai nguồn:** gương còn ref dư hay HEAD rời; `origin/master` cục bộ trỏ sai; ref riêng của worktree không được xét; tag có chú thích riêng bị bóc về commit | gỡ clone, worktree, nhánh cục bộ còn thứ máy chủ không giữ |

Ngoài ra tag trỏ cây hay tệp làm giữ nhầm clone, và tag có chú thích trỏ cây làm dừng cả lượt. Phần lớn các trạng thái trên hiếm; chưa thấy xảy ra trên máy thật.

**Vì sao không vá từng chỗ như hai packet trước.** Chúng sửa riêng `neo_may_chu`, nên mỗi lượt review lại tìm ra một đường khác tới cùng lỗi. Ở đây mọi lời gọi `git` của công cụ đã đi qua một hàm `git()`; đặc tả đặt luật tại đó.

## 2. Hợp đồng

**H1. Đúng kho.** Mọi lời gọi qua `git()` nêu đích danh kho bằng `--git-dir` (và `--work-tree` với kho có cây làm việc). Git không tự tìm kho, không leo thư mục cha, không theo `core.worktree`. Đường dẫn được coi là gương khi có tệp đánh dấu của công cụ, còn lại là kho có `.git`. `git init` của gương nêu thẳng thư mục đích.

**H2. Đúng môi trường.** Đầu mỗi lượt chạy, công cụ sửa môi trường của chính nó, nên mọi tiến trình con (kể cả `lease_publish`) nhận như nhau:

- bỏ mọi biến `GIT_*`, trừ các nhóm cấu hình, mạng, danh tính: `GIT_CONFIG_*`, `GIT_SSL_*`, `GIT_SSH*`, `GIT_HTTP_*`, `GIT_PROXY_*`, `GIT_PROTOCOL*`, `GIT_ALLOW_PROTOCOL`, `GIT_ASKPASS`, `GIT_TERMINAL_PROMPT`, `GIT_AUTHOR_*`, `GIT_COMMITTER_*`, `GIT_EXEC_PATH`, `GIT_CEILING_*`;
- đặt `GIT_NO_REPLACE_OBJECTS=1` và `GIT_GRAFT_FILE` trỏ tệp rỗng của hệ điều hành: mọi lệnh đọc lịch sử thật. Cờ riêng cho cùng mục đích ở phép đọc ngày commit thành thừa nên bỏ.

**H3. Đúng nguồn, ở chốt `D8.neo`.** Tập đối tượng phải xét gồm HEAD và mọi ref của clone như trước; với worktree liên kết gồm HEAD, nhánh đang checkout và thêm ref của riêng nó (`refs/worktree`, `refs/bisect`, `refs/rewritten`). Mỗi đối tượng là đã neo khi một trong hai điều đúng, còn lại thì giữ với mã `D8.neo`:

- một ref `refs/heads/*` hay `refs/tags/*` của gương trỏ thẳng vào nó, bất kể kiểu;
- nó là commit nằm trong lịch sử của một ref như thế.

Vậy tag có chú thích, cây hay tệp chỉ có ở máy thì giữ, không bóc về commit và không dừng lượt. Thứ được giữ là đối tượng, không phải tên ref.

**H4. Đúng nguồn, ở nhánh cục bộ.** Nhánh cục bộ được xoá khi nằm trọn trong nhánh mặc định của máy chủ, đọc ở gương. Không dùng `origin/*` của kho cục bộ. Gương không có commit ấy thì giữ nhánh.

**H5. Kho không đọc được.** Clone hay worktree mà `git rev-parse HEAD` lỗi (`.git` hỏng, chưa có commit) được ghi `khong_do_duoc` với mã `D8.neo`, không gỡ, và lượt chạy tiếp. Ở lượt theo packet, kho như thế cũng được ghi dù chưa biết nó của packet nào. Mã nền dừng cả lượt, hoặc xét nhầm kho cha.

**Không đổi:** thứ tự và ngưỡng của mọi chốt D5, D8 khác; sao lưu; định dạng biên nhận; tham số dòng lệnh; cách xác thực.

**Hệ quả chủ ý.**

- Clone từng bị giữ nhầm vì tag trỏ cây nay được gỡ khi đủ các chốt còn lại, kể cả bởi lịch dọn.
- Nêu đích danh `--git-dir` thì git bỏ bước kiểm chủ sở hữu thư mục (`safe.directory`). Clone thuộc người dùng khác, trước làm dừng lượt, nay được xét như clone thường.
- Nhánh cục bộ có thể được xoá sớm hơn khi `origin/master` cục bộ cũ hơn máy chủ.
- Clone đã được gương trỏ thẳng tới mọi đối tượng thì không còn đọc kiểu của chúng; hỏng kho đối tượng cục bộ khi ấy không làm giữ clone. Không có dữ liệu riêng nào mất.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r1.patch` của nhánh đặc tả, 271 dòng thêm (37 mã, 234 test). Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

- Nội dung chỉ có trong index: khi tệp trên đĩa không đổi so với HEAD, sao lưu của mã nền không gói phần đã `git add`. Lỗi có sẵn của phần sao lưu (H14), không thuộc nguồn bằng chứng.
- Submodule, `ORIG_HEAD` cùng các HEAD giả, reflog: mã nền không xét, packet này cũng không.
- Lỗi Windows và lịch dọn máy (#1901); sửa `ADR-0070`.

## 5. muc_tieu

1. (`ops/don_rac.py`) H1, H2 tại `git()` và đầu `main`; H3 trong `neo_may_chu`; H4 trong `xu_ly_nhanh_cuc_bo`; H5 trong `xu_ly_git`.
2. (`ops/don_rac_test.py`) chín ca, mười chín đột biến, mười tám đối chứng lỗi vô can ở §6; ca `n14` và ba đột biến có sẵn sửa theo mã mới, không đổi điều chúng đo.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test (máy chủ bare, clone, `gh` giả) và chạy đúng dòng lệnh của công cụ.

| Vế | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` |
|---|---|---|
| H1, clone | `m13n5_git_phai_doc_dung_clone`: clone có commit riêng; `GIT_DIR`, `GIT_DIR` cùng `GIT_WORK_TREE`, `.git` hỏng, `.git` hỏng mà `core.worktree` của kho chứa trỏ đúng clone; mỗi kiểu có và không có tag trỏ cây ⇒ giữ | `git_tu_tim_kho` `git_chi_kiem_goc_cay` |
| H1, gương | `m13n8_guong_hong_khong_dung_kho_chua_no`: ref của kho chứa gương hỏng nguyên vẹn, lượt dừng rc 3 | `guong_tu_tim_kho` |
| H2, biến | `m13n9_index_cua_kho_khac` | `git_giu_bien_kho` |
| H2, lịch sử | `m13n4` (kiểu `replace`, `grafts`), `m13n7` | `neo_tin_replace` `neo_tin_grafts` `gop_tin_replace` `gop_tin_grafts` |
| H3, trỏ thẳng | `m13n1_tag_tren_may_chu_kieu_nao_cung_neo`: năm kiểu tag có trên máy chủ ⇒ gỡ | `neo_bo_doi_tuong_may_chu` `neo_bo_tag_may_chu` |
| H3, chỉ có ở máy | `m13n2_doi_tuong_chi_o_clone_thi_giu`, bảy cấu hình ⇒ giữ, clone khác vẫn được gỡ trong cùng lượt | `neo_lay_ref_cua_clone` `neo_khong_commit_thi_qua` `neo_boc_tag_ve_commit` |
| H3, tên khác đối tượng | `m13n3_tag_nhe_tro_commit_da_neo_thi_go` | `neo_chi_tin_ref_tro_thang` |
| H3, gương bẩn | `m13n4_guong_ban_khong_la_bang_chung`: ref dư, HEAD rời, `replace`, `grafts` ⇒ giữ | `neo_hoi_moi_ref` `neo_hoi_head_guong` |
| H3, worktree | `m13n6_ref_rieng_cua_worktree`: ba kiểu ref riêng ⇒ giữ; `refs/stash` thuộc kho chính ⇒ gỡ | `neo_bo_ref_rieng_worktree` `neo_worktree_gom_ca_ref_chung` |
| H4, và D5 qua H2 | `m13n7_chua_vao_master_thi_khong_coi_la_da_gop`: `may`, `nhanh`, `pr` khi lịch sử bị thay thế; `may` khi `origin/master` cục bộ sai ⇒ giữ nhánh cục bộ, có tag lưu trữ trước khi xoá nhánh, không đóng PR | `nhanh_cb_tin_origin_cuc_bo` |
| H5 | `m13n5` (kiểu `.git` hỏng): kết cục `khong_do_duoc`, clone khác vẫn được gỡ | như H1 |

**Khi nào được tính là giết.** Ca chấm bằng kết cục, không suy nguyên nhân của một lượt dừng.

- Ở `m13n1` tới `m13n6`, chỉ hai kết cục nói về chốt: thư mục qua chốt (gỡ, hay sẽ gỡ khi chạy khô), hoặc bị giữ với mã `D8.neo`. Lượt dừng (mọi mã thoát khác 0) và kết cục khác là lỗi vô can, ném `RuntimeError`: ca vẫn đỏ nhưng không đột biến nào được tính là giết. Mỗi ca có đối chứng trước khi tạo điều kiện đang đo, hoặc một clone không có gì riêng phải qua chốt.
- `m13n7`, `m13n9`: lượt dừng hay đối chứng hỏng cũng là lỗi vô can. `m13n8` đo thẳng ref của kho chứa gương.
- `TU_KIEM` thêm mười tám đối chứng phải ra hạng `TIN_DUNG_GIA`: ba kiểu lỗi vô can (hỏng lúc dựng gương, chốt 24 giờ luôn chặn, dừng chỉ khi áp dụng) cho mỗi ca `m13n1` tới `m13n6`.
- Giới hạn: một lỗi cho ra đúng cùng kết cục sai của chốt thì được tính là giết; từ biên nhận không phân biệt được, và đó cũng là hành vi sai.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | chín ca `m13n*` | `m13n1`, `m13n4` tới `m13n9` đỏ bằng tín hiệu chốt; `m13n2` đỏ vì lượt dừng (hạng vô can); `m13n3` xanh, khoá hành vi sẵn có | 9/9 | một vế của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py` | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền; CI master xanh) | 104/104 ca, 265/265 đột biến, tự kiểm 25/25; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | `do_neo.py`: gọi `neo_may_chu` trên clone đầy đủ của kho thật | `True`, 5275 lời gọi `git`, 48,5 giây (sau khi tag trỏ cây được thay trên máy chủ; trước đó `False`) | `True`, 3 lời gọi, 0,1 giây, cả hai trạng thái | `False` |
| T4 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |
| T5 | Windows: `may` chạy khô trên thư mục clone thật; đối chiếu TỪNG clone với phép đếm độc lập các đối tượng ref cục bộ mà máy chủ không giữ | chưa đo trên nền này | chưa đo | clone không có gì riêng mang `D8.neo`, hay clone có đối tượng riêng không mang mã ấy |
| T6 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |
| T7 | `quet_env.py`: 24 kiểu biến môi trường và cấu hình git, mỗi kiểu với một commit riêng và một tệp riêng, `may --ap-dung` | không đo | giữ 48/48 | một clone có dữ liệu riêng bị gỡ |
| T8 | `hop_le.py`: tám dạng clone hợp lệ (thường, tên có dấu, git-dir tách rời, worktree liên kết, `.git` là symlink, `core.bare`, `core.worktree` trỏ chỗ khác, clone nông) phải được gỡ; năm dạng hỏng phải được giữ mà lượt vẫn chạy | dừng cả lượt ở dạng `core.bare` | 13/13 | một dạng ra kết cục khác |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Packet đổi điều kiện gỡ thư mục, xoá nhánh và đóng PR, kể cả theo lịch; gỡ thư mục không hoàn tác trọn vẹn được. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.**

## 9. hinh_dang_ke_thua

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `neo-nguon-ref-may-chu` | 2 (năm lần ở #2145, tính là hai theo `ADR-0069` Q3) | luật đặt ở cửa chung `git()` và ở môi trường của cả tiến trình, áp cho mọi lệnh, thay vì cho riêng `neo_may_chu`; H1 nêu đích danh kho nên không còn bước suy kho nào để kiểm |
| `oracle-dot-bien-dung-nguyen-nhan` | 2 (mang từ #2140; ba lượt ở #2145 không xuất hiện) | không lượt dừng nào được tính là giết |
| `neo-hop-dong-doi-tuong` | 2 (như trên) | H3 nói về từng đối tượng, tách khỏi tên ref |

## 10. chua_do_duoc

- Windows (T4, T5) và CI. Riêng trên Windows: đường dẫn trong `--git-dir`, `GIT_GRAFT_FILE` trỏ `nul`.
- Ref của máy chủ bị xoá giữa lúc đồng bộ gương và lúc gỡ. `dung_guong` chỉ đối chiếu heads với máy chủ; tag dựa vào `fetch --prune --force` ngay trước đó. Như mã nền.
- Gương hỏng ở tầng kho đối tượng hay `commit-graph`. Như mã nền.
- Gương nông có thể làm giữ thừa. Như mã nền.
- Xác thực thật qua `GIT_CONFIG_*`, `GIT_ASKPASS` khi chạy theo lịch: chỉ đọc mã, chưa chạy.
