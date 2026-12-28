# ADR-0072: Review tới approve rồi mới chạy selftest; chỉ chạy mã nền cho ca đỏ

- **Trạng thái:** Accepted (2026-12-28, chủ kho `ducthangho` duyệt `spec_hash` `d8e8d48817beebca0e81474b02c3ec00b646be641277c53e8b6d58ab922c7a37` của đặc tả wp2072 trên Issue #2072: https://github.com/ducthangho/tra-luat/issues/2072#issuecomment-8134952720)

## Bối cảnh

§10.1 của protocol bản trước đòi chạy trọn bộ trước review. Mỗi lượt vá theo review đổi SHA, nên phải chạy lại hết. Đo ngày
27-12-2026 trên 104 nhánh packet mở PR từ 01-12-2026 sau khi loại hai nhánh chỉ sửa sổ sách theo diff thực tế (`#1787`, `#1799`):
9 nhánh đỏ ở lượt `gate` đầu tiên có kết luận; selftest đỏ ở 1 nhánh, bộ test của tệp vừa sửa hay bên dùng nó đỏ ở 8 nhánh,
và kiểm đăng ký test mới đỏ ở 1 nhánh. Ở #2052, cặp đo mã nền và mã mới đầu tiên mất 97 phút rồi bị bỏ vì review đòi vá.
Nhiều nhánh đã chạy selftest trước khi đẩy, nên số đo này không nói selftest vô ích; nó nói chạy trước review là chạy lại
nhiều lần. Chủ kho cho Claude, Codex và Agy phản biện, rồi duyệt đưa kết quả vào kế hoạch CI bản sửa 2 ngày 28-12-2026.

## Quyết định

ADR này đổi **lúc chạy** các phép kiểm tại máy. Nó không đổi cách đọc kết quả, danh sách phép kiểm bắt buộc, điều kiện dùng lại
evidence hay thẩm quyền miễn. Chỗ khác trong kho chỉ trỏ về đây, không chép lại điều kiện.

**Q1. Thứ tự cho nhánh mã.**

1. Vá, commit tại máy, chạy test tập trung (Q2) và các kiểm rẻ trên đúng commit ấy.
2. Review trên đúng SHA ấy. Finding P0 tới P2 thì về bước 1. Lặp tới approve trong các trần đang có.
3. Trên đúng SHA được approve, chạy một lượt mọi phép kiểm mà bất biến (a) ở §12 đòi, trong đó có selftest trọn bộ, cộng bộ test
   nặng mà đặc tả đòi.
4. Mọi phép kiểm ở bước 3 đạt thì đẩy một lần và mở PR nháp theo ADR-0060. Đạt hay chưa đọc theo hợp đồng kết quả của chính phép
   kiểm ấy và §10.2.3; thiếu bằng chứng là chưa đạt.
5. Chưa đạt thì không đẩy. Phải sửa mã thì về bước 1: SHA mới phải review lại, các bộ đếm trần giữ nguyên.

**Q2. Test tập trung** là bộ test của tệp vừa sửa, bộ test của bên dùng trực tiếp, ca hồi quy của lỗi vừa vá, và phép kiểm đăng ký
test khi thêm hay đổi tên bộ. Bộ chạy quá hai phút thì chỉ chạy các ca liên quan.

Trước approve không chạy selftest hay bộ nặng, trừ khi reviewer hay Executor cần thấy kết quả của một ca mà ca ấy không gọi riêng
được, ví dụ ca `rNNN_` của `tl.py --selftest`. Khi ấy chạy cả bộ chứa ca đó. Lượt này dùng lại được ở bước 3 nếu SHA được approve
chính là SHA ấy và evidence đủ điều kiện dùng lại ở §10.1; không đủ thì bước 3 chạy lại. Phép kiểm chưa chạy ghi `not_run`; ở lượt
review, đó không phải finding.

**Q3. Mã nền.** Bước 3 chỉ chạy mã mới, không chạy cặp mã nền và mã mới. Ca nào đỏ thì mới chạy ca ấy trên mã nền, là merge-base với
`master`, cùng máy và cùng cách dựng cây; ca không gọi riêng được thì chạy nhóm nhỏ nhất chứa nó.

- Chỉ kết luận "đỏ sẵn trên nền" khi ca ấy giống nhau ở hai bên và đỏ cùng chữ ký lỗi ở cả ba lần chạy trên mỗi bên. Đỏ sẵn vẫn
  chặn và đi theo §10.2.3.
- Mọi trường hợp khác coi là lỗi của mã mới cho tới khi tìm ra nguyên nhân. Không chạy lại cho tới khi xanh.
- Không chạy trọn mã nền thì không được khẳng định nhanh hơn bao nhiêu phần trăm.

Q3 không áp cho cặp đo mà luật khác đòi (ADR-0060 M3, M9; nợ CI nền ở §10.2.3; phép đo delta hay môi trường) và không gỡ cặp đo mà
một đặc tả đã đóng băng đòi; bỏ cặp ấy là quyền của chủ kho.

**Q4. Nhánh đặc tả.** Đặc tả được soạn và review trên bản tại máy. Approve rồi mới đẩy, một lần cho mỗi revision, không cần
selftest. Chỉ áp cho nhánh sổ sách theo bất biến (c) ở §12; nhánh chứa tệp thuộc write set mã thì theo Q1, dù tên là gì.

**Q5. Lời nhắc đẩy tự động.** Stop hook hay lời nhắc của môi trường về commit chưa đẩy không phải lệnh đẩy và không cấp quyền. Chưa
đủ điều kiện đẩy thì giữ commit tại máy và nói rõ lý do.

## Phạm vi hiệu lực

- Hiệu lực từ commit land của packet #2072, cho lượt review bắt đầu sau đó.
- Packet chạy bằng state của `.claude/dev/packet_loop.py` chưa áp Q1 và Q2: máy ghi `accepted` ngay khi approve và không có cạnh quay
  về `running`. Packet ấy chạy đủ phép kiểm của bước 3 trước review, tới khi một packet mã thêm cạnh đó. Q3, Q4, Q5 vẫn áp.
- T3, T4, T5 của §10.1, required check và các bất biến ở §12 giữ nguyên.

## Cưỡng chế

0 cổng đo thứ tự này; bảng đo từng vị trí nằm ở đặc tả wp2072. Hook pre-push, khi đã bật, chặn nhánh thiếu hồ sơ cho đúng SHA nhưng
nhận cả hồ sơ chỉ ghi lý do, nên không chứng minh Q1 đã làm đủ.

## Xem lại

Khi đủ 20 nhánh đẩy theo Q1 (lọc theo cùng tiêu chí diff thực tế của đặc tả wp2072: có ít nhất một tệp ngoài bốn tiền tố sổ sách của
`ops/ci_duong_nhanh.py`, kể cả nhánh trộn mã và hồ sơ), đếm lại mỗi nhánh một lần cho lượt `gate` đầu tiên có kết luận. Tỷ lệ đỏ cao
hơn mốc 9/104 thì xét lại Q1.
