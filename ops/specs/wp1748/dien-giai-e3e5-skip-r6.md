# Quyết định diễn giải E3/E5 — ca skip theo thiết kế nền tảng trong M3 của #1748 r6

quyet_dinh_id: wp1748-r6-skip-nen-tang
nguoi_quyet: ducthangho (chủ kho)
ap_cho: wp1748 r6/g6, đặc tả SHA-256 018925b4521926b106144cbd42a138f343661924bff014903b6b4b057d0c0416
khong_ap_cho: mọi revision, generation, SHA, packet khác
het_hieu_luc: cùng ngoại lệ closure r6 (2026-12-31T00:00:00Z), hoặc khi đặc tả r6 bị thu hồi

## Vì sao

ADR-0060 M3(a): ca bắt buộc bị `skipped` thì không xanh. r6 mục 4 chỉ cho nhãn `not_applicable` trên Windows. Đo tĩnh trên
mã B và T (hai SHA giống nhau ở các chỗ này), các ca tự trả skip theo nhánh nền tảng:

| Nền | Tệp | Số ID | Ví dụ lý do nguyên văn |
|---|---|---|---|
| Windows | launcher_test.py | 99 (80 `if LA_WINDOWS`, 17 `platform.system() != 'Linux'`, 2 `os.name == 'nt'`) | `BO QUA shell POSIX` (54), `can /proc cua Linux` (6) |
| Windows | packet_loop_test.py | 3 ID của M3(a.1), cộng 13 ID chỉ có ở B (đã có trong `not_applicable`) | |
| POSIX | packet_loop_test.py | 38 (37 `wp1342_native_*`, `luong_canonical_chay_that`) | `ca native Windows (kernel32) — nền Linux không đo, KHÔNG tính đạt` |
| POSIX | launcher_test.py | 2 (`t62_…`, `r484_g4_windows_sid_alias_identity`) | `fixture nay danh cho Windows; ban POSIX la t63 …` |

Giữ nguyên chữ của M3(a), lượt M3 chắc chắn ra không xanh trên cả hai nền, ở cả B lẫn T, bất kể mã T đúng hay sai.
Khi ấy suất M3 duy nhất không đo được điều nó sinh ra để đo.

## Quyết định

1. **Quy tắc cặp chéo.** Một cặp (SHA, ID, nền P) có kết quả gốc `skipped` được ghi nhãn `not_applicable`, và không làm
   M3(a) không xanh, khi và chỉ khi đủ cả bốn điều:
   a. ID nằm trong danh sách niêm phong của nền P trong manifest harness, kèm tệp:dòng của nhánh nền tảng và lý do nguyên văn;
   b. lý do skip đo được khớp **nguyên văn** lý do niêm phong (cause `OSError` với packet_loop, theo cách đếm của `_legacy_main`);
   c. cùng SHA, cùng ID, trên nền **kia**, kết quả gốc là `passed` hoặc `failed` (tức ca đã thực sự chạy ở nền kia). Nếu nền
      kia cũng `skipped`, `not_run` hoặc `not_applicable` thì điều kiện không đạt;
   d. B và T có cùng nhánh nền tảng cho ID ấy (danh sách niêm phong giống nhau ở hai SHA, trừ 13 ID chỉ có ở B).
   ID nào ngoài danh sách niêm phong mà `skipped` thì vẫn làm M3 không xanh. Kết quả của nền kia vẫn chịu M3(b), M3(c) như mọi ID.
2. **Mở rộng nhãn sang POSIX.** Đoạn "`not_applicable` chỉ được dùng trên Windows" của r6 mục 4 được đọc là: dùng trên cả hai nền,
   nhưng chỉ theo quy tắc ở mục 1. 13 ID của B trên Windows giữ quy tắc cũ (failed đúng chẩn đoán `unsupported native operating system`).
3. **Không đổi.** Ba ID của M3(a.1) giữ nguyên nghĩa vụ và cách ghi của ADR. Mọi điều khác của r6 (mốc, suất, ngân sách,
   cách ly, niêm phong, nghiệm thu, review mã T) giữ nguyên. Dispatcher không được tự thêm ID vào danh sách sau khi chủ kho duyệt
   băm manifest harness.
4. **Danh sách** do Dispatcher sinh từ mã của chính B và T bằng phân tích tĩnh có kiểm lại, ghi vào `config.json` của harness;
   chủ kho duyệt cùng lúc với băm manifest harness (r6 mục 5.5).

## Lưu

Tệp `ops/specs/wp1748/dien-giai-e3e5-skip-r6.md` trên một nhánh `ops/**` kèm tag `luu-tru/*`, đăng nguyên văn lên Issue #1748,
ghim SHA-256 của chính tệp này. Thiếu bước lưu thì quyết định không có hiệu lực.
