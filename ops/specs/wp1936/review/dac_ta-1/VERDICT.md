Reviewed spec: b2ef7c4bf824db53fa6a9384abb3a6b517f1ef226715149a9f3ba9247b0e6eff

# Review độc lập wp1936 r1 — dac_ta/1

**Kết luận: changes_requested.** Có 4 P2 và 2 P3. Hướng chỉ sửa test khả thi, nhưng M3 chưa bù đủ độ phủ bị mất và A2 chưa chứng minh từng chốt hoạt động.

## 1. Đối tượng và môi trường

- HEAD `e6a5d68159a191b8fb47cbd75b594c9f596b8b5d`
- Tree `f17bad2294f9be513283f3f36848ef4f5eea4898`
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`
- `git rev-parse`, `git diff`, `sha256sum` và kiểm blob đặc tả đều rc=0. HEAD chỉ thêm đặc tả. Checkout sạch ở hai mốc.
- Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `26722bc3`. Model và effort phục vụ `KHONG_DO_DUOC`. Sandbox `workspace-write`, tuân thủ chỉ đọc kho.
- Linux x86_64, Git 2.43.0, Python 3.13.18, PyYAML 6.0.1. Đo ngày 26-12-2026, 07:14–07:21 UTC.

Quy ước dẫn chứng: `S` = `ops/specs/wp1936-r1.md`, `P` = `ops/lease_publish.py`, `T` = `ops/lease_publish_test.py` trên base, `N` = `ban-nhap-wp1936.patch`.

## 2. Kiểm hiện trạng

`git version --build-options` rc=0, không có dòng TLS. `git --exec-path` rc=0, trả `/usr/lib/git-core`. Helper HTTPS bắt đầu `#!/bin/sh`, `ldd` rc=1. Helper HTTP là ELF, `ldd` rc=0, liên kết libcurl-gnutls. Gọi trực tiếp hàm Linux trả `None`, `hoso_adapter_do` ném `Chan(12)` đúng thông điệp. Khớp P:1771–1793,1845–1855.

Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=<ID>` trên bản sao base và bản nháp (`git apply` rc=0).

| Ca | Base rc | Nháp rc | Mục đích và độ phủ |
|---|---:|---:|---|
| t136 | 1 | 0 | Discovery, mỏ neo, miền hồ sơ thực, T:6998–7041 |
| t139 | 1 | 0 | Ba mutant gọi t136, T:7316–7319,7358–7359 |
| t222 | 1 | 0 | TLS trực tiếp, validator và digest, T:14263–14283 |
| t231 | 1 | 0 | Hai khóa image, có validator thật, T:14500–14517 |
| t235 | 1 | 0 | Audit và từ chối TLS đổi, T:14756–14773 |
| t314 | — | 0 | Máy không khai TLS, helper script |

`t139` xác nhận chính xác **107/101/3/3 → 107/104/3/0** theo thứ tự mẫu số, giết, sống, tín dụng giả. Ba lỗi TLS là `A2-bo-so-profile`, `A2-fallback-symref`, `F08-bo-validator-mien`. Đã loại lỗi dựng bản sao thiếu `launcher.py` trước khi kết luận.

Quét Python và workflow xác nhận discovery chỉ được gọi từ test, cờ `False`, tập duyệt rỗng, receipt ghi `KHONG_CHAY` (P:1444,1452,1925,2776). Câu “không lệnh nào” đúng trong phạm vi CLI sản phẩm. Selftest vẫn nằm trên đường CI và đăng lease (`ci.yml:816`, `ops-publish-lease.yml:139`).

## 3. Bảng nghiệm thu

| Mục | Kết quả tự kiểm |
|---|---|
| A1 | Sáu ca nháp `passed`, mỗi ca 1/1, không skip. Năm ca base `failed` đúng gốc. |
| A2 | Ba mutant rc=1 lần lượt tại `tls-may`, `tls-nhi-phan`, `tls-may`. Có khoảng trống F04. |
| A3 | Bỏ cả hai mock và ghi đè TLS, bốn ca đều rc=1 đúng lỗi TLS. Xem F05. |
| A4 | Quét AST rc=0. Ngoài M1 và t314 còn t256, t257, t310. Phải tính cả `getattr` ở T:19597. |
| A5 | Đo được bằng tập ID và transcript. AST đếm 352→353 ID duy nhất, không mất ID. Trọn suite `not_run`. |
| A6 | Trên bản sao nháp, Ruff 0.16.9 `check --select F --no-cache` hai bên rc=0. `git diff --check`, `--name-only`, `doctrine-scan`, `adr-song`, `bash_nen.py quet` đều rc=0. Một tệp +37/−5, 20 tệp doctrine, 70 ADR, 1.376 Python. |
| A7 | `not_run`. M3(a–c) đo được. t193 mô phỏng rc=0 hai bên, sổ 13 ca Ubuntu-only (T:12288–12294). Giữ nguyên trạng thái skip, K6 đòi mọi ID trình lên đều passed hoặc miễn hợp lệ. Windows t139 có 106 mẫu (T:7376–7422). |
| A8 | `not_run`. Đọc marker tại gate-ops (`ci.yml:809–816`). Audit đủ chạy riêng (`ci-dot-bien-du.yml:9–16,91`), không tự chứng minh t314. Phân biệt checkout merge và SHA head. |

## 4. Findings

**F01 — P2 — `mat-phu-ho-so-tls-that`** — S:37–41, N:68–70.

M3 chỉ kiểm hình thức TLS. Mất kiểm tra hồ sơ thật qua validator và discovery trên Linux không bọc, runner và Windows. Tôi mô phỏng Git không bọc với helper ELF thật, đo `GnuTLS 3.8.3`. Đột biến P:1893 từ chối GnuTLS làm bốn ca base rc=1, nhưng sáu ca nháp cùng t256/t257/t310 đều rc=0. Thêm kiểm validator vào t314 làm mutant đỏ rc=1 cả khi máy bọc và không bọc. Yêu cầu kiểm miền, digest và đường discovery tương ứng với hồ sơ thật khi đo thành công, giữ fixture ngoại tuyến.

**F02 — P2 — `phan-nhanh-tls-may`** — S:40, N:71–77, P:1808–1837,1846.

Nháp phân nhánh bằng môi trường cha. Đặt `GIT_EXEC_PATH` tới helper nhị phân khiến sản phẩm đúng trả 12 nhưng t314 rc=1. Đột biến cho sản phẩm kế thừa môi trường cha lại làm t314 rc=0. Đồng bộ môi trường tối thiểu đảo kết quả về 0/1. Windows đo DLL độc lập với shebang. Fixture t310 thêm helper `.exe` bắt đầu `#!` vẫn đo được OpenSSL và Schannel, rc=0. Giới hạn ngoại lệ theo nền và nguồn đo, khóa đúng lý do 12, thử môi trường cha gây nhiễu.

**F03 — P2 — `phu-thuoc-helper-http-linux`** — S:41,48, N:83.

Không bảo đảm mọi Linux có HTTP nhị phân liên kết libcurl phù hợp. Mô phỏng HTTP vắng, là script hoặc ELF thiếu libcurl đều khiến t314 rc=1 dù HTTPS thật đo được GnuTLS. Xác định trước năng lực fixture, chọn helper HTTPS/HTTP đã kiểm độc lập, khai thiếu năng lực khi không có nguồn phù hợp. Giữ đối chứng script và tránh đường tuyệt đối phụ thuộc bản phân phối.

**F04 — P2 — `dot-bien-khong-tach-chot`** — S:48, N:77–85.

Bỏ riêng `tls-script` hoặc bỏ riêng lời kiểm `tls-may`, t314 vẫn rc=0 và cả ba mutant A2 vẫn rc=1. Vì vậy A2 không phát hiện hai chốt bị gỡ. Đòi bằng chứng từng nhánh và mutant riêng chỉ giết bởi đúng nhánh đó, kể cả đối chứng bỏ từng chốt.

**F05 — P3 — `bat-bien-ho-so-co-dinh`** — S:37,49.

Bỏ riêng ghi đè TLS trên Git giả khai `OpenSSL 3.3.0` làm M1 trả 3.3.0 thay 3.0.0, bốn ca và t314 vẫn rc=0. Bỏ mock Windows hoặc thay `git_sha256` bằng 64 số 0 cũng xanh. Bổ sung so từng khóa với hồ sơ đối chứng, thử cả đường build-options và fallback.

**F06 — P3 — `khai-windows-khong-khop-cong`** — S:10.

Dòng khai có dấu đầu dòng và chú thích, không khớp regex tại `.claude/dev/packet_loop.py:3480`. Tách `windows: required` thành dòng riêng để tránh phụ thuộc từ khóa của diff.

## 5. BẢNG LỚP

Nguồn chung dac_ta/1, SHA đặc tả đầu báo cáo. Phép đóng từng lớp là các phản chứng tương ứng ở trên.

| class_slug | ID | Mức mở |
|---|---|---|
| mat-phu-ho-so-tls-that | F01 | P2 |
| phan-nhanh-tls-may | F02 | P2 |
| phu-thuoc-helper-http-linux | F03 | P2 |
| dot-bien-khong-tach-chot | F04 | P2 |
| bat-bien-ho-so-co-dinh | F05 | P3 |
| khai-windows-khong-khop-cong | F06 | P3 |
| hien-trang-va-discovery | — | Sạch |
| catalog-va-tap-id | — | Sạch |
| write-set-va-tham-quyen | — | Sạch |
| gate-tinh | — | Sạch |

## 6. Phân loại và giới hạn

- Windows **required**. M3 bước 1 không thuộc làn lưu trữ, bước 2 khớp dòng mã thêm, dừng. Classifier trên hai tree mô phỏng xác nhận `required`.
- `review_class: sensitive`, đo bằng P:427–449. `full_mutant_audit: required`, M9 trả `True`.
- `pham_vi_e` không chạm E4/E5. Giữ E2 và E3 như S:70–71.
- Chưa có ứng viên, chưa đo Windows native, macOS, CI hay toàn suite. Các cấu hình Git khác là mô phỏng. Không mạng. Đã dọn scratch rc=0.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1936",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "b2ef7c4bf824db53fa6a9384abb3a6b517f1ef226715149a9f3ba9247b0e6eff",
  "luc": "2026-12-26T07:21:26Z",
  "reviewer": {"provider":"openai_codex","model_family":"openai"},
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id":"F01","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"},
    {"id":"F02","class_slug":"phan-nhanh-tls-may","muc":"P2"},
    {"id":"F03","class_slug":"phu-thuoc-helper-http-linux","muc":"P2"},
    {"id":"F04","class_slug":"dot-bien-khong-tach-chot","muc":"P2"},
    {"id":"F05","class_slug":"bat-bien-ho-so-co-dinh","muc":"P3"},
    {"id":"F06","class_slug":"khai-windows-khong-khop-cong","muc":"P3"}
  ],
  "bang_lop": [
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F01"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"phan-nhanh-tls-may","finding_ids":["F02"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"phu-thuoc-helper-http-linux","finding_ids":["F03"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dot-bien-khong-tach-chot","finding_ids":["F04"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"bat-bien-ho-so-co-dinh","finding_ids":["F05"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"khai-windows-khong-khop-cong","finding_ids":["F06"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
