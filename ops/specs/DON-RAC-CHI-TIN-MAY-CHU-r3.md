tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-CHI-TIN-MAY-CHU r3 — công cụ dọn chỉ tin máy chủ, và luôn đọc đúng kho

- packet_id: DON-RAC-CHI-TIN-MAY-CHU
- revision: 3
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

**Vì sao không vá từng chỗ như hai packet trước.** Chúng sửa riêng `neo_may_chu`, nên mỗi lượt review lại tìm ra một đường khác tới cùng lỗi. Ở đây đặc tả đặt luật ở nơi mọi lời gọi `git` đi qua: hàm `git()` của công cụ, và môi trường mà các lời gọi còn lại thừa kế.

Bản r1 bỏ sót một đường: bước quét lease dùng `lease_publish`, vốn gọi `git` trần. Khi trong gương có thêm `.git`, bước ấy đọc kho khác, không thấy lease còn hạn, và nhánh đang có lease bị xoá. Bản r2 ghim cả đường ấy.

Bản r3 không đổi mã công cụ so với r2. Nó sửa thước đo (T5 thành chương trình có phép thử riêng, bỏ một biến thể mà ca test có thể lặng lẽ bỏ qua) và nói rõ ranh giới tin cậy ở §4.

## 2. Hợp đồng

**H1. Đúng kho.** Mọi lời gọi `git` đọc hay ghi một kho phải nhận kho ấy đích danh, không để git tự tìm. Danh sách đủ các lối gọi:

| Lối gọi | Cách ghim |
|---|---|
| hàm `git()`, mọi nơi trong `don_rac.py` | `--git-dir`, `--work-tree` trong dòng lệnh |
| `lease_publish._quet_lease_toan_kho` | `GIT_DIR` là gương, chỉ đặt trong lúc gọi hàm ấy rồi bỏ |
| `git init` của gương | nêu thẳng thư mục đích |
| `git apply` lúc thử bản sao lưu | không đọc kho nào: chạy trong thư mục tạm, có `GIT_CEILING_DIRECTORIES` như mã nền |
| `ls-remote` (kho là `.`) | không đọc ref hay đối tượng của kho cục bộ nào: hỏi URL, chạy ở thư mục hiện hành như mã nền; git vẫn áp cấu hình của người vận hành (§4) |

**"Máy chủ"** trong đặc tả này là nơi `git` tới được từ URL của `--remote` sau khi áp cấu hình git của người vận hành.

Với `git()`: kho có tệp đánh dấu của công cụ là gương (`--git-dir` là chính thư mục), còn lại là kho có `.git` (thêm `--work-tree`). Git không leo thư mục cha, không theo `core.worktree`.

**H2. Đúng môi trường.** Đầu mỗi lượt chạy, công cụ sửa môi trường của chính nó, nên mọi tiến trình con (kể cả các lệnh `git` của `lease_publish`) nhận như nhau:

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
- `--kho` phải là gốc của kho hay của một worktree. Trỏ vào thư mục con thì trước đây git tự leo lên, nay lượt chạy dừng. Lịch dọn trên Windows truyền gốc kho.
- Nhánh cục bộ có thể được xoá sớm hơn khi `origin/master` cục bộ cũ hơn máy chủ.
- Clone đã được gương trỏ thẳng tới mọi đối tượng thì không còn đọc kiểu của chúng; hỏng kho đối tượng cục bộ khi ấy không làm giữ clone. Không có dữ liệu riêng nào mất.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r3.patch` của nhánh đặc tả, 297 dòng thêm (40 mã, 257 test). Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

**Ranh giới tin cậy.** Packet sửa việc `git` đọc sai KHO, sai LỊCH SỬ hay sai INDEX, và việc công cụ dùng sai NGUỒN trong kho đã đọc đúng. Các thứ dưới đây được tin như mã nền; packet không kiểm chúng và không thêm phụ thuộc mới vào chúng:

- **Cấu hình git của người vận hành** (tệp cấu hình các cấp, `includeIf`, `GIT_CONFIG_*`), trừ `core.worktree` và phần lịch sử thay thế mà H1, H2 đã vô hiệu. Riêng `url.<đích>.insteadOf` và `pushInsteadOf` đổi được máy chủ mà lệnh đọc hay ghi tới. Nếu người vận hành đặt chúng, nhất là có điều kiện theo thư mục, thì `fetch`, `push` và `ls-remote` có thể tới các máy chủ khác nhau, và công cụ có thể gỡ hay xoá nhầm (tái hiện ở lượt review 2, finding C04; mã nền cũng thế). Không chặn ở đây vì hai khoá này cũng là cách hợp lệ để đổi giao thức hay thêm xác thực.
- Chương trình `git`, `gh` tìm thấy trong `PATH`, và trả lời của GitHub API.
- Kho đối tượng, `commit-graph` và tệp `shallow` của gương.
- Trạng thái máy chủ không đổi giữa lúc đồng bộ gương và lúc gỡ.

**Việc khác không làm:**

- Nội dung chỉ có trong index: khi tệp trên đĩa không đổi so với HEAD, sao lưu của mã nền không gói phần đã `git add`. Lỗi có sẵn của phần sao lưu (H14), không thuộc nguồn bằng chứng.
- Submodule, `ORIG_HEAD` cùng các HEAD giả, reflog: mã nền không xét, packet này cũng không.
- Lỗi Windows và lịch dọn máy (#1901); sửa `ADR-0070`.

## 5. muc_tieu

1. (`ops/don_rac.py`) H1, H2 tại `git()`, lời gọi `lease_publish` trong `TienDo`, và đầu `main`; H3 trong `neo_may_chu`; H4 trong `xu_ly_nhanh_cuc_bo`; H5 trong `xu_ly_git`.
2. (`ops/don_rac_test.py`) mười ca, hai mươi mốt đột biến, mười tám đối chứng lỗi vô can ở §6; ca `n14` và một đột biến có sẵn sửa theo mã mới, không đổi điều chúng đo.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test (máy chủ bare, clone, `gh` giả) và chạy đúng dòng lệnh của công cụ.

| Vế | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` |
|---|---|---|
| H1, clone | `m13n5_git_phai_doc_dung_clone`: clone có commit riêng; `GIT_DIR`, `GIT_DIR` cùng `GIT_WORK_TREE`, `.git` hỏng, `.git` hỏng mà `core.worktree` của kho chứa trỏ đúng clone; mỗi kiểu có và không có tag trỏ cây ⇒ giữ | `git_tu_tim_kho` `git_chi_kiem_goc_cay` |
| H1, gương | `m13n8_guong_hong_khong_dung_kho_chua_no`: ref của kho chứa gương hỏng nguyên vẹn, lượt dừng rc 3 | `guong_tu_tim_kho` |
| H1, quét lease | `m13n10_quet_lease_doc_dung_guong`: trong gương có thêm `.git` là thư mục hay tệp trỏ kho khác, và một đối chứng không có ⇒ nhánh có lease còn hạn được giữ với mã `D5.4`, nhánh khác đã gộp vẫn được xoá. Không có biến thể nào được bỏ qua; `.git` là symlink đi cùng một đường tìm kho, không thành ca vì Windows có thể không cho tạo symlink | `lease_tu_tim_kho` |
| H2, biến | `m13n9_index_cua_kho_khac` | `git_giu_bien_kho` |
| H2, lịch sử | `m13n4` (kiểu `replace`, `grafts`), `m13n7` | `neo_tin_replace` `neo_tin_grafts` `gop_tin_replace` `gop_tin_grafts` |
| H3, trỏ thẳng | `m13n1_tag_tren_may_chu_kieu_nao_cung_neo`: năm kiểu tag có trên máy chủ ⇒ gỡ | `neo_bo_doi_tuong_may_chu` `neo_bo_tag_may_chu` |
| H3, chỉ có ở máy | `m13n2_doi_tuong_chi_o_clone_thi_giu`, bảy cấu hình ⇒ giữ, clone khác vẫn được gỡ trong cùng lượt | `neo_lay_ref_cua_clone` `neo_khong_commit_thi_qua` `neo_boc_tag_ve_commit` |
| H3, tên khác đối tượng | `m13n3_tag_nhe_tro_commit_da_neo_thi_go` | `neo_chi_tin_ref_tro_thang` |
| H3, gương bẩn | `m13n4_guong_ban_khong_la_bang_chung`: ref dư, HEAD rời, `replace`, `grafts` ⇒ giữ | `neo_hoi_moi_ref` `neo_hoi_head_guong` |
| H3, worktree | `m13n6_ref_rieng_cua_worktree`: ba kiểu ref riêng ⇒ giữ; `refs/stash` thuộc kho chính ⇒ gỡ | `neo_bo_ref_rieng_worktree` `neo_worktree_gom_ca_ref_chung` |
| H4, và D5 qua H2 | `m13n7_chua_vao_master_thi_khong_coi_la_da_gop`: `may`, `nhanh`, `pr` khi lịch sử bị thay thế; `may` khi `origin/master` cục bộ sai ⇒ giữ nhánh cục bộ, có tag lưu trữ trước khi xoá nhánh, không đóng PR | `nhanh_cb_tin_origin_cuc_bo` |
| H5 | `m13n5` (kiểu `.git` hỏng): kết cục đúng là `khong_do_duoc` với mã `D8.neo`, không phải `giu`; clone khác vẫn được gỡ | `hong_ghi_giu` |

**Khi nào được tính là giết.** Ca chấm bằng kết cục, không suy nguyên nhân của một lượt dừng.

- Ở `m13n1` tới `m13n6`, chỉ hai kết cục nói về chốt: thư mục qua chốt (gỡ, hay sẽ gỡ khi chạy khô), hoặc bị giữ với mã `D8.neo`. Trạng thái `khong_do_duoc` chỉ được nhận ở kiểu `.git` hỏng. Lượt dừng (mọi mã thoát khác 0) và kết cục khác là lỗi vô can, ném `RuntimeError`: ca vẫn đỏ nhưng không đột biến nào được tính là giết. Mỗi ca có đối chứng trước khi tạo điều kiện đang đo, hoặc một clone không có gì riêng phải qua chốt.
- `m13n7`, `m13n9`, `m13n10`: lượt dừng hay đối chứng hỏng cũng là lỗi vô can. `m13n8` đo thẳng ref của kho chứa gương.
- `TU_KIEM` thêm mười tám đối chứng phải ra hạng `TIN_DUNG_GIA`: ba kiểu lỗi vô can (hỏng lúc dựng gương, chốt 24 giờ luôn chặn, dừng chỉ khi áp dụng) cho mỗi ca `m13n1` tới `m13n6`.
- Giới hạn: một lỗi cho ra đúng cùng kết cục sai của chốt thì được tính là giết; từ biên nhận không phân biệt được, và đó cũng là hành vi sai.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | mười ca `m13n*` | `m13n1`, `m13n4` tới `m13n9` đỏ bằng tín hiệu chốt; `m13n2` đỏ vì lượt dừng (hạng vô can); `m13n3`, `m13n10` xanh, khoá hành vi sẵn có | 10/10 | một vế của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py` | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền; CI master xanh) | 105/105 ca, 267/267 đột biến, tự kiểm 25/25; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | `do_neo.py`: gọi `neo_may_chu` trên clone đầy đủ của kho thật | `True`, 5275 lời gọi `git`, 48,5 giây (sau khi tag trỏ cây được thay trên máy chủ; trước đó `False`) | `True`, 3 lời gọi, 0,1 giây, cả hai trạng thái | `False` |
| T4 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền; một ca `m13n*` không chạy hay bị bỏ qua |
| T5 | Windows: `may` chạy khô trên thư mục clone thật, rồi `do_t5.py BIEN_NHAN BAN_SAO_MOI` chấm từng thư mục | chưa đo trên nền này | chưa đo | `do_t5.py` thoát khác 0 (3: có kết cục sai; 4: chưa đủ hai cột; mã khác: lỗi đo) |
| T5a | Linux: `do_t5_thu.py`, thử chính thước chấm của T5 | thước báo mã nền sai (rc 3) | 7/7: công cụ đúng ⇒ 0; bỏ chốt neo, chốt giữ hết, kho hỏng ghi `giu` ⇒ 3; chỉ có một cột ⇒ 4; bỏ phép ghim trong thước ⇒ 3 | một dòng `SAI` |
| T6 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |
| T7 | `quet_env.py`: 24 kiểu biến môi trường và cấu hình git, mỗi kiểu với một commit riêng và một tệp riêng, `may --ap-dung` | không đo | 48/48 | một lượt có rc khác 0, hay kết cục khác `giu` với `D8.neo` |
| T8 | `hop_le.py`: tám dạng clone hợp lệ (thường, tên có dấu, git-dir tách rời, worktree liên kết, `.git` là symlink, `core.bare`, `core.worktree` trỏ chỗ khác, clone nông) phải được gỡ; năm dạng hỏng phải được giữ mà lượt vẫn chạy | dừng cả lượt ở dạng `core.bare` | 13/13 | một dạng ra kết cục khác |

**Thước chấm T5** là chương trình `do_t5.py` trong thư mục của đặc tả, không dùng mã của công cụ và dùng thuật toán khác:

- Máy chủ: một bản `git clone --mirror` vừa tạo. Tập đã neo gồm đích của mọi heads, tags cùng mọi commit tới được từ chúng.
- Từng thư mục: tự đọc `.git` để biết thư mục git, rồi ghim nó bằng `--git-dir`, bỏ mọi biến `GIT_*`. Không bao giờ leo lên kho cha. Tập phải neo gồm HEAD và mọi ref; với worktree liên kết là HEAD và ref riêng của nó.
- "Có đối tượng riêng" khi còn đối tượng ngoài tập đã neo. "Không đọc được" khi `rev-parse HEAD` đã ghim lỗi.

| Kết cục trong biên nhận | Clone có đối tượng riêng | Clone không có |
|---|---|---|
| chốt đứng trước: `D8.symlink`, `D8.app`, `D8.giu`, `D8.worktree`, `D8.nhieu_packet` | không chấm, ghi riêng | không chấm, ghi riêng |
| `giu` với `D8.neo` | đúng | sai |
| qua neo: `se_lam`, hay chốt đứng sau (`D8.tuoi`, `D8.lon`) | sai | đúng |
| `khong_do_duoc` với `D8.neo` | chỉ đúng khi thước cũng không đọc được HEAD | như bên trái |

Thước không đọc được HEAD mà công cụ vẫn ra kết luận khác thì là sai. Kết cục không có trong bảng là lỗi đo, không phải đạt. T5 chỉ được tính là đã đo khi mỗi cột có ít nhất một thư mục được chấm.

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
| `neo-nguon-ref-may-chu` | 4 (hai mang sang từ #2145 theo `ADR-0069` Q3, một ở r1, một ở r2); lần nữa là dừng cứng | luật đặt ở nơi mọi lời gọi `git` đi qua, H1 liệt kê đủ các lối gọi; §4 nói rõ cái gì được tin, nên bất biến không còn rộng hơn phần được sửa |
| `oracle-dot-bien-dung-nguyen-nhan` | 4 (hai mang từ #2140, một ở r1, một ở r2); lần nữa là dừng cứng | không lượt dừng nào được tính là giết; thước T5 là chương trình có phép thử riêng (T5a) thay cho lời mô tả; không ca nào lặng lẽ bỏ qua biến thể; T7 đòi đúng kết cục, không chỉ "còn thư mục" |
| `neo-hop-dong-doi-tuong` | 2 (như trên) | H3 nói về từng đối tượng, tách khỏi tên ref |

## 10. chua_do_duoc

- Windows (T4, T5) và CI. Riêng trên Windows: đường dẫn trong `--git-dir`, `GIT_GRAFT_FILE` trỏ `nul`.
- `dung_guong` chỉ đối chiếu heads với máy chủ; tag dựa vào `fetch --prune --force` ngay trước đó. Như mã nền.
- Gương nông có thể làm giữ thừa. Như mã nền.
- Xác thực thật qua `GIT_CONFIG_*`, `GIT_ASKPASS` khi chạy theo lịch: chỉ đọc mã, chưa chạy.
