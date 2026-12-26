Reviewed commit: 8a56385abad4ac302930e3d04dc600091628fb5d

# Review độc lập wp1936 r2 — ma/2

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `VERDICT-ma-1.md:56–90`, SHA `d56910fc7097c8abcbfe15a7f3b1497dd013c089`.

Quy ước `T` = `ops/lease_publish_test.py`, `P` = `ops/lease_publish.py`, `S` = `wp1936-r2.md`, `K` = `.claude/dev/packet_loop.py`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F02 | **VÁ HỜ** | Thêm rồi xóa biến tại P:1777,1781,1847 và kế thừa Windows P:1813 đều rc=1 tại G3. Khóa thừa giá trị `None` vẫn lọt. |
| F09 | **VÁ HỜ** | Băm rỗng, thiếu fingerprint, sai SHA master và digest discovery đều rc=1 tại G1 GnuTLS. Còn mất kiểm tra biến thể hồ sơ. |
| F10 | **VÁ HỜ** | Fallback cùng tên khác thư mục và đo thêm rồi bỏ kết quả đều rc=1 tại G2. Fallback kiểm tra tệp tồn tại vẫn lọt. |
| F11 | **ĐÃ VÁ THẬT** | Nối `: ĐÃ CHẤP NHẬN` làm G2 và M riêng rẽ rc=1. T:19902,19938,19957. |
| F12 | **ĐÃ VÁ THẬT** | AST giữ nguyên hai chuỗi regex. SyntaxWarning giảm 4→2, bằng base. T:19967. |

**Đóng 2/5 lớp (40%).** Một lớp mới F13. Còn bốn P2.

## 2. Đối tượng và môi trường

- Tree `ff757093a9547567ad1c3af961ed8afa7c550c98`.
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`, đúng hai commit.
- Lease `ops/leases/wp1936-r2-g1-claude.yaml:4–54` tại `694c8339919fece901864660db4ec878f91e363f` khớp r2/g1, nhánh và write set.
- Spec blob `15238a1a9090ade62d70592c2f03cf02151d1433` tại `33e38d6dff177c39ff4ebe13b3a1c98380eff5f2` và bản giao cùng SHA-256 `fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c`.
- Executor Claude. Reviewer `openai_codex / openai / codex_cli / machine`, run `2926026c`. Model/effort phục vụ `KHONG_DO_DUOC`.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.1. Sandbox `workspace-write`, chỉ đọc checkout, thử nghiệm ngoại tuyến trong `/tmp`.

## 3. Bảng M

| Mục | Kết quả |
|---|---|
| M1 | Đạt. Chỉ thay helper Linux rồi ghi đè TLS. T:6985–6990. |
| M2 | Đạt về diff. Bốn ca đổi nguồn, bỏ đúng một chốt TLS, giữ t139. T:7006,14268,14507,14763. |
| M3 | Chưa đạt đầy đủ. G1/G2/G3/G4/M còn các khoảng trống dưới đây. G5 đạt. |
| M4 | Đạt. 13 đột biến qua bộ kiểm đúng tiền tố. T:19251–19275,19965–19979. |

## 4. Bảng nghiệm thu

Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`.

| Mục | Kết quả tự đo |
|---|---|
| A1 | **passed**. Sáu ca rc=0, từng ca 1/1, không skip. Năm ca base rc=1 đúng nguyên nhân TLS. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **passed**. 13/13 đúng tiền tố. Gỡ riêng G1/G2/G3/G4/M trên script và ELF đều rc=1 do sống hoặc sai chỗ. Tiêm RuntimeError bị báo tín dụng giả. |
| A3 | **passed**. Bỏ ghi đè, bỏ mock, đổi `git_sha256` đều rc=1 tại G5. |
| A4 | **passed**. AST rc=0. Ngoài M1, t314 chỉ còn t256, t257, t310, gồm `getattr` T:19604. |
| A4b | **passed**. Git chuyển tiếp tới ELF thật, `script=False`, GnuTLS 3.8.3, rc=0. Phá đường dẫn `ldd` cho rc=1 tại M. |
| A5 | **not_run** theo chỉ thị. AST đếm 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Một tệp +99/−5, 20 tệp doctrine, 70 ADR. |
| A7 | **not_run** Windows native. |
| A8 | **not_run** GitHub Actions. |

## 5. Findings

### F02 · P2 · `phan-nhanh-tls-may`

T:19912,19944–19946, P:1812–1813, S:43.

G3 dùng `.get()` hai phía nên đồng nhất khóa vắng với khóa có giá trị `None`. Chèn `env["GIT_EXEC_PATH"] = os.environ.get("GIT_EXEC_PATH")` trước lệnh Windows khi biến cha vắng, t310 và t314 đều rc=0. Mô phỏng Windows với subprocess thật ném `TypeError`.

So cả tập khóa và giá trị ngay khi gọi, chỉ in tên lệch. Bản thử bắt đúng G3 rc=1 trên cả bốn vị trí.

### F09 · P2 · `mat-phu-ho-so-tls-that`

T:7018–7021,14274–14290,14518–14522,14768–14779,19927–19936.

G1/M chỉ kiểm hồ sơ nguyên vẹn. Trên ELF, ba đột biến riêng GnuTLS đều lọt sáu ca ứng viên rc=0.

| Đột biến | Ca base bắt được, rc=1 |
|---|---|
| Chuẩn hóa `proxy=None` trước băm | t136, t222 |
| Chuẩn hóa hai khóa image thành `None` trước băm | t222, t231 |
| Bắt buộc fingerprint audit | t235 |

Dùng chung phép kiểm biến thể cho hồ sơ đo được, gồm thay từng khóa bắt buộc và bỏ/sửa khóa audit. Giữ digest audit độc lập. Bản thử bắt cả ba tại G1 GnuTLS rc=1.

### F10 · P2 · `dinh-danh-helper-https`

T:19903,19913–19919,19937–19938, P:1780–1785, S:42.

Fixture `/gia` không dựng tệp. Sau khi `ldd` thất bại, thử HTTP nếu `other.is_file()` vẫn xanh 13/13 trên ELF. Gọi qua `env ldd` cũng lọt vì mock trả phiên bản Git cho lệnh lạ. Trên máy script cả hai chỉ chết tại M.

Dựng helper và tệp cạnh trong thư mục tạm, kiểm toàn bộ argv và đường dẫn đã đo. Bản thử bắt cả hai tại G2 rc=1, không phụ thuộc Git phân phối.

### F13 · P2 · `uu-tien-tls-build-options`

T:19939–19940,19951–19956, P:1850–1853, S:44–46.

G4 chỉ thử OpenSSL. M lấy TLS sản phẩm trả làm giá trị mong. Bỏ riêng dòng GnuTLS hoặc mbedTLS tại P:1851, Git giả khai phiên bản 3.6.2 nhưng sản phẩm trả GnuTLS 3.8.3 từ ELF. `t314` vẫn rc=0, 13/13.

Thử cả ba tên với libcurl báo khác, đối chiếu M với dòng khai độc lập khi có. Bản thử bắt riêng tại G4 và M, rc=1.

## 6. BẢNG LỚP

Nguồn ma/2, SHA đầu báo cáo. Các đối chứng tăng cường kết hợp vẫn xanh 13/13 trên script, ELF và Git khai TLS.

| class_slug | ID | Trạng thái |
|---|---|---|
| phan-nhanh-tls-may | F02 | P2 |
| mat-phu-ho-so-tls-that | F09 | P2 |
| dinh-danh-helper-https | F10 | P2 |
| uu-tien-tls-build-options | F13 | P2 |
| thong-diep-thieu-tls | F11 | Đóng |
| escape-neo-regex | F12 | Đóng |
| dot-bien-khong-tach-chot | F04 | Đóng A2 |
| phan-giai-git-khi-gia-nen | F07 | Đóng |
| nhan-log-may-va-dot-bien | F08 | Đóng |
| bat-bien-ho-so-co-dinh | — | Sạch A3 |
| phu-thuoc-helper-http-linux | — | Sạch A4b |
| catalog-va-tap-id | — | Sạch |
| khai-windows-khong-khop-cong | — | Sạch |
| write-set-va-tham-quyen | — | Sạch |
| gate-tinh | — | Sạch A6 |

## 7. Phân loại và giới hạn

- Windows **required**. M3 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, `subprocess`, `sys.platform`, dừng. Classifier rc=0.
- `review_class: sensitive`, `full_mutant_audit: required`, P:427–449, K:3461–3481. `pham_vi_e` không chạm E4/E5.
- F02 và F09 chạm lần xuất hiện thứ ba tính cả review đặc tả. Áp checkpoint `xet_lai_cach_lam` theo ADR-0069:65–75.
- Đã quan sát 20/20 lời gọi giả, hai DLL Windows giả, đường dẫn Unicode và bảy cấu hình ImageOS/ImageVersion. Chưa đo native, macOS, toàn suite, CI và authority trực tuyến. Phản chứng ELF ban đầu thiếu `sleep`, đã bổ sung trong fixture và đo lại t260/t139 rc=0.
- `kiem-verdict --truoc` rc=0. Dọn scratch rc=0. HEAD, tree, index, tracked, untracked không đổi tại hai mốc. `.codex/` ignored có sẵn.

```json
{
  "schema":"verdict_lop.v1",
  "packet_id":"wp1936",
  "loai":"ma",
  "luot":2,
  "doi_tuong":"8a56385abad4ac302930e3d04dc600091628fb5d",
  "luc":"2026-12-26T08:38:25Z",
  "reviewer":{"provider":"openai_codex","model_family":"openai"},
  "nguon":"stdout của lượt ma/2",
  "ket_luan":"changes_requested",
  "findings":[
    {"id":"F02","class_slug":"phan-nhanh-tls-may","muc":"P2"},
    {"id":"F09","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"},
    {"id":"F10","class_slug":"dinh-danh-helper-https","muc":"P2"},
    {"id":"F13","class_slug":"uu-tien-tls-build-options","muc":"P2"}
  ],
  "bang_lop":[
    {"class_slug":"phan-nhanh-tls-may","finding_ids":["F02"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F09"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dinh-danh-helper-https","finding_ids":["F10"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"thong-diep-thieu-tls","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"escape-neo-regex","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"uu-tien-tls-build-options","finding_ids":["F13"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"}
  ],
  "doi_chieu":[
    {"finding_id_truoc":"F02","class_slug":"phan-nhanh-tls-may","nhan":"VÁ HỜ","bang_chung":"Thêm rồi xóa và env=None đỏ G3. Khóa thừa giá trị None lọt t314 rc=0."},
    {"finding_id_truoc":"F09","class_slug":"mat-phu-ho-so-tls-that","nhan":"VÁ HỜ","bang_chung":"Sai hồ sơ, băm hoặc SHA đỏ G1. Ba đột biến proxy, image và audit riêng GnuTLS lọt sáu ca rc=0."},
    {"finding_id_truoc":"F10","class_slug":"dinh-danh-helper-https","nhan":"VÁ HỜ","bang_chung":"Đổi đường dẫn trực tiếp đỏ G2. Fallback có is_file hoặc qua env ldd lọt trên ELF rc=0."},
    {"finding_id_truoc":"F11","class_slug":"thong-diep-thieu-tls","nhan":"ĐÃ VÁ THẬT","bang_chung":"Nối hậu tố làm G2 và M riêng rẽ rc=1."},
    {"finding_id_truoc":"F12","class_slug":"escape-neo-regex","nhan":"ĐÃ VÁ THẬT","bang_chung":"AST giữ nguyên hai chuỗi regex, SyntaxWarning 4 xuống 2 như base, 13/13 đúng chốt."}
  ]
}
```

KET_LUAN: changes_requested
