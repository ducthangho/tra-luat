# Tham vấn thiết kế — packet kế nhiệm thứ sáu của Issue #1985 (`kiem-dong-wp` kiểm `spec_ref`)

Bạn là một trong hai AI được mời phản biện độc lập (bên kia là một AI khác họ model). Đây là **tham vấn thiết kế trước
khi soạn đặc tả**, không phải review đặc tả hay review mã. Chỉ đọc: KHÔNG sửa tệp nào trong `./w`, không commit, không
push. Mọi thử nghiệm, nguyên mẫu, script đo đặt trong `./scratch/`. Không cần mạng: mọi ref cần thiết đã fetch sẵn.

**Luật bằng chứng (bắt buộc):** mọi nhận định về hành vi, số đếm, kích thước hay rủi ro phải kèm phép đo chạy được
(lệnh, rc, trích output) hoặc ghi rõ `KHÔNG ĐO ĐƯỢC` kèm lý do. Nhận định không có phép đo bị coi là phỏng đoán.
Mỗi con số ghi kèm thời điểm đo (UTC). Không tự soạn chuỗi dựng đường dẫn thoát cây thư mục; cần thì mô tả bằng lời.

> **Đường dẫn trên máy này (Windows):** clone chỉ đọc là `D:\tl-win\session_015GtxraH13nkXQVTQ5HbqjQ\tv1\w` (gọi tắt `./w` bên dưới); thư mục nháp `D:\tl-win\session_015GtxraH13nkXQVTQ5HbqjQ\tv1\scratch` (`./scratch`); đầu ra `D:\tl-win\session_015GtxraH13nkXQVTQ5HbqjQ\tv1\out` (`./out`). Mọi lệnh `git -C w …` nghĩa là `git -C D:\tl-win\session_015GtxraH13nkXQVTQ5HbqjQ\tv1\w …`. Python: `python` (3.13).

## 1. Bài toán

`python .claude/dev/packet_loop.py kiem-dong-wp` là cổng chạy tay trước khi đóng một Work Packet (mốc D1–D5). Workflow
`ops-kiem-dong-wp` chạy bộ thu `ops/kiem_dong_wp_gate.py` trước cổng; hàm `doc_dac_ta` của bộ thu đọc khoá `spec_ref` của
lease cuối (`refs/heads/<nhánh>@<OID40>`), kiểm `spec_hash`, `spec_path`, `spec_sha256_required`, rồi đọc blob tại OID ghim.
Cổng tay **không** đọc `spec_ref`, nên cùng một packet thì cổng tay trả `ĐÓNG ĐƯỢC WP` còn workflow mở lại Issue. Ca thật:
#1554, lease `wp1554-r5-g1-claude` có `spec_ref: 'ops/wp1554-spec @ 3c6b4b7…, blob 841b7a7…'` (sai dạng).
Mục tiêu: cổng tay (mốc D4) kết luận về `spec_ref` **như workflow sẽ kết luận**.

## 2. Lịch sử — năm packet đã dừng cứng ở cùng hai lớp

Luật dừng: `docs/adr/0069-dung-som-vong-va.md` (Q3, Q4: lần xuất hiện thứ năm của một lớp là dừng cứng; packet kế nhiệm
kế thừa lớp có ≥2 lần ở mức 2). Hai lớp lặp: `spec-ref-acceptance-coverage` (test không phân biệt được đột biến) và
`acceptance-observation` (cách test quan sát/chấm điểm có lỗ).

| packet | dừng ở | hướng |
|---|---|---|
| `kiem-dong-wp-spec-ref`, `-2`, `-3` | review đặc tả | đặc tả liệt kê chốt/đột biến, `packet_loop.py` CHÉP lại luật của `doc_dac_ta` |
| `-4` | review mã lượt 3 | chép luật (hàm `_kiem_spec_ref` ~40 dòng); reviewer tự đo đột biến; mỗi lượt tìm thêm phía ranh giới mới (130+ đột biến, lượt 3 còn Y01–Y17 sống) |
| `-5` | review đặc tả lượt 3 | chép luật + bảng nghiệm thu đóng băng có script đối chiếu; chính script đối chiếu bị lủng |

Hiện vật (đọc bằng `git -C w show <ref>:<path>`):
- `-4`: ref `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-4-r2-review`: `ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-{1,2,3}-codex/VERDICT.md`,
  `ops/specs/kiem-dong-wp-spec-ref-4/review/verdict_lop/ma-{1,2,3}.json`, bundle mã `ops/specs/kiem-dong-wp-spec-ref-4/ma-dung-cung-H3.bundle`
  (nền `5ffa0ac`, đỉnh `1c43b0b`). Đặc tả `-4`: ref `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-4-spec-r1`, tệp `ops/specs/kiem-dong-wp-spec-ref-4-r2.md`.
  Lưu ý: bản `-4` còn một hồi quy đã đo: ca có sẵn `moc_dot_bien_phai_khop_DUNG_MOT_CHO` đỏ vì regex `spec_ref` bị chép trùng.
- `-5`: ref `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-5-spec-r1`: `ops/specs/kiem-dong-wp-spec-ref-5-r{1,2,3}.md`,
  `ops/reviews/kiem-dong-wp-spec-ref-5-spec-review-{1,2,3}-codex/VERDICT.md`, script `ops/specs/kiem-dong-wp-spec-ref-5/doi_chieu_bang.py`.

## 3. Hướng đã chọn sơ bộ (chủ kho đã đồng ý theo khuyến nghị, nhưng muốn phản biện độc lập trước khi chốt)

Giả thuyết gốc: hai lớp lặp vì đặc tả bắt `packet_loop.py` **chép** luật của bộ thu rồi chứng minh tương đương; bề mặt
đột biến là năm bước × mọi phía ranh giới, nên không hội tụ. Đổi kiến trúc: **uỷ quyền** cho bộ thu.

- **Q1** hướng (a): `_kiem_spec_ref` nạp `ops/kiem_dong_wp_gate.py` và gọi `doc_dac_ta`, không chép luật. Đã loại (b) đi tiếp
  hướng `-5`, (c) không làm mã, chỉ dùng miễn.
- **Q2** nạp từ blob `refs/remotes/origin/master:ops/kiem_dong_wp_gate.py` (như `_canon` ở `packet_loop.py` dòng ~2593–2620,
  vốn nạp `ops/lease_publish.py`, `ops/bien_nhan_v2.py` từ origin/master), không từ cây làm việc — vì workflow chạy bản trên master.
- **Q3** N3 (độ đủ đột biến) do reviewer mã tự đo, nhưng CHỈ trên các dòng mới của diff trong `packet_loop.py`; đột biến trên
  bộ thu (không đổi) ngoài phạm vi.
- **Q4** viết lại từ master `cc8e782` (#1991 đã land vào hai tệp ở `5663d06`); chỉ mang sang các ca CLI N1 của `-4`.
- **Q5** `packet_id: kiem-dong-wp-spec-ref-6`, Issue #1985, write set `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`,
  Review Class `sensitive`, `windows: required`.
- **Q6** chủ kho duyệt băm đặc tả.
- **Q7** ánh xạ: `Do(ma)` ⇒ dòng `D4 spec_ref: <ma>: <ly_do>`; `KhongDoDuoc(ma)` ⇒ `D4 spec_ref: KHÔNG ĐO ĐƯỢC: <ma>: <ly_do>`;
  ngoại lệ khác ⇒ `D4 spec_ref: KHÔNG ĐO ĐƯỢC: loi_bat_ngo: <kiểu>` (như tầng `quyet_dinh` của bộ thu).
- **Q8** nạp hỏng (blob vắng, exec lỗi, thiếu `doc_dac_ta`/`Do`/`KhongDoDuoc`) ⇒ một dòng `D4 spec_ref: KHÔNG ĐO ĐƯỢC: không nạp
  được bộ thu (…)`, không `_die` (để còn miễn được bằng `mien_cong … D4`).
- **Q9** chỉ nạp khi lease **có** khoá `spec_ref`; không khoá ⇒ None, không đọc origin/master.
- **Q10** nghiệm thu tối thiểu (ca CLI kho tạm thật, so mọi dòng chứa `D4` trên cả hai luồng, rc ∉ {0,12} là CLI sập):
  không khoá rc 0; chuỗi #1554 ⇒ `spec_ref_sai`; hợp lệ, HEAD khác ⇒ rc 0; sai băm ⇒ `spec_hash_lech`; OID vắng ⇒ `KHÔNG ĐO
  ĐƯỢC: khong_doc_duoc_dac_ta`; lỗi kép + miễn đúng/sai neo/sai tác giả; D1 hỏng ⇒ không gọi bộ thu; **origin/master của kho tạm
  mang bộ thu đã sửa (luôn ném `Do("ma_thu")`), cây làm việc bản thật ⇒ dòng D4 là `ma_thu`**; nạp hỏng ⇒ dòng Q8.
  Kèm N3 theo Q3, `full_mutant_audit` M9 (ADR-0060), ruff delta so `cc8e782`, Windows theo ADR-0060 M3.

## 4. Việc của bạn

1. **Hướng.** Hướng (a) có thật sự là tốt nhất không? Có phương án nào tốt hơn mà danh sách trên bỏ sót (ví dụ: cổng tay gọi
   chính CLI của bộ thu như tiến trình con; đưa phép kiểm vào chỗ khác; rút phạm vi)? So sánh bằng tiêu chí: khả năng hội tụ dưới
   ADR-0069, kích thước, rủi ro, chi phí test.
2. **Phản biện từng quyết định Q1–Q10.** Với mỗi câu: đồng ý / sửa / bác, kèm bằng chứng đo. Gợi ý những chỗ cần đo thật:
   - nạp và `exec` mã từ blob `origin/master` có rủi ro tin cậy/an ninh nào (ai ghi được ref ấy trong kho tạm, trên máy người dùng,
     trên CI)? `_canon` hiện làm gì để giảm rủi ro và có áp được không?
   - import `ops/kiem_dong_wp_gate.py` có tác dụng phụ lúc nạp không; nó phụ thuộc gì (stdlib, đường dẫn, biến môi trường)?
   - hàm `git` của bộ thu (nhóm tiến trình riêng, tệp tạm, `HET_GIO_GIT`) chạy trong tiến trình `packet_loop.py` có xung đột gì
     (Windows `CREATE_NEW_PROCESS_GROUP`, `_1174_scoped`/`--no-replace-objects` của `_git_do`, thời gian chạy)?
   - `doc_dac_ta(root, ls, lease_oid, h, master)` khi có `spec_ref` có thật sự chỉ đọc OID ghim (không cần `lease_oid`, `h`,
     `master`)? Gọi với giá trị nào là an toàn?
   - tầng `quyet_dinh` của bộ thu thật sự ánh xạ ngoại lệ khác thành `KHONG_DO_DUOC/loi_bat_ngo` không (đọc mã, chạy thử)?
   - mapping `ls` của cổng tay (`_yaml_cay`) và của bộ thu (`doc_yaml`) có cho cùng giá trị trên cùng byte lease không? Lệch thì
     uỷ quyền vẫn có thể kết luận khác workflow — đo trên vài lease thật trong `refs/remotes/origin/*` và `refs/tags/luu-tru/*`.
3. **Hội tụ.** Với hướng bạn khuyên, hai lớp lặp còn chỗ nào để tái phát không? Đề xuất tiêu chí nghiệm thu **hữu hạn, mỗi tiêu
   chí nói được phép đo làm nó ĐỎ**, và phạm vi N3 khiến reviewer không thể tìm "phía ranh giới mới" vô hạn.
4. **Nguyên mẫu (khuyến khích mạnh).** Dựng thử trong `./scratch/` một bản sao `packet_loop.py` có uỷ quyền (khoảng 20–40 dòng),
   chạy vài ca Q10 trên kho tạm thật, đo số dòng thêm (`git diff --numstat`), và thử 5–10 đột biến trên các dòng mới xem test
   nào giết. Báo kết quả thật.

## 5. Đầu ra

Chế độ headless của bạn KHÔNG có quyền ghi tệp (lượt trước bị từ chối `write_file`). Vì vậy: **không ghi tệp**; chỉ chạy lệnh
đọc và đo (script đo có thể chạy bằng `python -c` hay đọc từ `{B}\scratch\do_dac.py` đã có từ lượt trước). Trả **toàn bộ**
bản lập trường trong câu trả lời cuối, dạng Markdown, gồm: (1) Kết luận một đoạn; (2) Bảng Q1–Q10: đồng ý/sửa/bác · lý do ·
bằng chứng; (3) Phương án thay thế đã xét; (4) Rủi ro còn lại; (5) Tiêu chí nghiệm thu đề xuất; (6) Nhật ký phép đo (lệnh, rc,
trích output, thời điểm UTC); (7) Câu hỏi mở cần chủ kho quyết.

Bổ sung bối cảnh mới đo được sau khi soạn bản này (14:59Z 27-12): ngoài `-5`, kho đã có `kiem-dong-wp-spec-ref-6` (đặc tả r3 approve,
mã ứng viên `49300f3`, dừng cứng ở review mã lượt 1 vì `acceptance-observation` lần tính 5; ref `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-6-spec-r1`,
`refs/remotes/origin/ops/kiem-dong-wp-spec-ref-6-r3-review`) và `kiem-dong-wp-spec-ref-7` đang soạn (ref `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-7-spec-r1`,
tiếp tục hướng chép luật, chỉ vá F01/F02 của `-6`). Chủ kho đã chọn để `-7` đi tiếp. Bản lập trường của bạn sẽ là tư liệu nếu `-7`
lại dừng: hãy so sánh hướng uỷ quyền với chính hướng của `-6`/`-7`, kèm phép đo.
