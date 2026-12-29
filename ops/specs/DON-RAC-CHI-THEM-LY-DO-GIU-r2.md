tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-CHI-THEM-LY-DO-GIU r2 — công cụ dọn dừng hoặc giữ khi git đọc sai kho hay sai lịch sử

- packet_id: DON-RAC-CHI-THEM-LY-DO-GIU
- revision: 2
- `packet_issue`: 2162
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `dca610b493d14eb56a55e90ce6ac8d00e0b03112`, ngày 29-12-2026 UTC. Nền của packet là commit ghi trong lease.
- Kế nhiệm #2146 (đã dừng, đóng). Hồ sơ: tag `luu-tru/ops/don-rac-chi-tin-may-chu-spec`.

## 1. nguon_cap_viec

#2162, Mission #1506, `ADR-0070` D5, D8. Chủ kho nói trong chat ngày 29-12-2026: "tạo package để sửa các vấn đề nêu trên."

**Lỗi.** Tám ca ở §6 tái hiện trên mã nền: khi git bị dẫn sang kho khác, đọc lịch sử bị thay thế, hay công cụ hỏi nhầm nguồn, `ops/don_rac.py` gỡ thư mục còn thứ riêng, xoá nhánh chưa gộp, hoặc `fetch` ghi đè ref của một kho khác. Mọi ca cần trạng thái hiếm; chưa thấy trên máy thật.

**Khác #2140, #2145, #2146.** Ba packet ấy ĐỔI cách công cụ gọi git hay cách nó kết luận, nên mỗi bản vá sinh thêm một đường gỡ nhầm. Packet này chỉ THÊM phép kiểm; không lời gọi git nào đang có bị sửa hay bỏ.

Bản r1 đặt vài phép kiểm quá sớm: chúng giữ một thư mục rồi cho lượt chạy tiếp, ở đúng chỗ mã nền dừng cả lượt. Bản này hỏi sau cùng, nên mã nền dừng ở đâu thì vẫn dừng ở đó.

## 2. Hợp đồng

**Bất biến P (chỉ thêm).** Trên cùng một trạng thái đầu vào của cả lượt, tập việc bản mới làm (gỡ thư mục, xoá nhánh, đóng PR, xoá sao lưu cũ) là tập con của tập việc mã nền làm. Lượt nào mã nền dừng thì bản mới cũng dừng, ở cùng chỗ hoặc sớm hơn. P đúng nhờ hai luật đặt chỗ:

- K1 tới K5 chỉ có một kết cục là dừng cả lượt. K1 tới K4 đứng trước mọi việc xoá; K5 đứng ngay trước khi gỡ thư mục đang xét.
- K6 tới K8 chỉ hỏi khi MỌI bước cũ của mục ấy đã chạy xong và đã cho làm, ngay trước khi làm. Trả lời "giữ" thì chỉ mục ấy được giữ, rồi lượt đi tiếp y như mã nền đi tiếp sau khi làm xong mục ấy.

Các phép kiểm thêm, là danh sách ĐÓNG:

| Mã | Khi nào kiểm | Điều kiện | Không đạt thì |
|---|---|---|---|
| K1 | đầu mọi lệnh | môi trường không có biến nào trong danh sách `git rev-parse --local-env-vars` của chính git, thêm `GIT_NAMESPACE`, trừ `GIT_CONFIG_PARAMETERS` và `GIT_CONFIG_COUNT` | dừng, rc 2, nêu tên biến |
| K2 | trước khi `fetch` vào gương | thư mục git mà git đọc khi chạy ở gương chính là thư mục gương | dừng, rc 3 |
| K3 | ngay sau K2 | gương chỉ có ref dưới `refs/heads/` và `refs/tags/`; HEAD trỏ một nhánh; không có `info/grafts` | dừng, rc 3, nêu thứ lạ |
| K4 | đầu lệnh `may` | thư mục git mà git đọc khi chạy ở `--kho` chính là thứ `.git` của `--kho` trỏ tới | dừng, rc 3 |
| K5 | sau chốt cuối cùng của từng clone, worktree, trước khi sao lưu và gỡ | như K4 cho thư mục ấy, và gốc cây làm việc git báo chính là thư mục ấy | dừng, rc 3, nêu tên thư mục và cách chữa |
| K6 | ngay sau K5 | mọi đối tượng KHÔNG phải commit mà ref của clone trỏ tới (tag có chú thích, cây, tệp) phải được một ref dưới `refs/heads/` hay `refs/tags/` của gương trỏ thẳng; không bóc tag về commit. Commit thì chốt cũ đã xét | giữ: `D8.neo` |
| K7 | ngay sau K5, với worktree liên kết | ref riêng của nó (`refs/worktree/`, `refs/bisect/`, `refs/rewritten/`): như K6; riêng commit thì phải nằm trong lịch sử của một ref như thế | giữ: `D8.neo` |
| K8 | sau điều kiện cũ (`origin/*` cục bộ) của từng nhánh cục bộ | gương cũng nói nhánh nằm trọn trong nhánh mặc định | giữ nhánh, không ghi mục, như điều kiện cũ |

**Không đổi:** mọi lời gọi git, chốt, ngưỡng, thứ tự, sao lưu, định dạng biên nhận và tham số đang có.

**Hệ quả chủ ý.**

- Lượt chạy có thể dừng ở nơi trước đây chạy được: chạy từ hook git hay alias (git đặt `GIT_DIR`, `GIT_PREFIX`), `--kho` trỏ vào thư mục con, gương có thứ lạ. Lời dừng nêu cách chữa. Lịch trên máy Windows và workflow lịch không đặt các biến ấy và truyền gốc kho.
- Một thư mục có `.git` hỏng hay `core.worktree` trỏ chỗ khác làm dừng lượt cho tới khi người vận hành sửa hay chuyển nó đi. Chọn dừng thay vì giữ rồi chạy tiếp, vì ở chính các trạng thái ấy mã nền có thể sập lúc sao lưu, tức cũng không chạy tiếp.
- Clone có tag có chú thích mà máy chủ không còn trỏ tới thì được giữ.
- Thứ đang làm mã nền dừng cả lượt (tag có chú thích trỏ cây chỉ có ở máy, `.git` hỏng nằm ngoài mọi kho, `core.bare`) vẫn làm dừng. Packet không chữa việc ấy.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/ban-thu-r2.patch` của nhánh đặc tả, 269 dòng thêm (64 mã, 205 test); phần mã không xoá và không sửa dòng nào có sẵn. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

Packet **không khai là đã đóng mọi đường gỡ nhầm**. Nó đóng tám phép kiểm ở §2. Những thứ dưới đây mã nền đã tin và packet không kiểm. Bất biến P bảo đảm chúng không gây thêm việc xoá nào so với mã nền, không hơn thế:

- Cấu hình git của người vận hành, gồm `insteadOf`, `pushInsteadOf`, `includeIf`: có thể đổi máy chủ mà lệnh đọc hay ghi tới (#2146, C04).
- Kho đối tượng, `commit-graph`, tệp `shallow` của gương; `git`, `gh` trong `PATH`; trả lời của GitHub API; trạng thái đổi giữa lúc kiểm và lúc làm.
- Lịch sử bị thay thế trong kho cục bộ: riêng nó không đủ để xoá nhánh, vì K8 hỏi thêm gương đã qua K3.
- Nội dung chỉ có trong index mà sao lưu không gói; submodule; HEAD giả; reflog.
- Tốc độ của chốt neo. Lỗi Windows và lịch dọn máy (#1901). Sửa `ADR-0070`.

## 5. muc_tieu

1. (`ops/don_rac.py`) K1 trong `main`; K2, K3 trong `dung_guong`; K4 trong `lenh_may`; K5, K6, K7 trong một hàm mới, gọi ở một chỗ trong `xu_ly_git`; K8 trong `xu_ly_nhanh_cuc_bo`.
2. (`ops/don_rac_test.py`) chín ca, mười chín đột biến, tám đối chứng lỗi vô can ở §6. Ca `y04` có sẵn thêm một bước dọn ref thay thế do chính nó để lại từ lượt trước, vì nay gương như thế làm dừng; điều nó đo không đổi.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test và chạy đúng dòng lệnh của công cụ.

| Kiểm | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` (tiền tố `r2162_`) |
|---|---|---|
| P | `r2162i`: thư mục làm mã nền dừng (tag có chú thích trỏ cây, gitfile hỏng, `core.bare`) ⇒ vẫn dừng rc 3; clone khác, nhánh cục bộ đã gộp và sao lưu quá hạn đều còn. Đối chứng không có lỗi thì dọn hết | `hoi_som` |
| K1 | `r2162a`: bốn cách đặt biến ⇒ dừng và nêu tên biến; biến cấu hình và `GIT_EDITOR` ⇒ chạy bình thường | `bo_kiem_moi_truong` `bo_namespace` `cam_ca_cau_hinh` |
| K2 | `r2162b`: gương hỏng nằm trong kho khác; gương chứa `.git` là thư mục hay tệp ⇒ dừng, ref của kho kia nguyên vẹn | `bo_kiem_guong_dung_kho` |
| K3 | `r2162c`: ref dư, ref tên đúng `refs/tags`, HEAD rời, `refs/replace`, `info/grafts` ⇒ dừng | `bo_kiem_guong` `bo_ref_la` `ref_la_thieu_gach` `bo_head_roi` `bo_grafts` |
| K4 | `r2162h`: `--kho` hỏng nằm trong kho khác ⇒ dừng, nhánh của kho kia còn | `bo_kiem_kho_chinh` |
| K5 | `r2162d`: `.git` hỏng; `.git` hỏng mà `core.worktree` của kho chứa trỏ đúng clone; worktree mất `.git`; clone có `core.worktree` trỏ chỗ khác ⇒ dừng, cả chạy khô lẫn áp dụng; thư mục xét sau còn nguyên | `bo_kiem_thu_muc` `chi_kiem_goc_cay` `chi_kiem_gitdir` `tin_gitdir_git_bao` |
| K6 | `r2162e`: tag có chú thích, tag lồng, tag nhẹ trỏ cây hay tệp, chỉ có ở máy ⇒ giữ; tag có chú thích của máy chủ không làm giữ | `khong_xet_kieu` |
| K7 | `r2162f`: ba kiểu ref riêng ⇒ giữ | `bo_ref_rieng` `bo_hoi_lich_su` |
| K8 | `r2162g`: `origin/master` cục bộ sai ⇒ giữ nhánh; nhánh đã gộp thật vẫn được xoá | `nhanh_cb_bo_hoi_guong` |

**Khi nào được tính là giết.** Ở `r2162c` tới `r2162f`, chỉ một kết cục là chốt hỏng: lượt phải dừng mà chạy hết với rc 0 (`c`, `d`), hay thư mục có thứ riêng qua mọi chốt trong một lượt rc 0 (`e`, `f`). Kết cục đúng được nêu đích danh cho từng ca (mã thoát kèm lời dừng, hay trạng thái kèm mã). Mọi kết cục còn lại là lỗi vô can, ném `RuntimeError`: ca vẫn đỏ nhưng không đột biến nào được tính là giết. Mã thoát được kiểm trước biên nhận. `r2162a`, `b`, `h` đo thẳng việc dừng hay ref của kho kia; `r2162g`, `i` coi đối chứng hỏng là lỗi vô can. `TU_KIEM` thêm tám đối chứng phải ra `TIN_DUNG_GIA`: chốt 24 giờ luôn chặn, và mã thoát sai sau khi đã ghi biên nhận, cho mỗi ca `r2162c` tới `r2162f`.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | chín ca `r2162*` | tám ca đỏ bằng tín hiệu chốt; `r2162i` xanh, khoá hành vi sẵn có | 9/9 xanh | một phép kiểm của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py` | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền) | 104/104 ca, 265/265 đột biến, tự kiểm 15/15; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | bất biến P, tĩnh: `git diff` của `ops/don_rac.py` | không áp dụng | 64 dòng thêm, 0 dòng xoá hay sửa | một dòng có sẵn bị xoá hay sửa |
| T4 | bất biến P, động: `do_don_dieu.py`. Mỗi lần một ca của bộ test gọi công cụ, chạy khô cả hai bản trên cùng trạng thái (chụp rồi trả lại nguyên thư mục). Mỗi cặp vào đúng một ô: cả hai chạy hết; cả hai dừng; chỉ nền dừng; chỉ bản thử dừng | không áp dụng | rc 0: 104 ca, 81 ca có gọi công cụ; 146 cặp cả hai chạy hết với 200 mục, 42 cặp cùng dừng, 0 cặp chỉ nền dừng, 19 cặp chỉ bản thử dừng; 0 vi phạm, 0 ca không đo được | rc 3: bản thử định làm thứ nền không làm, chạy tiếp khi nền dừng, hay dừng ngoài các ca `r2162a`, `b`, `c`, `d`, `h`. rc 4: một ca hỏng giữa chừng, hay chưa so được mục nào |
| T4a | `do_don_dieu_thu.py`, thử chính thước T4 | không áp dụng | 6/6: không hỏng gì ⇒ 0; đặt phép kiểm quá sớm, bỏ một chốt cũ, dừng ngoài danh sách ⇒ 3; ca hỏng trước lời gọi (kèm một ca lành), không gọi lần nào ⇒ 4 | một dòng `SAI` |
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
| `oracle-dot-bien-dung-nguyen-nhan` | 3 (hai mang sang, một ở r1) | kết cục đúng nêu đích danh từng ca; thước T4 xếp mọi cặp vào một ô, chỗ không đo được làm nó đỏ, và có phép thử riêng (T4a) |
| `don-dieu-quyen-don-toan-luot` | 1 (ở r1) | P phát biểu cho cả lượt; phép kiểm hỏi sau cùng; ca `r2162i` khoá |
| `neo-hop-dong-doi-tuong` | 2 (mang từ #2140; không xuất hiện ở #2145, #2146) | K6 nói về đối tượng, không nói về tên ref |

## 10. chua_do_duoc

- Windows (T5, T6) và CI.
- `samefile` trên đường dẫn mạng hay ổ `subst`: chưa thử; không so được thì dừng hoặc giữ.
- Bất biến P giữa hai thời điểm khác nhau: T4 so trên cùng trạng thái, không so khi trạng thái đổi giữa hai lần chạy. T4 chạy khô, nên không đo lượt áp dụng thật bị lỗi giữa chừng (vd không xoá được một thư mục); chỗ ấy packet không sửa dòng nào. Nếu mã nền sập vì một ngoại lệ không lường khi sao lưu một thư mục mà K6 hay K7 giữ lại, thì bản mới không gặp ngoại lệ ấy và chạy tiếp: P không nói tới trường hợp này.
