Reviewed commit: 74856ed6155763889879787c58366a5cf47c9cb5

**Review đặc tả wp2020-r1, lượt 2 — approve.** Đóng cả ba lớp của lượt trước. Không phát hiện finding mới trong phạm vi đặc tả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 `84d68b21`, SHA-256 đặc tả `1a0b70f2633eb25807edc913244a2d0fb3a596eeb29302e00d992e29203faa82`.

- **S-01 · P2 · ĐÃ VÁ THẬT** — dòng 48–58, 72–73. B1–B5 đã xác định thứ tự. Chạy `m12c/d/g` xác nhận lọc chủ trước, sau đó `D8.app`, `D8.giu`, `D8.worktree`, `D8.nhieu_packet`. Đột biến đảo B3/B4 bị `m12g` bắt.
- **S-02 · P1 · ĐÃ VÁ THẬT** — dòng 67–75. Chạy lại ba phản chứng. Bỏ `bool(dang)` bị `m12e` bắt. Đổi `>1` thành `>2` bị `m12d` bắt. Tiêm rc 128 cho `symbolic-ref` trên worktree `unrelated` trùng SHA của packet 7 trả rc 3, không biên nhận, thư mục còn nguyên. Đối chứng HEAD rời một đầu hợp lệ, hai đầu khác chủ và liên kết mất thư mục đều đạt.
- **S-03 · P2 · ĐÃ VÁ THẬT** — dòng 34–35. Tự đếm năm verdict #1977. `suy-chu-so-huu-tu-tep-thua-huong` xuất hiện năm lượt, ba lớp khác mỗi lớp một lượt. Danh sách kế thừa và cách tính hai lần đúng Q3.

## Kết quả kiểm tra

1. **Danh tính.** HEAD đúng H, checkout sạch. SHA-256 đặc tả khớp `14e5d816253a5b215b93be86fbee54f765066f2704fb313497acf1c5a2558a04`. Diff so với base chỉ thêm ba tệp dưới `ops/specs/`.

2. **Hai lỗi gốc có thật.** Trên H, `may --packet 7 --ap-dung` gỡ worktree nhánh 8 và clone còn đúng một liên kết. Thư mục liên kết bên ngoài còn nhưng mất HEAD và index. Cùng phép thử trên nháp giữ được cả hai và metadata bên ngoài.

3. **B1–B5.** Các ca chung ref, SHA trùng, HEAD rời, clone lẫn nhánh, `.git` dạng tệp, liên kết mất thư mục và đường dẫn có dấu cách đều đạt. Worktree của kho chính đặt trong gốc clone được nháp nhận diện theo danh sách worktree chính, vẫn `se_lam` khi đúng chủ. Không đo thấy đường gỡ nhầm mới thuộc phạm vi đặc tả.

4. **Nghiệm thu.** 21/21 ca tập trung đạt, gồm năm ca mới. 11/11 đột biến bị giết đúng ca đích. Không neo hỏng. Ruff F sạch cả hai phía. Diff nháp hai tệp, +130/−3. Số đo công bố đúng.

5. **Phạm vi.** `write_set` đúng hai tệp, dưới cả trần sensitive cũ và mới. Điều kiện chờ nhả lease wp2003 phù hợp. Phần Không làm, kế thừa, ngân sách Q2–Q3 và D8 không có mâu thuẫn đã chứng minh.

6. **Windows.** H không thuộc M8, không khớp M3 bước 2, khớp bước 3 do toàn bộ diff thuộc `ops/specs/` ⇒ **`not_required`**. Với bản nháp thi công, bước 1 không khớp, **bước 2 khớp ⇒ `required`** vì `ops/don_rac_test.py:990,999` thêm `encoding=`. Dừng tại bước 2. Đây là quyết định reviewer theo dòng 81–82. M9 bắt buộc `full_mutant_audit` cho diff Python, không bắt buộc cho H.

7. **Săn thêm**
   - Tên chứa `worktree ` làm tăng số đếm — B3, `m12d` — **KHÔNG PHẢI LỖI**, đếm đầu dòng đúng.
   - Worktree của kho khác trong gốc clone bị gỡ — `lenh_may`, B3, `m12d` — **KHÔNG PHẢI LỖI**, được giữ hoặc bỏ qua theo B1.
   - Lỗi Git bị coi là HEAD rời — B1, `m12f`, tiêm rc 128 — **KHÔNG PHẢI LỖI**, dừng đúng mã.
   - Lịch sử lớp bị mất khi tách — Q3 và năm verdict #1977 — **KHÔNG PHẢI LỖI**.

## Bảng lớp

| class_slug | ID nguồn | Trạng thái | Mức mở |
|---|---|---|---|
| `thieu-thu-tu-chot-thu-muc` | S-01 | Đóng | — |
| `thieu-phan-chung-bien-d8` | S-02 | Đóng | — |
| `bo-lich-su-lop-ke-thua` | S-03 | Đóng | — |

**Không đo được:** lease wp2003 đang hoạt động và first-parent của `origin/master` vừa fetch. Ba OID ADR đều đạt phép kiểm tạo tệp và thuộc first-parent H. Không chạy toàn bộ suite theo yêu cầu.

Đã ghi `ket-qua.json` đúng vị trí. `kiem-verdict --truoc` hợp lệ, rc 0. Kho vẫn sạch.

KET_LUAN: approve
