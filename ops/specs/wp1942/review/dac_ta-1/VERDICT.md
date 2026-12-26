Reviewed spec: 83bbe09c04a1fdd25363c0ce95a15402048096f169f052fca0216bf71f0afaca

# Review độc lập wp1942 r1 — dac_ta/1

**changes_requested — 3 P2 và 2 P3 mở.** M1 khắc phục năm ca đỏ trong container nhưng vẫn che được lỗi sản phẩm trên máy vốn đo được TLS.

## 1. Đối tượng và môi trường

- HEAD `afd6ec58967ccc8821c8321c39cb69ed0b772a3b`
- Tree `cd27880488b6c77f2a3248e9ecf3e8eb3dd716e6`
- Base `6ec7a668c2a098c23e52c28b4259efe579f83f30`
- Blob đặc tả `be1f681c2afbbe9a6bdd465e1137e434d6ca89fd`. SHA-256 của blob và checkout khớp đề, rc=0. Diff với base chỉ thêm đặc tả.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `47effd68`. Model và effort phục vụ chưa đo độc lập.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, sandbox `workspace-write`. Checkout chỉ đọc, thử nghiệm ngoại tuyến trong `/tmp`.

Quy ước S = `ops/specs/wp1942-r1.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1942.patch`, K = `.claude/dev/packet_loop.py`.

## 2. Bảng nghiệm thu tự đo

Áp bản nháp bằng `git apply` rc=0. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. Git thật không khai TLS, helper HTTPS là script, `ldd` rc=1. Mô phỏng không bọc bằng Git chuyển tiếp và liên kết tới ELF thật đo được GnuTLS 3.8.3.

| Mục | Kết quả |
|---|---|
| A1 | **passed** trên nháp. Năm ca base rc=1 đúng nguyên nhân. Sáu ca nháp rc=0, từng ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **failed** khi mở rộng phản chứng. 54 biến thể ELF gồm đối chứng, 48 khớp, 6 lệch. Nguyên vẹn `0000/0000`, Linux luôn `None` `1111/1111`. Chi tiết F01, F03. |
| A3 | **passed** theo danh sách. Cả bảy đột biến rc=1 trên cả script lẫn ELF, đối chứng rc=0. Ngoài danh sách còn F04. |
| A4 | **passed**. AST và so byte rc=0. Chỉ bốn thân ca đổi lời gọi, t139 nguyên vẹn. Ngoài M1/t314 chỉ t256/257/310, gồm `getattr` T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. AST xác nhận 352→353 ID duy nhất, không mất ca. |
| A6 | **passed** trên bản sao. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Một tệp +48/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, 3 probe. |
| A7 | **not_run** Windows native. Mô phỏng phát hiện F02, F05. |
| A8 | **not_run** CI. Workflow đo được qua dispatch đúng SHA, cần phân biệt checkout PR tổng hợp và head. `.github/workflows/ci.yml:25–42,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

## 3. Findings

### F01 · P2 · `mat-phu-ho-so-tls-that`

S:22,30–32,41,64. P:1850–1855. D:21,79–93.

Helper script vẫn có thể đi cùng Git khai TLS. Khi parser hỏng, M1 coi `None` là căn cứ thế TLS. M3 cho phép sai khác khi sản phẩm trả 12.

Git giả khai `GnuTLS: GnuTLS 3.6.2`, helper script, đối chứng hai bên xanh. Bỏ `GnuTLS:` tại P:1851 khiến bốn ca base rc=1, **cả sáu ca nháp rc=0**, kể cả t139 104/107 và t314. mbedTLS tái hiện trên bốn ca và t314. Bỏ OpenSSL được t314 bắt.

Sửa M1 bằng cách đọc độc lập build-options, cấm thế khi có dòng TLS. Thêm ma trận ba backend × script/ELF vào A2 và M3. Tránh lấy parser đang thử làm chuẩn.

### F02 · P2 · `phan-nhanh-tls-may`

S:30–32,65,77. P:1773–1774,1808–1825,1853. D:19–23,82.

Hàm Linux trả `None` trên mọi nền khác Linux. M1 có thể thế trước khi đường Windows được gọi.

Mô phỏng `win32`, có `.exe` và tệp không đuôi bắt đầu `#!`, DLL báo Schannel 10.0.20348 hoặc OpenSSL 3.2.3. Sản phẩm đo đúng, nháp trả OpenSSL 3.0.0, số lần mở DLL 1→0. DLL thiếu TLS cho 12→0. Darwin với script cũng 12→0, trái S:77.

Giới hạn thế trên Linux, kiểm `is None` tường minh. Thêm các tổ hợp trên và chuỗi rỗng vào M3. Giữ đường Windows nguyên vẹn.

### F03 · P2 · `dinh-danh-helper-https`

S:30,36,41,47,66. P:76,1777–1783,1845–1853. D:11–12,21,90–93.

M1 và t314 dùng chung phép phân giải đang được thử. Tại P:76, riêng khi `lenh[1:] == ["--exec-path"]`, chuyển lệnh sang `["/usr/bin/git","--exec-path"]`. Máy ELF bị nhận thành script. Bốn ca base rc=1, **sáu ca nháp rc=0**. Sáu biến thể đổi Git, môi trường hoặc đường dẫn làm lệch A2, năm biến thể `1111→0000`, một `1111→1000`.

Thêm nữa, thiếu helper nhưng Git khai TLS vẫn in `script=False`, rc=0.

Ghim Git và môi trường kỳ vọng, truy vấn exec-path độc lập với `_chay_utf8` sản phẩm. Đòi đường tuyệt đối, phân biệt script, nhị phân, thiếu và không xác định. Thêm phản chứng chuyển Git vào A2.

Bản thử phối hợp F01–F03 trên scratch giữ đúng kết quả mong đợi của bốn ca ở 19 cấu hình, rc=0. Mô phỏng Windows và Darwin cũng khớp sản phẩm.

### F04 · P3 · `ho-so-bi-sua-tai-cho`

S:30–32,42. D:76,89.

`is` không phát hiện sửa tại chỗ. Gán `image_os="unexpected"` khi TLS bằng giá trị thế vẫn qua sáu ca trong container. Chụp khóa, kiểu và giá trị ngay lúc sản phẩm trả, kiểm lại sau M1, thêm đột biến này vào A3. Không chuyển kiểu hồ sơ trước khi giao bốn ca.

### F05 · P3 · `windows-skip-k6`

S:46,71. T:574–581,623–626,12288–12300. K:4010–4015.

t193 rc=0 hai bên xác nhận 13 ID bỏ qua theo nền. K6 cô lập với 353 ID giả trả 0 khi tất cả passed, trả 12 khi 13 skipped. Nên ghi rõ dự kiến này, giữ báo cáo đủ ID và trình miễn K6 đúng SHA theo E2 nếu cần. Không đổi skipped thành passed. S:71 đã dự liệu quyền miễn.

## 4. BẢNG LỚP

Nguồn chung dac_ta/1, SHA và băm đầu báo cáo. Phép đóng và cách vá từng lớp mở ở mục 3.

| class_slug | Kết quả |
|---|---|
| mat-phu-ho-so-tls-that | F01 mở P2 |
| phan-nhanh-tls-may | F02 mở P2 |
| dinh-danh-helper-https | F03 mở P2 |
| ho-so-bi-sua-tai-cho | F04 mở P3 |
| windows-skip-k6 | F05 mở P3 |
| kieu-va-bam-ho-so | Sạch trên ELF, `MappingProxyType` 1001, float 1111, proxy 1100, image 0110, audit 0001, hai bên giống nhau |
| catalog-va-tap-id | Sạch A1/A4 |
| write-set-va-tham-quyen | Sạch |
| gate-tinh | Sạch A6 |
| ci-va-neo-sha | Có đường đo A8 |
| tach-packet-va-lich-su | Sạch về cấu trúc |

Đã đối chiếu phản chứng `wp1936-ma-1.md:56–84`, `wp1936-ma-2.md:57–93`, `wp1936-ma-3.md:56–86`, `wp1936-ma-4.md:55–75`. Không tính các đột biến cả hai bên cùng bỏ lọt là mất độ phủ.

## 5. Phân loại và giới hạn

- Windows **required**. ADR-0060:43–53 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0, P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:71–72.
- Việc tách phù hợp ADR-0069:45–75. Ba lớp kế thừa đều đạt lần thứ ba quy đổi, cần `xet_lai_cach_lam` mới neo lượt này trước khi tiếp tục. Chưa chạm lần thứ năm.
- Chưa xác minh sổ Issue, authority trực tuyến, Windows native, macOS thật, toàn suite và CI. Chưa có ứng viên mã.
- `kiem-verdict` rc=0. Dọn scratch rc=0. HEAD, tree, diff, index và danh sách untracked không đổi tại hai mốc. `.codex/` ignored có sẵn.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1942",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "83bbe09c04a1fdd25363c0ce95a15402048096f169f052fca0216bf71f0afaca",
  "luc": "2026-12-26T11:02:56Z",
  "reviewer": {"provider":"openai_codex","model_family":"openai"},
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id":"F01","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"},
    {"id":"F02","class_slug":"phan-nhanh-tls-may","muc":"P2"},
    {"id":"F03","class_slug":"dinh-danh-helper-https","muc":"P2"},
    {"id":"F04","class_slug":"ho-so-bi-sua-tai-cho","muc":"P3"},
    {"id":"F05","class_slug":"windows-skip-k6","muc":"P3"}
  ],
  "bang_lop": [
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F01"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"phan-nhanh-tls-may","finding_ids":["F02"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dinh-danh-helper-https","finding_ids":["F03"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"ho-so-bi-sua-tai-cho","finding_ids":["F04"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"windows-skip-k6","finding_ids":["F05"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
