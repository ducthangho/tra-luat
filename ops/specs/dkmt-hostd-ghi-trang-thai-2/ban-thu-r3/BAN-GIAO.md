# Bàn giao #1874, #1875, #1867

Chủ kho quyết ngày 24-12-2026: ba Issue này chuyển sang phiên "Tối ưu skill điều khiển Claude Code" (phiên đã làm PR #1883). Bàn giao không cấp quyền gì: chưa có lease, chưa băm nào của r3 được duyệt.

## Trạng thái

| Issue | Trạng thái |
|---|---|
| #1874 | r3 nháp, sha256 `b3674f934c4738fe5cc5e305ac491129cb7d86a6ca59f821736bd7a6cf277354`, tệp `ops/specs/dkmt-hostd-ghi-trang-thai-2-r3.md`. Chưa review, chưa đóng băng, chưa lease, chưa PR. Lời duyệt băm của r2 không áp cho r3 |
| #1875 | r3 nháp ở `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r3.md`, dựa trên #1874 r2 nên phải viết lại. Chưa review |
| #1867 | Phần A đã tách sang #1874 và #1875. Phần B (review an ninh sau merge cho #1844) chưa làm |

Với cả #1874 và #1875, r3 là bản đầy đủ cuối cùng được review theo `ADR-0069`; bản sau chỉ được khi thu hẹp. Ở #1875, lớp `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` xuất hiện thêm một lần nữa thì dừng cứng.

## Mã thử của #1874

Nền: master `c423bf06d88f3fbf4b915995f9545c6619d6cdbd`. Từ gốc kho: `git apply ma-thu.patch`. Bản vá không chứa ba tệp chạy trong `bin/`. Dựng lại bằng `scripts/build-release.sh`, rồi `--check` phải khớp `SHA256SUMS` trong bản vá (`src-5fcc43f53505`).

## Đã đo trên đúng bản mã này

| Phép đo | Kết quả |
|---|---|
| Linux: `cargo test` 10 lượt; ca supervisor 16 luồng 60 lượt | đạt hết |
| `test_dkmt.py`, 5 lượt; router | 1681/1681; 29/29 |
| Đột biến (`do/mut4.py`) | 257/257 bị bắt đúng ca |
| Hai `start` cùng lúc, 12 vòng | master để lại host mồ côi 12/12; bản thử 0/12 |
| Windows: cả bộ, 3 lượt | 52/53, 53/53, 53/53; ca đỏ thuộc `fileguard.rs` của #1873 |
| Windows: hai đột biến g16; `thu-tach-roi.py` | chỉ g16 đỏ; đạt hết, `stop` lâu nhất 8,1 giây |
| Windows: gọi trên cùng máy, so với Desktop Commander gọi thẳng | `ket-qua/windows-cung-may.txt`; đo trên bản dựng ngay trước bản cuối, mã Windows không đổi |

## Việc còn lại, theo thứ tự

1. Windows, chờ khoá máy rảnh: `nen-c423bf06-test.exe` 10 lượt, đếm số lượt đỏ của `a_stuck_direct_write_blocks_only_its_file`. Tới nay ca ấy đỏ 2/6 lượt trên Windows. Chưa chứng minh nó đỏ sẵn trên master.
2. Windows: `wp1874-r3-test.exe --skip a_stuck_direct_write` 10 lượt, mỗi lượt 52 đạt và 0 đỏ. Dựng lại hai tệp này bằng `do/wm9.py`; băm ở `ket-qua/win-test9.sha256`.
3. Master đã đi tiếp sau `c423bf06`; tới `9e72107` skill này chưa đổi. Đối chiếu lại trước khi review.
4. Review đặc tả r3 theo phân lớp.
5. Trình chủ kho: băm r3, 11 thay đổi hành vi ở §0.2, và trần 8 tệp, 2170 dòng (bản thử thêm 2082 dòng). Trần này chưa ai duyệt.
6. Quét lease trên mọi nhánh, cấp lease g1, rồi mới thi công.
7. Viết lại #1875 theo mục dưới.

## Còn tồn, đã ghi trong r3

- Hai `start` cùng lúc: lệnh thua chờ đủ 65 giây ở 2/12 vòng. Host thắng vẫn chạy.
- `py:dead_port` của `test_dkmt.py` đỏ một lần trên bản dựng trước, sau đó 5/5 xanh; chưa rõ nguyên nhân.
- Tệp `.lock.gd` sót lại làm mọi lệnh ghi lỗi (từ #1873). Chưa quyết có mở việc riêng không.
- Runner Windows của GitHub và máy ASUS chưa đo.

## #1875 r3 phải đổi gì

1. Dựa trên #1874 r3 và master mới; đo lại số dòng, ca, đột biến.
2. §2.2 dòng 3 coi trạng thái `Z` là đã thoát. Sai: `Z` chỉ nói về luồng chính. Phải kèm số luồng không quá 1.
3. §2.4, §2.5: dừng êm qua `stop_bridge` trước, chờ tới 21 giây; chỉ tắt cứng khi có `--force`.
4. "`start` không đụng tới tunnel" và ô T6 không còn đúng.
5. Luật từ chối của #1874 còn hai ca, nên T8 phải viết lại.
6. `write_set` thiếu 4 tệp `bin/`; đã có `dkmt-bin.yml` chạy test Rust.
7. Nhận thêm: `stop --force` chưa kiểm tiến trình đã hết; host chạy từ tệp đổi tên thì `stop`/`start` bỏ qua mà không báo.

## Script

`do/` giữ nguyên bản đã chạy nên ghi cứng đường dẫn của phiên cũ; phải sửa trước khi dùng. `phong.py` ghi vào khoá máy Windows: đổi session_id của khoá sang phiên đang chạy (`ADR-0059`). `dua.py` và `zombie.py` cần sẵn bản dựng để so. `thu-tach-roi.py` tự đứng được.
