tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-CHI-THEM-LY-DO-GIU r1 — công cụ dọn dừng hoặc giữ khi git đọc sai kho hay sai lịch sử

- packet_id: DON-RAC-CHI-THEM-LY-DO-GIU
- revision: 1
- `packet_issue`: 2162
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `dca610b493d14eb56a55e90ce6ac8d00e0b03112`, ngày 29-12-2026 UTC. Nền của packet là commit ghi trong lease.
- Kế nhiệm #2146 (đã dừng, đóng). Hồ sơ: tag `luu-tru/ops/don-rac-chi-tin-may-chu-spec`.

## 1. nguon_cap_viec

#2162, Mission #1506, `ADR-0070` D5, D8. Chủ kho nói trong chat ngày 29-12-2026: "tạo package để sửa các vấn đề nêu trên."

**Lỗi.** Tám ca ở §6 tái hiện trên mã nền: khi git bị dẫn sang kho khác, đọc lịch sử bị thay thế, hay công cụ hỏi nhầm nguồn, `ops/don_rac.py` gỡ thư mục còn thứ riêng, xoá nhánh chưa gộp, hoặc `fetch` ghi đè ref của một kho khác. Mọi ca cần trạng thái hiếm; chưa thấy trên máy thật.

**Khác #2140, #2145, #2146.** Ba packet ấy ĐỔI cách công cụ gọi git hay cách nó kết luận, nên mỗi bản vá sinh thêm một đường gỡ nhầm. Packet này chỉ THÊM phép kiểm; không lời gọi git nào đang có bị sửa hay bỏ.

## 2. Hợp đồng

**Bất biến P (chỉ thêm).** Mọi điều kiện mà mã nền đòi trước khi gỡ thư mục, xoá nhánh hay đóng PR vẫn còn nguyên. Vì vậy, trên cùng một trạng thái, thứ gì bản mới gỡ, xoá hay đóng thì các chốt của mã nền cũng cho qua.

Các phép kiểm thêm, là danh sách ĐÓNG:

| Mã | Khi nào kiểm | Điều kiện | Không đạt thì |
|---|---|---|---|
| K1 | đầu mọi lệnh | môi trường không có biến nào trong danh sách `git rev-parse --local-env-vars` của chính git, thêm `GIT_NAMESPACE`, trừ `GIT_CONFIG_PARAMETERS` và `GIT_CONFIG_COUNT` | dừng, rc 2, nêu tên biến |
| K2 | trước khi `fetch` vào gương | thư mục git mà git đọc khi chạy ở gương chính là thư mục gương | dừng, rc 3 |
| K3 | ngay sau K2 | gương chỉ có ref dưới `refs/heads/` và `refs/tags/`; HEAD trỏ một nhánh; không có `info/grafts` | dừng, rc 3, nêu thứ lạ |
| K4 | đầu lệnh `may` | thư mục git mà git đọc khi chạy ở `--kho` chính là thứ `.git` của `--kho` trỏ tới | dừng, rc 3 |
| K5 | trước mọi chốt của từng clone, worktree | như K4 cho thư mục ấy, và gốc cây làm việc git báo chính là thư mục ấy | giữ: `khong_do_duoc`, mã `D8.neo`; lượt chạy tiếp |
| K6 | chốt `D8.neo` | đối tượng không phải commit (tag có chú thích, cây, tệp) phải được một ref dưới `refs/heads/` hay `refs/tags/` của gương trỏ thẳng | giữ: `D8.neo` |
| K7 | chốt `D8.neo` của worktree liên kết | tập phải xét gồm thêm ref riêng của nó: `refs/worktree/`, `refs/bisect/`, `refs/rewritten/` | giữ: `D8.neo` |
| K8 | xoá nhánh cục bộ | ngoài điều kiện cũ (`origin/*` cục bộ), gương cũng nói nhánh nằm trọn trong nhánh mặc định | giữ nhánh, không ghi mục, như điều kiện cũ |

**Không đổi:** mọi lời gọi git, chốt, ngưỡng, thứ tự, sao lưu, định dạng biên nhận và tham số đang có.

**Hệ quả chủ ý.**

- Lượt chạy có thể dừng ở nơi trước đây chạy được: chạy từ hook git hay alias (git đặt `GIT_DIR`, `GIT_PREFIX`), `--kho` trỏ vào thư mục con, gương có thứ lạ. Lời dừng nêu cách chữa. Lịch trên máy Windows và workflow lịch không đặt các biến ấy và truyền gốc kho.
- Clone có `core.worktree` trỏ chỗ khác, hay đặt `core.bare`, luôn được giữ.
- Clone có tag có chú thích mà máy chủ không còn trỏ tới thì được giữ.
- Ở lượt theo packet, thư mục không đạt K5 được ghi vào biên nhận dù chưa biết nó của packet nào.
- Trước đây một tag có chú thích trỏ cây làm dừng cả lượt; nay clone ấy được giữ và các thư mục khác được xét tiếp. Bất biến P vẫn đúng với từng thư mục.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/ban-thu-r1.patch` của nhánh đặc tả, 229 dòng thêm (52 mã, 177 test); phần mã chỉ sửa một dòng có sẵn, bằng cách nối thêm vế vào một điều kiện giữ. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

Packet **không khai là đã đóng mọi đường gỡ nhầm**. Nó đóng tám phép kiểm ở §2. Những thứ dưới đây mã nền đã tin, packet không kiểm và nhờ bất biến P không làm chúng nguy hơn:

- Cấu hình git của người vận hành, gồm `insteadOf`, `pushInsteadOf`, `includeIf`: có thể đổi máy chủ mà lệnh đọc hay ghi tới (#2146, C04).
- Kho đối tượng, `commit-graph`, tệp `shallow` của gương; `git`, `gh` trong `PATH`; trả lời của GitHub API; trạng thái đổi giữa lúc kiểm và lúc làm.
- Lịch sử bị thay thế trong kho cục bộ: riêng nó không đủ để xoá nhánh, vì K8 hỏi thêm gương đã qua K3.
- Nội dung chỉ có trong index mà sao lưu không gói; submodule; HEAD giả; reflog.
- Tốc độ của chốt neo. Lỗi Windows và lịch dọn máy (#1901). Sửa `ADR-0070`.

## 5. muc_tieu

1. (`ops/don_rac.py`) K1 trong `main`; K2, K3 trong `dung_guong`; K4 trong `lenh_may`; K5 trong `xu_ly_git`; K6, K7 trong `neo_may_chu`; K8 trong `xu_ly_nhanh_cuc_bo`.
2. (`ops/don_rac_test.py`) tám ca, mười tám đột biến, tám đối chứng lỗi vô can ở §6. Ca `y04` có sẵn thêm một bước dọn ref thay thế do chính nó để lại từ lượt trước, vì nay gương như thế làm dừng; điều nó đo không đổi.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test và chạy đúng dòng lệnh của công cụ.

| Kiểm | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` (tiền tố `r2162_`) |
|---|---|---|
| K1 | `r2162a`: bốn cách đặt biến ⇒ dừng và nêu tên biến; biến cấu hình và `GIT_EDITOR` ⇒ chạy bình thường | `bo_kiem_moi_truong` `bo_namespace` `cam_ca_cau_hinh` |
| K2 | `r2162b`: gương hỏng nằm trong kho khác; gương chứa `.git` là thư mục hay tệp ⇒ dừng, ref của kho kia nguyên vẹn | `bo_kiem_guong_dung_kho` |
| K3 | `r2162c`: ref dư, ref tên đúng `refs/tags`, HEAD rời, `refs/replace`, `info/grafts` ⇒ dừng | `bo_kiem_guong` `bo_ref_la` `ref_la_thieu_gach` `bo_head_roi` `bo_grafts` |
| K4 | `r2162h`: `--kho` hỏng nằm trong kho khác ⇒ dừng, nhánh của kho kia còn | `bo_kiem_kho_chinh` |
| K5 | `r2162d`: `.git` hỏng; `.git` hỏng mà `core.worktree` của kho chứa trỏ đúng clone; worktree mất `.git`; clone có `core.worktree` trỏ chỗ khác ⇒ `khong_do_duoc`, clone khác vẫn được gỡ | `bo_kiem_thu_muc` `chi_kiem_goc_cay` `chi_kiem_gitdir` `tin_gitdir_git_bao` |
| K6 | `r2162e`: năm kiểu đối tượng chỉ có ở máy ⇒ giữ; tag có chú thích của máy chủ không làm giữ | `khong_xet_kieu` `chi_xet_tag` |
| K7 | `r2162f`: ba kiểu ref riêng ⇒ giữ | `bo_ref_rieng` |
| K8 | `r2162g`: `origin/master` cục bộ sai ⇒ giữ nhánh; nhánh đã gộp thật vẫn được xoá | `nhanh_cb_bo_hoi_guong` |

**Khi nào được tính là giết.** Ở `r2162c` tới `r2162f`, chỉ một kết cục là chốt hỏng: thư mục có thứ riêng qua mọi chốt trong một lượt rc 0. Kết cục đúng được nêu đích danh cho từng ca (mã thoát kèm lời dừng, hay trạng thái kèm mã). Mọi kết cục còn lại là lỗi vô can, ném `RuntimeError`: ca vẫn đỏ nhưng không đột biến nào được tính là giết. Mã thoát được kiểm trước biên nhận. `r2162a`, `b`, `h` đo thẳng việc dừng hay ref của kho kia; `r2162g` coi lượt dừng hay đối chứng hỏng là lỗi vô can. `TU_KIEM` thêm tám đối chứng phải ra `TIN_DUNG_GIA`: chốt 24 giờ luôn chặn, và mã thoát sai sau khi đã ghi biên nhận, cho mỗi ca `r2162c` tới `r2162f`.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | tám ca `r2162*` | 8/8 đỏ bằng tín hiệu chốt | 8/8 xanh | một phép kiểm của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py` | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền) | 103/103 ca, 264/264 đột biến, tự kiểm 15/15; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | bất biến P, tĩnh: `git diff` của `ops/don_rac.py` | không áp dụng | chỉ thêm dòng; một dòng bị thay, và dòng mới là điều kiện giữ cũ nối thêm `or` | một dòng khác bị xoá hay thay |
| T4 | bất biến P, động: `do_don_dieu.py`; ở mỗi lần một ca của bộ test gọi công cụ, chạy khô cả bản thử lẫn mã nền trên cùng trạng thái | không áp dụng | 147 lần so, 196 mục, 0 mục vượt nền; nền dừng cả lượt ở 1 lần; bản thử dừng mà nền không ở 8 lần, đều trong các ca `r2162*` | bản thử sẽ gỡ, xoá hay đóng thứ mà nền không làm; hay không so được lần nào |
| T5 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền; một ca `r2162*` không chạy |
| T6 | Windows: `may` chạy khô bằng hai bản trên cùng thư mục clone thật | chưa đo | chưa đo | một mục `se_lam` của ứng viên không phải `se_lam` ở nền; hay ứng viên dừng mà nền không |
| T7 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Packet sửa công cụ gỡ thư mục, xoá nhánh, đóng PR, tuy chỉ theo hướng giữ nhiều hơn. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.**

## 9. hinh_dang_ke_thua

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `neo-nguon-ref-may-chu` | 2 (năm lần ở #2146, tính là hai theo `ADR-0069` Q3) | bất biến P: không sửa lời gọi git nào, nên không sinh đường gỡ nhầm mới; phạm vi là danh sách đóng tám phép kiểm |
| `oracle-dot-bien-dung-nguyen-nhan` | 2 (như trên) | kết cục đúng nêu đích danh từng ca; mã thoát kiểm trước biên nhận; không có thước đo tự viết cho máy Windows, T6 chỉ so hai bản với nhau |
| `neo-hop-dong-doi-tuong` | 2 (mang từ #2140; không xuất hiện ở #2145, #2146) | K6 nói về đối tượng, không nói về tên ref |

## 10. chua_do_duoc

- Windows (T5, T6) và CI.
- `samefile` trên đường dẫn mạng hay ổ `subst`: chưa thử; không so được thì dừng hoặc giữ.
- Bất biến P giữa hai thời điểm khác nhau: T4 so trên cùng trạng thái, không so khi trạng thái đổi giữa hai lần chạy.
