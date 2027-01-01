# Review độc lập wp2236 r1 — lượt 1

## Tóm tắt

**Đề nghị sửa đặc tả trước khi đóng băng.** Có một finding P2 về khai báo provider. Nội dung kỹ thuật M1, M2 và các tiêu chí A1–A4 đều khả thi. Bản thử tái hiện đúng bảng hiện trạng và giữ đủ 54/54 đột biến trên Linux.

| Thuộc tính | Kết quả |
|---|---|
| `reviewed_sha` | `2f218f7bd8e1c9cfa1e78609b6b15d4dc3649dba` |
| Tree | `9ab26862bf948008d852ecea8e68a971ba51d04f` |
| Mốc soạn | `348a37d0b7e7f96db4254baa15b71e022d976170` |
| Đặc tả | `ops/specs/wp2236-r1.md` |
| SHA-256 | `d3bf90a77bd8f4a258f843314108b72d2e38dc4015c4fa3d166697c291ce3904` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `8d585346` |
| Model / effort theo receipt | `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, sandbox `workspace-write` |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản local khớp SHA-256 được giao. HEAD, tree, diff, index và trạng thái worktree sạch ở đầu và cuối lượt. Mọi phép thử dùng bản sao ngoài checkout với `PYTHONDONTWRITEBYTECODE=1`.

## Bảng lớp

| class_slug | Finding IDs | Trạng thái | Mức cao nhất còn mở | Nguồn | Cách đóng lớp |
|---|---|---|---|---|---|
| `spec-provider-placeholder` | `f01` | `mo` | P2 | r1, lượt 1, `2f218f7` | Chốt executor hợp lệ trước khi đóng băng, kiểm lại toàn bộ khai báo provider và tính tương thích với lease |

Tổng cộng **1 lớp mở, 1 finding**. P0 = 0, P1 = 0, P2 = 1, P3 = 0. Lượt đầu chưa có finding trước để đối chiếu.

## Finding

### f01 — P2 — `spec-provider-placeholder`

**Vị trí:** `ops/specs/wp2236-r1.md:19–20`.

```yaml
executor: chon_khi_cap_lease
reviewer: chon_khi_cap_lease
```

**Vấn đề.** PROTOCOL §3.2 quy định `executor` thuộc tập `claude | codex | google_antigravity | deepseek`. Đây là trường của hợp đồng Packet Spec. Đổi executor sau khi đóng băng làm phát sinh revision mới.

R1 để việc chọn executor tới lúc cấp lease. Nếu đóng băng nguyên băm hiện tại, dispatcher sẽ phải thay giá trị thuộc hợp đồng đã đóng băng để cấp lease hợp lệ.

**Bằng chứng tự đo.** Đọc YAML của r1 bằng `yaml.safe_load`, sau đó gọi `_kiem_provider_identity` trong `ops/lease_publish.py` với `role=executor`, `assurance_target=cross_approved`.

| Executor | Reviewer | Kết quả |
|---|---|---|
| `chon_khi_cap_lease` | `chon_khi_cap_lease` | `provider không hợp lệ` |
| `claude` | `chon_khi_cap_lease` | `reviewer không hợp lệ` |
| `claude` | `codex` | Đạt |

Script phản chứng rc 0, bắt và ghi nhận hai ngoại lệ `Chan` như dự kiến. Đây là phép kiểm identity khi chuyển sang lease. Căn cứ trực tiếp cho lỗi đặc tả là §3.2.

Đã quét các trường provider trong toàn bộ r1 và tìm `chon_khi_cap_lease` trong kho. Chỉ thấy hai khai báo trên.

**Đề xuất.** Chốt executor được giao trước khi trình băm. Nếu chọn Claude thi công và Codex review thì khai `executor: claude`, `reviewer: codex`. Nếu reviewer được điều phối sau, có thể bỏ trường reviewer tùy chọn khỏi phần schema §3.2 và ghi yêu cầu assurance riêng. Tính lại băm và review revision sửa.

## Đã kiểm mà không thấy lỗi

### 1. Bảng hiện trạng Darwin

Tự chạy `timeout 110 python "$W/mac.py"` trên bản sao HEAD trước và sau `git apply "$W/thu.patch"`. Cả hai lượt rc 0. Trình giả lập bắt ngoại lệ từng ca nên kết luận dựa trên kết quả từng dòng.

| Ca | Nền tự đo | Bản thử tự đo |
|---|---|---|
| `r2175_danh_tinh_launcher` | Đạt | Đạt |
| `r2175_launcher_song_va_status` | Hỏng `song phai True` | Bỏ qua |
| `r2175_stop_mo_coi` | Hỏng, nhận `da_dung` | Bỏ qua |
| `r2175_giu_mo_coi_cuoi` | Đạt | Đạt |

**Bảng r1 đúng cả bốn dòng.**

Đo bổ sung bằng `sitecustomize.py` trong scratch để thay `platform.system()` cả ở tiến trình Python con và gây `FileNotFoundError` khi Python mở `/proc/*`. Hai ca giữ lại vẫn đạt, hai ca M2 vẫn bỏ qua.

### 2. Phụ thuộc nền và đột biến

- `r2175_danh_tinh_launcher` kiểm danh tính được ghi trước và sau khi chạy. `_khoa_danh_tinh` có nhánh Darwin dùng `ps -o lstart=`.
- `r2175_giu_mo_coi_cuoi` chủ động ghi `mo_coi` rồi kiểm việc giữ nhãn và danh tính khi chốt sổ. Ca này không cần `_launcher_song` chứng minh launcher đã chết. Điều kiện bỏ qua Windows hiện hữu vẫn giữ nguyên.
- Hai ca M2 thực sự cần kết quả đo riêng của Linux. Điều kiện mới nằm trước khi tạo tiến trình con.
- Bộ chạy tại `launcher_test.py:22476–22491` phân biệt ca đích bỏ qua, neutral hỏng và đột biến bị giết.

Chạy `chay_dot_bien()` trên bản thử, giới hạn registry ở `R2175_DOT_BIEN`, chia sáu nhóm chín đột biến, mỗi nhóm có hạn 115 giây. Cả sáu nhóm rc 0.

| Ca đích | Giết đúng đích | Không đo được |
|---|---:|---:|
| `r2175_danh_tinh_launcher` | 9/9 | 0 |
| `r2175_launcher_song_va_status` | 27/27 | 0 |
| `r2175_stop_mo_coi` | 14/14 | 0 |
| `r2175_giu_mo_coi_cuoi` | 4/4 | 0 |
| **Tổng** | **54/54** | **0** |

Không mất phép đo nào trên Linux sau M2.

### 3. Hành vi M1

Đối chiếu `launcher.py:379–380`, `1989–2025`, `4234–4312` với khối tài liệu tại `docs/GOI_AGENT_DA_NEN.md:861–867`.

- `TRANG_THAI_KET_THUC` có chín giá trị. Danh sách nền thiếu đúng `mo_coi`.
- `status` bổ sung `launcher_song` cho `dang_chay` ở cả chế độ danh sách và `--id`.
- `_launcher_song` trả `None` ngoài Linux. `null` không chứng minh launcher chết.
- `stop` chọn `mo_coi` khi `song is False`, giữ nhãn nếu sổ đã kết thúc. Khi thiếu PID hoặc khóa danh tính con, các nhánh từ chối vẫn có hiệu lực.

M1 diễn đạt đúng hành vi. Quét các danh sách trạng thái trong tài liệu và những tệp Markdown liên quan không phát hiện thêm danh sách đầy đủ hiện hành nào thiếu `mo_coi`. Các đoạn nói riêng về mã 18, trạng thái workspace hoặc tình huống lịch sử có phạm vi khác.

### 4. Khả năng nghiệm thu

| Tiêu chí | Phép đo trên bản thử | Kết quả |
|---|---|---|
| A1 | So tập bằng Python với `TRANG_THAI_KET_THUC` | `passed`, đúng 9 giá trị |
| A1 | `python scripts/tl.py doc-claims-check --strict --json` | `passed`, rc 0, 139 tệp, `flags=[]` |
| A1 | `python .claude/dev/packet_loop.py doctrine-scan` | `passed`, rc 0, 21 tệp, 0 vi phạm |
| A2 | `python .claude/dev/launcher_test.py --lap-ca <tên> --lan 1` | `passed`, bốn lượt rc 0, mỗi lượt 1/1 qua, 0 bỏ qua |
| A3 | Giả lập Darwin và Windows, chặn `subprocess.Popen` bằng mock | `passed`, hai ca M2 trả chuỗi `bo qua`, 0 lần gọi trên mỗi nền |
| A4 | Sáu nhóm đột biến nhắm đích | `passed`, 54/54 |

**Kiểm rẻ và kích thước**

- `git diff --check` rc 0.
- `git diff --numstat` cho bản thử đúng hai tệp, +8/−5, nằm trong cả trần cũ và trần ADR-0053.
- `python -m ruff check --no-cache --select F .claude/dev/launcher_test.py` với Ruff 0.17.8 đều rc 1 trên nền và bản thử. Cùng năm F841, đầu ra giống hệt. **Bare lint `failed`, tiêu chí delta 0 `passed`.**

## Ghi nhận

Lượt `doc-claims-check` đầu trên bản sao `git archive` trả rc 2 vì thiếu lịch sử Git để xác minh SHA. Đã chạy lại trên clone local đầy đủ, detached đúng HEAD, áp cùng patch và nhận rc 0. Đây là khác biệt môi trường kiểm thử.

## Không chạy được hoặc chưa chạy

| Phép đo | Trạng thái | Lý do |
|---|---|---|
| macOS thật | `not_run` | Môi trường Linux, chỉ giả lập Darwin |
| Windows thật | `not_run` | Chưa có phép đo trên máy Windows chủ kho trong lượt review đặc tả |
| Selftest trọn bộ | `not_run` | R1 đặt sau approve |
| Full mutant audit toàn kho | `not_run` | Chỉ chạy đủ 54 đột biến thuộc A4 |
| Ruff pin/probe contract | `not_run` | Đã đo riêng bare lint và delta |
| GitHub, CI, lease/generation thi công | `not_run` | Chỉ thị review offline, chưa cấp lease thi công |

## Phân loại Windows theo ADR-0060 M3

**Đối với thay đổi sản phẩm dự kiến của wp2236**

1. Không thuộc làn lưu trữ M8.
2. Chạm `.claude/dev/launcher_test.py` và sửa dòng chứa `platform.system` trong tệp Python. Khớp `required`. Dừng tại bước 2.

**Kết luận Windows của packet là `required`.** Chưa có bằng chứng miễn riêng hoặc kết quả Windows thật.

Riêng diff của commit đặc tả đang review chỉ thêm `ops/specs/wp2236-r1.md`, không khớp bước 1–2, nên thuộc `not_required` ở bước 3. Phân loại này không miễn nghĩa vụ Windows của bản thi công.

KET_LUAN: changes_requested
