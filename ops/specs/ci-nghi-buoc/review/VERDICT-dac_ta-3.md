ket_luan: approve

doi_tuong_sha256:
- `ci-nghi-buoc-r3.md`: `0e7d0fa6a390e3c4432c8ad5d375e1745d6baf961b7d13ae81ff8d382b1123af`
- `ban-ma-r3.patch`: `2a5053a496479fac357514a539bf6c8ba52f1d6f5026dc6e42e30f379549501e` (khớp `ban_ma_sha256`)

Đo trước khi đọc và ngay trước khi kết luận, không đổi. Nền `d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e`. Lượt 3, lượt cuối, 31-12-2026, 13:43Z tới 13:51Z, máy cloud Linux, không có `actionlint`, `shellcheck`, `pwsh`.

Còn mở: 0 P0, 0 P1, 0 P2, 2 P3 (F15, F16). Cả hai là lời khai, không đụng bản vá. Hai phép đo của phiên soạn chưa xong khi kết luận (cuối tệp): approve này không thay cho A2 và A10.

## Bảng đóng

| Id | Trạng thái | Bằng chứng tự đo |
|---|---|---|
| F07 (P2) | đóng | Mục 8 điểm 7 khai T3: lượt PR dùng làm bằng chứng land có thể thiếu tới mười bước. Câu "Giữ nguyên" nêu T2 và T4, khớp `ADR-0072`. Điểm 3 nay có runner, catalog, trạng thái chung, manifest, package, khớp danh sách ở §10.1. Vế "release gate vẫn chạy" đúng: `release-check`, `release-verify`, `release-bundle` không mang `nghi`. Phần Windows của điểm 7: xem F15 |
| F12 (P3) | đóng | Chú thích dòng 148 nay là "luat nay khong ap cho push vao master"; hàm trả rỗng với `push` |
| F13 (P3) | đóng ở đặc tả và công cụ | A10 so theo tên ca, không so rc. Công cụ lưu log đầy đủ; bộ `lease` chạy hết mọi ca rồi in từng ca đỏ theo tên, nên phép so làm được. Số đo của `lease` còn chờ |
| F14 (P3) | đóng | Dòng `t56` dẫn sang điểm (a) mục 3. `doc-claims-check strict` và `eol-policy survey` không có `if:`; `kiem-re` chỉ chạy khi `che_do == duong_nhanh`. Lời mới đúng cả hai nhánh |

## Finding mới

### F15 · `khai-lech-protocol-thieu` · P3
**Chỗ:** mục 6, "CI Windows … không đổi"; mục 8, điểm 7, câu cuối "Lượt đủ mười bước dời sang `push`", và "Hệ quả".
**Lỗi:** với PR gắn nhãn `windows`, job `chuan-bi` thêm `windows-latest` vào ma trận, và `nghi` áp cho cả nhánh Windows ấy, vì mười điều kiện không phân biệt nền. Lượt `push` thì chỉ chạy Ubuntu. Vậy bước nghỉ ở nhánh Windows của PR không có lượt đủ nào sau merge bù lại.
**Bằng chứng:** biểu thức `outputs.os` và mười `if:` trong `ci.yml` đã vá; `ADR-0049` mục 1.
**Vì sao chỉ P3:** đường Windows đang dùng thật không đổi. Trong dữ liệu lượt chạy phiên soạn đã tải, 16 lượt có nhánh `gate (windows-latest)`: 15 lượt là `workflow_dispatch` (luôn `nghi` rỗng), 1 lượt là PR có nhãn. Bước nghỉ vẫn chỉ là bước mà PR không chạm phần nó kiểm. Điểm 7 đã khai việc thiếu bước ở lượt PR.
**Vá:** khi trình duyệt băm, nói thêm một câu: PR gắn nhãn `windows` cũng nghỉ bước trên nhánh Windows; muốn đủ thì gọi tay `ci.yml`. Không cần ra revision chỉ vì điểm này.

### F16 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** mục 5, "`master` lúc 13:50Z (3718d1d6d) chưa đổi tệp nào".
**Lỗi:** tệp đặc tả ghi lúc 13:43:08Z, nên không thể có số đo lúc 13:50Z. Lần fetch gần nhất của kho là 13:42:51Z.
**Nội dung vẫn đúng:** `git diff d5ed5b2e5 3718d1d6d` trên ba tệp ấy rỗng; `master` chỉ đổi `ops/don_rac_test.py`.
**Vá:** ghi giờ đúng nếu có revision sau. `luat_dung` đã buộc so lại `master` trước khi áp.

## Bảng lớp

| Lớp | Finding | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|
| `khai-lech-protocol-thieu` | F07, F15 | P2 đóng, còn P3 | Đối chiếu từng vế §10.1 với mục 8, cả hai nền |
| `loi-khai-rong-hon-phep-do` | F08, F12, F16 | F08, F12 đóng, còn P3 | Đối chiếu giờ và lời khai với tệp |
| `nghiem-thu-khong-do-duoc-bang-thieu` | F06, F13 | đóng | So tên ca đỏ |
| `ly-do-khong-khai-sai` | F09, F14 | đóng | `if:` của ba bước ở dòng `t56` |
| `bang-phu-thuoc-khai-thieu`, `bo-chon-tu-mien`, `goi-phat-hanh-theo-danh-sach-loai-tru`, `bang-chung-nghiem-thu-vang` | F01 tới F05, F10, F11 | đóng từ lượt 2 | r3 không đổi `ci.yml` lẫn ba bảng |

## Đã kiểm và đạt

- **Bản vá:** áp nguyên văn trên nền; ba tệp giống từng byte cây `/home/user/work/pt/kho`; numstat 39/11, 46/1, 207/55. So với r2 chỉ khác năm dòng như khai: hai ở `ci_duong_nhanh.py`, ba ở bộ test; `ci.yml` giống hệt.
- **Điều kiện viết lại:** cùng nghĩa. Chạy `phan_loai_nghi` của r2 và r3 trên 7.200 tổ hợp (8 sự kiện, 10 × 10 cặp nhánh gồm `None`, rỗng, sai hoa thường, thừa dấu cách, 9 diff): giá trị và lý do giống hệt. 18 tổ hợp cho giá trị khác rỗng, nên phép so không rỗng.
- **Neo đột biến:** áp thử hàm biến đổi của cả 790 đột biến: không neo nào hỏng hay trùng, mọi ca đích có thật, tệp Python sau đột biến đều biên dịch được. Đây là kiểm neo, không phải chạy ca.
- **Bốn neo đã sửa:** cả bốn bị giết ở mọi ca đích, đúng lý do. Ba cái `la_*` sửa đúng dòng 461 trong `phan_loai_launcher`; `bong_output_them_khoa_thu_bay` đỏ vì output thừa khoá.
- **25 đột biến `ng_*`:** 25 bị giết. Thêm 3 đột biến tự viết vào điều kiện mới (nhánh rỗng khớp rỗng, `and` thành `or`, cho `workflow_dispatch`): 3 bị giết.
- **Ca:** `t17`, `y09`, `y12`, `y13`, `y17`, `t110`, `t2151a`, `t2151b`, `t2151c`, `tng1`, `tng2`, `tng3`: rc 0.

## Chưa đo được

- Hai dòng còn "đang" ở `ket-qua-thu.md` khi kết luận: trọn 790 đột biến trên r3 (A2); nhóm `lease` trên cây cô lập và lượt `--bo ops/bash_nen.py` (A10). Phải xong và đạt trước khi trình duyệt băm; có đột biến sống hay ca chỉ đỏ trên cây cô lập ngoài bảng ngoại lệ thì approve này không còn hiệu lực.
- Các ca còn lại của bộ trên r3, và A5, không chạy lại ở lượt này; lượt 2 đã đo trên r2.
- Lời chủ kho lúc 20:33 và 20:34 (không gọi GitHub hay công cụ nhắn tin); số REST ở mục 1 và 4; A6 tới A9; Windows.
