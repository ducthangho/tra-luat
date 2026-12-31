Reviewed spec: 1ef069192a34c83cce9934a57267cf9257ec0889d1d074a4edf4317b0cc8559c

## Đã đọc gì

- Workspace `HEAD` `4dbe3263c443643f6c3edec36105fef20dd4a00b` (trên nền `d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e`), sạch. SHA-256 của [wp2218-r1.md](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r1.md) khớp `1ef06919…559c`. OID trần `ADR-0055@d2e3052d…` và `ADR-0053@8ab10079…` đều đạt đủ 3 phép đo first-parent.
- Đọc trọn: [wp2218-r1.md](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r1.md), [ban-thu.py.txt](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/ban-thu.py.txt), [launcher_agy_run_test.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py), [deepseek_ban_va.py](file:///F:/tl-win/wp2218-r1/w/ops/deepseek_ban_va.py), [GOI_AGENT_DA_NEN.md](file:///F:/tl-win/wp2218-r1/w/docs/GOI_AGENT_DA_NEN.md), [SKILL.md](file:///F:/tl-win/wp2218-r1/w/.claude/skills/soan-spec/SKILL.md), ADR-0053/0055/0060/0067/0068/0069/0071/0072.
- Đọc mục liên quan: [launcher.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L209-L360) (`_ten_lenh_chuan`, `_quyet_dinh_agent`, `_dinh_danh_van_chuyen`), [L3254-L3495](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L3254-L3495) (`_kiem_lenh_agy_run`, `_ghi_ly_do_con`), [L3663-L4190](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L3663-L4190) (`lenh_run`), [PROTOCOL_DA_PHIEN.md](file:///F:/tl-win/wp2218-r1/w/docs/PROTOCOL_DA_PHIEN.md) (§3.2, §8, §12, §20), [bien_nhan_v2.py](file:///F:/tl-win/wp2218-r1/w/ops/bien_nhan_v2.py#L208-L320) & [L1443-L1473](file:///F:/tl-win/wp2218-r1/w/ops/bien_nhan_v2.py#L1443-L1473), [packet_loop.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/packet_loop.py#L4144-L4179), [duyet_truoc_push.py](file:///F:/tl-win/wp2218-r1/w/.githooks/duyet_truoc_push.py#L19-L64), [ci_dang_ky_test.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/ci_dang_ky_test.py#L62).
- **Bốn giá trị sổ & bên tiêu thụ:** `provider: deepseek`, `execution_surface: api_ban_va`, `transport: machine` khớp ADR-0071 điều a; `agent_suy_ra: deepseek` là khoá ghi đè riêng của `launcher.py` (như `agy`); `model_family` không ghi (chủ đích, nêu ở `ngoai_pham_vi`). Không bên tiêu thụ `run.json` nào bị hỏng (`_ghi_ly_do_con`, `duyet_truoc_push.py`, `bien_nhan_v2.py` L-SURFACE, `packet_loop.py` K4 đều an toàn/đúng chiều đóng).
- **M1:** Áp thử bản vá trong bộ nhớ: cả **33/33** neo đột biến của [launcher_agy_run_test.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py#L274-L309) vẫn khớp đúng 1 chỗ; `ten0` không dùng lại sau dòng 3307.
- **Kích thước:** Tối thiểu và gọn (`launcher.py` `+31/-8`, test `+59`, tài liệu `+14`, tổng 104 dòng / 3 tệp, dưới trần ADR-0053), tái dùng đúng khung sẵn có.

## Bảng A1–A5

| Mã | Đo được / Đường xanh giả | Đột biến nêu tên |
|---|---|---|
| A1 | Không kiểm ca `ws_chot != a.workspace` (khác `t08`), nên viết nhầm `a.workspace` thay `kq["workspace"]` vẫn xanh (`F-02`). | 6/6 chết khi `ws != root` và cwd launcher khác `ws`. |
| A2 | Lệnh thứ 11 `bash -c` không kèm `--agent khong` sẽ bị `VO_SHELL` chặn mã 2, trái câu "vẫn chạy" (`F-02`). | 3/3 chết (`ap`/`kiem`/cờ trước `goi`/tên trùng/thiếu tệp). |
| A3 | Không đòi `so_ghi == {}` / không tạo thư mục lượt dù M3 hứa "trước khi ghi sổ"; nửa `--agent claude` bị `_CHAN_BASE_URL` che nếu env bẩn (`F-02`). | `ds_bo_chan_agent_khac` chết nhờ ca `--agent codex`. |
| A4 | Đúng mẫu `ci_dang_ky_test.py:62`. Dùng `python3` (ổn trên Linux cloud; Windows không giả định có `python3`). | Đỏ khi M1 đổi hành vi cũ. |
| A5 | Lần 3 (`--agent claude`) có đường xanh giả nếu `ANTHROPIC_BASE_URL` khác dạng cho phép vì `_quyet_dinh_agent` trả mã 2 trước M3 (`F-02`). | Bỏ M3 bị lần 1–2 giết; riêng lần 3 có thể vẫn xanh giả. |

## Phân loại Windows (ADR-0060 M3)

1. Làn lưu trữ (M8): **không khớp** (chạm mã `.claude/dev/**`).
2. `required`: **KHỚP** tại bước 2 vì diff chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_agy_run_test.py` (`.claude/dev/**`). Dừng tại đây ⇒ **`required`** (chạy trên máy Windows theo ADR-0057/0058/0059, cộng thêm Windows CI). Khớp `chua_do_duoc:122`.

## Finding

- **F-01** · `class_slug`: `khuon-goi-deepseek-bo-sot` · **P2**
  - Trích (`wp2218-r1.md:52-54`): *"đúng khi và chỉ khi: token ngay sau script đúng bằng `goi`; và script, resolve theo `ws` ... là cùng một tệp (`os.path.samefile`) với `ops/deepseek_ban_va.py` của `ws` hoặc của kho chứa `launcher.py`"*.
  - Phản chứng: Các lệnh hợp lệ gọi thẳng `deepseek_ban_va.py` (không phải vỏ shell/`-m`/`uv run`/lệnh bọc nên không thuộc `ngoai_pham_vi:90`) nhưng rơi về `local_process` — và kèm `--agent claude` sẽ lọt chốt M3, ghi nhầm `anthropic_claude`:
    1. `python3 ops/deepseek_ban_va.py -- goi ...` — chạy thật `deepseek_ban_va.main(['--', 'goi', '--lease', 'x', '--ho-so', 'h', '--model', 'm'])` (`ops/deepseek_ban_va.py:495-533`) vào `lenh_goi` trả `rc 4` (không phải lỗi argparse `2`), nhưng `ds[i+1]` là `"--"`.
    2. `python3 -- ops/deepseek_ban_va.py goi ...` và `python3 -i ops/deepseek_ban_va.py goi ...` — chạy thật bằng `sys.executable` đều `rc 0`, `sys.argv[1:] == ['goi']`; `_vi_tri_script` kế thừa `launcher.py:3294-3309` dừng ở `--`/`-i`.
    3. `py -V:3.12 ... goi` và `pythonw ... goi` — chạy thật trên Windows đều `rc 0`; `_PY_TEN_RE` (`:3254`) thiếu `pythonw`/`python3.13t` và `_PY_CO_PY_VER` (`:3257`) thiếu `-V:...`/`-3.12-arm64` (`py -h`).
    4. Đường dẫn tới bản sao thứ ba (`/clone-khac/ops/deepseek_ban_va.py goi ...`) không khớp hai gốc của M2.
  - Hướng sửa cho cả lớp: Không nới `_vi_tri_script` (giữ `t04` nghiêm cho `agy`). Bỏ qua `--` ngay trước `goi` trong `_la_goi_deepseek` (thêm ca A1/đột biến); phần còn lại (`--`, `-i`, `py -V:...`, `pythonw`, `python3.13t`, bản sao thứ ba) hoặc xử lý riêng trong bộ nhận DeepSeek, hoặc khai rõ là giới hạn ở `ngoai_pham_vi` và M5.

- **F-02** · `class_slug`: `tieu-chi-xanh-gia` · **P2**
  - Trích (`wp2218-r1.md:72-76`): A1 (`t09`), A2 (*"`bash -c`) vẫn chạy"*), A3 (*"mã 2 và không sinh tiến trình con"*), A5 (*"lần ba rc 2 và không có thư mục lượt mới"*).
  - Phản chứng: (1) `launcher.py:280` chặn `--agent claude` với `Chan(MA_THAM_SO, _CHAN_BASE_URL)` trước M3 (`:3685`), nên khi `ANTHROPIC_BASE_URL` khác mẫu, A5 lần 3 và vế `claude` của A3 xanh giả dù xoá M3. (2) A3 không kiểm chưa ghi sổ (`so_ghi == {}`, `run_root` rỗng) dù M3 hứa trước khi ghi sổ. (3) `launcher.py:274` (`VO_SHELL`) chặn `bash -c` mã 2 khi thiếu `--agent khong`. (4) `t09` thiếu ca `ws_chot != a.workspace` như `t08` (`launcher_agy_run_test.py:265`).
  - Hướng sửa cho cả lớp: Rà đủ A1–A5: ghi rõ `--agent khong` cho `bash -c` ở A2; kiểm `not so_ghi` và `run_root` rỗng ở A3; kiểm thông điệp chặn của M3 và đặt/kiểm `ANTHROPIC_BASE_URL` vắng hoặc hợp lệ ở A3, A5; thêm ca `ws_chot != a.workspace` và đột biến `ds_resolve_theo_hint_khong_theo_con` ở A1.

- **F-03** · `class_slug`: `khong-neo-ban-sao-script` · **P3**
  - Trích (`wp2218-r1.md:52-54,63-65`): M2 nhận `ws/ops/deepseek_ban_va.py`; M5 ghi *"danh tính trong `run.json` chỉ nói lệnh nào được chạy"*.
  - Phản chứng: Khác `agy` (`launcher.py:3313,3378-3380`, chỉ tin bản của kho launcher và ghi `agy_route_sha256`), M2 khớp mọi nội dung ở `<ws>/ops/deepseek_ban_va.py` (kể cả tệp stub/sửa trên nhánh) và ghi `provider: deepseek` mà không lưu băm script hay gốc khớp; `transport_sha256` (`launcher.py:358-360`) là băm Python.
  - Hướng sửa cho cả lớp: Tối thiểu hoá thay đổi bằng cách nêu rõ ở M5 rằng `transport_sha256` là băm Python, `run.json` không băm/không phân biệt bản `ws` với bản kho launcher (hoặc nếu muốn chặt hơn thì ghi thêm `deepseek_ban_va_sha256`).

- **F-04** · `class_slug`: `tuan-thu-soan-spec-l7-e-code` · **P3**
  - Trích (`wp2218-r1.md:25-26,94,117`): *"băm đặc tả và merge vẫn chờ chủ kho duyệt riêng"*; *"Không chạm E4. E5: không đổi... Chủ kho vẫn duyệt băm"*; *"- E3: nếu nhận tên DeepSeek đòi mở lại phần đã dừng ở #1770, #1771 thì dừng và hỏi chủ kho."*
  - Phản chứng: `soan-spec/SKILL.md` L7 và ADR-0067 đòi (a) mọi câu chờ/hỏi chủ kho mang mã E, (b) `pham_vi_e` khai rõ không chạm E4, E5, (c) dòng E3 kèm gói bắt buộc (*"quyết định nào, bằng chứng, hậu quả nếu giữ nguyên"*).
  - Hướng sửa cho cả lớp: Ghi rõ `"Không chạm E4, không chạm E5"`, gắn mã E (hoặc dẫn rõ ADR-0067 QĐ2/QĐ4 cho packet ngoài Mission) ở hai câu chờ duyệt, và thêm gói mang theo của E3 ở `luat_dung`.

- **F-05** · `class_slug`: `ten-bo-danh-tinh-adr0071` · **P3**
  - Trích (`wp2218-r1.md:13`): *"run.json ghi bộ ba danh tính của ADR-0071 thay cho local_process."*
  - Phản chứng: ADR-0071 điều a định nghĩa **bộ bốn** (`provider`, `model_family`, `execution_surface`, `transport`); `model_family` không được ghi vào `run.json` (đã giải thích ở `ngoai_pham_vi:88`).
  - Hướng sửa cho cả lớp: Sửa `objective` thành *"bộ ba `provider`/`execution_surface`/`transport` của bộ bốn ADR-0071 (không ghi `model_family`)"*.

## BẢNG LỚP

| `class_slug` | Finding ID | Mức cao nhất còn mở | Chỗ đã quét |
|---|---|---|---|
| `khuon-goi-deepseek-bo-sot` | F-01 | P2 | `ban-thu.py.txt`, `launcher.py:3254-3314`, `deepseek_ban_va.py:495-533`, `py -h`, thử Python/argparse |
| `tieu-chi-xanh-gia` | F-02 | P2 | `wp2218-r1.md:72-82`, `launcher.py:274-282,3672-3686`, `launcher_agy_run_test.py:265-309` |
| `khong-neo-ban-sao-script` | F-03 | P3 | `wp2218-r1.md:52-65`, `launcher.py:355-360,3313,3378-3386`, `GOI_AGENT_DA_NEN.md:586` |
| `tuan-thu-soan-spec-l7-e-code` | F-04 | P3 | `wp2218-r1.md:25-26,94,116-117`, `ADR-0067`, `soan-spec/SKILL.md` L7 |
| `ten-bo-danh-tinh-adr0071` | F-05 | P3 | `wp2218-r1.md:13,58,88`, `ADR-0071` điều a, `deepseek_ban_va.py:195-196` |

## Bảng săn

| Hướng săn | Chỗ đã đọc / đo | Kết luận |
|---|---|---|
| Phá AST `_provider_chinh_tac` của `bien_nhan_v2.py` | `ops/bien_nhan_v2.py:208-320`, `ban-thu.py.txt` | Không chạm `_TRANSPORT_CONTRACTS`/`_PROVIDER_NGOAI_CLI`; an toàn. |
| `agent_suy_ra: deepseek` lọt vào `AGENT_CHO_PHEP` / `_la_codex` / `--tam-trust-claude` | `launcher.py:209-286,2640-2642,3672-3705` | Không lọt; `--agent deepseek` vẫn chặn mã 2, M3 chặn trước `tam.cap`. |
| Nhánh sau dòng 3685 đọc `provider`/`agy_meta` bị lệch với `deepseek` | `launcher.py:3476-3495,3680-4195`, `launcher_test.py:18820-18826` | Không đổi hành vi; `_ghi_ly_do_con` và `mau_err` xử như `local_process`. |
| `goi -h` thoát 0 không gọi API nhưng ghi `deepseek` | `deepseek_ban_va.py:495-533`, chạy `main(['goi', '-h'])` | `rc 0` nhưng thuộc giới hạn đã khai ở `chua_do_duoc:123` (danh tính lệnh). |
| Windows trailing space/dot/`::$DATA`/drive-relative với `samefile` | Chạy thử `os.path.samefile`, `os.path.join`, `subprocess.run` | Trailing space/dot khớp cả hai; `C:ops\...` khác ổ `F:` không neo về `ws` (suy luận). |
| `_vi_tri_script([])` ném `IndexError` nếu gọi trực tiếp | `wp2218-r1.md:50-51`, `launcher.py:3288,3667` | Hai nơi gọi đều chặn rỗng trước; không phát sinh lỗi runtime. |

## Phần không kiểm được

- Trạng thái mạng/GitHub: Issue #2218, lease `wp2175-r3-g1-google_antigravity`, và lớp lặp #1770/#1771/#1899 (không có mạng).
- Thực thi trọn `launcher_agy_run_test.py` `t04` trên sandbox Windows bị `WinError 5` ở `os.link` (chỉ kiểm tĩnh 33/33 neo và cú pháp bản vá).
- Lời gọi DeepSeek thật và kiểm tra Windows native `ADR-0060` M3 (chưa có mã ứng viên).
- Phép đếm "852 đột biến" trong `launcher_test.py` (không chạy `launcher_test.py --dot-bien` vì chỉ đọc đặc tả).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp2218",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "1ef069192a34c83cce9934a57267cf9257ec0889d1d074a4edf4317b0cc8559c",
  "luc": "2026-12-31T10:49:19Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F-01", "class_slug": "khuon-goi-deepseek-bo-sot", "muc": "P2"},
    {"id": "F-02", "class_slug": "tieu-chi-xanh-gia", "muc": "P2"},
    {"id": "F-03", "class_slug": "khong-neo-ban-sao-script", "muc": "P3"},
    {"id": "F-04", "class_slug": "tuan-thu-soan-spec-l7-e-code", "muc": "P3"},
    {"id": "F-05", "class_slug": "ten-bo-danh-tinh-adr0071", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "khuon-goi-deepseek-bo-sot", "finding_ids": ["F-01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "tieu-chi-xanh-gia", "finding_ids": ["F-02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "khong-neo-ban-sao-script", "finding_ids": ["F-03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tuan-thu-soan-spec-l7-e-code", "finding_ids": ["F-04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "ten-bo-danh-tinh-adr0071", "finding_ids": ["F-05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested
