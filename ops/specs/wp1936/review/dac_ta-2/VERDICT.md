Reviewed spec: fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c

# ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `dac_ta/1`, đặc tả `b2ef7c4bf824db53fa6a9384abb3a6b517f1ef226715149a9f3ba9247b0e6eff`, `ops/specs/wp1936/review/dac_ta-1/VERDICT.md:52–74`.

Quy ước dẫn chứng `S` = `ops/specs/wp1936-r2.md`, `P` = `ops/lease_publish.py`, `T` = `ops/lease_publish_test.py` trên base, `N` = `ban-nhap-wp1936.patch`, `K` = `.claude/dev/packet_loop.py`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | Validator từ chối GnuTLS làm bốn ca base đỏ trên Git không bọc. Nháp bắt tại G1 cả khi helper script và ELF, rc=1. Chặn riêng hồ sơ máy cũng đỏ tại M. S:41,46, N:86–93. |
| F02 | VÁ HỜ | `GIT_EXEC_PATH` gây nhiễu cho kết quả đúng 0/1 với sản phẩm gốc/đột biến kế thừa. `t310` thêm helper `.exe` có shebang vẫn rc=0. G3 còn bỏ lọt đường gọi mặc định. N:94–101. |
| F03 | ĐÃ VÁ THẬT | Mô phỏng HTTP vắng, script và ELF không liên kết libcurl, HTTPS thật đo GnuTLS 3.8.3, cả ba rc=0. Đo nhầm HTTP tuyệt đối bị G2 bắt, rc=1. |
| F04 | VÁ SINH LỖI MỚI | Bỏ G2 hoặc M trên cả hai dạng máy đều rc=1 đúng lý do. Bỏ G4 gây lỗi vô can ở G5. N:97–101. |
| F05 | ĐÃ VÁ THẬT | Ba đột biến A3 đều rc=1 tại G5. Git khai OpenSSL 3.3.0 khiến bốn ca cũ vẫn xanh khi bỏ ghi đè, nhưng G5 bắt được. N:9–14,99–101. |
| F06 | ĐÃ VÁ THẬT | S:4 khớp regex đúng một lần. Trên diff Python trung tính, classifier r1 `unknown`, r2 `required`, rc=0. K:3478–3481. |

**Tỷ lệ đóng lớp 4/6 (66,7%).** Hai lớp mới F07, F08. Không có P0–P2 mở.

## Đối tượng và môi trường

- Reviewed SHA `b068eff574c2389f6236b2bafef48c22ce38628a`
- Tree `6d2feb7f7599d076075cc9fce33fb013f5d7b54d`
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`
- `git rev-parse`, `git diff`, `sha256sum`, kiểm blob và quan hệ tổ tiên rc=0. HEAD chỉ thêm đặc tả và hồ sơ review.
- Reviewer `openai_codex`, họ `openai`, Codex qua Bash trong container, transport `machine`, run `52debb6b`. Model/effort phục vụ `KHONG_DO_DUOC`. Sandbox `workspace-write`, tuân thủ chỉ đọc checkout.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.1.
- `git version --build-options` rc=0, thiếu TLS. HTTPS là script, `ldd` rc=1. HTTP liên kết libcurl-gnutls, rc=0. Hàm Linux trả `None`, hồ sơ trả 12 đúng thông điệp (P:1771–1793,1845–1855).

## Bảng nghiệm thu

`git apply` rc=0 trên bản sao. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=<ID>_`.

| Mục | Kết quả tự đo |
|---|---|
| A1 | **passed**. Base t136/139/222/231/235 đều rc=1 đúng gốc. Nháp cả sáu rc=0, mỗi ca 1/1, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **failed một phần**. 7/7 giết đúng tiền tố. Bỏ G1/G2/G3/G4/M đều rc=1, lần lượt sống, sai chỗ, sống, lỗi vô can, sống. F04. |
| A3 | **passed**. Bỏ ghi đè, bỏ mock, đổi `git_sha256` đều bị G5 bắt. |
| A4 | **passed**. AST rc=0, ngoài M1 và t314 chỉ còn t256, t257, t310, gồm `getattr` ở T:19597. |
| A4b | **passed**. Helper ELF, rc=0, `script=False`, GnuTLS 3.8.3. Phá đường dẫn `ldd`, rc=1 tại M. |
| A5 | **not_run** theo chỉ thị. AST đếm 352 → 353 ID duy nhất, không mất ca. |
| A6 | **passed trên nháp**. Ruff 0.16.9 `check --no-cache --select F` cả hai rc=0. `git diff --check`, `--name-only`, `doctrine-scan`, `adr-song`, `bash_nen.py quet` đều rc=0. Một tệp +78/−5, 20 tệp doctrine, 70 ADR. |
| A7 | **not_run** native. t193 mô phỏng rc=0 hai bên. Sổ 13 ca Ubuntu-only ở T:12288–12294. Giữ nguyên skip, K6 đòi mọi ID trình lên đều passed hoặc miễn hợp lệ. |
| A8 | **not_run**. Đường chạy `.github/workflows/ci.yml:809–816` và audit riêng `ci-dot-bien-du.yml:9–16`. Phân biệt SHA checkout với head PR. |

## Findings

**F02 · P3 · `phan-nhanh-tls-may`** — S:43,54, N:73–101.

G3 kiểm 12/15 lời gọi. Đột biến chỉ kế thừa môi trường khi thiếu `git_exe` ở phép đọc build-options vẫn rc=0, kể cả khi gây nhiễu. Dời kiểm tra sau toàn bộ G* bắt được, rc=1. Kiểm mọi đường gọi, tránh in giá trị môi trường cha.

**F04 · P3 · `dot-bien-khong-tach-chot`** — S:44,47,54,85, N:97–101.

Bỏ G4 khiến `nen` thành thông điệp lỗi, `dict(nen,…)` ở G5 ném `ValueError`. Lời khai A2 chưa được tái lập đầy đủ. Đảo ưu tiên sang libcurl vẫn xanh 7/7, dù máy giả trả GnuTLS thay OpenSSL. Cho G4 hai nguồn hợp lệ khác nhau đã đo được đối chứng rc=0, đảo ưu tiên rc=1, bỏ G4 báo mutant sống. Tách dữ liệu đối chứng khỏi chốt trước.

**F07 · P3 · `phan-giai-git-khi-gia-nen`** — S:38–45,60, N:80,100, P:1716–1728.

G5 giả Linux rồi tìm lại Git theo `/usr/bin:/bin`. Mô phỏng Windows thiếu Git POSIX làm cả hai cấu hình DLL đỏ trước M. Truyền executable đã giải trước khi giả nền cho rc=0, đo OpenSSL 3.2.3 và Schannel 10.0.20348. Ghim executable chung cho fixture.

**F08 · P3 · `nhan-log-may-va-dot-bien`** — S:61, N:109,125.

Cùng nhãn máy xuất hiện hai lần với rc=0 và 3 trên ELF, 12 và 3 trên script. Chỉ in nhãn nghiệm thu cho module thật đã cho đúng một dòng mỗi lượt, vẫn giết 7/7.

## BẢNG LỚP

Nguồn `dac_ta/2`, SHA đầu báo cáo. Phép đóng là các đối chứng tương ứng phía trên.

| class_slug | ID | Trạng thái |
|---|---|---|
| mat-phu-ho-so-tls-that | F01 | Đóng |
| phan-nhanh-tls-may | F02 | P3 |
| phu-thuoc-helper-http-linux | F03 | Đóng |
| dot-bien-khong-tach-chot | F04 | P3 |
| bat-bien-ho-so-co-dinh | F05 | Đóng |
| khai-windows-khong-khop-cong | F06 | Đóng |
| phan-giai-git-khi-gia-nen | F07 | P3 |
| nhan-log-may-va-dot-bien | F08 | P3 |
| hien-trang-va-discovery | — | Sạch |
| catalog-va-tap-id | — | Sạch |
| write-set-va-tham-quyen | — | Sạch |
| gate-tinh | — | Sạch |

## Phân loại và kết luận

- Windows **required**. ADR-0060 M3 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4 và dòng mã thêm, dừng. Classifier rc=0.
- `review_class: sensitive` (P:427–449), `full_mutant_audit: required` (K:3461–3463), tự đo rc=0.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:77–78.
- Bốn P3 xử lý được trong write set hiện có. Đã thử phối hợp các sửa đổi trên bản sao, A2 và A3 đạt đúng lý do. **Approve đặc tả**. P3 cần đóng hoặc miễn đúng SHA trước merge.
- Chưa có ứng viên. Chưa đo Windows native, macOS, toàn suite, CI hoặc authority GitHub. `kiem-verdict --truoc` rc=0. Đã dọn scratch rc=0. HEAD, tree, index và trạng thái checkout sạch không đổi tại hai mốc.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1936",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c",
  "luc": "2026-12-26T07:43:13Z",
  "reviewer": {"provider":"openai_codex","model_family":"openai"},
  "nguon": "stdout của lượt dac_ta/2",
  "ket_luan": "approve",
  "findings": [
    {"id":"F02","class_slug":"phan-nhanh-tls-may","muc":"P3"},
    {"id":"F04","class_slug":"dot-bien-khong-tach-chot","muc":"P3"},
    {"id":"F07","class_slug":"phan-giai-git-khi-gia-nen","muc":"P3"},
    {"id":"F08","class_slug":"nhan-log-may-va-dot-bien","muc":"P3"}
  ],
  "bang_lop": [
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"phan-nhanh-tls-may","finding_ids":["F02"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"phu-thuoc-helper-http-linux","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"dot-bien-khong-tach-chot","finding_ids":["F04"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"bat-bien-ho-so-co-dinh","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"khai-windows-khong-khop-cong","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"phan-giai-git-khi-gia-nen","finding_ids":["F07"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"nhan-log-may-va-dot-bien","finding_ids":["F08"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"}
  ],
  "doi_chieu": [
    {"finding_id_truoc":"F01","class_slug":"mat-phu-ho-so-tls-that","nhan":"ĐÃ VÁ THẬT","bang_chung":"Chặn GnuTLS làm t314 rc=1 ở G1 trên cả script và ELF. Chặn riêng hồ sơ máy làm M đỏ."},
    {"finding_id_truoc":"F02","class_slug":"phan-nhanh-tls-may","nhan":"VÁ HỜ","bang_chung":"GIT_EXEC_PATH nhiễu cho rc=0/1. G3 chỉ thấy 12/15 lời gọi, kế thừa riêng khi thiếu git_exe vẫn rc=0."},
    {"finding_id_truoc":"F03","class_slug":"phu-thuoc-helper-http-linux","nhan":"ĐÃ VÁ THẬT","bang_chung":"HTTPS đo GnuTLS 3.8.3 khi HTTP vắng, là script hay ELF thiếu libcurl, cả ba rc=0."},
    {"finding_id_truoc":"F04","class_slug":"dot-bien-khong-tach-chot","nhan":"VÁ SINH LỖI MỚI","bang_chung":"Bỏ G2 hoặc M cho rc=1 đúng lý do. Bỏ G4 gây ValueError tại G5. Đảo ưu tiên vẫn rc=0."},
    {"finding_id_truoc":"F05","class_slug":"bat-bien-ho-so-co-dinh","nhan":"ĐÃ VÁ THẬT","bang_chung":"Bỏ ghi đè, bỏ mock và đổi git_sha256 đều rc=1 tại G5."},
    {"finding_id_truoc":"F06","class_slug":"khai-windows-khong-khop-cong","nhan":"ĐÃ VÁ THẬT","bang_chung":"Dòng 4 khớp một lần. Với diff trung tính, classifier đổi unknown thành required, rc=0."}
  ]
}
```

KET_LUAN: approve
