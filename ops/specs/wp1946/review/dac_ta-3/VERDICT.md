Reviewed spec: bfb5a339b51e553d929e19aeeb154868b565e4b24d405ab5ba329d5f6e6cebb6

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `ops/specs/wp1946/review/dac_ta-2/VERDICT.md:45–65`, SHA `c3cc353e9c249807f12f7741883c4bcf1ba86ef8`.

Quy ước S = `ops/specs/wp1946-r3.md`, P = `ops/lease_publish.py`, T = `ops/lease_publish_test.py` trên base, D = `ban-nhap-wp1946.patch`, K = `.claude/dev/packet_loop.py`. Chuỗi bốn chữ số ghi rc của t136/222/231/235 theo thứ tự base/nháp.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 · `dinh-danh-helper-https` | **ĐÃ VÁ THẬT** trong đặc tả | Đường tương đối lần đầu `1111/1111` trên 12 máy. Đường chưa giải liên kết `1000/1000` trên máy liên kết. Ba đột biến coi stderr lần đầu của version, exec-path, ldd là lỗi đều `1111/1111` trên máy script đọc được. Hai đột biến Git cũng khớp trên ELF. S:31–42 bắt buộc đo trước. |

**Đóng 1/1 lớp lượt trước. Một lớp kế thừa khác tái mở, P2.**

## 2. Đối tượng và môi trường

- HEAD detached `c6f231bef33ba8acf8872a47f786b33c731c4dcb`.
- Tree `52b80a0a4f9b63dce471562dd329f1434d43402a`.
- Base `dfe55b83c7556d3698198184fbec92e4e54749e1`.
- Blob đặc tả `3c6aa4488c27df5ffdb62860d0d9d14077e9fb2d`. SHA-256 blob và checkout khớp, rc=0.
- Reviewer `openai_codex / openai / codex_cli / machine`, run `2de2c2d3`. Executor dự kiến Claude. Model/effort phục vụ chưa đo độc lập.
- Linux x86_64, Python 3.13.18, Git 2.43.0. Sandbox `workspace-write`, checkout chỉ đọc. Phép thử hai GID chạy ngoài sandbox sau khi được cấp quyền, tiến trình thử đã hạ quyền. Không mạng.

## 3. Bảng nghiệm thu

`git apply --check` và `git apply` rc=0 trên bản sao. Chạy riêng `python3 ops/lease_publish_test.py --chi-ca=tNNN_`. `unshare -m true` rc=1, dùng Git chuyển tiếp và điều chỉnh đường dẫn tương ứng trên bản sao theo S:56.

| Mục | Kết quả tự đo |
|---|---|
| A1 | **passed** trên nháp. Năm ca base rc=1 đúng nguyên nhân TLS. Sáu ca nháp rc=0, 1/1 từng ca, không skip. Catalog 107/101/3/3 → 107/104/3/0. |
| A2 | **failed** khi mở rộng. 58 biến thể gồm đối chứng × 12 máy, 5.568 lượt chạy. 684/696 cặp khớp. Đối chứng toàn bộ `0000/0000`. Mười hai lệch do import của nháp. Máy thứ 13 phát hiện F02. |
| A3 | **passed**. 19/19 đột biến rc=1 đúng chốt trên cả container và ELF. Hai đối chứng rc=0. |
| A4 | **passed**. AST và so thân hàm rc=0. Ngoài M1/t314 còn đúng t256/257/310, gồm `getattr` tại T:19597. Ba ca rc=0 hai bên. |
| A5 | **not_run** theo chỉ thị. Đếm 352→353 ID duy nhất, không mất ca. |
| A6 | **passed** trên bản sao. Ruff 0.16.9 `check --no-cache --select F` hai bên, `git diff --check`, `--name-only`, `packet_loop.py doctrine-scan --root .`, `adr-song --root .`, `ops/bash_nen.py quet` đều rc=0. Một tệp +88/−4, 20 tệp doctrine, 70 ADR. `loi_ruff_ci()` riêng rc=0, ba probe. |
| A7 | **not_run** Windows native. t193 rc=0 hai bên. K6 cô lập với 353 ID trả 0 khi toàn passed, 12 khi 13 skipped. |
| A8 | **not_run** CI. Có đường dispatch đúng SHA. Phải phân biệt SHA merge tổng hợp với head PR. `.github/workflows/ci.yml:25–43,716–722,809–816`, `.github/workflows/ci-dot-bien-du.yml:9–22,46–54`. |

## 4. Finding

### F02 · P2 · `mat-phu-ho-so-tls-that`

S:32–44,46–52,61,86. P:1724–1728,1773–1785,1845–1855. D:16–23,34–39.

**Bất biến 2 sai.** Git chạy trực tiếp được chưa bảo đảm `shutil.which` chọn Git ấy. Python kiểm `os.access` theo danh tính thực, còn thực thi dùng danh tính hiệu lực. Xem `/usr/local/lib/python3.13/shutil.py:1481–1483,1496,1574–1575`.

**Phản chứng đã chạy.** Dựng PATH tối thiểu gồm hai thư mục trên bản sao. Git thứ nhất là bản sao binary `/usr/bin/git`, mode 0754, nhóm 44572. Git thứ hai khai GnuTLS 3.6.2. Tiến trình có GID thực 44571, hiệu lực 44572.

Máy Linux, Git thứ nhất không liên kết, `os.access(X_OK)` trả False, kiểm theo quyền hiệu lực trả True. Ba lần đo độc lập đều cho exec-path đúng `/usr/lib/git-core\n` rc=0, build-options không TLS rc=0, helper `#!`, ldd rc=1. Đủ sáu vế ổn định.

Sản phẩm nguyên vẹn chọn Git thứ hai, trả **0, GnuTLS 3.6.2**. t314 xác nhận `container=True`, sản phẩm rc=0.

Đột biến duy nhất tại P:1725 thêm `mode=os.F_OK` vào `shutil.which`, bỏ kiểm quyền thực thi. Giữ nguyên cả hai đường dẫn mô phỏng.

| Biến thể | Base/nháp |
|---|---|
| Nguyên vẹn | `0000/0000` |
| Bỏ X_OK | **`1111/0000`** |
| Bỏ X_OK, thêm chốt độc lập | `1111/1111` |

t314 nháp vẫn rc=0. Mô phỏng bổ sung cho t139 cũng rc=0, 104/107 sau khi bổ sung `sleep` thiếu trong PATH của giàn thử. Hai lượt thiếu `sleep` trước đó rc=1 tại S8.

**Vá cả lớp.** Bổ sung điều kiện độc lập xác nhận Git thứ nhất đủ điều kiện được bộ phân giải nguyên vẹn chọn, gồm `os.access(GIT_CONTAINER, os.X_OK)`. Giả lập quyền này trong M3, thêm tình huống quyền thực và hiệu lực khác nhau vào A2, đột biến bỏ chốt vào A3. Bản thử giữ sáu ca container rc=0, gỡ chốt khiến t314 rc=1 đúng tình huống mới.

### Lưu ý thi công riêng cho bản nháp

D:33 import `unittest.mock` trước phép đo, trái thứ tự S:31. Tại P:1862, thay giá trị TLS bằng `tls if "ssl" in sys.modules else ""` cho `0100/0000` trên cả 12 máy. t222 base chưa nạp `ssl`, nháp đã nạp. Dời import xuống nhánh thử lại khôi phục t222 rc=1 trên 12/12 máy. Đây là sai khác của nháp mà đặc tả đã cấm.

## 5. BẢNG LỚP

Nguồn chung dac_ta/3, SHA đầu báo cáo. Đã đối chiếu bảy verdict wp1936 và wp1942.

| class_slug | Kết quả |
|---|---|
| `dinh-danh-helper-https` | F01 đóng trong đặc tả, kiểm theo mục 1 |
| `mat-phu-ho-so-tls-that` | F02 mở P2. Hai máy U+00A0, CR của `wp1942-dac_ta-3.md:54–72` đã khớp `1111/1111` với regex hẹp, bỏ Linux và chuyển exec-path. Còn lệch lựa chọn executable |
| `phan-nhanh-tls-may` | Mô phỏng bằng mã Windows thật giữ Schannel 10.0.20348 và OpenSSL 3.2.3, mở DLL 1/1. Thiếu TLS trên Windows/Darwin đều 12/12 |
| `uu-tien-tls-build-options` | Bỏ từng backend trên script tương ứng, kể cả GnuTLS sau CR, đều `1111/1111` |
| `kieu-va-bam-ho-so` | ELF khớp MappingProxyType `1001`, float `1111`, proxy `1100`, image `0110`, audit `0001` |
| `ho-so-bi-sua-tai-cho` | A3 bắt sao chép và sửa tại chỗ ở cả hai nhánh |
| `windows-skip-k6` | S:66 giữ skipped và dự liệu miễn đúng SHA |
| `catalog-va-tap-id` | Sạch A1/A4 |
| `write-set-va-tham-quyen` | Sạch về phạm vi và kích thước |
| `gate-tinh` | Sạch A6 |
| `ci-va-neo-sha` | A8 đo được qua dispatch |
| `tach-packet-va-lich-su` | Ba lớp kế thừa đúng cấu trúc Q3 |

## 6. Phân loại và giới hạn

- Windows **required**. ADR-0060:43–53, bước 1 không thuộc làn lưu trữ, bước 2 khớp S:4, dừng.
- `review_class: sensitive`, `full_mutant_audit: required`. Classifier rc=0 tại P:427–449, K:3461–3481.
- `pham_vi_e` không chạm E4/E5. Giữ E2/E3 theo S:93–94.
- F02 là lần thứ ba quy đổi của lớp kế thừa, cần `xet_lai_cach_lam` mới. Đã dùng ba revision. Nếu cần revision mới, áp thu hẹp hoặc tách theo ADR-0069:45–76. Chưa chạm dừng cứng Q4. Giữ quyết định chủ kho tại S:9,92.
- Chưa kiểm Windows native, macOS thật, toàn suite, CI và authority trực tuyến. Chưa có ứng viên mã.

`kiem-verdict --truoc` rc=0. Dọn scratch rc=0. HEAD, tree, diff, index, untracked và ignored không đổi tại hai mốc quan sát.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1946",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "bfb5a339b51e553d929e19aeeb154868b565e4b24d405ab5ba329d5f6e6cebb6",
  "luc": "2026-12-26T13:47:38Z",
  "reviewer": {
    "provider": "openai_codex",
    "model_family": "openai"
  },
  "nguon": "stdout của lượt dac_ta/3",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F02",
      "class_slug": "mat-phu-ho-so-tls-that",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dinh-danh-helper-https",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "mat-phu-ho-so-tls-that",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "dinh-danh-helper-https",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "S:31–42 buộc đo trước. Đường tương đối 1111/1111, chưa giải liên kết 1000/1000, ba cảnh báo đầu 1111/1111. Dời import của nháp theo S:31 khôi phục t222 rc=1 trên 12/12 máy."
    }
  ]
}
```

KET_LUAN: changes_requested
