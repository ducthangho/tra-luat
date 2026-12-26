Reviewed spec: a7207d12fde921f69e7be17a55b23cbc9adf3145606bea1fe92553a7f725103e

# Review độc lập wp1946 r1 — dac_ta/1

**changes_requested — 1 P2 mở.** Bất biến về TLS đúng trên các máy đã đo. Tuy nhiên, việc gọi trước `_git_exe_toi_thieu()` che được hồi quy mà cả bốn ca base bắt được, ngay trên máy đo được TLS.

## 1. Đối tượng và môi trường

- Kho `ducthangho/tra-luat`, HEAD detached `2c96a942951c7e8661d3ca10099b168041378e3a`.
- Tree `a128dd5ba992a4c021c8ebaa73c3dbf8f8f0d456`.
- Base `4e60843d51c9a9a5e2e2b955744ee73531c6ef53`.
- Blob đặc tả `3cb3da20bb1b3ad7bfeba32270cea9de36fd2ec6`. SHA-256 blob và checkout khớp đề, rc=0. Diff chỉ thêm đặc tả.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `f1af6ad8`. Model và effort phục vụ `KHONG_DO_DUOC`. Executor dự kiến Claude.
- Linux x86_64, Python 3.13.18, Git 2.43.0, sandbox `workspace-write`. Checkout chỉ đọc, thử nghiệm ngoại tuyến trong `/tmp`.

Quy ước S = `ops/specs/wp1946-r1.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1946.patch`.

## 2. Bảng nghiệm thu tự đo

`git apply --check` và `git apply` trên bản sao đều rc=0. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. `unshare -m true` rc=1, nên dùng Git chuyển tiếp và điều chỉnh đường dẫn trên bản sao theo S:53. Không tính việc trỏ ngược về Git container để gỡ mô phỏng là phản chứng.

| Mục | Kết quả |
|---|---|
| A1 | **passed** trên nháp. Năm ca base rc=1 đúng nguyên nhân. Sáu ca nháp rc=0, từng ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **failed** khi mở rộng. Chín máy nguyên vẹn đều `0000/0000`. Trong 504 cặp gồm đối chứng và 55 đột biến mỗi máy, 495 khớp, 9 lệch do lần phân giải Git đầu tiên. Phản chứng bổ sung bên dưới loại trừ lỗi thiếu executable. |
| A3 | **passed**. Cả 15 đột biến rc=1 đúng chốt trên cả container và ELF, hai đối chứng rc=0. |
| A4 | **passed**. AST và so thân hàm rc=0. Chỉ bốn lời gọi đổi, t139 nguyên vẹn. Ngoài M1/t314 còn t256/257/310, gồm `getattr` tại T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. Đếm đăng ký 352→353 ID duy nhất, không mất ca. |
| A6 | **passed** trên bản sao. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `ops/bash_nen.py quet` đều rc=0. Một tệp +82/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, ba probe. |
| A7 | **not_run** Windows native. t193 rc=0 hai bên. K6 cô lập với 353 ID trả 0 khi toàn passed, 12 khi 13 skipped. |
| A8 | **not_run** CI. Có đường dispatch đúng SHA. Phải phân biệt checkout PR tổng hợp với head. `.github/workflows/ci.yml:25–43,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

Các lượt thử thiếu phụ thuộc, lệch neo `ldd` hoặc thiếu `sleep` đã được loại và chạy lại sau khi sửa giàn đo.

## 3. Finding

### F01 · P2 · `dinh-danh-helper-https`

S:31–42,49,58,84. P:1712–1728,1845,1884–1886. T:6998–7000. D:16–23,31,89,125.

M1 gọi `_git_exe_toi_thieu()` trước cả khi biết nền và helper có phù hợp hay không. `hoso_adapter_do()` gọi lại chính hàm ấy. Nếu lần đầu và các lần sau khác nhau, bốn ca mất khả năng kiểm tra kết quả đầu tiên. Câu kết S:40 vì vậy sai ngay cả khi không thế TLS.

**Phản chứng đã chạy.** Thay lời trả tại P:1728 bằng cơ chế lưu đường dẫn. Nếu `_git_exe_toi_thieu.cache` đã tồn tại thì trả nó. Lần đầu lưu `str(Path(duong).resolve())` nhưng trả `os.path.relpath(duong)`. Cả hai đường dẫn trỏ cùng executable chạy được.

Mã thoát theo thứ tự t136/222/231/235.

| Máy và biến thể | Base/nháp |
|---|---|
| Chín máy nguyên vẹn | `0000/0000` |
| Cả chín máy, lần đầu trả đường dẫn tương đối | `1111/0000` |
| Git qua liên kết, lần đầu trả `duong`, sau trả đường dẫn đã giải | `1000/0000` |

Trên ELF và máy liên kết, sản phẩm nguyên vẹn đo GnuTLS 3.8.3. Với đột biến tương ứng, cả sáu ca nháp vẫn rc=0, t139 giết 104/107. t314 cũng đã gọi hàm phân giải trước khi đối chiếu.

**Vá cả lớp.** Quy định kiểm năm điều kiện độc lập trước, chỉ hỏi hàm phân giải sản phẩm sau khi tất cả đạt. Không làm nóng trạng thái mô-đun dùng làm đối chứng trong t314. Thêm hai đột biến trên vào A2.

Bản thử trì hoãn vế 2 trên giàn mô phỏng đồng bộ khôi phục `1111/1111` ở chín máy và `1000/1000` ở máy liên kết. Sáu ca container vẫn rc=0, A3 vẫn bắt 30/30 lượt.

## 4. BẢNG LỚP

Nguồn chung dac_ta/1, SHA và băm đầu báo cáo. Một lớp mở, hai biểu hiện chính.

| class_slug | Kết quả và phép kiểm |
|---|---|
| `dinh-danh-helper-https` | F01 mở P2. Phép đóng tại mục 3. Các phản chứng chuyển Git, môi trường và thư mục cũ không làm lệch cặp. |
| `mat-phu-ho-so-tls-that` | Sạch về điều kiện thế. Sáu vế thật đạt, `ldd` rc=1, sản phẩm trả 12. Không tìm thấy máy ổn định đủ sáu vế mà sản phẩm trả 0. P:1771–1793,1842–1855. |
| `phan-nhanh-tls-may` | Mô phỏng với mã Windows thật giữ Schannel 10.0.20348 và OpenSSL 3.2.3, mở DLL 1/1. Thiếu TLS trên Windows và Darwin đều 12/12. |
| `uu-tien-tls-build-options` | Bỏ từng backend trên script khai đúng tên, kể cả GnuTLS sau CR, đều `1111/1111`. |
| `kieu-va-bam-ho-so` | ELF hai bên cùng bắt MappingProxyType `1001`, float `1111`, proxy `1100`, image `0110`, audit `0001`. |
| `ho-so-bi-sua-tai-cho` | A3 bắt sửa tại chỗ và sao chép cả hai nhánh. |
| `windows-skip-k6` | S:63 giữ skipped và dự liệu miễn đúng SHA. |
| `catalog-va-tap-id` | Sạch A1/A4, không mất ID. |
| `write-set-va-tham-quyen` | Sạch về cấu trúc và kích thước. |
| `gate-tinh` | Sạch A6. |
| `ci-va-neo-sha` | A8 đo được qua dispatch. |
| `tach-packet-va-lich-su` | Ba lớp kế thừa đúng. F01 cần ghi sổ mới. |

Đã đối chiếu bảy verdict cũ. Hai máy U+00A0 và CR của `wp1942-dac_ta-3.md:54–72` đều cho `1111/1111` khi thu hẹp regex, bỏ phép đo Linux hoặc chuyển exec-path sang helper bọc.

## 5. Phân loại và giới hạn

- Windows **required**. ADR-0060:43–53 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0, P:427–449, `.claude/dev/packet_loop.py:3461–3481`.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:89–90.
- ADR-0069:45–75 cho phép tách. F01 là lần thứ ba quy đổi, cần `xet_lai_cach_lam` mới neo lượt này. Chưa chạm dừng cứng.
- Chưa xác minh authority trực tuyến, sổ Issue, Windows native, macOS thật, toàn suite và CI. Chưa có ứng viên mã.

`kiem-verdict` rc=0. Dọn scratch rc=0. HEAD, tree, diff, index và danh sách tệp ngoài Git không đổi tại hai mốc quan sát.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1946",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "a7207d12fde921f69e7be17a55b23cbc9adf3145606bea1fe92553a7f725103e",
  "luc": "2026-12-26T12:37:17Z",
  "reviewer": {"provider":"openai_codex","model_family":"openai"},
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id":"F01","class_slug":"dinh-danh-helper-https","muc":"P2"}
  ],
  "bang_lop": [
    {"class_slug":"dinh-danh-helper-https","finding_ids":["F01"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
