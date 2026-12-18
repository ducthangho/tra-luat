# Quyết định diễn giải E3/E5 — nhãn not_applicable trong M3 của #1748 r7

quyet_dinh_id: wp1748-r7-not-applicable
nguoi_quyet: ducthangho (chủ kho)
ap_cho: wp1748 r7/g7, đặc tả `ops/specs/wp1748-r7.md` SHA-256 8b107bc3beda4b001494fbdee70d6fc0f673f7f313acb8284687bfa7cbd4d9e1
khong_ap_cho: mọi revision, generation, SHA, packet khác
thay_cho: quyết định wp1748-r6-skip-nen-tang (f6f340f9…cfab0) và quyết định M3(a.1) r6 (5e6d9729…30e) — cả hai chỉ áp r6
het_hieu_luc: cùng ngoại lệ closure r7 (2027-01-15T00:00:00Z), hoặc khi đặc tả r7 bị thu hồi hay đổi một byte

## Vì sao

M3 r6 không xanh (#1748 comment 7850780556). ADR-0060 M3(a.1) không áp cho lượt r7 vì gắn với suất r6 đã tiêu. ADR-0060 M3(a)
coi ca bắt buộc `skipped` là không xanh, trong khi mã B và T có nhánh skip theo nền tảng; ca POSIX bị skip trên Windows được đo ở
POSIX và ngược lại.

## Quyết định

1. **13 ID của B trên Windows** (danh sách trong manifest harness r7, như r6): `not_applicable` khi lần gọi gốc failed đúng chẩn đoán
   `unsupported native operating system`.
2. **Quy tắc cặp chéo.** Một cặp (SHA, ID, nền P) có kết quả gốc `skipped` được ghi `not_applicable`, không làm M3(a) không xanh,
   khi và chỉ khi đủ cả bốn:
   a. ID nằm trong danh sách niêm phong của nền P trong manifest harness r7, kèm tệp:dòng của nhánh nền tảng và lý do nguyên văn;
   b. lý do skip đo được khớp **nguyên văn** lý do niêm phong (và cùng loại cause, theo cách đếm của `_legacy_main`);
   c. cùng SHA, cùng ID, trên nền **kia**, kết quả gốc là `passed` hoặc `failed`;
   d. B và T có cùng nhánh nền tảng cho ID ấy.
3. **Ba ID trước đây thuộc M3(a.1)** (`r812_nguoi_giu_dau_cheo_nguoc`, `r812_r6_receipt_native`,
   `bien_nhan_sha256_root_xuong_dong_dem_MOT`) vào danh sách cặp chéo trên Windows, với điều kiện **bổ sung**: các bước kịch bản
   và đột biến như r6 (`scen_steps`) phải chạy, và trạng thái nghĩa vụ theo bảng của ADR-0060 M3(a.1) (dùng làm tiêu chí, không dùng
   làm căn cứ áp dụng) phải `dat` trên cả hai nền. Thiếu ⇒ giữ `skipped`.
4. **Không mở rộng sau duyệt.** Danh sách sinh theo đặc tả r7 mục 5.1 (C), niêm phong trong harness, chủ kho duyệt cùng băm manifest.
   Ca skip vì môi trường (mạng, gói, quyền) **không** vào danh sách; harness r7 phải khử nguyên nhân (nhóm A, B, D của MCR-1642-33).
5. Mọi điều khác của ADR-0060 M3(a)–(c) và của đặc tả r7 giữ nguyên.

## Lưu

Tệp `ops/specs/wp1748/dien-giai-e3e5-r7.md` trên nhánh `ops/**` kèm tag `luu-tru/*`, đăng nguyên văn lên Issue #1748, ghim SHA-256
của chính tệp này. Thiếu bước lưu thì quyết định không có hiệu lực.
