ket_luan: approve

## Phân loại Finding (ADR-0060, ADR-0068)

| ID | Class Slug | Mức | Trạng thái |
|---|---|---|---|
| F01 | `security-logic-flaw` | P0 | Đã vá |
| F02 | `error-handling-network` | P1 | Đã vá |

## Các Finding đã giải quyết (ĐỐI CHIẾU LƯỢT TRƯỚC)

**ID**: F01
**Class Slug**: `security-logic-flaw`
**Mức**: P0
**Tệp:dòng**: `.claude/dev/packet_loop.py:4248`
**Trạng thái**: ĐÃ VÁ THẬT
**Mô tả**: Ở lượt 1, lỗi cho phép kẻ tấn công kéo dài lease vô hạn bằng cách giả mạo committer date về tương lai (đánh lừa `han_sau <= luc_commit`). Lượt 2, mã đã thêm `han_sau <= datetime.now(timezone.utc)`. Điều kiện này vô hiệu hóa giờ tương lai vì lúc đo `datetime.now()` là hiện tại, nên `han_sau` (tương lai) sẽ lớn hơn `now`, làm cổng chặn ngay lập tức. Điều kiện `han_sau <= now` không chặn oan quy trình thật, vì `kiem-dong-wp` thực tế chạy ở đợt 2 khi lease ĐÃ hết hạn, lúc đó `han_sau` nằm ở quá khứ nên qua cổng an toàn.
**Bằng chứng**: Chạy tự kiểm (ca `c21m_gio_commit_gia_tuong_lai_bi_chan` PASS không chập chờn sau 5 lần). Ca `c21o_tang_han_lease_da_het_bi_chan` đo chuẩn xác việc đẩy hạn lùi về sau (vẫn trong quá khứ) chứng minh cần cả 2 chốt cùng hoạt động.
**Đề xuất**: Giữ nguyên giải pháp. (Không yêu cầu thêm).

**ID**: F02
**Class Slug**: `error-handling-network`
**Mức**: P1
**Tệp:dòng**: `.claude/dev/packet_loop.py:4214`
**Trạng thái**: ĐÃ VÁ THẬT
**Mô tả**: Ở lượt 1, `ls-remote` lỗi mạng làm cổng cản nhưng báo chung chung là "không phải commit nhả". Lượt 2 tách rành mạch mã trạng thái: nếu `ls-remote` exit != 0, hàm trả về `None`, và báo lỗi cụ thể `KHÔNG ĐO ĐƯỢC máy chủ có giữ nha_lease không (git/ls-remote lỗi)`. Lý lẽ GIỮ fail-close hoàn toàn khớp đặc tả §4 H1: thiếu mạng đồng nghĩa không có bằng chứng dương (không thể chứng minh commit nằm trên máy chủ), do đó phải fail-close chặn cửa để tránh rủi ro giả ref cục bộ. Không tìm thấy góc chết chặn oan (cả tag có chú thích, HEAD đều vượt bình thường hoặc pass qua nhanh thay thế).
**Bằng chứng**: Chạy `kiem-dong-wp` chặn đứng với rc=12 khi giả lập hỏng origin, xuất thông báo đúng lỗi `KHÔNG ĐO ĐƯỢC máy chủ...`. Khi có origin bare giả, xuất `ĐÓNG ĐƯỢC WP`.
**Đề xuất**: Giữ nguyên giải pháp. (Không yêu cầu thêm).

## Phép đo đã chạy

**A. don_rac_test.py (Kiểm định toàn bộ)**
```text
CA: 68/68 dat
DOT BIEN: 84/84 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
*(Chạy lặp 5 lần không chập chờn)*

**B. H1 / F02 - Lỗi mạng & Ref dị biệt**
- Dựng origin giả mô phỏng không kết nối mạng (trỏ hỏng):
`kiem-dong-wp` dừng với rc=12 và xuất: `THIẾU  D5 biên nhận [...] d2.json: KHÔNG ĐO ĐƯỢC máy chủ có giữ nha_lease không (git/ls-remote lỗi)`.
- Annotated Tags: `git for-each-ref` xuất tag object OID (`b024b72...`), khớp chuỗi `ls-remote` (`b024b72...`).
- Không chặn oan nhánh trùng tag, không chặn oan `HEAD`.

**C. H2 - Committer Date & Dung sai**
Đã kiểm chứng thủ công `c21m`, `c21k` (+8 phút vượt cổng), và `c21l` (+21 phút bị chặn do quá dung sai 20p). Không có bất đồng phép tính thời gian.

**D. Xác nhận mặt đột biến bộ test**
Các đột biến `cong_bo_het_han_luc_do` và `cong_ls_remote_loi_thanh_khong` giết đúng những ca c21m, c21n, c21o theo thiết kế.

**E. H3/H4 CLI**
Khớp CLI flag của `.claude/dev/packet_loop.py kiem-dong-wp` và `ops/don_rac.py nhanh / pr` với github actions. Lệnh quét `doctrine-scan --root .` trả về `sạch — đã quét 12 tệp, 0 chỗ chép doctrine`.

**F. N2 - kiem-dong-wp**
Dựng origin cục bộ bare cấp ref bù trừ mạng:
```text
D2b ĐẠT ops/land/pr1791-wp1790-provenance/danh-gia-gate-output-50465509270.txt@62f006cc6978945c1a99cbcf109c691323d22039
ĐÓNG ĐƯỢC WP wp1790 — merge 34fca4768309815e2b3aa69377334d342ab1bbc9
```

**G. Đối chiếu đặc tả §3-§5**
Write set 3 tệp.
`ruff check --select F`: 3 lỗi `F841`, delta = 0 so với HEAD ở commit base. (Trần ADR-0053 đạt chuẩn).
