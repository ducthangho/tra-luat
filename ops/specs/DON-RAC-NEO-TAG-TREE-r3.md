tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-NEO-TAG-TREE r3 — don_rac.py may thôi giữ nhầm clone vì tag trỏ vào cây thư mục

- packet_id: DON-RAC-NEO-TAG-TREE
- revision: 3
- `packet_issue`: 2140
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 04:58Z)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `82cec991191d436ff5d2133abd31df8851af2cf5` (merge #2137). Mọi giờ là UTC ngày 29-12-2026. Nền của packet là commit ghi trong lease.
- r1 bị trả ở review đặc tả lượt 1 (C01 P2, C02 và C03 P3); r2 bị trả ở lượt 2 (C03 P2 vá hờ, C01 và C04 P3; C02 đã đóng). Hồ sơ: `review/dt-l1/`, `review/dt-l2/` trong `ops/specs/DON-RAC-NEO-TAG-TREE/` của nhánh đặc tả.

## 1. nguon_cap_viec

Mission #1506, `ADR-0070` D8. Phần còn sót của #1790. Chủ kho nói trong chat ngày 29-12-2026: "Mở Issue đề xuất packet: don_rac.py giữ nhầm mọi bản sao vì tag rescue/d0-2026-08-04 trỏ vào cây thư mục", rồi "Soạn đặc tả #2140, cho agy review, đạt thì trình tôi mã băm. Chưa thi công." Sau đó chủ kho đổi reviewer: "Đổi reviewer đặc tả #2140 sang Codex, huỷ lượt Agy đang chờ."

**Lỗi.** Trước khi gỡ một clone, `neo_may_chu` của `ops/don_rac.py` đòi mọi ref của clone đã có trên máy chủ. Hàm bóc từng đối tượng về commit rồi mới hỏi kho gương. Tag `rescue/d0-2026-08-04` của kho trỏ thẳng vào một cây thư mục (`dacc4e76`), không bóc được về commit, nên hàm trả "chưa neo" dù máy chủ có đúng tag ấy. Mọi clone lấy tag này đều bị giữ với mã `D8.neo`. #1790 đã sửa đúng loại tag này ở chỗ đọc tag của gương (`_tag_commit`), không sửa ở `neo_may_chu`.

### Phép đo nền

| Điều đo | Mã nền | Bản thử |
|---|---|---|
| `neo_may_chu` trên một clone đầy đủ mới lấy từ kho thật (1800 ref commit, 35 tag có chú thích, 1 tag trỏ cây), không có gì riêng | `False`; 5256 lời gọi `git`, 42,8 giây (Linux) | `True`; 3 lời gọi `git`, dưới 0,1 giây |
| Tag có chú thích trỏ cây hay tệp | dừng cả lượt, `Dung(3)` | xét theo §2, các clone khác vẫn được xét |
| Tag có chú thích chỉ có ở clone, trỏ commit đã lên máy chủ | clone bị gỡ, mất đối tượng tag, không sao lưu (Codex đo, lượt 1) | clone được giữ |
| Gương còn ref dư ngoài heads, tags, giữ một commit mà máy chủ đã bỏ | clone chứa commit ấy bị gỡ (Codex đo) | clone được giữ |
| Kho chính có `origin/master` cục bộ trỏ commit máy chủ chưa có | nhánh cục bộ chứa commit ấy bị xoá (Codex đo) | nhánh được giữ |
| Worktree liên kết có ref riêng (`refs/worktree/*`, `refs/bisect/*`, `refs/rewritten/*`) trỏ commit chưa lên máy chủ | worktree bị gỡ, mất ref (Codex đo, lượt 2) | worktree được giữ |
| `don_rac.py may` chạy khô trên máy Windows, 16 clone của một phiên | 15 clone được xét, cả 15 bị giữ vì `D8.neo`; đối chiếu ref riêng thì chỉ ba clone có commit chưa lên máy chủ; lượt mất khoảng 24 phút | đúng ba clone ấy còn mang `D8.neo`; bốn clone giữ vì `D8.tuoi`; tám clone đủ điều kiện gỡ; lượt mất 66 giây (đo với bản thử r1) |

## 2. Hợp đồng

**Bất biến.** Công cụ chỉ gỡ một clone hay worktree, hoặc xoá một nhánh cục bộ, khi mọi đối tượng mà HEAD và các ref bị mất theo đang trỏ tới đều được `refs/heads/*` hay `refs/tags/*` của máy chủ giữ. Thứ được bảo toàn là ĐỐI TƯỢNG (commit, cây, tệp, đối tượng tag có chú thích cùng lời nhắn, người tạo, chữ ký), không phải TÊN ref: tên một nhánh hay tag nhẹ mất theo clone khi đối tượng nó trỏ tới đã được máy chủ giữ. Khi phân vân thì giữ.

**B1. Máy chủ có ref trỏ thẳng.** Đối tượng trùng SHA với đích của một ref `refs/heads/*` hay `refs/tags/*` trong gương là đã neo, bất kể kiểu: commit, tag có chú thích, cây hay tệp. Gương vừa được đồng bộ và so với máy chủ ở `dung_guong`.

**B2. Đối tượng còn lại.** Chỉ commit có thể neo: nó phải có trong gương và nằm trong lịch sử của một ref `refs/heads/*` hay `refs/tags/*`. Tag có chú thích, cây hay tệp không trùng B1 là CHƯA neo, kể cả khi commit hay cây nó trỏ tới đã ở máy chủ. Đây là chỗ chặt hơn mã nền: mã nền bóc tag về commit rồi bỏ qua chính đối tượng tag.

**B3. Không dừng cả lượt.** Đối tượng không phải commit chỉ làm clone ấy bị giữ, không ném `Dung`.

**B4. Chỉ tin máy chủ.** Phép hỏi "nằm trong lịch sử" đọc ở gương và chỉ tính heads, tags; ref dư khác trong gương không được tính. Chốt xoá nhánh cục bộ (`xu_ly_nhanh_cuc_bo`) hỏi nhánh mặc định trong gương, không hỏi `origin/<mặc định>` của kho cục bộ.

**B5. Ref riêng của worktree liên kết.** Với worktree, ngoài HEAD và nhánh đang checkout, xét thêm `refs/worktree/*`, `refs/bisect/*`, `refs/rewritten/*` của chính nó, vì gỡ worktree là mất. Ref thuộc kho chính (nhánh khác, tag, stash, ref theo dõi) không mất theo worktree nên không xét.

**Không đổi:** mọi chốt khác của D8 (24 giờ, danh sách giữ, tệp chưa theo dõi, sao lưu rồi mới gỡ); với clone vẫn gom HEAD và mọi ref cục bộ (stash, tag, ref theo dõi); lệnh `nhanh` và `pr`; định dạng biên nhận.

**Hệ quả chủ ý.** Nhiều clone trước đây bị giữ nhầm nay sẽ được gỡ khi đủ các chốt còn lại, kể cả bởi lịch dọn. Đó là điều D8 đã quy định. Ngược lại, clone hay worktree mà mã nền gỡ nhầm nay được giữ: có đối tượng tag chú thích riêng (kể cả tag chú thích mà máy chủ đã xoá hay dời, không còn ref nào trỏ thẳng), hay có ref riêng ở B5. Tag nhẹ mà máy chủ đã xoá không làm giữ clone nếu commit của nó vẫn còn trong lịch sử của một ref máy chủ.

**Khác biệt nhỏ ở B1.** Mã nền đọc kiểu của từng đối tượng trong clone trước. Bản mới không đọc khi máy chủ đã trỏ thẳng vào đối tượng ấy, nên một clone hỏng kho đối tượng cục bộ không còn bị giữ bởi chốt này; không có dữ liệu riêng nào mất, và lỗi đọc ở các chốt sau vẫn làm lượt dừng như trước.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r3.patch` của nhánh đặc tả, 132 dòng thêm trên hai tệp. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

- Lỗi Windows và lịch dọn máy của #1901.
- Xoá hay dời tag `rescue/d0-2026-08-04`: tag ấy là bản cứu hộ, và xoá tag là E4.
- HEAD giả (`ORIG_HEAD`, `FETCH_HEAD`, `MERGE_HEAD`…) và reflog: D8 xét HEAD và ref, không xét hai thứ này. Mã nền cũng không xét; không đổi.
- Clone thật sự có commit chưa lên máy chủ: vẫn giữ, đúng luật.
- Sửa `ADR-0070`: luật D8 không đổi.

## 5. muc_tieu

1. (`ops/don_rac.py`) B1 tới B5 trong `neo_may_chu` và `xu_ly_nhanh_cuc_bo`.
2. (`ops/don_rac_test.py`) sáu ca, mười một đột biến và mười đối chứng lỗi vô can ở §6.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test (máy chủ bare, clone, `gh` giả), chạy đúng lệnh `may --ap-dung`. Ca `m13n1`, `m13n2` có thêm clone thứ hai không có gì riêng và đòi nó được gỡ, để thấy lượt vẫn chạy tiếp.

| Vế | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` |
|---|---|---|
| B1 | `m13n1_tag_tren_may_chu_kieu_nao_cung_neo`: tag trỏ cây, trỏ tệp, tag có chú thích trỏ cây, tệp, commit, đều có trên máy chủ ⇒ clone được gỡ | `neo_bo_doi_tuong_may_chu` `neo_bo_tag_may_chu` |
| B2, B3 | `m13n2_doi_tuong_chi_o_clone_thi_giu`, bảy cấu hình chỉ có ở clone: tag trỏ cây, tệp, cây của commit đã lên máy chủ; tag có chú thích trỏ cây, tệp, commit đã lên máy chủ; tag lồng hai lớp ⇒ giữ `D8.neo` | `neo_lay_ref_cua_clone` `neo_khong_commit_thi_qua` `neo_khong_commit_thi_dung` `neo_boc_tag_ve_commit` |
| B4, clone | `m13n3_ref_du_trong_guong_khong_phai_may_chu`: gương còn ref dư giữ commit của nhánh máy chủ vừa xoá ⇒ giữ | `neo_tin_ref_du_cua_guong` |
| B4, nhánh cục bộ | `m13n4_nhanh_cuc_bo_so_voi_may_chu`: `origin/master` cục bộ trỏ commit riêng ⇒ nhánh riêng còn, nhánh đã gộp vẫn được xoá | `nhanh_cb_tin_origin_cuc_bo` |
| Tên ref khác đối tượng | `m13n5_tag_nhe_tro_commit_da_neo_thi_go`: tag nhẹ máy chủ đã xoá, commit của nó là tổ tiên của `master` mà không ref nào trỏ thẳng ⇒ gỡ | `neo_chi_tin_ref_tro_thang` |
| B5 | `m13n6_ref_rieng_cua_worktree`: ba loại ref riêng trỏ commit chưa lên máy chủ ⇒ giữ `D8.neo`; đối chứng stash của kho chính ⇒ vẫn gỡ | `neo_bo_ref_rieng_worktree` `neo_worktree_gom_ca_ref_chung` |
| Giữ nguyên | ca sẵn có `m13c_neo_chi_cuc_bo`, `m13d_neo_stash`, `m15_nhanh_cuc_bo` | đột biến sẵn có `neo_chi_nhanh` `neo_bo_stash` `xoa_nhanh_gan_wt` |

**Giết đúng lý do.** Không nhận diện lỗi qua lời văn của thông báo. Hai cơ chế cùng áp:

1. **Vị trí.** Riêng `m13n1`, `m13n2` (đo B3), bộ test bọc `neo_may_chu` khi nạp công cụ: `Dung` thoát ra từ chính hàm ấy thì in một chuỗi ngẫu nhiên của lượt chạy. Lượt dừng mà không có chuỗi ấy là lỗi vô can, ném `RuntimeError`, không phải tín hiệu chốt. Bốn ca còn lại không đo việc dừng, nên mọi lượt dừng đều là lỗi vô can.
2. **Đối chứng trong ca.** `m13n1`, `m13n2`, `m13n6` chạy khô cùng clone hay worktree TRƯỚC khi đặt tag hay ref đang đo và đòi nó gỡ được; `m13n3` làm vậy trước khi máy chủ xoá nhánh. Không gỡ được là lỗi vô can.

Bảng `TU_KIEM` có mười đối chứng phải ra hạng `TIN_DUNG_GIA`: `neo_loi_vo_can_1` tới `_6` (hỏng lúc dựng gương, cả sáu ca), `neo_vo_can_truoc_chot_1`, `_2` (hỏng ngay trước chốt, chỉ khi có tag, thông báo chứa SHA của tag), `neo_vo_can_trong_chot_1`, `_2` (hỏng ngay đầu `neo_may_chu`, thông báo chứa mọi SHA).

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | sáu ca `m13n*` | năm ca đỏ; `m13n5` xanh (khoá hành vi sẵn có) | 6/6 | một vế của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py`: ca, đột biến, tự kiểm phân hạng | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền; CI master xanh) | 101/101 ca, 257/257 đột biến, tự kiểm 17/17; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không bị giết đúng lý do |
| T3 | `do_neo.py`: gọi `neo_may_chu` trên clone đầy đủ của kho thật | `False` | `True` | tag trỏ cây lại làm giữ nhầm |
| T4 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |
| T5 | Windows: `don_rac.py may` CHẠY KHÔ trên thư mục clone thật của một phiên | 15/15 bị giữ vì `D8.neo` | 3/15, đúng ba clone có commit riêng (bản thử r1); đo lại khi thi công | clone không có gì riêng vẫn mang mã `D8.neo`, hay clone có commit riêng không mang mã ấy |
| T6 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Sau packet này công cụ gỡ được nhiều thư mục hơn trên máy, kể cả theo lịch. D8 đòi sao lưu trước, nhưng gỡ thư mục vẫn là việc không hoàn tác trọn vẹn được. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.** Không đụng cổng cấp lease, cổng merge hay danh sách thẩm quyền.

## 9. hinh_dang_ke_thua

`khong_ap_dung`: không phải packet kế nhiệm sau dừng cứng. #1790 là quickfix đã land cùng gốc (tag không trỏ commit).

Lớp đã mở ở hai lượt review:

| Lớp | Số lần | Chỗ r3 xử lý |
|---|---:|---|
| `neo-hop-dong-doi-tuong` | 2 | bất biến nói rõ bảo toàn đối tượng, không bảo toàn tên ref; `m13n2` và `m13n5` khoá hai phía |
| `oracle-dot-bien-dung-nguyen-nhan` | 2 | bỏ hẳn cách đọc lời văn; đo vị trí và đối chứng trong ca |
| `neo-nguon-ref-may-chu` | 1 | đã đóng ở lượt 2 |
| `neo-thu-thap-head-ref` | 1 | B5 |

Đã quét lại cả lớp trong `ops/don_rac.py`: `rg -n 'commit\}'` còn `_tag_commit` (#1790, dùng để biết nhánh được tag giữ, không quyết định gỡ clone) và `neo_may_chu`; `rg -n '"--all"|origin/'` không còn chỗ nào quyết định gỡ hay xoá.

## 10. chua_do_duoc

- Windows T4 và CI: chưa đo cho bản thử. T5 mới đo với bản thử r1, sẽ đo lại trên mã thi công.
- Một ref của máy chủ bị xoá trong khoảng giữa lúc đồng bộ gương và lúc gỡ thư mục: mã nền cũng không đo khoảng ấy, packet này không đổi.
- Tag nằm bên trong một tag lồng khác của máy chủ mà clone lại trỏ thẳng vào lớp trong: bị giữ thừa, đúng chủ ý "phân vân thì giữ"; chưa có ca.
- Clone hỏng kho đối tượng cục bộ (§2, "Khác biệt nhỏ"): chưa có ca.
