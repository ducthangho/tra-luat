Reviewed spec: 6679df1ff9b4a5fa62e2b070ce4d40d09d33a8b4c3431315686bbb2225c6aca3

# Review độc lập wp1942 r3 — dac_ta/3

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `ops/specs/wp1942/review/dac_ta-2/VERDICT.md:49–68`, SHA `31e708d82d1a06c3cd766f33ae5cf655638b252b`.

Quy ước S = `ops/specs/wp1942-r3.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1942.patch`, K = `.claude/dev/packet_loop.py`. Chuỗi bốn chữ số ghi rc của t136/222/231/235, theo thứ tự base/nháp.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | Script đọc được qua `ldd` giả, libcurl-gnutls.so.4, nguyên vẹn `0000/0000`. Thu hẹp regex hoặc Linux luôn trả `None` đều `1111/1111`. Regex hỏng làm cả sáu ca nháp đỏ. Tuy nhiên, hai phản chứng đường dẫn mới cho `1111/0000`, xem mục 4. |

Đã kiểm lại lưu ý lượt 2. Bỏ parser GnuTLS sau CR đơn cho `1111/1111`. NSS, Schannel, wolfSSL và chỉ có `.exe` đều giữ mã 12.

**Đóng 0/1 lớp. Còn một P2.**

## 2. Đối tượng và môi trường

- HEAD `28874ce4744ca82e6bcf06a7ffdb526abc4e8372`
- Tree `9b7170bf32188d4db8779e3d978ceb8f006e57fd`
- Base `6ec7a668c2a098c23e52c28b4259efe579f83f30`
- Blob đặc tả `68c16d00544337e13ba296ac7b49f087e047a9b4`. SHA-256 blob và checkout khớp đề, rc=0.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `e4238e07`. Model và effort phục vụ chưa đo độc lập.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, sandbox `workspace-write`. Checkout chỉ đọc, thử nghiệm ngoại tuyến trên bản sao `/tmp`.
- Đúng phạm vi review đặc tả. Chưa có ứng viên mã hay generation thi công.

## 3. Bảng nghiệm thu tự đo

`git apply` rc=0. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. Git container không khai TLS, helper script, `ldd` rc=1, sản phẩm rc=12.

| Mục | Kết quả |
|---|---|
| A1 | **passed**. Năm ca base rc=1. Sáu ca nháp rc=0, mỗi ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **passed** trên bảy máy quy định. 55 biến thể kể cả đối chứng × 7 máy, 385/385 cặp khớp, 3.080 lượt chạy riêng. **failed** khi mở rộng kiểm bất biến M1. |
| A3 | **passed**. 24/24 lượt đột biến rc=1 đúng chốt, hai đối chứng rc=0. |
| A4 | **passed**. AST và so byte rc=0. Bốn thân ca chỉ đổi lời gọi, t139 nguyên vẹn. Ngoài M1/t314 chỉ t256/257/310, gồm `getattr` T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. Đếm đăng ký 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `ops/bash_nen.py quet` đều rc=0. Một tệp +79/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, ba probe. |
| A7 | **not_run** Windows native. Mô phỏng t193 rc=0 hai bên. K6 cô lập với 353 ID trả 0 khi toàn passed, 12 khi 13 skipped. |
| A8 | **not_run** CI. Có đường dispatch đúng SHA. Cần phân biệt checkout PR tổng hợp với head. `.github/workflows/ci.yml:25–43,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

A2 đã đối chiếu `wp1936-ma-1.md:56–84`, `wp1936-ma-2.md:57–93`, `wp1936-ma-3.md:56–86`, `wp1936-ma-4.md:55–75`.

Các lượt t139 thiếu workflow, launcher hoặc `sleep` trong môi trường thử đã được loại và chạy lại đủ phụ thuộc.

## 4. Finding

### F01 · P2 · `mat-phu-ho-so-tls-that`

S:30–35,44,48–54,76. P:76–78,1777–1784,1850–1855. D:15–21,34–39,122–124.

**Bất biến M1 sai.** Bốn điều kiện chưa bảo đảm test và sản phẩm nguyên vẹn chạy `ldd` trên cùng tệp. Test bỏ khoảng trắng trên bytes rồi `os.fsdecode`. Sản phẩm giải mã UTF-8, chuẩn hóa CR rồi `str.strip()`. Hai phép biến đổi có thể chọn hai thư mục tồn tại khác nhau.

**Phản chứng đã chạy.** Dựng hai cặp thư mục tuyệt đối. Git thật với `GIT_EXEC_PATH` xác nhận đúng bytes đầu ra, rc=0.

| Đường dẫn Git trả | Helper test chọn | Helper sản phẩm chọn |
|---|---|---|
| `git-core\u00a0` với U+00A0 cuối tên | Script, ldd 1 | `git-core`, ELF, ldd 0 |
| `git\rcore` với CR bên trong | Script, ldd 1 | `git\ncore`, ELF, ldd 0 |

Cả hai máy đều Linux, Git không khai TLS, script bắt đầu `#!`. M1 nhận đủ bốn điều kiện nhưng sản phẩm nguyên vẹn trả **0, GnuTLS 3.8.3**.

| Biến thể trên cả hai máy | Base/nháp |
|---|---|
| Nguyên vẹn | `0000/0000` |
| Thu hẹp regex P:1784 thành `libcurl\.so\S*` | `1111/0000` |
| Linux luôn trả `None` | `1111/0000` |
| Chuyển riêng exec-path tại P:1777 sang `/usr/bin/git` | `1111/0000` |

Trên máy U+00A0, chèn trước P:76 `if lenh[1:] == ["--exec-path"]: lenh=["/usr/bin/git", "--exec-path"]` cũng cho `1111/0000`. **Cả sáu ca nháp rc=0**, t139 giết 104/107, t314 in sản phẩm rc=12. `_git_exe_toi_thieu()` giữ nguyên.

**Vá cả lớp.** Bổ sung vào M1 điều kiện đường dẫn nguyên văn sau khi bỏ ký tự kết dòng phải trùng đường dẫn được giải mã và chuẩn hóa độc lập theo quy tắc của sản phẩm nguyên vẹn. Mơ hồ hoặc không giải mã được thì không thế. Thêm hai cấu hình trên vào M3/A2.

Bản thử trên scratch khôi phục `1111/1111` với regex hỏng, Linux trả `None` và chuyển exec-path, giữ sáu ca container rc=0.

## 5. BẢNG LỚP

Nguồn chung dac_ta/3, SHA và băm đầu báo cáo.

| class_slug | Kết quả kiểm |
|---|---|
| mat-phu-ho-so-tls-that | F01 mở P2, hai biểu hiện cùng cơ chế, phép đóng mục 4 |
| phan-nhanh-tls-may | Sạch. Win32 giữ Schannel 10.0.20348 và OpenSSL 3.2.3, mở DLL 1/1. Thiếu TLS trên Windows/Darwin đều 12/12 |
| dinh-danh-helper-https | Sáu phép chuyển Git, môi trường, thư mục trên ELF đều `1111/1111`. Đường lỗi, rỗng, tương đối không thế. Sai khác chuẩn hóa đã gộp F01 |
| ho-so-bi-sua-tai-cho | Sạch. Hai nhánh sao chép và sửa tại chỗ đều đỏ |
| windows-skip-k6 | Sạch về thiết kế, giữ skipped và xin miễn đúng SHA |
| kieu-va-bam-ho-so | Sạch. MappingProxyType `1001`, float `1111`, proxy `1100`, image `0110`, audit `0001` hai bên |
| catalog-va-tap-id | Sạch A1/A4 |
| write-set-va-tham-quyen | Sạch |
| gate-tinh | Sạch A6 |
| ci-va-neo-sha | Đo được theo A8 |
| tach-packet-va-lich-su | Kế thừa đúng cấu trúc Q3. Đã chạm dừng cứng |

## 6. Phân loại và giới hạn

- Windows **required** theo ADR-0060:43–53. Bước 1 không thuộc làn lưu trữ. Bước 2 khớp S:4, `sys.platform`, `subprocess`, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0, P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:83–84.
- **F01 đạt lần thứ năm quy đổi. Dừng cứng wp1942 và tách packet kế nhiệm** theo ADR-0069:45–76. Không tiếp tục bằng r4.
- Chưa kiểm trực tuyến authority, sổ Issue, toàn bộ lịch sử wp1936, Windows native, macOS, toàn suite và CI. Ref `origin/master` cục bộ chậm hai commit so với base giao.
- `kiem-verdict` rc=0. Dọn scratch rc=0. HEAD/tree, diff, index, untracked và ignored không đổi tại hai mốc quan sát.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1942",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "6679df1ff9b4a5fa62e2b070ce4d40d09d33a8b4c3431315686bbb2225c6aca3",
  "luc": "2026-12-26T11:54:35Z",
  "reviewer": {
    "provider": "openai_codex",
    "model_family": "openai"
  },
  "nguon": "stdout của lượt dac_ta/3",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "mat-phu-ho-so-tls-that",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "mat-phu-ho-so-tls-that",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "mat-phu-ho-so-tls-that",
      "nhan": "VÁ HỜ",
      "bang_chung": "Script đọc được và regex hỏng cho 1111/1111. Với U+00A0 cuối exec-path hoặc CR bên trong, sản phẩm nguyên vẹn đo GnuTLS 3.8.3. Thu hẹp regex hoặc trả None cho 1111/0000. Chuyển lệnh tại P:76 trên máy U+00A0 vẫn lọt cả sáu ca nháp."
    }
  ]
}
```

KET_LUAN: changes_requested
