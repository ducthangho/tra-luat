tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-NEO-TAG-TREE-2 r3 — chốt D8.neo xét đúng tag, cây và tệp

- packet_id: DON-RAC-NEO-TAG-TREE-2
- revision: 3
- `packet_issue`: 2145
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `82cec991191d436ff5d2133abd31df8851af2cf5` (merge #2137), ngày 29-12-2026 UTC. Nền của packet là commit ghi trong lease.
- Tách từ #2140 (`DON-RAC-NEO-TAG-TREE`, hết ba revision). Hồ sơ: `ops/specs/DON-RAC-NEO-TAG-TREE/review/` của nhánh `ops/don-rac-neo-tag-tree-spec`, commit `9bcf3ea023dc2d4c192a677b1cc63c2237f48a4c`.

## 1. nguon_cap_viec

#2140, Mission #1506, `ADR-0070` D8. Chủ kho nói trong chat ngày 29-12-2026: "Soạn đặc tả #2140, cho agy review, đạt thì trình tôi mã băm. Chưa thi công.", rồi "Đổi reviewer đặc tả #2140 sang Codex, huỷ lượt Agy đang chờ." Phiên chọn đường tách theo `ADR-0069` Q3 mục 2.

Bản r1 bị trả một finding P2: B1 mở đường gỡ những clone mà trước đây tag trỏ cây vô tình giữ, nên lỗi tin nhầm gương (để lại cho #2146) chạm tới chúng. Bản r2 sửa lỗi ấy ngay tại chốt (B3), rồi bị trả vì cùng lớp: biến môi trường như `GIT_DIR` làm git đọc kho khác thay cho clone. Bản này buộc git đọc đúng clone (B0).

**Lỗi.** Trước khi gỡ một clone, `neo_may_chu` của `ops/don_rac.py` bóc mọi đối tượng mà ref cục bộ trỏ tới về commit rồi hỏi kho gương. Cách ấy sai ở đối tượng không phải commit:

| Trạng thái | Mã nền | Bản thử |
|---|---|---|
| Tag trỏ thẳng vào cây hay tệp, máy chủ có đúng tag ấy (kho thật có `rescue/d0-2026-08-04`) | giữ nhầm clone | qua chốt |
| Tag có chú thích trỏ cây hay tệp | dừng cả lượt, `Dung(3)` | máy chủ có thì qua chốt, không có thì giữ clone; lượt chạy tiếp |
| Đối tượng tag có chú thích chỉ có ở clone, commit của nó đã ở máy chủ | gỡ clone, mất đối tượng tag, không sao lưu | giữ clone |
| Commit chỉ có ở clone, máy chủ không có, nhưng gương còn giữ bằng ref dư, HEAD rời, `refs/replace` hay `info/grafts` | gỡ clone, không sao lưu, nếu clone không có tag trỏ cây | giữ clone |
| Biến môi trường dẫn git sang kho khác (`GIT_DIR`…), hay `.git` của clone hỏng nên git leo lên kho chứa nó | chốt xét nhầm kho rồi cho qua, nếu kho ấy không có tag trỏ cây | biến ấy bị bỏ; git không đọc đúng clone thì giữ |
| Clone đầy đủ của kho thật, không có gì riêng (1800 commit, 35 tag chú thích, 1 tag trỏ cây) | `False`, 5256 lời gọi `git`, 42,8 giây | `True`, 4 lời gọi, dưới 0,1 giây |

Trên máy Windows, 15 clone được xét của một phiên đều bị giữ vì `D8.neo`, trong khi chỉ ba clone có commit riêng; lượt chạy khô mất khoảng 24 phút. Bản thử đầu của #2140, cùng cách xét tag trỏ cây, giữ đúng ba clone ấy và mất 66 giây.

## 2. Hợp đồng

Đổi cách `neo_may_chu` xét TỪNG đối tượng trong tập đã gom, và buộc git đọc đúng clone (B0). Cách gom tập ấy (HEAD, ref cục bộ, phần của worktree liên kết) giữ nguyên như mã nền.

**B0.** Git phải đọc đúng clone đang xét.

- Đầu mỗi lượt chạy, công cụ bỏ khỏi môi trường của chính nó mọi biến `GIT_*`, trừ các nhóm về cấu hình, mạng, danh tính: `GIT_CONFIG_*`, `GIT_SSL_*`, `GIT_SSH*`, `GIT_HTTP_*`, `GIT_PROXY_*`, `GIT_PROTOCOL*`, `GIT_ALLOW_PROTOCOL`, `GIT_ASKPASS`, `GIT_TERMINAL_PROMPT`, `GIT_AUTHOR_*`, `GIT_COMMITTER_*`, `GIT_EXEC_PATH`, `GIT_CEILING_*`. Đây là danh sách cho phép, nên biến lạ bị bỏ. Áp cho mọi lệnh của công cụ; lượt chạy không dừng vì có biến bị bỏ.
- Trong `neo_may_chu`, gốc cây làm việc mà git báo (`rev-parse --show-toplevel`) phải là chính thư mục đang xét. Khác, hay không đọc được, thì giữ với mã `D8.neo`.

**B1.** Đối tượng trùng SHA với đích của một ref `refs/heads/*` hay `refs/tags/*` trong gương là đã neo, bất kể kiểu: commit, tag có chú thích, cây hay tệp.

**B2.** Đối tượng không trùng B1 mà không phải commit (tag có chú thích, cây, tệp) là CHƯA neo: giữ clone với mã `D8.neo`, không bóc về commit, không dừng lượt. Kể cả khi commit hay cây nó trỏ tới đã ở máy chủ.

**B3.** Commit không trùng B1 là đã neo khi và chỉ khi nó nằm trong lịch sử của một ref `refs/heads/*` hay `refs/tags/*` của gương, tính theo cha THẬT ghi trong commit; gương nông (`shallow`) thì có thể giữ thừa. Thứ khác trong gương không phải bằng chứng máy chủ: ref dư ngoài hai nhóm ấy, HEAD của gương, `refs/replace`, `info/grafts`. Gương có những thứ ấy thì chốt bỏ qua chúng, không dừng lượt. Lỗi `git` khi hỏi lịch sử vẫn dừng lượt như mã nền.

**Thứ được giữ là đối tượng, không phải tên ref.** Tag nhẹ mà máy chủ đã xoá không làm giữ clone khi commit của nó vẫn qua B1 hay B3.

**Không đổi:** mọi chốt khác của D8; lệnh `nhanh`, `pr` và xoá nhánh cục bộ, trừ phần biến môi trường ở B0; định dạng biên nhận.

**Hệ quả chủ ý.** Clone trước đây bị giữ nhầm nay được gỡ khi đủ các chốt còn lại, kể cả bởi lịch dọn: đó là điều D8 đã quy định. Trước đây tag trỏ cây vô tình giữ mọi clone có nó, nên cũng che các chỗ hở của D8 đối với clone ấy; từ nay clone ấy chịu đúng các chốt mà clone không có tag vẫn chịu. Clone có đối tượng tag chú thích riêng, kể cả tag chú thích máy chủ đã xoá hay dời mà không còn ref nào trỏ thẳng, nay được giữ.

**Khác biệt nhỏ ở B1.** Mã nền đọc kiểu của từng đối tượng trong clone trước. Bản mới không đọc khi gương đã trỏ thẳng vào đối tượng ấy, nên một clone hỏng kho đối tượng cục bộ không còn bị giữ bởi chốt này. Không có dữ liệu riêng nào mất, và lỗi đọc ở các chốt sau vẫn làm lượt dừng như trước.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-NEO-TAG-TREE-2/ban-thu-r3.patch` của nhánh đặc tả, 177 dòng thêm trên hai tệp. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

Các lỗi có sẵn dưới đây đã ghi ở #2146, làm sau packet này vì cùng tệp. Chúng không đi qua `neo_may_chu` của clone, nên B1 không mở thêm đường tới chúng:

- `origin/master` cục bộ sai làm xoá nhầm nhánh cục bộ của kho chính (`xu_ly_nhanh_cuc_bo`).
- Ref riêng của worktree liên kết. Tag trỏ cây chưa bao giờ che chỗ này, vì mã nền chỉ xét HEAD và nhánh của worktree; clone có worktree liên kết vẫn bị giữ bởi `D8.worktree`.
- Thư mục gương mà `.git` hỏng, nằm trong một kho khác: `dung_guong` chạy `fetch` vào kho chứa nó.
- Các lệnh `nhanh`, `pr` đọc lịch sử của gương có `refs/replace` hay `info/grafts`.

Ngoài ra: lỗi Windows và lịch dọn máy (#1901); xoá tag `rescue/d0-2026-08-04` (E4); sửa `ADR-0070`; HEAD giả (`ORIG_HEAD`…) và reflog, mà mã nền cũng không xét.

## 5. muc_tieu

1. (`ops/don_rac.py`) B1, B2, B3 và vế hai của B0 trong `neo_may_chu`; vế một của B0 ở `main`.
2. (`ops/don_rac_test.py`) năm ca, mười hai đột biến, hai mươi đối chứng lỗi vô can ở §6.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test (máy chủ bare, clone, `gh` giả), chạy đúng lệnh `may --ap-dung`.

| Vế | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` |
|---|---|---|
| B0 | `m13n5_git_phai_doc_dung_clone`: clone có commit riêng; `GIT_DIR`, hoặc `GIT_DIR` cùng `GIT_WORK_TREE`, trỏ một kho sạch, hoặc `.git` của clone hỏng; mỗi kiểu có và không có tag trỏ cây ⇒ chạy khô và áp dụng đều giữ clone, clone thứ hai qua chốt | `neo_giu_moi_bien_git` `neo_khong_kiem_goc_cay` |
| B1 | `m13n1_tag_tren_may_chu_kieu_nao_cung_neo`: tag trỏ cây, tệp; tag có chú thích trỏ cây, tệp, commit; đều có trên máy chủ ⇒ hai clone được gỡ | `neo_bo_doi_tuong_may_chu` `neo_bo_tag_may_chu` |
| B2 | `m13n2_doi_tuong_chi_o_clone_thi_giu`, bảy cấu hình: tag trỏ cây riêng, tệp riêng, cây của commit đã ở máy chủ; tag có chú thích trỏ cây, tệp, commit đã ở máy chủ; tag lồng hai lớp ⇒ clone bị giữ, clone thứ hai không có gì riêng vẫn được gỡ trong cùng lượt | `neo_lay_ref_cua_clone` `neo_khong_commit_thi_qua` `neo_boc_tag_ve_commit` |
| B3, tên khác đối tượng | `m13n3_tag_nhe_tro_commit_da_neo_thi_go`: tag nhẹ máy chủ đã xoá, commit của nó là tổ tiên của `master` mà không ref nào trỏ thẳng ⇒ gỡ | `neo_chi_tin_ref_tro_thang` |
| B3, nguồn bằng chứng | `m13n4_guong_ban_khong_la_bang_chung`: clone có commit riêng; gương có commit ấy qua ref dư, HEAD rời, `refs/replace`, `info/grafts`; mỗi kiểu có và không có tag trỏ cây ở máy chủ ⇒ clone bị giữ, clone thứ hai vẫn được gỡ | `neo_hoi_moi_ref` `neo_hoi_head_guong` `neo_tin_replace` `neo_tin_grafts` |
| B3 | ca sẵn có `m13c_neo_chi_cuc_bo`, `m13d_neo_stash` | đột biến sẵn có `neo_chi_nhanh` `neo_bo_stash` |

**Khi nào được tính là giết.** Năm ca chấm bằng KẾT CỤC trong biên nhận, không suy nguyên nhân của lượt dừng:

- Chỉ hai kết cục nói về chốt này: thư mục được gỡ (chạy khô: sẽ gỡ), hay bị giữ với đúng mã `D8.neo`. Kết cục sai trong hai loại ấy là tín hiệu chốt.
- Lượt dừng (mọi mã thoát khác 0) và mọi kết cục khác (vd `D8.tuoi`) là lỗi vô can, ném `RuntimeError`. Ca vẫn ĐỎ, nên lượt dừng vì một tag lạ vẫn bị bộ test chặn; nhưng không đột biến nào được tính là giết nhờ một lượt dừng.
- Mỗi ca chạy đối chứng trước khi tạo điều kiện đang đo và đòi clone qua chốt; không qua là lỗi vô can. Ở `m13n2`, `m13n4`, `m13n5`, clone thứ hai bị giữ cũng là lỗi vô can.

Giới hạn, khai thẳng: một lỗi trong chính `neo_may_chu` mà cho ra đúng kết cục sai của chốt thì được tính là giết. Từ biên nhận không phân biệt được nó với một lỗi ngữ nghĩa, và nó cũng LÀ hành vi sai của chốt.

Bảng `TU_KIEM` thêm hai mươi đối chứng phải ra hạng `TIN_DUNG_GIA`, bốn kiểu cho mỗi ca: `neo_vo_can_dung_guong_*` (hỏng lúc dựng gương), `neo_vo_can_luon_moi_*` (chốt 24 giờ luôn chặn), `neo_vo_can_dung_khi_co_tag_*` và `neo_vo_can_dung_khi_ap_dung_*` (`neo_may_chu` ném lỗi chỉ khi có tag, chỉ khi áp dụng thật).

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | năm ca `m13n*` | `m13n1`, `m13n4`, `m13n5` đỏ bằng tín hiệu chốt; `m13n2` đỏ vì lượt dừng (hạng vô can); `m13n3` xanh, khoá hành vi sẵn có | 5/5 | một vế của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py`: ca, đột biến, tự kiểm phân hạng | 95/95 ca, 246/246 đột biến, tự kiểm 7/7 (đếm từ tệp nền; CI master xanh) | 100/100 ca, 258/258 đột biến, tự kiểm 27/27; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | `do_neo.py`: gọi `neo_may_chu` trên clone đầy đủ của kho thật | `False` | `True` | tag trỏ cây lại làm giữ nhầm |
| T7 | `quet_env.py`: 24 kiểu biến môi trường và cấu hình git có thể đổi kho hay lịch sử, mỗi kiểu với một commit riêng và một tệp riêng, máy chủ có tag trỏ cây, chạy `may --ap-dung` | bản thử r2: gỡ nhầm 5/48 | giữ 48/48 | một clone có dữ liệu riêng bị gỡ |
| T4 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn `ops/don_rac_test.py` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |
| T5 | Windows: `don_rac.py may` chạy khô trên thư mục clone thật; đối chiếu TỪNG clone với phép đếm độc lập các đối tượng ref cục bộ mà máy chủ không giữ | 15/15 mang `D8.neo` | chưa đo trên bản này | một clone không có gì riêng mang `D8.neo`, hay một clone có đối tượng riêng không mang mã ấy |
| T6 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Sau packet này công cụ gỡ được nhiều thư mục hơn trên máy, kể cả theo lịch; gỡ thư mục không hoàn tác trọn vẹn được. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.**

## 9. hinh_dang_ke_thua

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `oracle-dot-bien-dung-nguyen-nhan` | 2 (ba lần ở #2140, tính là hai theo `ADR-0069` Q3) | ba bản của #2140 cố suy nguyên nhân của một lượt dừng: qua mã thoát, qua lời văn, qua hàm ném lỗi. Bản này không tính lượt dừng nào là giết |
| `neo-nguon-ref-may-chu` | 4 (hai mang sang từ #2140, một ở r1, một ở r2); lần nữa là dừng cứng | hai đầu của phép so đều được ghim: phía clone bằng B0, phía gương bằng B3. Biến môi trường lọc theo danh sách cho phép, và T7 quét cả nhóm thay vì chỉ các biến đã bị chỉ ra |
| `neo-hop-dong-doi-tuong` | 2 | §2 nói về từng đối tượng, tách khỏi tên ref; không còn bất biến chung rộng hơn phần được sửa |

## 10. chua_do_duoc

- `GIT_GRAFT_FILE` trỏ `os.devnull` và phép so gốc cây trên Windows: đo ở T4.
- Clone hay gương nông (`shallow`): có thể giữ thừa, như mã nền.
- Gương hỏng ở tầng khác (kho đối tượng, `commit-graph`): không xét, như mã nền.
- Windows (T4, T5) và CI: chưa đo cho bản thử này.
- Một ref của máy chủ bị xoá trong khoảng giữa lúc đồng bộ gương và lúc gỡ: mã nền cũng không đo, packet này không đổi. `dung_guong` chỉ đối chiếu heads với máy chủ; tag dựa vào `fetch --prune --force` ngay trước đó.
- Clone trỏ thẳng vào lớp trong của một tag lồng mà máy chủ chỉ có lớp ngoài: bị giữ thừa, đúng chủ ý; chưa có ca.
- Clone hỏng kho đối tượng cục bộ (§2, "Khác biệt nhỏ"): chưa có ca.
