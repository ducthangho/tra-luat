Reviewed spec: 738b9475ab4c4d72e218a88b179c46348ce99191ac5ba4ff4c1e736739fd57ec

# Review độc lập wp1942 r2 — dac_ta/2

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `ops/specs/wp1942/review/dac_ta-1/VERDICT.md:35–77`, SHA `afd6ec58967ccc8821c8321c39cb69ed0b772a3b`.

Quy ước S = `ops/specs/wp1942-r2.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1942.patch`, K = `.claude/dev/packet_loop.py`. Chuỗi bốn chữ số là rc của t136/222/231/235 theo thứ tự, hai vế là base/nháp.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | Bỏ từng OpenSSL, GnuTLS, mbedTLS trên script khai đúng tên đều `1111/1111`. Còn phản chứng script đo được dưới đây. |
| F02 | **ĐÃ VÁ THẬT** | Mô phỏng win32 với cả hai tên helper, giữ Schannel 10.0.20348 và OpenSSL 3.2.3, số lần mở DLL 1/1. Thiếu TLS trên Windows và Darwin đều 12/12. |
| F03 | **ĐÃ VÁ THẬT** | Sáu biến thể đổi Git, môi trường hoặc thư mục trên ELF đều `1111/1111`, gồm chuyển lệnh tại P:76. Exec-path lỗi, rỗng, tương đối đều không thế. |
| F04 | **ĐÃ VÁ THẬT** | Gán `image_os="unexpected"` tại chỗ làm t314 rc=1 trên script và ELF. Đối chứng rc=0. |
| F05 | **ĐÃ VÁ THẬT** | t193 rc=0 hai bên. K6 cô lập với 353 ID trả 0 khi toàn passed, 12 khi 13 skipped. S:57 đã quy định giữ skipped và xin miễn đúng SHA. |

**Đóng 4/5 lớp (80%). Còn một P2.**

## 2. Đối tượng và môi trường

- HEAD `31e708d82d1a06c3cd766f33ae5cf655638b252b`
- Tree `1f9b658a9f4a6e0d145800eeb774f968171240aa`
- Base `6ec7a668c2a098c23e52c28b4259efe579f83f30`
- Blob đặc tả `7b52fd83c786ba5f619e11a6ca6d5829b311837d`. SHA-256 blob và checkout khớp đề, rc=0.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `f12d7fe5`. Model và effort phục vụ chưa đo độc lập.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, sandbox `workspace-write`. Thử nghiệm ngoại tuyến trên bản sao `/tmp`.

## 3. Bảng nghiệm thu tự đo

`git apply` rc=0. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. Git container không khai TLS, helper script, `ldd` rc=1.

| Mục | Kết quả |
|---|---|
| A1 | **passed**. Năm ca base rc=1. Sáu ca nháp rc=0, mỗi ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **passed** trên năm máy quy định. 50 biến thể kể cả đối chứng × 5 máy, 250/250 cặp khớp. **failed** khi mở rộng theo M3, xem F01. |
| A3 | **passed**. 22/22 lượt đột biến rc=1 đúng chốt, hai đối chứng rc=0. |
| A4 | **passed**. AST và so byte rc=0. Bốn thân ca chỉ đổi lời gọi, t139 nguyên vẹn. Ngoài M1/t314 chỉ t256/257/310, gồm `getattr` T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. AST đếm 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Một tệp +69/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, ba probe. |
| A7 | **not_run** Windows native. Mô phỏng F02/F05 đạt. |
| A8 | **not_run** CI. Có đường dispatch đúng SHA. Phải phân biệt checkout PR tổng hợp với head. `.github/workflows/ci.yml:25–43,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

A2 đã đối chiếu `wp1936-ma-1.md:56–84`, `wp1936-ma-2.md:57–93`, `wp1936-ma-3.md:56–86`, `wp1936-ma-4.md:55–75`.

## 4. Finding

### F01 · P2 · `mat-phu-ho-so-tls-that`

S:22,30–33,37–43,47–53,75. P:1777–1793,1850–1855. D:25–31,95–103,112–114.

M1 vẫn dùng `None` của chính phép đo đang kiểm để quyết định thế trên Linux có script và Git không khai TLS. M3 thừa nhận script đo được, nhưng A2 thiếu cấu hình đó.

**Phản chứng đã chạy.** Dựng Git chuyển tiếp có helper script. Mô phỏng riêng kết quả `ldd` thành công với `libcurl-gnutls.so.4` trỏ thư viện thật. Sản phẩm đo GnuTLS 3.8.3. Thu hẹp regex tại P:1784 từ `libcurl\S*` thành `libcurl\.so\S*`.

| Cấu hình | Base/nháp |
|---|---|
| Script đo được, nguyên vẹn | `0000/0000` |
| Script đo được, regex hỏng | `1111/0000` |
| ELF, regex hỏng | `1111/1111` |
| Script đo được, Linux luôn `None` | `1111/0000` |

Với regex hỏng, **cả sáu ca nháp rc=0**, t139 giết 104/107, t314 in sản phẩm rc=12. Fixture D:95 chỉ dùng `libcurl.so.4` nên bỏ lọt. Đây là mô phỏng khả năng đo của M3, chưa quan sát trên helper script thật.

**Vá cả lớp.** Chỉ cho phép thế khi phép kiểm độc lập xác nhận `ldd` không đọc được đúng helper script. Khi phép kiểm ấy thành công, giữ nguyên thất bại sản phẩm. Bổ sung máy thứ sáu vào A2, kiểm cả tên libcurl có hậu tố và đột biến Linux trả `None`. Bản thử trên scratch khôi phục `1111/1111` với regex hỏng, vẫn giữ sáu ca container rc=0.

**Lưu ý thi công.** D:15–17 còn lệch hợp đồng S:31. Dòng GnuTLS sau CR đơn bị bỏ sót, bỏ parser cho `1111/0000`. NSS, Schannel hoặc chỉ có `.exe` dạng script cũng bị thế. Dùng `splitlines()`, xử lý khai báo lạ thận trọng và chỉ nhận đúng tên helper Linux. Đây là điểm của nháp cần sửa khi thi công.

## 5. BẢNG LỚP

Nguồn chung dac_ta/2, SHA và băm đầu báo cáo.

| class_slug | Kết quả kiểm |
|---|---|
| mat-phu-ho-so-tls-that | F01 mở P2, phép đóng tại mục 4 |
| phan-nhanh-tls-may | F02 đóng, Linux/Windows/Darwin |
| dinh-danh-helper-https | F03 đóng về thiết kế, truy vấn độc lập |
| ho-so-bi-sua-tai-cho | F04 đóng, bản chụp và hai nhánh sao chép |
| windows-skip-k6 | F05 đóng, giữ nguyên kết quả bỏ qua |
| kieu-va-bam-ho-so | Sạch. MappingProxyType `1001`, float `1111`, proxy `1100`, image `0110`, audit `0001` hai bên |
| catalog-va-tap-id | Sạch A1/A4 |
| write-set-va-tham-quyen | Sạch |
| gate-tinh | Sạch A6 |
| ci-va-neo-sha | Đo được theo A8 |
| tach-packet-va-lich-su | Phù hợp cấu trúc Q3 |

## 6. Phân loại và giới hạn

- Windows **required** theo ADR-0060:43–53. Bước 1 không thuộc làn lưu trữ. Bước 2 khớp S:4, `sys.platform`, `subprocess`, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0, P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:82–83.
- F01 đạt lần thứ tư quy đổi. Cần mục sổ `xet_lai_cach_lam` mới neo dac_ta/2 trước khi tiếp tục. Lần thứ năm dừng cứng theo ADR-0069:60–76.
- Chưa kiểm trực tuyến sổ Issue, authority, toàn bộ lịch sử wp1936, Windows native, macOS, toàn suite và CI. Chưa có ứng viên mã.
- `kiem-verdict` rc=0. Dọn scratch rc=0. HEAD/tree, diff, index, untracked và ignored không đổi tại hai mốc quan sát.

```json
{
  "schema":"verdict_lop.v1",
  "packet_id":"wp1942",
  "loai":"dac_ta",
  "luot":2,
  "doi_tuong":"738b9475ab4c4d72e218a88b179c46348ce99191ac5ba4ff4c1e736739fd57ec",
  "luc":"2026-12-26T11:28:50Z",
  "reviewer":{"provider":"openai_codex","model_family":"openai"},
  "nguon":"stdout của lượt dac_ta/2",
  "ket_luan":"changes_requested",
  "findings":[
    {"id":"F01","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"}
  ],
  "bang_lop":[
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F01"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"phan-nhanh-tls-may","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"dinh-danh-helper-https","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"ho-so-bi-sua-tai-cho","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"windows-skip-k6","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null}
  ],
  "doi_chieu":[
    {"finding_id_truoc":"F01","class_slug":"mat-phu-ho-so-tls-that","nhan":"VÁ HỜ","bang_chung":"Bỏ từng backend đúng dòng LF cho 1111/1111. Script đo được qua ldd giả, thu hẹp regex P:1784 cho 1111/0000, t139 và t314 nháp rc=0."},
    {"finding_id_truoc":"F02","class_slug":"phan-nhanh-tls-may","nhan":"ĐÃ VÁ THẬT","bang_chung":"win32 mở DLL 1/1, giữ Schannel và OpenSSL. Thiếu TLS trên win32 và darwin đều 12/12."},
    {"finding_id_truoc":"F03","class_slug":"dinh-danh-helper-https","nhan":"ĐÃ VÁ THẬT","bang_chung":"Sáu cách chuyển Git, môi trường hoặc thư mục trên ELF đều 1111/1111. Exec-path lỗi, rỗng, tương đối đều không thế."},
    {"finding_id_truoc":"F04","class_slug":"ho-so-bi-sua-tai-cho","nhan":"ĐÃ VÁ THẬT","bang_chung":"Gán image_os tại chỗ làm t314 rc=1 trên script và ELF, đối chứng rc=0."},
    {"finding_id_truoc":"F05","class_slug":"windows-skip-k6","nhan":"ĐÃ VÁ THẬT","bang_chung":"t193 rc=0 hai bên. K6 giả lập 353 ID rc=0 khi toàn passed, rc=12 với 13 skipped. S:57 giữ skipped và yêu cầu miễn."}
  ]
}
```

KET_LUAN: changes_requested
