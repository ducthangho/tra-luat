# Thẻ vòng vá và review (một trang)

Thẻ này là CHỈ DẪN ĐỌC, không phải luật và không phải cổng. Đọc thẻ không cấp quyền gì và không thay việc đọc nguồn.
Luật nằm ở `docs/PROTOCOL_DA_PHIEN.md` và ADR ghi cạnh từng bước; lệch nhau thì nguồn thắng, thẻ sai.
Thẻ không chép con số trần nào: số chỉ ở nguồn. Đọc lại thẻ sau mỗi lần nén ngữ cảnh.

## A. ADR dễ quên nhất, vì cổng của chúng chỉ chặn lúc merge hoặc chưa có cổng
- `ADR-0060`: điều kiện merge, push theo M5, giữ draft. Mặc định cho mọi packet chưa merge (`ADR-0062` N1).
- `ADR-0068`: review theo lớp cho MỌI lượt review, kể cả review đặc tả và kế hoạch.
- `ADR-0067`: chỉ hỏi chủ kho ở E1 tới E5; việc khác tự quyết và ghi sổ `uy_quyen_quyet_dinh.v1`.
- `ADR-0055` (cùng `ADR-0052`): trần lời gọi Codex do dòng khai của đặc tả chọn; đếm TRƯỚC mỗi lời gọi.
- `ADR-0072`: chạy gì trước review, chạy gì sau approve, khi nào chạy mã nền, lúc nào đẩy đặc tả.
- `ADR-0044`, `ADR-0053`: trần kích thước; cặp số nào áp do Review Class và dòng khai của đặc tả quyết định.
ADR khác tra theo vai ở PROTOCOL §20. Thi công và review: 0017, 0028, 0032, 0034, 0035, 0038, 0040, 0042, 0048,
0050, 0056, 0063. Điều phối và lease: 0023, 0025, 0027, 0029, 0030, 0033. Chỉ khi chạm việc: Windows 0057 tới 0059;
hết quota 0024; hết lượt Codex hay chạm trần vòng 0037; đảo vai 0045; cloud 0020; test 0031; land 0022.

## B. Trước khi viết dòng đầu tiên
1. Có đặc tả đã đóng băng và lease còn hiệu lực. Đóng băng mặc định là chủ kho duyệt băm; tự đóng băng sau review
   độc lập chỉ khi đủ điều kiện QĐ2 của `ADR-0067`, và phải ghi sổ `dong_bang_dac_ta`. Nguồn: PROTOCOL §3.2, §4.
2. Đọc đặc tả từ đúng nguồn được chỉ định, kiểm băm, so revision và generation với lease; lệch thì dừng (§3.2.1).
3. Không cần dòng `dieu_kien_merge`; nếu khai thì theo đúng `ADR-0062` N1.
4. Review Class lấy mức cao hơn giữa lời khai và classifier; không rõ là `sensitive`; executor không tự hạ.
   Đo bằng classifier của `ops/lease_publish.py`, đừng suy từ đuôi tệp. Nguồn: PROTOCOL §8.
5. Diff dự kiến vượt trần kích thước thì dừng TRƯỚC review: chia, hoặc khối `nang_tran`. Nguồn: `ADR-0053`.

## C. Review offline, trước khi push
6. Reviewer là phiên mới, độc lập, chỉ đọc, trên đúng SHA ứng viên ở máy. Head đổi thì review, CI và mọi evidence
   của SHA cũ hết giá trị. Nguồn: PROTOCOL §8, `ADR-0060` M12.
7. Mỗi finding một `class_slug` giữ nguyên qua các lượt; quét cả lớp trước khi báo; lượt nào cũng có bảng lớp,
   kể cả lượt approve. Nguồn: `ADR-0068` Q1, PROTOCOL §8.3.
8. Từ lượt hai: mục `ĐỐI CHIẾU LƯỢT TRƯỚC` xếp TỪNG finding cũ vào đúng bốn nhãn của PROTOCOL §8, có bằng chứng
   reviewer tự đo, rồi mới kết luận.
9. Vá theo lớp; vá riêng từng biểu hiện chỉ khi verdict ghi lý do cơ chế. Trong vòng vá chạy gate nhắm đích; evidence
   đầy đủ chỉ tái dùng khi mọi identity khớp. Nguồn: `ADR-0068` Q1 mục 5, `ADR-0072` Q1, Q2, PROTOCOL §8.3, §10.1.
10. Tiếp tục hay dừng: xét ĐỦ các điều kiện dừng và các trần độc lập của PROTOCOL §12, trần nào chạm trước thì
    thắng. Lượt Codex sau lượt đầu phải có lý do (`ADR-0052`). Đổi revision hay cắt phạm vi không xoá lịch sử lớp.
11. Một lớp xuất hiện ở ba lượt review khác nhau: DỪNG vá, xét lại cách làm, ghi sổ `loai: xet_lai_cach_lam`.
    Không hỏi chủ kho, trừ E1 hoặc E3. Nguồn: `ADR-0068` Q1 mục 7, PROTOCOL §12.

## D. Push, PR và merge
12. Sau approve chạy gì rồi mới push: `ADR-0072` Q1. Chỉ push khi review offline approve và bất biến (a) của PROTOCOL §12 đạt trên đúng SHA sẽ đẩy, có ghi rc và SHA.
    Push thêm theo bất biến (b) và `ADR-0060` M5.
    Hook `pre-push` đòi ghi chú tại máy cho SHA của nhánh khác `master`: dùng `ghi` với `--run-dir` hoặc `--ly-do`, cú pháp xem ở `python .githooks/duyet_truoc_push.py ghi --help`. Ghi chú chỉ chống quên: không thay K4, không miễn luật nào.
13. PR mở ở draft; commit mới thì về draft. Bỏ draft chỉ khi đủ các điều kiện của `ADR-0060` M6. Chưa đủ thì
    báo đúng dạng `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu …`; không nói "sẵn sàng merge".
14. Severity và P3 còn mở: `ADR-0060` M1, đọc cùng mục *Thay những gì* của `ADR-0067`.
15. Windows: phân loại theo ĐÚNG THỨ TỰ các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp. Bước `required`
    xét TRƯỚC bước miễn tài liệu, nên đừng miễn chỉ vì tệp nằm trong `docs/`. `full_mutant_audit`: M9.
16. Duyệt merge: chủ kho duyệt neo đúng SHA (M7). Tự merge chỉ khi hàng *Duyệt merge* trong bảng chuyển tiếp
    của `ADR-0067` đã có hiệu lực và đủ QĐ3, QĐ4; chưa thì không tự merge.
17. Máy kiểm: `python .claude/dev/packet_loop.py kiem-merge` trước merge, `kiem-dong-wp` trước khi đóng WP (`ADR-0060` M11).
18. Sau merge: bản ghi hoàn tất đủ trường của `ADR-0060` M8 lên Issue, đọc lại khớp, CI master, nhả lease.
    Bản ghi ấy là điểm cuối: không review, không mở PR cho nó.

## E. Khối dán vào đầu lời gọi Codex review
```text
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
```
