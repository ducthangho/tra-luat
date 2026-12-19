ket_luan: request_changes

# Đánh giá đặc tả DON-RAC-C2 r1

| class_slug | mức | số finding | tóm tắt |
|---|---|---|---|
| `h1-an-toan-tag` | P0 | 1 | Nới lỏng H1 tạo lỗ hổng cho phép vượt cổng D5 chỉ bằng tag cục bộ |
| `h3-cli-khong-khop` | P1 | 1 | Lệnh dự kiến ghi vào SKILL thiếu cờ bắt buộc |
| `n2-phu-thuoc-ngoai` | P2 | 1 | N2 phụ thuộc đầu vào ngoài kho, không tái lập được thuần tuý từ kho |
| `h2-tran-dung-sai` | P3 | 1 | Trần dung sai 30 phút rộng so với tiền lệ 8-12 phút |

## wp1796-f1: Nới lỏng H1 tạo lỗ hổng (tag cục bộ)
- **class_slug**: `h1-an-toan-tag`
- **mức**: P0
- **vị trí**: `ops/specs/wp1796-r1.md`:41 (mục H1)
- **mô tả**: Nới lỏng H1 bằng cách kiểm tra `refs/tags/luu-tru/*` (qua `git for-each-ref`) mở ra lỗ hổng lớn. Dù `refs/remotes/origin/*` ở bản cũ cũng là bộ đệm cục bộ, nhưng nó chỉ được git tự động cập nhật khi có thao tác mạng (`git push` hoặc `fetch`). Với `refs/tags/luu-tru/*`, đây là tag cục bộ; một phiên executor hoàn toàn có thể chạy `git tag luu-tru/ops/wp...` ở máy nội bộ rồi chạy `kiem-dong-wp`. Lệnh kiểm tra sẽ vượt qua (rc 0) mà không cần commit rút hạn được đẩy lên máy chủ. Lease trên máy chủ sẽ vĩnh viễn không được nhả vì luồng `ops-publish-lease` chưa từng được kích hoạt.
- **bằng chứng**: Chạy bản vá thử `packet_loop_ban_va_thu.py` với đầu vào chuẩn trả rc 0. Mã vá dùng `for-each-ref` với `refs/tags/luu-tru/`, lệnh này sẽ đọc tag cục bộ trên máy mà không xác minh tính đồng bộ với remote.
- **đề xuất sửa**: Cần đổi luật kiểm tra hoặc bổ sung bước kiểm chứng tag đó có tồn tại trên `origin` thông qua lệnh `git ls-remote` (nếu chạy online), hoặc nếu chạy offline thì đòi hỏi phải có bằng chứng từ action (vd. URL log workflow). Nếu chấp nhận rủi ro offline này vì coi executor là đáng tin, phải ghi rõ cảnh báo trong đặc tả.

## wp1796-f2: Lệnh trong SKILL thiếu cờ bắt buộc
- **class_slug**: `h3-cli-khong-khop`
- **mức**: P1
- **vị trí**: `ops/specs/wp1796-r1.md`:43-44 (mục H3)
- **mô tả**: H3 hứa ghi lệnh cụ thể vào `land-packets/SKILL.md` nhưng các lệnh này không khớp với CLI hiện tại. Lệnh `don_rac.py nhanh --packet --dot 1` thiếu cờ `--ban-ghi-m8` (cờ này bắt buộc khi dùng `--packet`). Lệnh `kiem-dong-wp --bien-nhan-don hai lần` thiếu các cờ bắt buộc `--bien-ban` và `--lease`.
- **bằng chứng**: Chạy `python3 ops/don_rac.py nhanh --help` xuất ra `--ban-ghi-m8 BAN_GHI_M8 URL comment bản ghi M8 (bắt buộc khi có --packet)`. Chạy `python3 .claude/dev/packet_loop.py kiem-dong-wp --help` đòi hỏi `--bien-ban` và `--lease`.
- **đề xuất sửa**: Sửa lại chuỗi lệnh trong H3 cho đúng CLI: `don_rac.py nhanh --packet --ban-ghi-m8 <URL> --dot 1` và `kiem-dong-wp --bien-ban <tệp> --lease <tệp> --bien-nhan-don <tệp 1> --bien-nhan-don <tệp 2>`.

## wp1796-f3: N2 phụ thuộc tệp ngoài kho
- **class_slug**: `n2-phu-thuoc-ngoai`
- **mức**: P2
- **vị trí**: `ops/specs/wp1796-r1.md`:54 (mục N2)
- **mô tả**: N2 yêu cầu `kiem-dong-wp` cho #1790 đạt rc 0 với "đầu vào ở §2". Tuy nhiên, các đầu vào này (biên bản M8, lease rút hạn, 2 biên nhận) không nằm trong cây thư mục `tra-luat` ở bất kỳ nhánh hay tag nào, mà là các tệp cung cấp bên ngoài (qua thư mục `/vao/`). Do đó không thể tái lập N2 hoàn toàn từ mã nguồn trong kho mà cần chuẩn bị môi trường trước.
- **bằng chứng**: Kiểm tra tag `luu-tru` và lịch sử commit không chứa các tệp JSON/YAML biên bản cần thiết để cung cấp cho cờ của lệnh.
- **đề xuất sửa**: Nêu rõ trong tiêu chí N2 rằng đầu vào kiểm tra phải được tạo giả lập (dummy) hoặc tái lập từ dữ liệu ngoài kho (được cung cấp riêng).

## wp1796-f4: Dung sai thời gian khá rộng
- **class_slug**: `h2-tran-dung-sai`
- **mức**: P3
- **vị trí**: `ops/specs/wp1796-r1.md`:42 (mục H2)
- **mô tả**: Đặc tả H2 cho phép `han_sau <= luc_commit + 30 phút`. Theo phép đo 4 commit rút hạn trước đây, độ lệch chỉ từ +8 đến +12 phút. Mặc dù trần 30 phút giúp bao phủ khoảng thời gian chạy của workflow `ops-publish-lease`, nó hơi rộng so với tiền lệ và có thể mở một cửa sổ nhỏ cho lease vẫn "được coi là nhả" nhưng lại còn hạn sống thêm 30 phút. 
- **bằng chứng**: Chênh hạn: `ebb05a8` (+11.9m), `1f0668a` (+11.9m), `4c3a973` (+8.0m), `daa36f5` (+8.0m).
- **đề xuất sửa**: Giữ nguyên cũng được, nhưng có thể cân nhắc giảm trần xuống +15 hoặc +20 phút để chặt chẽ hơn với thực tế.

## Phép đo đã chạy
- Tính chênh lệch thời gian của 4 commit so với `lease_expires_at_utc` / `han_moi_utc` từ mã nguồn: kết quả khớp chính xác +12, +12, +8, +8 phút.
- Xác nhận commit `4c3a973` chỉ tồn tại ở tag `luu-tru/ops/wp1790-g1-lease` (không có trong branch `-r`).
- Chạy `kiem-dong-wp` (mã nguyên bản) trên đầu vào của #1790: kết quả rc 12, lỗi "nha_lease không phải commit nhả lease wp1790-r1-g1-claude".
- Chạy `kiem-dong-wp` (với mã vá từ thư mục `/vao/`) trên đầu vào của #1790: kết quả rc 0, in "ĐÓNG ĐƯỢC WP wp1790".
- Đo line number của `_d5_nha_that`: dòng 4206-4222 trong `.claude/dev/packet_loop.py`.
- Patch thủ công các mutation của H1 vào `ops/don_rac_test.py` và chạy thử: xác nhận các đột biến "bỏ tag luu-tru", "nhận mọi tag", "bỏ dung sai", "bỏ trần dung sai" đều làm ca đích tương ứng chuyển màu đỏ như dự kiến (N1 đạt nếu được code đúng theo bản vá).
