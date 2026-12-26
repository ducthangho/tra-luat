Reviewed commit: ca610c161dc2f455aa2e9887d9973ade402ad599

# Review độc lập wp1936 r2 — ma/4

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `VERDICT-ma-3.md:54–86`, SHA `5295dac75139ecc3c51ff7f48d336358034ae27c`.

Quy ước `T` = `ops/lease_publish_test.py`, `P` = `ops/lease_publish.py`, `S` = `wp1936-r2.md`, `K` = `.claude/dev/packet_loop.py`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F09 | **VÁ HỜ** | `schema_version=2.0` riêng GnuTLS từng lọt ma/3, nay rc=1 tại G1 và M. Ba đột biến proxy, image, audit của ma/2 đều rc=1 đúng G1. Tuy nhiên vẫn lọt hồ sơ `MappingProxyType` mà base bắt được. |
| F10 | **ĐÃ VÁ THẬT** | Fallback HTTP qua `shutil.which` trên ELF từng lọt base và ma/3, nay rc=1 tại G2. Năm biến thể `is_file`, `env ldd`, khác thư mục, đo rồi bỏ kết quả và DLL khác đều rc=1 tại G2. |
| F14 | **ĐÃ VÁ THẬT** | Thêm `indent=1` riêng GnuTLS khi băm từng lọt base và ma/3, nay rc=1 tại G1. Giới hạn vào GnuTLS 3.6.2 riêng máy thì rc=1 tại M. |

**Đóng 2/3 lớp (66,7%). Còn một P2.**

## 2. Đối tượng và môi trường

- Tree `4a40748cd63b3df07f7d872480bb3041c43b4420`.
- Base `93ada135f6b702c21e6f30efd1395b044def4b2a`, đúng bốn commit, một tệp +99/−5.
- Lease `ops/leases/wp1936-r2-g1-claude.yaml:4–54` tại `694c8339919fece901864660db4ec878f91e363f` khớp r2/g1, nhánh và write set.
- SHA-256 đặc tả và blob Git cùng `fdff689e785671d267700936689ff7583185e07c1b030d31617fa81131a9f10c`.
- Executor Claude. Reviewer `openai_codex / openai`, run `5ad5b015`, `codex_cli / machine/local` theo lease. Model/effort phục vụ `KHONG_DO_DUOC`.
- Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3. Sandbox `workspace-write`, phép đo ngoại tuyến trên bản sao `/tmp`.

## 3. Bảng M

| Mục | Kết quả |
|---|---|
| M1 | Đạt. Chỉ thay helper Linux rồi ghi đè TLS. T:6985–6990. |
| M2 | Đạt về diff. So nguyên thân bốn ca sau thay nguồn và bỏ đúng dòng TLS của t222. t139 nguyên vẹn. T:7006,14268,14507,14763. |
| M3 | **Chưa đạt** G1/M vì F09. G2–G5 đạt các phản chứng đã đo. T:19907–19960. |
| M4 | Đạt. Mười đột biến qua bộ kiểm tiền tố, gồm đủ bảy đột biến yêu cầu. T:19251–19275,19968–19979. |

## 4. Bảng nghiệm thu

Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`.

| Mục | Kết quả tự đo |
|---|---|
| A1 | **passed**. Sáu ca ứng viên rc=0, mỗi ca 1/1, không skip. Năm ca base rc=1. Catalog 107/101/3/3 → 107/104/3/0. Máy script trả 12 đúng thông điệp. |
| A2 | **passed**. Ghi nhận 10/10 đúng tiền tố. Gỡ riêng G1/G2/G3/G4/M trên script và ELF đều rc=1 vì sống hoặc chết sai chỗ. Tiêm `RuntimeError` bị báo tín dụng giả. |
| A3 | **passed**. Bỏ ghi đè TLS, bỏ mock, đổi `git_sha256` đều rc=1 tại G5. |
| A4 | **passed**. AST rc=0. Ngoài M1 và t314 chỉ còn t256, t257, t310, gồm `getattr` T:19604. Ba ca rc=0. |
| A4b | **passed**. Git chuyển tiếp tới ELF thật, `script=False`, GnuTLS 3.8.3, rc=0. Phá đường dẫn `ldd` cho rc=1 tại M. |
| A5 | **not_run** theo chỉ thị. AST đếm 352→353 ID duy nhất, không mất ca. |
| A6 | **passed**. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `bash_nen.py quet` đều rc=0. Đủ 20 tệp doctrine, 70 ADR. |
| A7 | **not_run** Windows native. |
| A8 | **not_run** GitHub Actions. |

## 5. Finding

### F09 · P2 · `mat-phu-ho-so-tls-that`

T:6990,19907–19914,19939,19959. P:1856–1869,1880,1925–1926. S:40–46.

`khop` kiểm kiểu từng giá trị nhưng bỏ qua kiểu của chính hồ sơ. `dict(ket[1])` chuyển hồ sơ sang kiểu hợp lệ trước discovery và trước khi chạy lại bốn ca. Validator sản phẩm đòi `isinstance(hoso, dict)`.

**Phản chứng đã chạy.** Tại P:1856–1869, đặt tên hồ sơ trả về là `profile`, nhập `MappingProxyType` từ `types`, rồi trả:

`return MappingProxyType(profile) if tls.startswith("GnuTLS") else profile`

| Phép đo trên ELF | Kết quả |
|---|---|
| Base nguyên vẹn | Năm ca rc=0 |
| Base có đột biến | t136, t235 rc=1 |
| Ứng viên có đột biến | Sáu ca A1 và t256/257/310 đều rc=0 |
| Validator trên hồ sơ nguyên bản | Mã 12 |
| Validator sau `dict(...)` | Mã 0 |

Giới hạn đột biến vào GnuTLS 3.6.2 riêng máy cũng lọt M. Đây là hồi quy độ phủ cụ thể.

**Vá cả lớp.** Kiểm `isinstance(ket[1], dict)` trước mọi chuyển đổi. Đưa nguyên hồ sơ đo được qua băm và discovery, chỉ sao chép sau khi xác nhận hợp lệ. Bản thử bắt đúng G1 và M rc=1, ba đối chứng script/ELF/Git khai TLS vẫn rc=0, 10/10.

## 6. BẢNG LỚP

Nguồn ma/4, SHA đầu báo cáo.

| class_slug | Bất biến và kết quả |
|---|---|
| mat-phu-ho-so-tls-that | F09 mở P2, còn ép kiểu hồ sơ |
| dinh-danh-helper-https | F10 đóng, sáu phản chứng G2 |
| bam-ho-so-thieu-doi-chung | F14 đóng, SHA-256 độc lập |
| phan-nhanh-tls-may | Sạch, 22/22 lời gọi giả đúng môi trường, tám đột biến đỏ G3 |
| uu-tien-tls-build-options | Sạch, bỏ riêng ba backend đều đỏ G4/M |
| thong-diep-thieu-tls | Sạch, thêm hậu tố đỏ G2/M |
| escape-neo-regex | Hai SyntaxWarning như base |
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
- Mô phỏng `mod.sys`, CDLL, đường dẫn Unicode, Schannel 10.0.20348 và OpenSSL 3.2.3 đều rc=0. Thiếu TLS đỏ M. Bảy cấu hình ImageOS/ImageVersion và Python 3.12.3 trên script/ELF đều rc=0. Chưa đo Windows native, macOS, CI hay authority trực tuyến.
- Lớp F09 xuất hiện lần thứ năm, gồm `dac_ta-1`, `ma-1` tới `ma-4`. Theo ADR-0069:45–55,65–76, **dừng cứng và tách Packet**, không tiếp tục vòng vá hiện tại.
- `kiem-verdict --truoc` rc=0. Dọn scratch rc=0. HEAD, tree, index và tracked không đổi tại hai mốc. Không có untracked mới. Thư mục ignored `.codex/` đổi mtime trong phiên, chưa xác minh nội dung.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: F09 còn mở, chạm dừng cứng, thiếu bằng chứng A5/A7/A8.**

```json
{
  "schema":"verdict_lop.v1",
  "packet_id":"wp1936",
  "loai":"ma",
  "luot":4,
  "doi_tuong":"ca610c161dc2f455aa2e9887d9973ade402ad599",
  "luc":"2026-12-26T09:42:37Z",
  "reviewer":{"provider":"openai_codex","model_family":"openai"},
  "nguon":"stdout của lượt ma/4",
  "ket_luan":"changes_requested",
  "findings":[{"id":"F09","class_slug":"mat-phu-ho-so-tls-that","muc":"P2"}],
  "bang_lop":[
    {"class_slug":"mat-phu-ho-so-tls-that","finding_ids":["F09"],"trang_thai":"mo","muc_cao_nhat_con_mo":"P2"},
    {"class_slug":"dinh-danh-helper-https","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null},
    {"class_slug":"bam-ho-so-thieu-doi-chung","finding_ids":[],"trang_thai":"dong","muc_cao_nhat_con_mo":null}
  ],
  "doi_chieu":[
    {"finding_id_truoc":"F09","class_slug":"mat-phu-ho-so-tls-that","nhan":"VÁ HỜ","bang_chung":"schema_version=2.0 bị G1 và M bắt, rc=1. MappingProxyType riêng GnuTLS làm t136 và t235 base rc=1, sáu ca ứng viên rc=0. Validator trả 12 trước khi ép dict, 0 sau đó."},
    {"finding_id_truoc":"F10","class_slug":"dinh-danh-helper-https","nhan":"ĐÃ VÁ THẬT","bang_chung":"Trên ELF, fallback HTTP qua shutil.which lọt ma/3 rc=0, nay đỏ G2 rc=1. Năm biến thể cùng lớp cũng đỏ G2."},
    {"finding_id_truoc":"F14","class_slug":"bam-ho-so-thieu-doi-chung","nhan":"ĐÃ VÁ THẬT","bang_chung":"Thêm indent=1 riêng GnuTLS lọt ma/3 rc=0, nay đỏ G1 rc=1. Giới hạn ở GnuTLS 3.6.2 của máy thì đỏ M rc=1."}
  ]
}
```

KET_LUAN: changes_requested
