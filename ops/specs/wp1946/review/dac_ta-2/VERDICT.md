Reviewed spec: 378b6a3048d0a3ec14d370b366375cf28fb7b26af2de2d52843632da7e36e562

# Review độc lập wp1946 r2 — dac_ta/2

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `ops/specs/wp1946/review/dac_ta-1/VERDICT.md:37–57`, SHA `2c96a942951c7e8661d3ca10099b168041378e3a`.

Quy ước S = `ops/specs/wp1946-r2.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1946.patch`, K = `.claude/dev/packet_loop.py`. Chuỗi bốn chữ số ghi rc của t136/222/231/235 theo thứ tự base/nháp.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 · `dinh-danh-helper-https` | **VÁ HỜ** | Lần đầu trả đường tương đối cho `1111/1111` trên cả mười máy. Git liên kết, lần đầu trả đường chưa giải cho `1000/1000`. Hai phản chứng cũ đã đóng. Tuy nhiên M1 vẫn tiêu thụ lần gọi đầu của các lệnh bên ngoài, còn ba phản chứng `1111/0000` dưới đây. |

**Đóng 0/1 lớp. Còn một P2, ba biểu hiện cùng cơ chế.**

## 2. Đối tượng và môi trường

- Kho `ducthangho/tra-luat`, HEAD detached `c3cc353e9c249807f12f7741883c4bcf1ba86ef8`.
- Tree `0b6f2077ac5fde77960e651f12c48d659b4be296`.
- Base `dfe55b83c7556d3698198184fbec92e4e54749e1`.
- Blob đặc tả `8846c7ca17ebe5b8796c29797c88121a02b275f2`. SHA-256 blob và checkout khớp đề, rc=0.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `36ceee7b`. Model và effort phục vụ `KHONG_DO_DUOC`. Executor dự kiến Claude.
- Linux x86_64, Python 3.13.18, Git 2.43.0, sandbox `workspace-write`. Checkout chỉ đọc, thử nghiệm ngoại tuyến trong `/tmp`. Chưa có ứng viên mã.

## 3. Bảng nghiệm thu tự đo

`git apply --check` và `git apply` rc=0 trên bản sao. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. `unshare -m true` rc=1, dùng Git chuyển tiếp và điều chỉnh đường dẫn trên bản sao theo S:53. Không tính việc gỡ mô phỏng là phản chứng.

| Mục | Kết quả |
|---|---|
| A1 | **passed** trên nháp. Năm ca base rc=1 đúng nguyên nhân TLS. Sáu ca nháp rc=0, từng ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **passed** trên mười máy quy định. 54 biến thể gồm đối chứng × 10 máy, 540/540 cặp khớp, 4.320 lượt chạy riêng. **failed** khi mở rộng kiểm bất biến M1, xem F01. |
| A3 | **passed**. Mười lăm đột biến đều rc=1 đúng chốt trên cả container và ELF. Hai đối chứng rc=0. |
| A4 | **passed**. AST và so thân hàm rc=0. Bốn ca chỉ đổi lời gọi, t139 nguyên vẹn. Ngoài M1/t314 chỉ t256/257/310, gồm `getattr` tại T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. Đếm đăng ký 352→353 ID duy nhất, không mất ca. |
| A6 | **passed** trên bản sao. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `ops/bash_nen.py quet` đều rc=0. Một tệp +82/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, ba probe. |
| A7 | **not_run** Windows native. t193 rc=0 hai bên. K6 cô lập với 353 ID trả 0 khi toàn passed, 12 khi 13 skipped. |
| A8 | **not_run** CI. Có đường dispatch đúng SHA. Phân biệt checkout PR tổng hợp với head. `.github/workflows/ci.yml:25–43,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

Lượt `bash_nen.py quet` đầu rc=2 vì bản sao thiếu hai ảnh chụp đóng băng. Đã dựng lại index và đủ tệp Python từ base, chạy lại rc=0.

## 4. Finding

### F01 · P2 · `dinh-danh-helper-https`

S:31–42,49,58,84. P:76–78,1777–1783,1845–1855. D:16–23,31–37,125–127.

M1 đã bỏ lời gọi sản phẩm trước phép đo. Tuy nhiên, ba lệnh dò vẫn chạy trước sản phẩm. Khi lệnh có trạng thái giữa các lần chạy, sản phẩm mất quan sát đầu tiên. Nạp mô-đun Python mới không khôi phục trạng thái ấy. Kết luận không mất độ phủ tại S:40 vẫn sai.

**Phản chứng đã chạy.** Dựng Git chuyển tiếp với helper ELF, và máy helper script có `ldd` đo được libcurl thật. Mỗi ca bắt đầu trong thư mục riêng. Riêng lệnh đang thử, thêm `/usr/bin/mkdir .cache-git 2>/dev/null && echo 'initializing git cache' >&2` trước khi chuyển tiếp. Chỉ lần đầu có cảnh báo. Giữ nguyên stdout và rc của lệnh.

Sản phẩm nguyên vẹn đo GnuTLS 3.8.3 cả hai lần, rc=0. Đột biến riêng từng điều kiện thất bại bằng cách thêm `or p.stderr`, hoặc `or linked.stderr` cho `ldd`.

| Lệnh và vị trí | Nguyên vẹn | Đột biến |
|---|---|---|
| `version --build-options`, P:1848 | `0000/0000` | `1111/0000` |
| `--exec-path`, P:1778 | `0000/0000` | `1111/0000` |
| `ldd`, P:1782 | `0000/0000` | `1111/0000` |

Cả ba tái hiện trên máy script đo được. Hai lệnh Git tái hiện thêm trên ELF. Với đột biến P:1848, cả sáu ca nháp rc=0, t139 giết 104/107, t314 in `container bọc helper=False`, sản phẩm rc=0.

**Vá cả lớp.** Để sản phẩm thực hiện lượt đo đầu tiên. Chỉ xét sáu điều kiện độc lập sau khi phép đo Linux thật trả `None` cho đúng Git. Dời phép dò riêng của t314 xuống sau phép đo. Bổ sung ba ca có cảnh báo lần đầu vào A2, khởi tạo lại trạng thái cho từng vế.

Bản thử trên scratch khôi phục `1111/1111` cho cả ba phản chứng, đối chứng `0000/0000`. Sáu ca container vẫn rc=0, catalog 107/104/3/0.

## 5. BẢNG LỚP

Nguồn chung dac_ta/2, SHA đầu báo cáo. Đã đối chiếu cả bảy verdict wp1936 và wp1942 được giao.

| class_slug | Kết quả và phép kiểm |
|---|---|
| `dinh-danh-helper-https` | F01 mở P2. Kiểm đóng theo mục 4. |
| `mat-phu-ho-so-tls-that` | Sáu vế đạt trên container, `ldd` rc=1, sản phẩm trả 12 qua ba lượt. Chưa tìm thấy máy ổn định đủ sáu vế mà trả 0. Hai máy U+00A0 và CR của `wp1942-dac_ta-3.md:54–72` cho `1111/1111` với regex hẹp, bỏ Linux hoặc chuyển exec-path. |
| `phan-nhanh-tls-may` | Mô phỏng bằng mã Windows thật giữ Schannel 10.0.20348 và OpenSSL 3.2.3, mở DLL 1/1. Thiếu TLS trên Windows/Darwin đều 12/12. |
| `uu-tien-tls-build-options` | Bỏ từng backend trên script khai đúng tên, kể cả GnuTLS sau CR, đều `1111/1111`. |
| `kieu-va-bam-ho-so` | ELF khớp MappingProxyType `1001`, float `1111`, proxy `1100`, image `0110`, audit `0001`. |
| `ho-so-bi-sua-tai-cho` | A3 bắt sửa tại chỗ và sao chép hai nhánh. |
| `windows-skip-k6` | S:63 giữ skipped và dự liệu miễn đúng SHA. |
| `catalog-va-tap-id` | Sạch A1/A4. |
| `write-set-va-tham-quyen` | Sạch về phạm vi và kích thước. |
| `gate-tinh` | Sạch A6. |
| `ci-va-neo-sha` | A8 đo được qua dispatch. |
| `tach-packet-va-lich-su` | Ba lớp kế thừa đúng cấu trúc Q3. |

## 6. Phân loại và giới hạn

- Windows **required**. ADR-0060:43–53 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0 tại P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:89–90.
- F01 đạt lần thứ tư quy đổi. Cần `xet_lai_cach_lam` mới neo lượt này. Chốt lặp ID trên đường state vẫn ưu tiên nếu áp dụng. ADR-0069:60–76. Chưa chạm lần thứ năm hoặc hai chuyển tiếp liên tiếp dưới 50%.
- Chưa kiểm Windows native, macOS thật, toàn suite, CI, sổ Issue và authority trực tuyến. t314 trên Python 3.12.3 Linux rc=0.

`kiem-verdict --truoc` rc=0. Dọn scratch rc=0. HEAD, tree, diff, index và danh sách untracked không đổi tại hai mốc. `.codex/` ignored có sẵn.

```json
{
  "schema":"verdict_lop.v1",
  "packet_id":"wp1946",
  "loai":"dac_ta",
  "luot":2,
  "doi_tuong":"378b6a3048d0a3ec14d370b366375cf28fb7b26af2de2d52843632da7e36e562",
  "luc":"2026-12-26T13:14:55Z",
  "reviewer":{"provider":"openai_codex","model_family":"openai"},
  "nguon":"stdout của lượt dac_ta/2",
  "ket_luan":"changes_requested",
  "findings":[{"id":"F01","class_slug":"dinh-danh-helper-https","muc":"P2"}],
  "bang_lop":[{"class_slug":"dinh-danh-helper-https","finding_ids":["F01"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"}],
  "doi_chieu":[{"finding_id_truoc":"F01","class_slug":"dinh-danh-helper-https","nhan":"VÁ HỜ","bang_chung":"Hai phản chứng cũ đã khớp 1111/1111 và 1000/1000. M1 vẫn gọi Git và ldd trước sản phẩm. Khi chỉ lần đầu ghi cảnh báo, ba đột biến tại ops/lease_publish.py:1778,1782,1848 đều cho 1111/0000 trên script đo được GnuTLS 3.8.3. Dời phép dò ra sau khôi phục 1111/1111."}]
}
```

KET_LUAN: changes_requested
