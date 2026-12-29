tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-NEO-TAG-TREE r1 — don_rac.py may thôi giữ nhầm clone vì tag trỏ vào cây thư mục

- packet_id: DON-RAC-NEO-TAG-TREE
- revision: 1
- `packet_issue`: 2140
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 04:58Z)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `82cec991191d436ff5d2133abd31df8851af2cf5` (merge #2137). Mọi giờ là UTC ngày 29-12-2026. Nền của packet là commit ghi trong lease.

## 1. nguon_cap_viec

Mission #1506, `ADR-0070` D8. Phần còn sót của #1790. Chủ kho nói trong chat ngày 29-12-2026: "Mở Issue đề xuất packet: don_rac.py giữ nhầm mọi bản sao vì tag rescue/d0-2026-08-04 trỏ vào cây thư mục", rồi "Soạn đặc tả #2140, cho agy review, đạt thì trình tôi mã băm. Chưa thi công."

**Lỗi.** Trước khi gỡ một clone, `neo_may_chu` của `ops/don_rac.py` đòi mọi ref của clone đã có trên máy chủ. Hàm bóc từng đối tượng về commit rồi mới hỏi kho gương. Tag `rescue/d0-2026-08-04` của kho trỏ thẳng vào một cây thư mục (`dacc4e76`), không bóc được về commit, nên hàm trả "chưa neo" dù máy chủ có đúng tag ấy. Mọi clone lấy tag này đều bị giữ với mã `D8.neo`. #1790 đã sửa đúng loại tag này ở chỗ đọc tag của gương (`_tag_commit`), không sửa ở `neo_may_chu`.

### Phép đo nền

| Điều đo | Mã nền | Bản thử |
|---|---|---|
| `neo_may_chu` trên một clone đầy đủ mới lấy từ kho thật (1800 ref commit, 35 tag có chú thích, 1 tag trỏ cây), không có gì riêng | `False`; 5256 lời gọi `git`, 42,8 giây (Linux) | `True`; 3 lời gọi `git`, dưới 0,1 giây |
| Tag có chú thích trỏ cây hay tệp | dừng cả lượt, `Dung(3)` | xét như mọi tag, các clone khác vẫn được xét |
| `don_rac.py may` chạy khô trên máy Windows, 16 clone của một phiên | 15 clone được xét, cả 15 bị giữ vì `D8.neo`; đối chiếu ref riêng thì chỉ ba clone có commit chưa lên máy chủ; lượt mất khoảng 24 phút | đúng ba clone ấy còn mang `D8.neo`; bốn clone giữ vì `D8.tuoi`; tám clone đủ điều kiện gỡ; lượt mất 66 giây |

## 2. Hợp đồng

**Bất biến.** Một clone chỉ được qua chốt `D8.neo` khi mọi đối tượng mà ref cục bộ hay HEAD của nó trỏ tới đều đang được ref của máy chủ giữ.

**B1. Đối tượng máy chủ trỏ thẳng.** Đối tượng trùng SHA với đích của một ref `refs/heads/*` hay `refs/tags/*` trong gương là đã neo, bất kể kiểu: commit, tag có chú thích, cây hay tệp. Gương vừa được đồng bộ và so với máy chủ ở `dung_guong`.

**B2. Đối tượng còn lại.** Xét như mã nền: tag có chú thích thì bóc về commit; commit phải có trong gương và nằm trong lịch sử của một ref máy chủ. Đối tượng không phải commit, hay tag không bóc được về commit, là CHƯA neo. Kể cả khi nội dung cây ấy có trong một commit của máy chủ: không ref nào của máy chủ trỏ thẳng vào nó thì giữ clone.

**B3. Không dừng cả lượt.** Tag không bóc được về commit chỉ làm clone ấy bị giữ, không ném `Dung`.

**Không đổi:** mọi chốt khác của D8 (24 giờ, danh sách giữ, worktree, tệp chưa theo dõi, sao lưu rồi mới gỡ); cách xét stash, tag cục bộ, ref theo dõi và worktree liên kết; lệnh `nhanh` và `pr`; định dạng biên nhận.

**Hệ quả chủ ý.** Nhiều clone trước đây bị giữ nhầm nay sẽ được gỡ khi đủ các chốt còn lại, kể cả bởi lịch dọn. Đó là điều D8 đã quy định.

**Khác biệt nhỏ ở B1.** Mã nền đọc kiểu của từng đối tượng trong clone trước. Bản mới không đọc khi máy chủ đã trỏ thẳng vào đối tượng ấy, nên một clone hỏng kho đối tượng cục bộ không còn bị giữ bởi chốt này; không có dữ liệu riêng nào mất, và lỗi đọc ở các chốt sau vẫn làm lượt dừng như trước.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r1.patch` của nhánh đặc tả, 54 dòng thêm trên hai tệp. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

- Lỗi Windows và lịch dọn máy của #1901.
- Xoá hay dời tag `rescue/d0-2026-08-04`: tag ấy là bản cứu hộ, và xoá tag là E4.
- Clone thật sự có commit chưa lên máy chủ: vẫn giữ, đúng luật.
- Sửa `ADR-0070`: luật D8 không đổi.

## 5. muc_tieu

1. (`ops/don_rac.py`) B1, B2, B3 trong `neo_may_chu`.
2. (`ops/don_rac_test.py`) ba ca và bảy đột biến ở §6.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test (máy chủ bare, clone, `gh` giả), chạy đúng lệnh `may --ap-dung`. Mỗi ca có thêm clone thứ hai không có gì riêng, để thấy lượt vẫn chạy tiếp.

| Vế | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` |
|---|---|---|
| B1 | `m13n1_tag_khong_tro_commit_tren_may_chu`: tag trỏ cây, trỏ tệp, tag có chú thích trỏ cây, trỏ tệp, đều có trên máy chủ ⇒ clone được gỡ | `neo_bo_doi_tuong_may_chu` `neo_bo_tag_may_chu` |
| B2, B3 | `m13n2_tag_khong_tro_commit_chi_o_clone`: bốn loại tag ấy chỉ có ở clone, và tag cục bộ trỏ cây của một commit đã lên máy chủ ⇒ clone bị giữ `D8.neo`, clone thứ hai vẫn được gỡ | `neo_lay_ref_cua_clone` `neo_khong_phai_commit_thi_qua` `neo_tag_khong_boc_duoc_thi_qua` `neo_tag_khong_boc_duoc_thi_dung` |
| B2, giữ nguyên | `m13n3_tag_chu_thich_cuc_bo_tro_commit_da_len`: tag có chú thích cục bộ trỏ commit đã lên máy chủ ⇒ gỡ như trước | `neo_khong_boc_tag` |
| B2, giữ nguyên | ca sẵn có `m13c_neo_chi_cuc_bo` (commit cục bộ), `m13d_neo_stash` (stash) | đột biến sẵn có `neo_chi_nhanh` `neo_bo_stash` |

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | ba ca `m13n*` | `m13n1`, `m13n2` đỏ; `m13n3` xanh | 3/3 | một vế của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py`: ca, đột biến, tự kiểm phân hạng | 95/95 ca, 246/246 đột biến (đếm từ tệp nền; CI master xanh) | 98/98 ca, 253/253 đột biến, tự kiểm 7/7; phần đột biến chạy bằng `do_dot_bien.py` (cùng hàm chấm, sáu luồng) | hồi quy, hay một đột biến không bị giết đúng lý do |
| T3 | `do_neo.py`: gọi `neo_may_chu` trên clone đầy đủ của kho thật | `False` | `True` | tag trỏ cây lại làm giữ nhầm |
| T4 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |
| T5 | Windows: `don_rac.py may` CHẠY KHÔ trên thư mục clone thật của một phiên | 15/15 bị giữ vì `D8.neo` | 3/15, đúng ba clone có commit riêng; đo lại khi thi công | clone không có gì riêng vẫn mang mã `D8.neo`, hay clone có commit riêng không mang mã ấy |
| T6 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Sau packet này công cụ gỡ được nhiều thư mục hơn trên máy, kể cả theo lịch. D8 đòi sao lưu trước, nhưng gỡ thư mục vẫn là việc không hoàn tác trọn vẹn được. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.** Không đụng cổng cấp lease, cổng merge hay danh sách thẩm quyền.

## 9. hinh_dang_ke_thua

`khong_ap_dung`: không phải packet kế nhiệm sau dừng cứng. #1790 là quickfix đã land cùng gốc (tag không trỏ commit). Đã tìm mọi chỗ còn lại trong `ops/don_rac.py` bóc một đối tượng về commit bằng `rg -n 'commit\}' ops/don_rac.py`: `_tag_commit` (đã sửa ở #1790) và `neo_may_chu` (packet này).

## 10. chua_do_duoc

- Windows T4 và CI: chưa đo cho bản thử. T5 đã đo một lượt chạy khô với bản thử, sẽ đo lại trên mã thi công.
- Một ref của máy chủ bị xoá trong khoảng giữa lúc đồng bộ gương và lúc gỡ thư mục: mã nền cũng không đo khoảng ấy, packet này không đổi.
- Clone hỏng kho đối tượng cục bộ (§2, "Khác biệt nhỏ"): chưa có ca.
