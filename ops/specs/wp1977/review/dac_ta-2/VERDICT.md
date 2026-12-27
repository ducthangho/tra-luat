Reviewed commit: 4871f6c537067fea967a9824fbe9bbd9ea2c6f9e

**Yêu cầu sửa đặc tả r1.** Còn hai lớp P1 và một lớp P2 mở. Đã ghi [ket-qua.json](../runs/e455888a/ket-qua.json), kiểm `kiem-verdict --truoc` đạt rc 0.

### ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 tại `ac49f79f`, đối chiếu với bản nháp lượt 2.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S-01 | VÁ HỜ | Tách từ nhánh lease 7 và merge thường sau squash đều được bỏ qua. Đổi tên, sửa bia mộ hoặc squash lease vào đầu nhánh 8 vẫn khiến cả ba lệnh nhận nhầm. |
| S-02 | ĐÃ VÁ THẬT | `m12c` đạt. Worktree 8 chung ref, clone 8 trùng SHA và HEAD rời mơ hồ đều được bỏ qua. Đo thêm worktree 8 khác SHA cũng đạt. |

### Kết quả kiểm tra

1. **Danh tính đạt.** SHA-256 `20ba03bc57f67c22e53c16b40d9e5f57967d731b6af1b030b1f809f83601b76f`. Cha `fa8ba864` trùng master trên gương. Diff chỉ thêm `ops/specs/wp1977-r1.md`.

2. **Lỗi gốc có thật.** Gương 438 nhánh cho packet 219 nhận 436 nhánh theo luật cũ. Fixture xác nhận cả ba nơi gọi `don_rac.py:379,457,620` lên kế hoạch xử lý nhầm nhánh, PR và clone 8.

3. **B1–B6 chưa đủ.** B1, chốt nhánh chung B3–B4 và nhận diện checkout B5 đạt các ca đã đo. B2 còn S-01, B5 còn S-03. B6 chấp nhận bỏ sót an toàn.

4. **Nghiệm thu cần bổ sung.** 32/32 ca tập trung đạt, chạy riêng `n11` cũng đạt. 22/22 đột biến bị giết, không neo hỏng, Ruff F sạch cả hai nền. Gương dựng lại xác nhận 1488 từ 41 xuống 6 đúng tên và SHA, 1547 từ 337 xuống 1, 219 từ 443 xuống 0, 1923 và 1579 giữ 4 và 5. Gương gốc có 155 packet, 92 lượt nhận, 11 nhánh chung.

5. **Phạm vi.** Lease wp2003 giữ đúng hai tệp. Bản nháp áp sạch lên `d32c7f8f`, thêm 180 dòng trong hai tệp, dưới trần 6/450. Giữ D5 và lịch dọn phù hợp. Còn vi phạm D7, nguy cơ mất dữ liệu D8 và thiếu khai báo ngân sách.

6. **Windows `not_required`.** Diff H dừng M3 bước 3 vì chỉ Markdown. Diff thi công dự kiến không khớp bước 1–3, chốt bước 4 vì dùng Git qua hàm sẵn có, không thêm phụ thuộc nền tảng. M9 bắt buộc `full_mutant_audit` cho mã thi công.

7. **Săn thêm**
   - Fast-forward hoặc trùng master, B2 và fixture Git — **KHÔNG PHẢI LỖI**, bỏ sót an toàn.
   - Xoá hẳn lease, B2 và ba lệnh — **KHÔNG PHẢI LỖI**, không nhận.
   - Squash vào nhánh 8, đổi tên, sửa bia mộ, B2–B3 — **LỖI**, S-01.
   - Clone có worktree phụ thuộc, B5 và `neo_may_chu` — **LỖI**, S-03.

### Findings

**S-01 · P1 · `suy-chu-so-huu-tu-tep-thua-huong` · dòng 50–55, 74–77.** Nhánh có đặc tả 8 sửa bia mộ lease 7, đổi tên tệp hoặc squash lease 7 vào commit cuối đều cho `se_lam` với tag, xoá nhánh, đóng PR và dọn clone. Cần bằng chứng sở hữu độc lập với thao tác chạm tệp, giữ trường hợp mơ hồ và bổ sung phản chứng cho cả ba lệnh.

**S-03 · P1 · `go-clone-con-worktree-lien-ket` · dòng 58–60, 78–79.** Clone chỉ có nhánh 7 nhưng chứa gitdir của worktree rời tại SHA 8 bên ngoài. Đo được index của worktree nằm trong clone, chứa phiên bản khác tệp làm việc. Clone vẫn `se_lam`. Cần giữ clone còn worktree liên kết chưa xác minh được phép gỡ, kiểm cả dữ liệu staged riêng.

**S-04 · P2 · `thieu-khai-bao-tran-dung-som` · dòng 1–3, 102–104.** ADR-0069 đã land tại `60a72f9`. Q1 yêu cầu mọi đặc tả mới khai `tran_dung_som: ADR-0069`. Bản này thiếu dòng ấy và quy định hỏi chủ kho khi vượt trần trái Q3 nếu áp dụng. Bổ sung khai báo và đồng bộ ngân sách, đường dừng theo Q2–Q3.

### Bảng lớp — lượt 2, SHA nêu đầu

| Lớp | ID | Mở | Kiểm đóng lớp |
|---|---|---|---|
| suy-chu-so-huu-tu-tep-thua-huong | S-01 | P1 | Ba lệnh bỏ qua mọi phản chứng 8 |
| suy-chu-thu-muc-tu-ref-dung-chung | S-02 | Đóng | Checkout và SHA mơ hồ đã đạt |
| go-clone-con-worktree-lien-ket | S-03 | P1 | Giữ clone bảo toàn gitdir phụ thuộc |
| thieu-khai-bao-tran-dung-som | S-04 | P2 | Khai báo và ngân sách khớp Q1–Q3 |

**Chưa đo được** GitHub trực tiếp và mốc tối đa 6,1 giây. Lượt lạnh tại đây đạt khoảng 7,8 giây. Chỉ chạy test tập trung, dùng dry-run cho phản chứng dọn. Kho review vẫn sạch.

KET_LUAN: changes_requested
