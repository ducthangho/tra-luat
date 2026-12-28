# Review đặc tả WP2072 r3 — lượt 5

**Approve đặc tả.** Cả hai finding lượt trước đã được vá thật. Không phát hiện finding mới hoặc lớp tái mở.

| Mức | Còn mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 0 |

## 1. Mốc review

| Trường | Giá trị |
|---|---|
| Packet | `wp2072`, revision 3, generation 1 |
| reviewed_sha | `d746db95d5f66931efb5ac9172b9bad266310faf` |
| reviewed_tree | `aa7b3db529c8bae0b64f7ccdf02fafc93b1d0855` |
| Baseline | `125fca1122cca342f62256484c9a2b18934fd5e0` |
| SHA lượt 4 | `28744acde1d4c349d3517f4121a175ccd1e97334` |
| spec_sha256 | `d8e8d48817beebca0e81474b02c3ec00b646be641277c53e8b6d58ab922c7a37` |
| Run | `bac75d5a700c4464b048c34bf9ae4dd8` |
| Provider | `openai_codex`, họ `openai` |
| Surface / transport | `codex_cli` / `machine` |
| Model | GPT-6 theo nhận dạng phiên. Model ID phục vụ và effort độc lập `KHONG_DO_DUOC` |
| Môi trường | Windows, Python 3.12.10, Git 2.56.0.windows.4 |
| Sandbox | `workspace-write`, thực hiện review chỉ đọc |
| Review Class | `sensitive` |

Đã đối chiếu 13/13 tệp thuộc diff từ baseline với blob tại exact SHA. Bản đặc tả trong checkout khớp nguồn Git.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ops/specs/wp2072/review/dac-ta-4/VERDICT.md` và `ops/specs/wp2072/review/verdict_lop/dac_ta-4.json`.

### F12 · P2 · `dinh-danh-provider-executor`

**ĐÃ VÁ THẬT.**

Vị trí `ops/specs/wp2072-r3.md:24–26`, `ops/lease_publish.py:175–226`, `.claude/dev/packet_loop.py:112–134`.

Đọc YAML trực tiếp từ blob của hai commit bằng `python -B`, dùng `yaml.safe_load`, rồi gọi các hàm kiểm identity hiện hành.

| Phép đo | Lượt 4 | Lượt 5 |
|---|---|---|
| `executor` | `antigravity` | `google_antigravity` |
| Thuộc `lease_publish.PROVIDERS` | Không | Có |
| Thuộc `packet_loop.PROVIDERS` | Không | Có |
| `_kiem_provider_identity()` | Từ chối, mã 8 | Chấp nhận |
| `_identity()` cho Executor | Từ chối, mã 2 | Chấp nhận |
| `_identity()` cho Reviewer | `codex`/`openai` | `codex`/`openai` |

Lệnh đo tổng hợp rc 0. Hai bảng provider đều trả `('claude', 'codex', 'google_antigravity', 'deepseek')`.

Bộ thuộc tính kiểm thử được cả hai validator chấp nhận:

```yaml
provider: google_antigravity
execution_surface: antigravity
transport: machine/local
model_family: gemini
```

Đã quét các khai báo provider, Executor, Reviewer, surface và transport trong đặc tả cùng các tệp phụ trợ. Không còn khai báo sai cùng cơ chế.

`gemini` là giá trị dùng để kiểm tương thích theo yêu cầu. Họ model Executor thực chạy vẫn phải được ghi nhận khi cấp lease và thi công.

### F13 · P3 · `sao-chep-nguong-lop-lap`

**ĐÃ VÁ THẬT.**

Vị trí `ops/specs/wp2072-r3.md:134–147`, đối chiếu `docs/adr/0069-dung-som-vong-va.md:30–75,110–135`.

Lệnh quét thực hiện bằng `rg -n -i` với các nhóm từ khóa `ADR-0069`, `trần`, `ngưỡng`, `lặp`, `lần`, `dừng cứng`, `xet_lai`, `hội tụ`, `lời gọi`, `50%`. Rc 0.

| Vị trí | Kết quả |
|---|---|
| Dòng 3 | Dòng khai ADR-0069 hợp lệ |
| Dòng 37, 67–68 | Lịch sử review và mục sổ |
| Dòng 134–136 | Dẫn nguồn quy tắc dừng và thẩm quyền |
| Dòng 141–145 | Số lần xuất hiện thực tế, khớp lịch sử JSON |
| Dòng 147 | Chỉ trỏ tới ADR-0069 Q3, Q4 và Q6 |

Không còn đoạn quy định lại con số trần hoặc ngưỡng lớp lặp trong đặc tả. Các dòng ngữ cảnh có sẵn trong patch và số liệu lịch sử đã được phân biệt với quy định mới.

## 3. Kiểm diff và tính toàn vẹn

`git diff --name-status 28744acde1d4c349d3517f4121a175ccd1e97334 d746db95d5f66931efb5ac9172b9bad266310faf` trả rc 0, đúng ba tệp.

```text
M  ops/specs/wp2072-r3.md
A  ops/specs/wp2072/review/dac-ta-4/VERDICT.md
A  ops/specs/wp2072/review/verdict_lop/dac_ta-4.json
```

`git diff -U0` trên đặc tả xác nhận đúng hai dòng thay đổi tại 24 và 147.

`git diff --exit-code` trên bốn tệp phụ trợ trả rc 0. Đọc lại từng blob bằng `git cat-file blob` và tính SHA-256 bằng Python, rc 0.

| Tệp | Byte | SHA-256 | Đối chiếu |
|---|---:|---|---|
| `van-ban.patch` | 30.302 | `42c7f1fed59da35917dde653252e23129d236864767132c8f58a2b54837081a8` | Nguyên byte, khớp dòng 76 |
| `kiem.py` | 4.723 | `2151f39d31598645bb2fced8a4297765013530f5014b8b4e656ef7ff5afc97ee` | Nguyên byte, khớp dòng 99 |
| `ca.py` | 1.613 | `330a5d1aecb966360e65415f8de2f4ef39f5873e2ff8b6703456d869d6d0f461` | Nguyên byte, khớp dòng 117 |
| `so-lieu.tsv` | 7.008 | `c6e3f7b3f78546389ebb9bddde3c2c673bf78b1ed76095f590175fd8f42a1a0f` | Nguyên byte |

**Giới hạn đối chiếu TSV.** Đặc tả không công bố SHA-256 của `so-lieu.tsv`. Băm trên được reviewer tự tính. Đếm lại bằng `csv.reader` được 104 nhánh riêng, 95 thành công, 9 thất bại, 8 đỏ ở bộ test và 1 đỏ selftest. Khớp dòng 61. Không có căn cứ mở finding vì thiếu băm riêng của dữ liệu bối cảnh này.

## 4. Bảng đo độc lập

| Lệnh hoặc phép đo | Rc | Kết quả |
|---|---:|---|
| `git diff --check` từ lượt 4 và từ baseline | 0 | Sạch |
| `git apply --check ops/specs/wp2072/van-ban.patch` | 0 | Áp sạch |
| `git apply --numstat` | 0 | 6 tệp, +116/−25 |
| Đối chiếu YAML write set, patch và `kiem.py:17–20` | 0 | Khớp 6/6 đường dẫn |
| Đếm ba trường chờ điền của ADR-0072 | 0 | Mỗi trường xuất hiện đúng một lần |
| `_tinh_lop_tu_write_set()` | 0 | Cả sáu tệp đều `sensitive` |
| `phan_loai_packet_loop()` | 0 | `chay`, chạm 4 tệp phụ thuộc |
| Đối chiếu `CHECK_BAT_BUOC` | 0 | Khớp đủ 5 check |
| Đếm ID theo lựa chọn của `ca.py` | 0 | 40 + 17 + 98 + 2 = 157 |
| `packet_loop_test_manh.chia(ids,16)` theo bộ lọc Linux | 0 | 2.047/2.049 ID, đúng hai ca dài ngoài PR |
| Đếm `MUTANTS` | 0 | 2.221 |
| Đếm lại tám vị trí cổng ở đặc tả:154–163 | 0 | Khớp toàn bộ bảng |

Đã đọc lại nội dung patch, hợp đồng A1–A4 và ranh giới phạm vi. Không phát hiện mâu thuẫn mới khiến Executor thi công sai hoặc nghiệm thu sai.

### Windows và M9

| Phạm vi | Windows theo M3 | M9 |
|---|---|---|
| Sáu tệp thi công | `not_required`, bước 3 | Không bắt buộc |
| Toàn bộ diff đặc tả từ baseline | `required`, bước 2 | Chạm M9 nếu đi qua PR |
| Diff riêng lượt 4 → 5 | `not_required`, bước 3 | Không bắt buộc |

Kết quả phân loại phù hợp với phạm vi mà đặc tả dòng 126 đã giới hạn.

## 5. Kiểm biên nhận verdict

Đã chạy:

```powershell
python -B .claude/dev/packet_loop.py kiem-verdict ops/specs/wp2072/review/verdict_lop/dac_ta-4.json --truoc ops/specs/wp2072/review/verdict_lop/dac_ta-3.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2072 dac_ta-4 ket_luan=changes_requested
```

`doi_tuong` lượt 4 khớp SHA-256 thực tế của đặc tả tại `28744acde1d4c349d3517f4121a175ccd1e97334`.

Đã kiểm tiếp chuỗi lượt 1–4 và bản ghi dự kiến lượt 5 trong bộ nhớ bằng `_vl_noi_tai()` và `_vl_chuyen()`. Rc 0, tập lớp mở lượt 5 rỗng, chuyển tiếp 4 → 5 hợp lệ. Không ghi tệp JSON mới.

## 6. BẢNG LỚP

Theo ADR-0068 Q1 và ADR-0069 Q5, chỉ đưa hai lớp còn mở ở lượt liền trước. Nguồn chung là lượt 4 tại `28744acde1d4c349d3517f4121a175ccd1e97334`.

| class_slug | Finding trước | Finding lượt 5 | Mức mở | Trạng thái | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `dinh-danh-provider-executor` | F12 · P2 | `[]` | `null` | `dong` | Sửa provider chuẩn, cả hai validator chấp nhận bộ identity |
| `sao-chep-nguong-lop-lap` | F13 · P3 | `[]` | `null` | `dong` | Thay ngưỡng bằng con trỏ, quét toàn bộ đặc tả không còn bản chép quy định |

- Lớp mở đầu lượt — 2.
- Finding cũ được xác minh ĐÃ VÁ THẬT — 2/2.
- Lớp mới, lớp tái mở, finding còn mở — 0.
- Tỷ lệ hội tụ `|F|/|U| = 2/2 = 100%`.

Không phát sinh lần xuất hiện mới theo ADR-0069 Q4. Không có tín hiệu dừng cứng do hội tụ. Lượt này là lời gọi review đặc tả thứ hai của r3 và kết thúc bằng approve, phù hợp Q2–Q3.

## 7. Giới hạn và kết luận

- **Passed** — hai phép kiểm đóng lớp, diff, băm, write set, khả năng áp patch, phân loại, số liệu và chuyển tiếp verdict.
- **Failed** — không có phép kiểm quyết định nào thất bại trên ứng viên.
- **Skipped** — không có trong các phép kiểm đã chọn.
- **Not run** — selftest trọn bộ, bộ test dài, thực thi 157 ca A2, A1 với comment duyệt thật, A3, A4, Windows gate và full mutant audit.
- **Not measured** — authority trên GitHub, lease thi công, CI thực tế, model ID và effort phục vụ độc lập.

HEAD, tree, nội dung index và trạng thái tracked, untracked, ignored khớp giữa các mốc quan sát. Hai lệnh `git diff --exit-code` và `git diff --cached --exit-code` đều rc 0.

Không sửa tệp, không commit, không ghi GitHub, không gọi mạng.

**Approve đặc tả trên exact SHA đã nêu.** Quyền duyệt băm, cấp lease, audit và duyệt merge theo E5 vẫn thuộc chủ kho.

KET_LUAN: approve
