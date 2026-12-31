Reviewed spec: 489ee15150aedbeb988e955ab2289e6c1d5902bf6813cbef8ce3c50b3d6ee846

Đã kiểm `HEAD` `099238f` (sạch), SHA-256 [wp2218-r2.md](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md) khớp `489ee151…e846`, diff r1→r2, [ban-thu.py.txt](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/ban-thu.py.txt), [stdout.log](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/review/dac_ta-1/stdout.log), [launcher.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py), [launcher_agy_run_test.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py), [deepseek_ban_va.py](file:///F:/tl-win/wp2218-r1/w/ops/deepseek_ban_va.py), [GOI_AGENT_DA_NEN.md](file:///F:/tl-win/wp2218-r1/w/docs/GOI_AGENT_DA_NEN.md), `ADR-0060/0062/0067/0068/0069/0071/0072` và [SKILL.md](file:///F:/tl-win/wp2218-r1/w/.claude/skills/soan-spec/SKILL.md).

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | `class_slug` | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F-01 | `khuon-goi-deepseek-bo-sot` | **VÁ SINH LỖI MỚI** | [wp2218-r2.md:63,101-104](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L101-L104) khai đủ dạng bỏ sót (`--`, `-i`, `py -V:…`, `py -3.12-arm64`, `pythonw`, `python3.13t`, kho thứ ba, `--` trước `goi`, `-m`, `uv run`, vỏ shell). Tuy nhiên đoạn thêm mới ghi *"không bị chặn: vỏ shell; … Không khai agent hoặc `--agent khong` thì sổ ghi `local_process`"*, trái [launcher.py:214,267-270](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L267-L270) và [GOI_AGENT_DA_NEN.md:627](file:///F:/tl-win/wp2218-r1/w/docs/GOI_AGENT_DA_NEN.md#L627): `VO_SHELL` (gồm cả `env`) khi không khai agent bị chặn mã `2`, không ghi sổ. Với các dạng không thuộc `VO_SHELL`, *"khai thiếu, không khai sai"* đúng khi bỏ trống hoặc `--agent khong`; với `--agent claude\|codex`, r2 đã khai rõ sổ theo lời khai. |
| F-02 | `tieu-chi-xanh-gia` | **VÁ HỜ** | A2 (`--agent khong`) và A5 (`env -u ANTHROPIC_BASE_URL`, stderr `luot DeepSeek`, đối chiếu [launcher.py:8033-8039](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L8033-L8039)) đã sạch. Nhưng A1 ([wp2218-r2.md:78,82](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L78-L82)) đặt 2 bản ở `root` và `ws` mà ca 5 chỉ ghi *"như `t08`"* (`a.workspace=ws`, `ws_chot=root`), nên `ds_resolve_theo_hint_khong_theo_con` **sống** (đo Python: `samefile` khớp `ws` → `True`; chỉ `False` khi `a.workspace` không có tệp). A3 ([wp2218-r2.md:84](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L84)) bỏ `not so_ghi`, coi `run_root` rỗng đồng nghĩa chưa ghi sổ/sinh con, dù giàn giả [launcher_agy_run_test.py:55,65](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py#L55-L65) mock `_ghi_so`/`_phong` trong RAM. |
| F-03 | `khong-neo-ban-sao-script` | **VÁ SINH LỖI MỚI** | M5 ([wp2218-r2.md:74-75](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L74-L75)) khai đúng `transport_sha256` là băm Python và không phân biệt hai bản. Nhưng câu thêm ở `chua_do_duoc` ([wp2218-r2.md:138](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L138)) *"head và worktree_sach trong sổ cho biết cây nào đã chạy"* sai khi chạy bản của kho launcher khác `ws`: [launcher.py:2394-2408](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L2394-L2408) chỉ đo `ws` (và `ws` bẩn thì `head` không định danh nội dung script). |
| F-04 | `tuan-thu-soan-spec-l7-e-code` | **ĐÃ VÁ THẬT** | [wp2218-r2.md:29-31,108,130-131](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L29-L31): đủ `"Không chạm E4, không chạm E5"`, gói E3 bắt buộc, mã E2 ở mọi câu chờ chủ kho. Kiểm `grep` không còn câu hỏi/duyệt khác. |
| F-05 | `ten-bo-danh-tinh-adr0071` | **ĐÃ VÁ THẬT** | [wp2218-r2.md:13](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L13) ghi đúng bộ ba `provider, execution_surface, transport` của ADR-0071 điều a `(không ghi model_family)`; các dòng 67, 73, 82, 86, 99 nhất quán. |

## Phân loại Windows (ADR-0060 M3)

1. Làn lưu trữ (M8): **không khớp** (chạm mã `.claude/dev/**`).
2. `required`: **KHỚP** (chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_agy_run_test.py`). Dừng ở bước 2 ⇒ **`required`** (chạy trên máy Windows theo ADR-0057/0058/0059 cộng Windows CI), khớp [wp2218-r2.md:136](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L136).

## Finding

- **F-01** · `khuon-goi-deepseek-bo-sot` · **P3**
  - Trích ([wp2218-r2.md:101-103](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L101-L103)): *"không bị chặn: vỏ shell; … Không khai agent hoặc `--agent khong` thì sổ ghi `local_process`"*.
  - Phản chứng: `VO_SHELL` (`bash/sh/dash/zsh/ksh/cmd/powershell/pwsh/env/wsl`, [launcher.py:214,267-270](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L267-L270)) thiếu `--agent` bị chặn mã `2` trước khi ghi sổ. (Kiểm `py -h`/`python --help`: các cờ còn lại đúng; thêm `py -3-arm64` và `C:ops\…` khác ổ là biến thể nhỏ của cùng lớp.)
  - Hướng sửa: Tách `VO_SHELL` (gồm `env`): thiếu `--agent` bị chặn mã `2`, khai `--agent khong` mới ghi `local_process`; đồng bộ sang M5.

- **F-02** · `tieu-chi-xanh-gia` · **P2**
  - Trích ([wp2218-r2.md:78,82,84](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L78-L84)): *"với hai bản… một ở workspace"*; *"khác `--workspace` (như `t08`)"*; *"`run_root` rỗng, tức chưa tạo thư mục lượt, chưa ghi sổ, chưa sinh con"*.
  - Phản chứng: (1) Nếu ca 5 dùng `a.workspace=ws`, `ws_chot=root` như `t08` ([launcher_agy_run_test.py:265](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py#L265)) khi `ws` cũng có `ops/deepseek_ban_va.py`, đột biến `ds_resolve_theo_hint_khong_theo_con` (`kq["workspace"]`→`a.workspace`) trả `True` (đã đo Python). (2) Trong `_chay_lenh_run_gia`, `_ghi_so` và `_phong` không chạm `run_root`, nên `run_root` rỗng không bắt được gọi `_ghi_so`/`_phong` trước khi chặn.
  - Hướng sửa: A1 chỉ rõ `--workspace` của ca 5 **không** chứa `ops/deepseek_ban_va.py` (ví dụ `ws/sub` rỗng, `ws_chot=root`); A3 đòi `not so_ghi`, `dem["phong"] == 0` và `run_root` rỗng.

- **F-03** · `khong-neo-ban-sao-script` · **P3**
  - Trích ([wp2218-r2.md:138](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r2.md#L138)): *"`head` và `worktree_sach` trong sổ cho biết cây nào đã chạy."*
  - Phản chứng: `chay_cac_chot` ([launcher.py:2394-2408](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L2394-L2408)) chỉ đo `kq["workspace"]`; chạy bản kho launcher khác `ws` thì hai trường đó không nói gì về cây chứa script.
  - Hướng sửa: Nêu rõ hai trường chỉ mô tả `workspace` (và chỉ gắn nội dung khi `worktree_sach` đúng), không mô tả kho chứa launcher.

## BẢNG LỚP

| `class_slug` | Finding ID | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `khuon-goi-deepseek-bo-sot` | F-01 | mo | P3 |
| `tieu-chi-xanh-gia` | F-02 | mo | P2 |
| `khong-neo-ban-sao-script` | F-03 | mo | P3 |
| `tuan-thu-soan-spec-l7-e-code` | — | dong | — |
| `ten-bo-danh-tinh-adr0071` | — | dong | — |

## Bảng săn

| Hướng săn | Chỗ đã đo | Kết luận |
|---|---|---|
| Duyệt băm, lease, merge vs ADR-0067/0060/0062 | `git grep` cổng `packet_loop.py`, `lease_publish.py`, `bien_nhan_v2.py`, `.github/workflows/` | 0 dòng `delegated_audited\|tu_merge\|uy_quyen_thuong_truc\|ADR-0067`. Băm/lease ngoài Mission ⇒ chủ kho (QĐ2, QĐ5; E2). Merge theo QĐ4 chưa có hiệu lực do chưa land packet đổi cổng K4/`tu_merge`, nên `ADR-0060 M7; mã E2` đúng hiện trạng (có thể dẫn thêm mục *Hiệu lực* của ADR-0067). |
| Nhất quán ADR-0068/0069/0071/0072 và L1–L7 | `wp2218-r2.md`, `SKILL.md` | Khớp: 7+3+1=11 đột biến mới (33+11=44); đếm lớp lượt 1 mỗi lớp 1; `wp2218` executor là `claude` nên điều f/g ADR-0071 không chặn chính nó; ADR-0072 đúng thứ tự; không có `dieu_kien_merge:` khớp ADR-0062. |
| `--tam-trust-claude` + `--agent claude` với lệnh DeepSeek | `launcher.py:3675-3699` | Chạy qua kiểm `:3675`, bị M3 chặn trước `tam.cap`. |
| Windows `samefile` với `::$DATA`, `\\?\`, dấu chấm/cách cuối, `C:ops\…` | Chạy Python 3.12.10 trong thư mục tạm | `::$DATA`, `\\?\`, `.`, ` ` đều `True`; `C:ops\…` khác ổ `F:` không neo về `ws`. |
| Cờ Python/py thật vs `_vi_tri_script` | `python --help`, `py -h`, chạy `python --`/`-i` | `_PY_CUM_CO_RE`/`_PY_CO_DOI_SO` phủ hết trừ `-i`, `--`, `py -V:…`, `py -3[.12]-arm64` (đều chạy `rc 0`). |

## Phần không kiểm được

- Issue #2218, lease `wp2175-r3-g1-google_antigravity`, `run 2328965c` và hồ sơ #1770/#1771/#1899 (không mạng/ngoài repo).
- Chạy `launcher_agy_run_test.py` hay bản vá ứng viên (chưa có mã ứng viên; bản thử không phải ứng viên).
- Phép đếm 852 đột biến và Windows native theo ADR-0060 M3.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp2218",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "489ee15150aedbeb988e955ab2289e6c1d5902bf6813cbef8ce3c50b3d6ee846",
  "luc": "2026-12-31T10:58:59Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/2",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F-01", "class_slug": "khuon-goi-deepseek-bo-sot", "muc": "P3"},
    {"id": "F-02", "class_slug": "tieu-chi-xanh-gia", "muc": "P2"},
    {"id": "F-03", "class_slug": "khong-neo-ban-sao-script", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "khuon-goi-deepseek-bo-sot", "finding_ids": ["F-01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tieu-chi-xanh-gia", "finding_ids": ["F-02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "khong-neo-ban-sao-script", "finding_ids": ["F-03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tuan-thu-soan-spec-l7-e-code", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "ten-bo-danh-tinh-adr0071", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null}
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F-01",
      "class_slug": "khuon-goi-deepseek-bo-sot",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "wp2218-r2.md:101-103 khai đủ dạng bỏ sót nhưng nói vỏ shell không bị chặn và không khai agent thì ghi local_process; trái launcher.py:214,267-270 và GOI_AGENT_DA_NEN.md:627 (VO_SHELL gồm env bị chặn mã 2 nếu thiếu --agent)."
    },
    {
      "finding_id_truoc": "F-02",
      "class_slug": "tieu-chi-xanh-gia",
      "nhan": "VÁ HỜ",
      "bang_chung": "A2/A5 đã sạch, nhưng A1 (wp2218-r2.md:78,82) theo fixture hai bản ở root và ws cộng 'như t08' làm ds_resolve_theo_hint_khong_theo_con sống (đo Python ra True khi ws có tệp); A3 bỏ not so_ghi dù giàn giả mock _ghi_so/_phong trong RAM (launcher_agy_run_test.py:55,65)."
    },
    {
      "finding_id_truoc": "F-03",
      "class_slug": "khong-neo-ban-sao-script",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "M5 (wp2218-r2.md:74-75) đã khai đúng, nhưng chua_do_duoc (wp2218-r2.md:138) thêm rằng head và worktree_sach cho biết cây nào đã chạy; launcher.py:2394-2408 chỉ đo workspace, không đo kho chứa launcher."
    },
    {
      "finding_id_truoc": "F-04",
      "class_slug": "tuan-thu-soan-spec-l7-e-code",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "wp2218-r2.md:29-31 gắn mã E2 ở các câu chờ duyệt, dòng 108 ghi rõ Không chạm E4 không chạm E5, dòng 130-131 đủ gói mang theo của E3; không còn câu chờ chủ kho khác."
    },
    {
      "finding_id_truoc": "F-05",
      "class_slug": "ten-bo-danh-tinh-adr0071",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "wp2218-r2.md:13 sửa thành bộ ba provider, execution_surface, transport của ADR-0071 điều a (không ghi model_family); kiểm các dòng 67, 73, 82, 86, 99 nhất quán."
    }
  ]
}
```

KET_LUAN: changes_requested
