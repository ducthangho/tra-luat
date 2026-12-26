Reviewed commit: d56910fc7097c8abcbfe15a7f3b1497dd013c089

# Review độc lập wp1936 r2 — ma/1

**changes_requested** — 3 P2 và 2 P3 mở. Sáu ca A1 đều xanh, nhưng phản chứng bổ sung cho thấy G2, G3 và phép kiểm hồ sơ TLS thật còn bỏ lọt hồi quy.

## 1. Đối tượng và môi trường

- Tree `28c12eeae85a87f8394f9c5a807edd36c72315b3`.
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`, đúng một commit.
- Lease `wp1936-r2-g1-claude`, revision 2, generation 1, đúng nhánh và write set. Kiểm tại `ops/leases/wp1936-r2-g1-claude.yaml:4–54` trên ref lease `694c8339919fece901864660db4ec878f91e363f`.
- Đặc tả tại commit `33e38d6dff177c39ff4ebe13b3a1c98380eff5f2`, blob `15238a1a9090ade62d70592c2f03cf02151d1433`. SHA-256 bản giao và blob cùng `fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c`.
- Executor Claude. Reviewer `openai_codex`, họ `openai`, `codex_cli`, transport `machine`, run `b045f50f`. Model/effort phục vụ `KHONG_DO_DUOC`.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.1. Sandbox `workspace-write`, tuân thủ chỉ đọc checkout, thử nghiệm trong `/tmp`, không mạng.

Quy ước `T` = `ops/lease_publish_test.py`, `P` = `ops/lease_publish.py`, `S` = `wp1936-r2.md`, `K` = `.claude/dev/packet_loop.py`.

## 2. Đối chiếu mục tiêu

| Mục | Kết quả |
|---|---|
| M1 | Đạt. Chỉ thay helper Linux và ghi đè TLS sau phép đo. T:6985–6990. |
| M2 | Đạt về diff. Bốn ca đổi nguồn, bỏ đúng một chốt TLS, giữ nguyên t139. T:7006,14268–14273,14507,14763. Phần bù còn thiếu ở F09. |
| M3 | Chưa đạt đầy đủ. G1/M thiếu đối chứng digest, G2 nhận diện helper chưa đủ, G3 chưa kiểm trọn môi trường. G4/G5 đạt. T:19895–19950. |
| M4 | Đạt. Chín mutant gồm bảy bắt buộc và hai bổ sung đúng phạm vi. T:19251–19275,19954–19967. |

## 3. Bảng nghiệm thu tự đo

Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_` trên các bản sao.

| Mục | Kết quả |
|---|---|
| A1 | **passed**. t136/139/222/231/235/314 đều rc=0, mỗi ca 1/1, không skip. Năm ca base rc=1. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **passed**. 9/9 đúng tiền tố. Gỡ riêng G1/G2/G3/G4/M trên cả script và ELF đều rc=1 do sống hoặc chết sai chỗ. Tiêm `RuntimeError` bị báo tín dụng giả, rc=1. |
| A3 | **passed**. Bỏ ghi đè, bỏ mock, đổi `git_sha256` đều rc=1 tại G5. |
| A4 | **passed**. AST rc=0. Ngoài M1 và t314 chỉ còn t256, t257, t310, gồm `getattr` tại T:19604. |
| A4b | **passed**. Git chuyển tiếp, HTTPS liên kết tới ELF thật, `script=False`, `GnuTLS 3.8.3`, rc=0. Phá đường dẫn `ldd` cho rc=1 tại M. |
| A5 | **not_run** theo chỉ thị. AST xác nhận 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Một tệp +87/−5, 20 tệp doctrine, 70 ADR. |
| A7 | **not_run** Windows native. |
| A8 | **not_run** CI. |

## 4. Bốn P3 từ review đặc tả

Nguồn `VERDICT-dac_ta-2.md:48–62`.

| ID | Kết luận và bằng chứng |
|---|---|
| F02 | **VÁ HỜ**. G3 thấy 18/18 lời gọi giả. Nhiễu `GIT_EXEC_PATH` cho rc=0, kế thừa riêng build-options mặc định cho rc=1, không in giá trị biến thử. Còn phản chứng dưới đây. |
| F04 | **ĐÃ VÁ THẬT**. Đảo ưu tiên bị G4 bắt. Gỡ G4 báo mutant sống, không còn `ValueError` ở G5. T:19929–19937. |
| F07 | **ĐÃ VÁ THẬT**. Mô phỏng Windows thiếu Git POSIX, đường dẫn Unicode có khoảng trắng, OpenSSL 3.2.3 và Schannel 10.0.20348 đều rc=0. Bỏ ghim tại G5 đều rc=1. |
| F08 | **ĐÃ VÁ THẬT**. Script và ELF mỗi lượt đúng một nhãn máy. Gỡ điều kiện T:19948 tái hiện hai nhãn với rc=12/3 và 0/3. |

## 5. Findings

### F02 · P2 · `phan-nhanh-tls-may`

T:19906,19913,19938–19947, P:1777–1781,1813,1846–1847.

G3 giữ tham chiếu `env`. Thêm biến cha trước lời gọi rồi xóa ngay sau đó vẫn rc=0, 9/9, cả build-options, exec-path và ldd. Đổi sang chụp `dict(env)` cho cả ba rc=1 đúng G3.

Đường Windows kế thừa môi trường tại P:1813 cũng lọt t310 và t314 trên cả hai DLL giả. Bổ sung lượt giả `win32` cho rc=1 đúng G3, đối chứng sạch rc=0. Chụp từng môi trường ngay khi gọi, xử lý riêng `None`, chỉ báo tên biến. Tránh phụ thuộc DLL máy thật.

### F09 · P2 · `mat-phu-ho-so-tls-that`

T:19919–19923,7007–7017,14270–14287,14519–14522,14768–14778.

`dung_duoc` dùng chính digest vừa tính làm mỏ neo, chỉ kiểm tên nhánh. Cho `bam_ho_so` trả `""` riêng với GnuTLS tại P:1910 khiến t136/222/231 base trên ELF rc=1, nhưng cả sáu ca ứng viên rc=0. Bỏ `git_sha256` hoặc trả digest discovery rỗng riêng GnuTLS cũng lọt.

Kiểm độc lập digest canonical, fingerprint Git, SHA master và digest trả về trong G1/M. Bản thử bắt cả ba mutant tại G1 GnuTLS, rc=1. Giữ `git_sha256` ngoài digest theo hợp đồng audit.

### F10 · P2 · `dinh-danh-helper-https`

T:19905–19912,19927–19928, S:42.

G2 chỉ so basename. Thêm fallback `ldd` sang `helper.parent.parent / "git-remote-https"` khi helper chính hỏng vẫn rc=0, kể cả t256/257/310. Fixture nhận nhầm hai tệp là cùng script.

So toàn bộ `Path` với helper suy từ exec-path giả, ghi nhận đường dẫn đã đo. Bản thử bắt fallback tại G2, rc=1. Tránh ghép chuỗi phân cách POSIX trên Windows.

### F11 · P3 · `thong-diep-thieu-tls`

T:19900,19928,19950, P:1855.

Nối thêm `: ĐÃ CHẤP NHẬN` vào thông điệp vẫn rc=0 ở G2 và M vì so chuỗi con. So nguyên thông điệp chuẩn cho rc=1 đúng từng chốt. Dùng chung một hằng để tránh lệch hai nhánh.

### F12 · P3 · `escape-neo-regex`

T:19958.

Hai literal mới sinh thêm hai `SyntaxWarning` do `\S`. Dùng raw string cho cả neo và thay thế. Bản thử giảm cảnh báo 4→2, vẫn giết 9/9. Giữ nguyên byte regex.

## 6. BẢNG LỚP

Nguồn chung ma/1, SHA đầu báo cáo. Phép đóng theo phản chứng tương ứng phía trên.

| class_slug | ID | Trạng thái |
|---|---|---|
| phan-nhanh-tls-may | F02 | P2 |
| mat-phu-ho-so-tls-that | F09 | P2 |
| dinh-danh-helper-https | F10 | P2 |
| thong-diep-thieu-tls | F11 | P3 |
| escape-neo-regex | F12 | P3 |
| dot-bien-khong-tach-chot | F04 | Đóng |
| phan-giai-git-khi-gia-nen | F07 | Đóng |
| nhan-log-may-va-dot-bien | F08 | Đóng |
| bat-bien-ho-so-co-dinh | — | Sạch A3 |
| phu-thuoc-helper-http-linux | — | Sạch A4b |
| catalog-va-tap-id | — | Sạch A1 |
| khai-windows-khong-khop-cong | — | Sạch |
| write-set-va-tham-quyen | — | Sạch |
| gate-tinh | — | Sạch A6 |

## 7. Phân loại và giới hạn

- Windows **required**. M3 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4 và dòng thêm `subprocess`, `sys.platform`, dừng. Classifier rc=0.
- `review_class: sensitive`, `full_mutant_audit: required` đã đo tại P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:77–78.
- Năm cấu hình `ImageOS`/`ImageVersion` giả đều rc=0. Chưa đo Windows native, macOS, toàn suite, GitHub và authority trực tuyến. CI cần kiểm `.github/workflows/ci.yml:809–816` và `ci-dot-bien-du.yml:9–16`.
- `kiem-verdict` rc=0. Đã dọn scratch rc=0. HEAD, tree, index, tracked và untracked không đổi tại hai mốc. `.codex/` ignored có sẵn.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1936",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "d56910fc7097c8abcbfe15a7f3b1497dd013c089",
  "luc": "2026-12-26T08:06:30Z",
  "reviewer": {"provider":"openai_codex","model_family":"openai"},
  "nguon": "stdout của lượt ma/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id":"F02","class_slug":"phan-nhanh-tls-may","muc":"P2"},
    {"id":"F09","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"},
    {"id":"F10","class_slug":"dinh-danh-helper-https","muc":"P2"},
    {"id":"F11","class_slug":"thong-diep-thieu-tls","muc":"P3"},
    {"id":"F12","class_slug":"escape-neo-regex","muc":"P3"}
  ],
  "bang_lop": [
    {"class_slug":"phan-nhanh-tls-may","finding_ids":["F02"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F09"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dinh-danh-helper-https","finding_ids":["F10"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"thong-diep-thieu-tls","finding_ids":["F11"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"escape-neo-regex","finding_ids":["F12"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
