Reviewed spec: 910095d9d08a919fa24a5c6a9bdc0c0b7af6f49ca061b8eb3a9cc4d11fd07a7c

Đã kiểm `HEAD` `55e757f` (sạch), SHA-256 [wp2218-r3.md](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md) khớp `910095d9…7a7c`, diff `r2→r3`, [stdout.log](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/review/dac_ta-2/stdout.log), [ban-thu.py.txt](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/ban-thu.py.txt), [launcher.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py), [launcher_agy_run_test.py](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py), [ADR-0060](file:///F:/tl-win/wp2218-r1/w/docs/adr/0060-dieu-kien-merge-va-moc-ready.md), [ADR-0062](file:///F:/tl-win/wp2218-r1/w/docs/adr/0062-adr-0060-mac-dinh-va-dong-bang-adr-0054.md), [ADR-0068](file:///F:/tl-win/wp2218-r1/w/docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md), [ADR-0071](file:///F:/tl-win/wp2218-r1/w/docs/adr/0071-deepseek-executor-chi-soan-ban-va.md), [ADR-0072](file:///F:/tl-win/wp2218-r1/w/docs/adr/0072-review-truoc-selftest-va-do-ma-nen-cho-ca-do.md), [PROTOCOL_DA_PHIEN.md](file:///F:/tl-win/wp2218-r1/w/docs/PROTOCOL_DA_PHIEN.md), [ci.yml](file:///F:/tl-win/wp2218-r1/w/.github/workflows/ci.yml) và [launcher-windows.yml](file:///F:/tl-win/wp2218-r1/w/.github/workflows/launcher-windows.yml).

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | `class_slug` | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F-01 | `khuon-goi-deepseek-bo-sot` | **ĐÃ VÁ THẬT** | [wp2218-r3.md:107-110](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L107-L110) giới hạn câu mô tả về `_quyet_dinh_agent`, tách rõ vỏ shell trong `VO_SHELL` (gồm `env`, [launcher.py:214,266-270](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L214)) thiếu `--agent` bị chặn mã 2 khỏi phần còn lại (`local_process` khi không khai hoặc `--agent khong`; theo lời khai khi `--agent claude|codex`). Quét lại r3 (`L42, L67, L72, L79-80, L107-110`): không còn câu nào nói ngược mã; `L42` ràng buộc M5 theo cùng câu. |
| F-02 | `tieu-chi-xanh-gia` | **ĐÃ VÁ THẬT** | A1 ([wp2218-r3.md:89](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L89)) nêu rõ ca 5 dùng `--workspace` là `ws/con` không chứa công cụ và gốc đã chốt là `ws`. Mô phỏng Python theo [ban-thu.py.txt](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218/ban-thu.py.txt): bản sạch trả `True`; đột biến `ds_resolve_theo_hint_khong_theo_con` (`kq["workspace"]`→`a.workspace`) trả `False` (**bị giết**); `ds_resolve_theo_cwd_launcher` cũng trả `False`. A3 ([wp2218-r3.md:91](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L91)) đòi trực tiếp số lần ghi sổ = 0, số lần sinh con = 0, `run_root` rỗng và thêm tham số tuỳ chọn cho `_chay_lenh_run_gia` ([launcher_agy_run_test.py:55,65](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher_agy_run_test.py#L55-L65)) để đọc hai số đếm khi bị chặn. Lần toàn bộ `lenh_run` ([launcher.py:3663-4188](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L3663-L4188)): mọi ghi sổ qua `_ghi_so` (11 chỗ, đều sau `L3684`), mọi sinh con qua `_phong` (`L3913`), mọi tạo thư mục lượt qua `_cap_id` (`L3713, L3751`), nên A3 phân biệt được chặn trước và sau khi ghi sổ/sinh con/tạo thư mục lượt. A4 (`L92`) sửa thành *“thân 8 ca và 33 đột biến cũ không đổi”*, khớp `69 3` của giàn. |
| F-03 | `khong-neo-ban-sao-script` | **ĐÃ VÁ THẬT** | [wp2218-r3.md:145](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L145) sửa thành *“`head` và `worktree_sach` chỉ mô tả workspace, không mô tả kho chứa launcher”*, khớp `chay_cac_chot` ([launcher.py:2394-2408](file:///F:/tl-win/wp2218-r1/w/.claude/dev/launcher.py#L2394-L2408)). Quét lại r3 (`L79-80, L145`): nhất quán. |

## Diff r2→r3 và phép kiểm sau approve

Không câu mới nào trong diff `r2→r3` nói rộng hơn hay khác mã. Riêng [wp2218-r3.md:95-96](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L95-L96) bỏ `--dot-bien` và năm bộ test khác khỏi danh sách sau approve nhưng giữ `launcher_test.py` trọn bộ và trỏ thẳng *“các phép kiểm mà bất biến (a) của PROTOCOL §12 đòi (ADR-0072 Q1)”*. Điều này **không trái** ADR-0072 Q1 hay PROTOCOL §12 bất biến (a): §12(a) chỉ đòi `scripts/tl.py --selftest`, cổng đặc tả và `git diff --check`; ADR-0072 yêu cầu chỉ trỏ về Q1 thay vì chép lại danh sách. Lưu ý thực tế (không phải finding): [ci.yml:596](file:///F:/tl-win/wp2218-r1/w/.github/workflows/ci.yml#L596) chỉ chạy `launcher_test.py` không kèm `--dot-bien` (bản `--dot-bien` chạy ở [launcher-windows.yml:106](file:///F:/tl-win/wp2218-r1/w/.github/workflows/launcher-windows.yml#L106) khi `push: master`, `workflow_dispatch` hoặc PR gắn nhãn `windows`); `ci.yml:810` chạy `ops/bien_nhan_v2_test.py`, `ci.yml:1163` chạy `ci_dang_ky_test.py --chay` (gồm các bộ `agy`); `t117` vẫn kiểm neo đột biến trong lượt thường, và ADR-0060 M9 (`full_mutant_audit`) vẫn áp qua K7.

## Phân loại Windows (ADR-0060 M3)

1. Làn lưu trữ (M8): **không khớp** (chạm mã `.claude/dev/**`).
2. `required`: **KHỚP** (chạm `.claude/dev/launcher.py`, `.claude/dev/launcher_agy_run_test.py`). Dừng ở bước 2 ⇒ **`required`** (chạy máy Windows theo ADR-0057/0058/0059 cộng Windows CI), khớp [wp2218-r3.md:143](file:///F:/tl-win/wp2218-r1/w/ops/specs/wp2218-r3.md#L143).

## Finding

Không có finding còn mở hay finding mới (`F-06` trở đi).

## BẢNG LỚP

| `class_slug` | Finding ID | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `khuon-goi-deepseek-bo-sot` | — | dong | — |
| `tieu-chi-xanh-gia` | — | dong | — |
| `khong-neo-ban-sao-script` | — | dong | — |

## Bảng săn

| Hướng săn | Chỗ đã đo | Kết luận |
|---|---|---|
| Va chạm neo đột biến khi áp M1 + M3 trong bộ nhớ | `launcher.py`, `ban-thu.py.txt`, AST `DOT_BIEN` | **33/33** neo `launcher_agy_run_test.py` khớp đúng 1 chỗ; **669/669** neo tĩnh của `launcher_test.py` giữ nguyên số khớp (16 mục động/starred bỏ qua). |
| Bộ đếm lớp ADR-0068 Q1(7) và điểm ghi/sinh trong `lenh_run` | `wp2218-r3.md:118`, `dac_ta-2`, `launcher.py:3663-4188` | Đếm 2 cho F-01/F-02/F-03 và 1 cho F-04/F-05 khớp lượt 2; cả 3 lớp đóng ở lượt 3 nên không chạm checkpoint 3 lượt. Không có `subprocess.Popen` trực tiếp trong `lenh_run`. |

## Phần không kiểm được

- Issue #2218, lease `wp2175-r3-g1-google_antigravity`, `run 8048b71e` và hồ sơ #1770/#1771/#1899 (không mạng/ngoài repo).
- Chạy ứng viên `wp2218` và Windows native theo ADR-0060 M3 (chưa có mã ứng viên); `numstat` `69 3` / `16 0` của bản thử phiên soạn.
- 16 mục động/starred trong `DOT_BIEN` của `launcher_test.py` (không chạy `launcher_test.py` vì chỉ review đặc tả).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp2218",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "910095d9d08a919fa24a5c6a9bdc0c0b7af6f49ca061b8eb3a9cc4d11fd07a7c",
  "luc": "2026-12-31T11:13:16Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/3",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {"class_slug": "khuon-goi-deepseek-bo-sot", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "tieu-chi-xanh-gia", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "khong-neo-ban-sao-script", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null}
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F-01",
      "class_slug": "khuon-goi-deepseek-bo-sot",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "wp2218-r3.md:107-110 giới hạn mô tả về _quyet_dinh_agent, tách VO_SHELL (gồm env, launcher.py:214,266-270) thiếu --agent bị chặn mã 2 khỏi phần còn lại; L42 ràng buộc M5 theo cùng câu; quét r3 không còn mâu thuẫn."
    },
    {
      "finding_id_truoc": "F-02",
      "class_slug": "tieu-chi-xanh-gia",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "A1 (wp2218-r3.md:89) chỉ rõ ca 5 dùng --workspace=ws/con không chứa công cụ và gốc đã chốt=ws (mô phỏng Python: sạch True, ds_resolve_theo_hint_khong_theo_con False, ds_resolve_theo_cwd_launcher False); A3 (L91) đếm trực tiếp ghi sổ=0 và sinh con=0 qua tham số tuỳ chọn của _chay_lenh_run_gia cùng run_root rỗng (mọi ghi sổ/sinh con trong lenh_run đều qua _ghi_so/_phong sau L3684)."
    },
    {
      "finding_id_truoc": "F-03",
      "class_slug": "khong-neo-ban-sao-script",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "wp2218-r3.md:145 sửa thành head và worktree_sach chỉ mô tả workspace, không mô tả kho chứa launcher, khớp chay_cac_chot (launcher.py:2394-2408)."
    }
  ]
}
```

KET_LUAN: approve
