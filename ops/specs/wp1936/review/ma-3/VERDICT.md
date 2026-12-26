Reviewed commit: 5295dac75139ecc3c51ff7f48d336358034ae27c

# Review độc lập wp1936 r2 — ma/3

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `VERDICT-ma-2.md:57–93`, SHA `8a56385abad4ac302930e3d04dc600091628fb5d`.

Quy ước `T` = `ops/lease_publish_test.py`, `P` = `ops/lease_publish.py`, `S` = `wp1936-r2.md`, `K` = `.claude/dev/packet_loop.py`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F02 | **ĐÃ VÁ THẬT** | Khóa thừa `None`, thêm rồi xóa biến tại P:1777,1781,1813,1847 đều rc=1 tại G3. Phản chứng Windows cũ rc=0 trên ma/2. |
| F09 | **VÁ SINH LỖI MỚI** | Ba đột biến proxy, image, audit đều rc=1 tại G1 GnuTLS. Tuy nhiên hồ sơ mang `schema_version=2.0` lọt cả sáu ca hiện tại, từng bị ma/2 bắt. |
| F10 | **VÁ HỜ** | Fallback qua `is_file()`, `env ldd`, khác thư mục, đo thêm rồi bỏ kết quả và DLL lạ đều rc=1 tại G2. Còn lọt fallback qua `shutil.which`. |
| F13 | **ĐÃ VÁ THẬT** | Bỏ riêng từng dòng OpenSSL, GnuTLS, mbedTLS đều rc=1 tại G4 và tại M khi cô lập G4. Ba đối chứng nguyên vẹn rc=0. |

**Đóng 2/4 lớp (50%).** Một lớp mới F14. Còn một P2 và hai P3.

## 2. Đối tượng và môi trường

- Tree `d4c1fcfbc4fb7f50888d27dae8b8ab3922256054`.
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`, đúng ba commit, một tệp +99/−5.
- Lease `ops/leases/wp1936-r2-g1-claude.yaml:4–54` tại `694c8339919fece901864660db4ec878f91e363f` khớp r2/g1, nhánh và write set.
- Blob đặc tả `15238a1a9090ade62d70592c2f03cf02151d1433` và bản giao cùng SHA-256 `fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c`.
- Executor Claude. Reviewer `openai_codex / openai / codex_cli / machine`, run `f46f67b1`. Model/effort phục vụ `KHONG_DO_DUOC`.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3. Sandbox `workspace-write`, checkout chỉ đọc, thử nghiệm ngoại tuyến trong `/tmp`.

## 3. Bảng M

| Mục | Kết quả |
|---|---|
| M1 | Đạt. Chỉ thay helper Linux và ghi đè TLS. T:6985–6990. |
| M2 | Đạt. Đối chiếu nguyên thân bốn ca sau thay nguồn và bỏ đúng chốt TLS của t222, t139 nguyên vẹn, rc=0. T:7006,14268,14507,14763. |
| M3 | **Chưa đạt** G1/M vì F09. G2 còn F10. G3/G4/G5 đạt các phản chứng đã đo. T:19908–19959. |
| M4 | Đạt. 10 đột biến đăng ký qua bộ kiểm đúng tiền tố. T:19251–19275,19965–19979. |

## 4. Bảng nghiệm thu

Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`.

| Mục | Kết quả tự đo |
|---|---|
| A1 | **passed**. Sáu ca rc=0, mỗi ca 1/1, không skip. Năm ca base rc=1. Catalog 107/101/3/3 → 107/104/3/0. Máy này helper script, TLS rc=12. |
| A2 | **passed**. 10/10 đúng tiền tố. Gỡ riêng G1/G2/G3/G4/M trên script và ELF đều rc=1 do sống hoặc sai chỗ. Tiêm `RuntimeError` bị báo tín dụng giả. |
| A3 | **passed**. Bỏ ghi đè TLS, bỏ mock, đổi `git_sha256` đều rc=1 tại G5. |
| A4 | **passed**. AST rc=0. Ngoài M1 và t314 chỉ còn t256, t257, t310, gồm `getattr` T:19604. Ba ca rc=0. |
| A4b | **passed**. Git chuyển tiếp tới ELF thật, `script=False`, GnuTLS 3.8.3, rc=0. Phá đường dẫn `ldd` cho rc=1 tại M. |
| A5 | **not_run** theo chỉ thị. AST đếm 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Đủ 20 tệp doctrine, 70 ADR. |
| A7 | **not_run** Windows native. |
| A8 | **not_run** GitHub Actions. |

## 5. Findings

### F09 · P2 · `mat-phu-ho-so-tls-that`

T:19908–19915,19937,19958. P:1857,1882–1883. S:41,46.

`dung_duoc` so sánh bằng `==`, rồi truyền `dict(mong)` cho bốn ca. Python coi `2.0 == 2`, trong khi validator bắt buộc integer.

Đột biến tại P:1857 thành `"schema_version": 2.0 if tls.startswith("GnuTLS") else 2,`.

Trên ELF, t136/222/231/235 của base đều rc=1, ma/2 t314 rc=1, sáu ca ứng viên đều rc=0. Giới hạn đột biến vào phiên bản 3.6.2 riêng máy cũng lọt M.

**Vá cả lớp** bằng kiểm kiểu dữ liệu và truyền bản sao `dict(ket[1])` của hồ sơ thực cho bốn ca. Bản thử bắt đúng G1 GnuTLS và M, rc=1.

### F10 · P3 · `dinh-danh-helper-https`

T:19918,19923–19939. P:1780–1785. S:42.

Tệp HTTP giả thiếu quyền thực thi. Sau khi `ldd` thất bại, tìm HTTP bằng `shutil.which("git-remote-http", path=str(helper.parent))` rồi đo nếu tìm thấy.

Trên ELF, t314 rc=0, cả năm ca base cũng rc=0. Máy script bắt tại M. Đây là khoảng trống còn lại, không phải mất độ phủ so với base.

Dựng helper cạnh có quyền thực thi trên POSIX và kiểm khả năng tìm thấy. Bản thử `chmod(0o755)` cho đối chứng rc=0, đột biến rc=1 tại G2.

### F14 · P3 · `bam-ho-so-thieu-doi-chung`

T:7007–7017,14274–14287,19908–19915. P:1908–1911.

Bản mới bỏ phép tự tính digest ở ma/2 T:19930–19931. Thêm `indent=1` riêng GnuTLS khi tuần tự hóa JSON làm digest đổi nhưng discovery dùng cùng hàm băm vẫn xanh.

Năm ca base và sáu ca ứng viên rc=0, ma/2 t314 rc=1. Không mất độ phủ so với base.

Khôi phục phép tính SHA-256 độc lập trên các khóa bắt buộc, giữ bốn ca kiểm biến thể. Bản thử bắt tại G1 và M, rc=1.

## 6. BẢNG LỚP

Nguồn ma/3, SHA đầu báo cáo. Ba cách sửa kết hợp trên bản sao vẫn xanh 10/10 với script, ELF và Git khai TLS.

| class_slug | Bất biến và kết quả |
|---|---|
| phan-nhanh-tls-may | F02 đóng, 22/22 lời gọi giả đúng môi trường |
| mat-phu-ho-so-tls-that | F09 mở P2, hồ sơ thực bị thay |
| dinh-danh-helper-https | F10 mở P3, thiếu điều kiện thực thi |
| uu-tien-tls-build-options | F13 đóng, cả ba backend |
| bam-ho-so-thieu-doi-chung | F14 mở P3, digest độc lập |
| thong-diep-thieu-tls | Đóng, thêm hậu tố đỏ G2/M |
| escape-neo-regex | Sạch, hai SyntaxWarning như base |
| dot-bien-khong-tach-chot | Sạch A2 |
| bat-bien-ho-so-co-dinh | Sạch A3 |
| phan-giai-git-khi-gia-nen | Sạch trong mô phỏng |
| phu-thuoc-helper-http-linux | Sạch A4b |
| nhan-log-may-va-dot-bien | Một dòng máy mỗi lượt |
| catalog-va-tap-id | Sạch A1 |
| khai-windows-khong-khop-cong | Sạch classifier |
| write-set-va-tham-quyen | Sạch diff |
| gate-tinh | Sạch A6 |

## 7. Phân loại và giới hạn

- Windows **required**. ADR-0060 M3 bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, `subprocess`, `sys.platform`, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`, classifier rc=0. P:427–449, K:3461–3481. `pham_vi_e` không chạm E4/E5.
- Mô phỏng `mod.sys`, CDLL, Schannel 10.0.20348, OpenSSL 3.2.3, đường dẫn Unicode và bảy cấu hình ImageOS/ImageVersion đều rc=0. Chưa đo native, macOS, toàn suite, CI hay authority trực tuyến.
- F09 lần thứ tư, F10 lần thứ ba. Cần mục sổ `xet_lai_cach_lam` mới theo ADR-0069:65–75.
- `kiem-verdict --truoc` rc=0. Dọn scratch rc=0. HEAD, tree, index, tracked, untracked và ignored không đổi tại hai mốc.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý findings và bằng chứng A5/A7/A8.**

```json
{
  "schema":"verdict_lop.v1",
  "packet_id":"wp1936",
  "loai":"ma",
  "luot":3,
  "doi_tuong":"5295dac75139ecc3c51ff7f48d336358034ae27c",
  "luc":"2026-12-26T09:09:38Z",
  "reviewer":{"provider":"openai_codex","model_family":"openai"},
  "nguon":"stdout của lượt ma/3",
  "ket_luan":"changes_requested",
  "findings":[
    {"id":"F09","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"},
    {"id":"F10","class_slug":"dinh-danh-helper-https","muc":"P3"},
    {"id":"F14","class_slug":"bam-ho-so-thieu-doi-chung","muc":"P3"}
  ],
  "bang_lop":[
    {"class_slug":"phan-nhanh-tls-may","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F09"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dinh-danh-helper-https","finding_ids":["F10"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"},
    {"class_slug":"uu-tien-tls-build-options","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"bam-ho-so-thieu-doi-chung","finding_ids":["F14"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P3"}
  ],
  "doi_chieu":[
    {"finding_id_truoc":"F02","class_slug":"phan-nhanh-tls-may","nhan":"ĐÃ VÁ THẬT","bang_chung":"Khóa thừa None tại cả bốn điểm gọi đều bị G3 bắt, rc=1."},
    {"finding_id_truoc":"F09","class_slug":"mat-phu-ho-so-tls-that","nhan":"VÁ SINH LỖI MỚI","bang_chung":"Proxy, image và audit đỏ G1. Với schema_version=2.0 riêng GnuTLS, bốn ca base rc=1, sáu ca ứng viên rc=0."},
    {"finding_id_truoc":"F10","class_slug":"dinh-danh-helper-https","nhan":"VÁ HỜ","bang_chung":"is_file và env ldd đỏ G2. Trên ELF, fallback qua shutil.which lọt rc=0, thêm quyền thực thi thì G2 đỏ rc=1."},
    {"finding_id_truoc":"F13","class_slug":"uu-tien-tls-build-options","nhan":"ĐÃ VÁ THẬT","bang_chung":"Bỏ riêng từng dòng OpenSSL, GnuTLS, mbedTLS đều làm G4 và M độc lập đỏ rc=1."}
  ]
}
```

KET_LUAN: changes_requested
