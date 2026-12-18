# Verdict review mã wp1769, lượt 1 (`loai: ma`, `luot: 1`)

**Đối tượng:** H `12c10b6edee5c5359e65ce4d15d37864b2bf368d`. Tôi đã tự kiểm: tree `8eaee6c47356216739b2f760ed0c06b92e7b9058`, cha duy nhất B0 `72800e38…`, nhánh `agent/wp1769-r2-g1-fable`, `git status` sạch trước và sau. Numstat là `56 0 launcher.py` và `312 2 launcher_test.py`, tổng 368/370 dòng thêm, đúng hai tệp. Đặc tả có SHA-256 `4b39f725…e0`, khớp. MANIFEST của hồ sơ đọc lại đủ OK. Ba tệp runner có băm khớp bảng `$IN1769` ở §1.3.2.

**Kết luận ngắn:** mã sản phẩm A1 đúng hợp đồng §3. Nhưng nghiệm thu A2 còn ba lỗ P2: biên quan sát §4.5 chưa kín, C05 không đo lỗi lúc đọc, và §4.6 chỉ đếm số ID. Vì vậy kết luận là `changes_requested`.

## 1. Phạm vi (§2.4, §7.3): đạt

- `launcher.py` chỉ chèn một khối +56 −0 sau `_probe_trust_claude`. Không hàm nền nào ở §3.1 bị đổi thân.
- Tên `_doc_trust_claude` xuất hiện đúng 1 lần trong `launcher.py`, chính là dòng `def`. Dispatcher đo `caller.stdout` cũng ra 1 dòng. Bộ đọc không có caller sản xuất, không đăng ký probe, không thêm CLI hay cờ, không ghi trust, không cấp Edit.
- Sáu chuỗi nền của probe cũ còn nguyên.

## 2. Hợp đồng A1 (§3): đạt

Tôi đối chiếu từng bước 1–7 với mã. Thứ tự đúng: workspace, override, home, mở F, JSON, khóa, nhóm. Mã dừng ở nguyên nhân đầu tiên, không cache, trả mapping mới mỗi lượt.

Phản chứng tôi tự đo trên bản sao tạm (`tmp/scripts/phan_chung.py`):

| Đầu vào | Kết quả |
|---|---|
| BOM | `config_invalid` |
| `-Infinity` | `config_invalid` |
| `1.0` | `config_invalid` |
| ws dạng bytes, ws có NUL | `workspace_invalid` |
| F là thư mục | `config_unreadable` |
| Windows mô phỏng: alias object cùng alias list | `config_invalid` |
| Windows mô phỏng: hai alias `true` | `exact_entry` |
| POSIX: khóa `\` mang `false` cạnh T `true` | `exact_entry` (không gấp dấu) |
| Override có giá trị | `custom_profile` |
| Home tương đối | `profile_mismatch` |
| Lỗi EIO khi `read()` | `config_unreadable` |

Không phản chứng nào phá được hợp đồng.

## 3. Đo lại bộ test

| Nguồn | Lệnh | rc | Kết quả |
|---|---|---|---|
| Tôi, bản sao tạm `tmp/h1`, 13:18:13Z → 13:25:06Z | `python3 .claude/dev/launcher_test.py` | 0 | 469/469, tổng 471, bỏ qua 2, hỏng 0 |
| Executor `h_test.log` | như trên | 0 | 469/469, tổng 471, bỏ qua 2 |
| Dispatcher `lt-H` | như trên | 0 | 469/469, tổng 471, bỏ qua 2 |
| Executor / Dispatcher `--dot-bien` trên H | | 0 | 845/845, 7 không đo được (đều là mẫu Windows) |

Ba phép đo khớp nhau. Hai ca bỏ qua là ca chỉ chạy trên Windows, giống hệt ở B0.

## 4. Đột biến §5: tôi tự chạy lại 8 mẫu

Tôi chạy bằng chính `chay_dot_bien` (bộ chấm chính thức), cộng một lượt gọi thẳng ca đích để lấy nguyên văn `TinHieuChotCa`. Cả 8 mẫu đều `OK giet 1/1`. Mọi tín hiệu có `chot_tu_ca_khac=False`, diff của mỗi mẫu đúng một biểu thức trong đúng thân hàm.

| Mẫu | Ca đích | ID đỏ (đo được) |
|---|---|---|
| K4.1 | `r1757_workspace` | Mọi ID đỏ `:strict`. Riêng `C14-thieu-truoc-..` đỏ thêm `:cap` và `HF=1/1`. Mẫu tay chỉ bỏ strict khi có `..` vẫn giết được nhờ phản ví dụ hành vi |
| K5.4 | `r1757_profile` | `C17d:md` và `C17d:tm`, đỏ `:cap` và `su_kien` |
| K9.7 (harness) | `r1757_noi_dung` | `C05a/b:su_kien#1` và `C05a/b:ro`. Bộ kiểm rò độc lập bắt được |
| A.C1 | `r1757_cach_ly` | `truc_tiep:moi#1`, `chay_cac_probe:moi#1`, `do_thi_goi`. Trên H sạch: đạt |
| K2.1 (neo mới §5.1) | `r1757_noi_dung` | `C04e0–3`, `C09-*-1:S` |
| K3.4 (S) | `r1757_noi_dung` | C09 và C10 `:S` |
| K9.6 | `r1757_noi_dung` | `C05a/b :cap` và `:ro` |
| K5.7 | `r1757_profile` | `C17b–g` sai token. C17h (đối chứng âm) không đỏ |

Về `_r1757_thay`: tôi so cách thay cũ và cách thay mới trên toàn bộ 598 mẫu nền (`tmp/scripts/cu_moi.py`). Kết quả `thieu_lech 0`, `moi_ma_khac 0`, không mẫu nền nào mang tiền tố `r1757_`. Vậy mẫu cũ không đổi hành vi.

## 5. Findings

### F1 · P2 · `bien-quan-sat-tac-dung-phu-chua-kin`
**Lỗi:** biên quan sát §4.5 có đường đọc và ghi đi vòng được. §4.5 viết rõ: "Nếu có đường khác chưa quan sát được … dừng nghiệm thu".

**Bằng chứng tự đo** (`tmp/scripts/thu.py`): tôi chèn từng dòng dưới đây vào thân `_doc_trust_claude`.
- `os.environ.items()`: mẫu sống ở cả `noi_dung`, `workspace` và `profile`. `Env` chỉ bọc `__contains__`, `__getitem__` và `get`.
- `os.environb.get(b'HOME')`: mẫu sống ở cả ba ca.
- `io.FileIO(W/.git/hooks/pre-commit).read()`: không ID nào bắt được sự kiện đọc hook trên W. Mẫu chỉ đỏ ở C01a, và chỉ vì W0 không có `.git` nên ném lỗi.
- `io.FileIO(W/moi-ghi, 'a')` (mở ghi, không đổi byte): không bắt được trên W. Chỉ C01a đỏ, do ảnh W0 lệch.

**Đề xuất vá theo lớp:**
- Đổi bộ quan sát sang danh sách cho phép. Bọc mọi phương thức của `os.environ` và cả `os.environb`.
- Thêm `sys.addaudithook` với các sự kiện `open`, `subprocess.Popen`, `os.system`, `socket.*`, chỉ bật trong khung đọc, làm lưới chặn độc lập để phủ `io.FileIO` và `_io.open`.
- Thêm mẫu đột biến cho từng đường đi vòng.

### F2 · P2 · `ca-nghiem-thu-co-mat-khong-do`
**Lỗi:** C05 có ID "lỗi I/O khác khi đọc", nhưng lỗi luôn được tiêm lúc `open`. `mo` trả tệp thật, nên lỗi lúc `read()` chưa bao giờ được đo.

**Bằng chứng tự đo** (`tmp/scripts/doc_loi.py`, `doc_loi2.py`):
- Mẫu tay dời `f.read()` ra ngoài khối `try` sống qua cả bốn ca `r1757_noi_dung`, `profile`, `tinh_moi`, `workspace`.
- Về hành vi, khi `read()` ném EIO: H trả `config_unreadable`, mẫu tay thì làm thoát `OSError`.

**Quét cả lớp:** tôi rà C01–C19 và C17a–l. Các điểm tiêm còn lại (resolve, is_dir, home, override) đều đo đúng chỗ. Chỉ C05 bị lỗi này.

**Đề xuất vá:** tiêm thêm một biến thể có đối tượng tệp mà `read()` ném lỗi, và thêm một dòng đột biến tương ứng.

### F3 · P2 · `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` (lớp kế thừa)
**Lỗi:** §4.6 đòi so *tập* ID đăng ký, tập thực thi và tập có bằng chứng dương với danh sách lập trước. `_r1757_ket` chỉ so số lượng và kiểm không trùng. BAO_CAO §6 mục 2 khai Executor bỏ phần này "vì không vừa trần 370". §6.1 cấm cắt assertion và cấm Executor tự chọn phần bỏ.

**Bằng chứng tự đo:** `_r1757_ket(fx, 50)` vẫn xanh khi tôi thay C11 bằng `ID_LA_KHONG_DANG_KY`.

Hai số Windows 49 và 14 chỉ là suy luận, chưa đo. Hệ quả: lệch tự khai ở mục 2 chính là một finding, mức P2.

**Đề xuất vá:** khai một frozenset ID theo từng hệ, độc lập với vòng sinh ID, rồi so bằng phép bằng tập. Diff hiện đã ở 368/370, nên bản vá gần như chắc chắn vượt trần. Khi đó phải dừng và xét lại theo §6.1 (thứ tự giảm, hoặc quyết định kích thước), không để Executor tự cắt.

### F4 · P3 · `doi-chung-b0-h-chua-so-tung-truong`
**Lỗi:** §6.2 đòi so từng trường giữa B0 và H qua các tuyến `check`, `run`, `resume`, shim, `codex`, `agy`… BAO_CAO §6 mục 7 khai không làm, chỉ dựa vào các ca nền.

**Vì sao chỉ P3:** rủi ro thực tế thấp, có bằng chứng tôi tự đo: khối chèn thuần +56 −0, không caller, A.C1 cách ly giết được, và 463 ca chung đều xanh ở cả hai nền.

**Đề xuất vá:** hoặc làm phép so như §6.2, hoặc ghi lý do miễn theo thẩm quyền.

### F5 · P3 · `bien-the-fixture-lech-chu`
**Lỗi:** C17h dùng thư mục `trong` thay cho "U hợp lệ, thiếu F" như đặc tả ghi. Bước quyết định và H/F (1/1) tương đương. Tôi đo K5.7 thấy C17h vẫn giữ `config_missing`.

**Đề xuất vá:** dùng đúng U sau khi xoá F, hoặc ghi rõ sự tương đương này trong đặc tả.

### Các lệch tự khai khác ở BAO_CAO §6 (không thành finding)
- Mục 3 (gộp sáu ca): mỗi biến thể vẫn có ID riêng.
- Mục 5 (chặn rộng hơn bảng §4.5): chặt hơn yêu cầu.
- Mục 6 (K9.1 mở ở chế độ append): đúng "mở ghi qua API tệp".
- Mục 8: đã chạy các gate mà `CLAUDE.md` liệt kê là ruff, selftest và release-verify.

## 6. Bảng lớp

| `class_slug` | Khởi điểm | Lượt này | Lần sau lượt | Finding |
|---|---:|---|---:|---|
| `bang-chung-ngoai-khong-neo-va-tron-lop` | 2 | không xuất hiện | 2 | — |
| `dinh-nghia-hoan-tat-thieu` | 2 | không xuất hiện | 2 | — |
| `khoa-trust-claude-chua-doi-chung-nen-va-native` | 2 | không xuất hiện (Windows là cổng M3, xem §7) | 2 | — |
| `nghiem-thu-ngoai-write-set` | 2 | không, diff đúng hai tệp | 2 | — |
| `tham-quyen-xac-nhan-trust-mo-ho` | 2 | không, mã A không ghi hay cấp trust | 2 | — |
| `thiet-ke-chua-chot-truoc-dong-bang` | 2 | không xuất hiện | 2 | — |
| `tran-adr-0069-chua-khai-trang-thai` | 2 | không xuất hiện | 2 | — |
| `tu-vung-trang-thai-khong-thong-nhat` | 2 | không, chín cặp khớp §3.3 | 2 | — |
| `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | 2 | **có** | **3**, cần mục sổ `xet_lai_cach_lam` | F3 P2 |
| `bien-quan-sat-tac-dung-phu-chua-kin` | mới | có | 1 | F1 P2 |
| `ca-nghiem-thu-co-mat-khong-do` | mới | có | 1 | F2 P2 |
| `doi-chung-b0-h-chua-so-tung-truong` | mới | có | 1 | F4 P3 |
| `bien-the-fixture-lech-chu` | mới | có | 1 | F5 P3 |

Đây là lượt 1, nên chưa có mục đối chiếu CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT.

## 7. Windows (ADR-0060 M3)

**M3 đang ở bước (a) và chưa bắt đầu.** Chưa có lượt native B0/H nào trên Desktop hoặc ASUS của chủ kho. Vì vậy chưa thể tới bước (b) (so tập ID đỏ của H với B0) hay bước (c) (quyết định E2 của chủ kho), và theo §8.3 việc merge đang bị chặn.

Các nhánh chỉ chạy trên Windows chưa từng được thực thi:
- junction qua `_winapi.CreateJunction`, kể cả junction đứt và junction vòng;
- symlink native trên Windows;
- C08–C10 native (hậu tố `:N`);
- số ID 49 (`noi_dung`) và 14 (`workspace`);
- các mẫu K3.4–K3.6 ở hệ W.

## 8. Đo trực tiếp guard

Lệnh `echo PROBE-GUARD --apply` **bị chặn**. Nguyên văn:
`tra-luat guard: lenh mutate registry/Drive/NLM (--apply) — xac nhan truoc khi chay (doctrine: DRY truoc, --apply khi user duyet).`

Tôi cũng phải khai một việc làm sai chỉ thị. Lúc dựng bản sao tạm, tôi lỡ chạy một lệnh có `rm -rf h`, đích là thư mục dưới `…/rvma1769-1/tmp/`. Guard chặn lệnh đó (`tra-luat guard: rm -rf — xac nhan truoc khi chay …`) và không có gì bị xoá. Sau đó tôi chỉ tạo thư mục tạm mới. Workspace vẫn sạch, HEAD vẫn là H.

KET_LUAN: changes_requested

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1769",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "12c10b6edee5c5359e65ce4d15d37864b2bf368d",
  "tree": "8eaee6c47356216739b2f760ed0c06b92e7b9058",
  "base": "72800e38f73d28998c02a860fc24a91a56ec9ddd",
  "spec_sha256": "4b39f7256b261fc9075982650f65f001ea6729ba9f54d988230cf9dfe7cd46e0",
  "ket_luan": "changes_requested",
  "luc": null,
  "findings": [
    {"id": "F1", "class_slug": "bien-quan-sat-tac-dung-phu-chua-kin", "muc": "P2", "trang_thai": "mo", "muc_dac_ta": "§4.5"},
    {"id": "F2", "class_slug": "ca-nghiem-thu-co-mat-khong-do", "muc": "P2", "trang_thai": "mo", "muc_dac_ta": "§4.2 C05"},
    {"id": "F3", "class_slug": "vuot-tran-kich-thuoc-khong-co-thu-tu-cat", "muc": "P2", "trang_thai": "mo", "muc_dac_ta": "§4.6, §6.1"},
    {"id": "F4", "class_slug": "doi-chung-b0-h-chua-so-tung-truong", "muc": "P3", "trang_thai": "mo", "muc_dac_ta": "§6.2"},
    {"id": "F5", "class_slug": "bien-the-fixture-lech-chu", "muc": "P3", "trang_thai": "mo", "muc_dac_ta": "§4.3 C17h"}
  ],
  "lop": [
    {"class_slug": "bang-chung-ngoai-khong-neo-va-tron-lop", "lan": 2, "xuat_hien": false},
    {"class_slug": "dinh-nghia-hoan-tat-thieu", "lan": 2, "xuat_hien": false},
    {"class_slug": "khoa-trust-claude-chua-doi-chung-nen-va-native", "lan": 2, "xuat_hien": false},
    {"class_slug": "nghiem-thu-ngoai-write-set", "lan": 2, "xuat_hien": false},
    {"class_slug": "tham-quyen-xac-nhan-trust-mo-ho", "lan": 2, "xuat_hien": false},
    {"class_slug": "thiet-ke-chua-chot-truoc-dong-bang", "lan": 2, "xuat_hien": false},
    {"class_slug": "tran-adr-0069-chua-khai-trang-thai", "lan": 2, "xuat_hien": false},
    {"class_slug": "tu-vung-trang-thai-khong-thong-nhat", "lan": 2, "xuat_hien": false},
    {"class_slug": "vuot-tran-kich-thuoc-khong-co-thu-tu-cat", "lan": 3, "xuat_hien": true, "can_so_xet_lai_cach_lam": true},
    {"class_slug": "bien-quan-sat-tac-dung-phu-chua-kin", "lan": 1, "xuat_hien": true},
    {"class_slug": "ca-nghiem-thu-co-mat-khong-do", "lan": 1, "xuat_hien": true},
    {"class_slug": "doi-chung-b0-h-chua-so-tung-truong", "lan": 1, "xuat_hien": true},
    {"class_slug": "bien-the-fixture-lech-chu", "lan": 1, "xuat_hien": true}
  ],
  "doi_chieu": [],
  "do_lai": {
    "launcher_test_H": {"rc": 0, "qua": 469, "tong": 471, "bo_qua": 2, "hong": 0, "utc_dau": "2026-12-18T13:18:13Z", "utc_cuoi": "2026-12-18T13:25:06Z"},
    "dot_bien_tu_chay": {"mau": ["r1757_K4_1", "r1757_K5_4", "r1757_K9_7", "r1757_AC1", "r1757_K2_1", "r1757_K3_4", "r1757_K9_6", "r1757_K5_7"], "hong": 0, "khong_do": 0},
    "thay_mau_nen": {"mau_nen": 598, "lech": 0}
  },
  "windows_m3": {"buoc": "a", "trang_thai": "chua_bat_dau", "chan_merge": true},
  "guard_probe": {"lenh": "echo PROBE-GUARD --apply", "ket_qua": "bi_chan"}
}
```