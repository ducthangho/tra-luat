Reviewed commit: b8bdc43611c87b0477e72273818f2bff722e1b14

Diff trong `ung-vien.patch` chỉ sửa `.claude/dev/packet_loop_test.py` (+43/−4 dòng, dưới trần 60 dòng thêm của `wp1919-r2.md:52`).

## Phân loại
- **`windows`:** `required` theo đúng thứ tự `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` M3 (dừng ở bước 2): bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp (chạm `.claude/dev/**`, thêm dòng chứa `subprocess` trong `*.py`, đặc tả khai `windows: required`).
- **`review_class`:** `sensitive` (`.claude/dev/packet_loop_test.py` không thuộc `_BANG_LOP` tại `ops/lease_publish.py:59-67`, fail-closed về `sensitive`).
- **`full_mutant_audit`:** `required` (ADR-0060 M9, chạm `.claude/dev/**`).
- **`pham_vi_e`:** không chạm E4, không chạm E5 (một tệp test, không đổi thẩm quyền hay cổng lease/merge).

## Đối chiếu mục tiêu M1–M4
| Mục | Đánh giá | Bằng chứng và nhận xét |
|---|---|---|
| M1 | Đạt | `_git_dung_kho` gọi `git` với `env=_ep_git_co_lap(os.environ.copy())` và `_doi(0, ...)` (`.claude/dev/packet_loop_test.py:191-193`); `_kho_mot_commit` tạo 1 commit rỗng (`.claude/dev/packet_loop_test.py:196-200`), đáp ứng `chot_head` (`MA_GIT = 3` tại `.claude/dev/launcher.py:135,2048-2051`). `Ctx.kho_phong = None` (`.claude/dev/packet_loop_test.py:299`) chỉ gán sau khi dựng xong (`.claude/dev/packet_loop_test.py:211-213`); `chay_suite` cấp thư mục `d` riêng cho mỗi ca (`.claude/dev/packet_loop_test.py:9285-9295`). Không thiếu, thừa hay lệch. |
| M2 | Đạt | Ba `assert` nhánh `truoc_spawn` đều kèm `sao = f"rc={p.returncode}, giai_doan={d.get('giai_doan')}, ly_do_dung={d.get('ly_do_dung')}"` (`.claude/dev/packet_loop_test.py:243-246`), khớp cấu trúc `run.json` khi lỗi probe (`.claude/dev/launcher.py:3135-3150`). Không thiếu, thừa hay lệch. |
| M3 | Đạt | `case_void_run_that_khong_phu_thuoc_cay_dang_test` (`.claude/dev/packet_loop_test.py:1363-1375`, đăng ký tại `.claude/dev/packet_loop_test.py:3170`) dựng worktree detached `wt` từ `kho-goc`, `patch.dict(globals(), ROOT=wt)`, chạy `run_json_that` rồi `_void_may` đòi rc=0; đối chứng gọi thẳng `launcher.py run --workspace wt` (không cần `--attempt-state`) đòi rc=14 (`MA_WORKTREE`, `.claude/dev/launcher.py:148,1909-1914`). Không thiếu, thừa hay lệch. |
| M4 | Đạt | `void_phong_tren_cay_dang_test` (`.claude/dev/packet_loop_test.py:4280-4283`) khai trong `MUTANTS_NHAM_TEST` (`.claude/dev/packet_loop_test.py:4370`), tách chuỗi `+` nên không tự khớp trong `MUTANTS`, trả `--workspace` về `str(ROOT)`, nhắm đúng ca M3. Khi `_legacy_main` nạp lại module đột biến (`importlib.util.spec_from_file_location`, `.claude/dev/packet_loop_test.py:12755-12768`), `suite.ROOT = ROOT` rồi `patch.dict(globals(), ROOT=wt)` trỏ đúng `suite.__dict__` và tự khôi phục khi thoát `with`. Không thiếu, thừa hay lệch. |

## Đối chiếu nghiệm thu A1–A8
| # | Trạng thái lời khai / review | Nhận xét |
|---|---|---|
| A1 | Executor báo đạt (chưa tự chạy) | 15/15 ca `void_*` trên worktree và clone (nền worktree 8/14). Mã khớp: 6 ca cũ gọi `run_json_that` + ca M3 đều qua `c.kho_phong`. |
| A2 | Executor báo đạt (chưa tự chạy) | 9 đột biến `void_*` giết đúng ca đích, đối chứng xanh, kiểm mốc xanh. Dưới M4, `run_json_that` nhận rc=14 không `void_reason` nên chết ở `assert` dòng 245 (`AssertionError`, không phải `_TinDungGia`). |
| A3 | Executor báo đạt (chưa tự chạy) | Mã 14 khớp `MA_WORKTREE`; `ung-vien.patch` chỉ chạm `.claude/dev/packet_loop_test.py`. |
| A4 | Executor báo đạt (chưa tự chạy) | Thông điệp `rc=14, giai_doan=probe, ly_do_dung=workspace la git worktree...` khớp dòng 243–245 và `.claude/dev/launcher.py:1910-1911`. |
| A5 | Đang chạy | Chưa có kết quả; ghi phần còn thiếu, không lập finding. |
| A6 | Executor báo đạt (chưa tự chạy) | Ruff 13 = 13 nền, các lệnh kia rc=0. |
| A7 | Chưa chạy (Windows) | Bắt buộc theo ADR-0060 M3; ghi phần còn thiếu, không lập finding. |
| A8 | Chưa chạy (`ci-dot-bien-du.yml`) | Cổng K7 trên SHA PR; ghi phần còn thiếu, không lập finding. |

## Kiểm F04 (P3 mang từ `VERDICT-dac_ta-2.md`)
Phần thuộc mã ứng viên — **4/4 đã vá**:
1. **Docstring `_kho_mot_commit`:** đã ghi `chot_head` (`.claude/dev/packet_loop_test.py:197`), khớp `.claude/dev/launcher.py:2048-2051`.
2. **Env git cô lập tường minh:** `_git_dung_kho` truyền `env=_ep_git_co_lap(os.environ.copy())` (`.claude/dev/packet_loop_test.py:192`, xoá `GIT_CONFIG_COUNT`/`KEY_*`/`VALUE_*` và áp `_GIT_BIEN_CO_LAP` tại `.claude/dev/packet_loop_test.py:67-115`).
3. **Không dùng lại kho dở khi lệnh git hỏng:** đã bỏ `if not ws.is_dir():`, chỉ gán `c.kho_phong` sau khi `_kho_mot_commit` trả về (`.claude/dev/packet_loop_test.py:211-213`). Nếu `commit` hỏng, `c.kho_phong` vẫn `None` nên lượt gọi lại không bỏ qua bước khởi tạo (vẫn chạy lại `init` và `commit`).
4. **`PYTHONDONTWRITEBYTECODE=1` ở lượt gọi launcher thứ hai:** đã đặt tại `.claude/dev/packet_loop_test.py:1374`.

Phần chỉ là câu chữ của đặc tả đã đóng băng `wp1919-r2.md` (ghi riêng, **không quy cho mã**): cờ `--ra`/`--gom THU_MUC --n 16`/`KQ_MANH=success` và việc `gom()` báo lỗi khi `rc != 0` hay loại `CA_DAI` ở A5 (`packet_loop_test_manh.py:106-125`); diễn đạt `"như các đột biến khác trong MUTANTS_NHAM_TEST"` ở M4 (`wp1919-r2.md:36`); phạm vi `"ca đỏ sẵn"` ở M3(c) và việc `WP1174_PLATFORM_REPORT_V1` in `BoQua` thành `"failed: ..."` (`.claude/dev/packet_loop_test.py:16223-16230`) ở A7 (`wp1919-r2.md:48`); chú thích hiệu lực `duyệt merge neo SHA` ở §7 (`wp1919-r2.md:66`).

## Findings
Không có finding P0, P1, P2 hay P3 trong phần mã đổi của `b8bdc43611c87b0477e72273818f2bff722e1b14`.

Ca M3 không rỗng: vế 1 bắt buộc `run_json_that` tránh `ROOT` (đang là worktree), vế 2 xác minh `wt` thật sự kích hoạt chốt rc=14 trước bước đọc `--attempt-state`. Các ca cũ gọi `run_json_that` (6/14 ca `void_*`: `void_cung_run_hai_lan_bi_chan`, `void_lat_phan_quyet_bi_hmac_chan`, `void_run_cheo_luot_bi_chan`, `void_run_that_dung_luot_duoc_tha`, `void_hai_ly_do_khong_dung_chung_run`, `void_phan_biet_loi_probe_va_sau_spawn`) đều hưởng `c.kho_phong` cô lập theo ca. Về Windows: tên thư mục ngắn ASCII (`ws-doc-lap`, `kho-goc`, `cay-worktree`, `runs-wt`), dùng `map(str, doi)` và `_txt` (`errors="replace"`), `_probe_workspace` nhận `.git` là tệp (`launcher.py:1731-1736`), `_probe_ghi` tạo rồi xoá `.launcher-probe-*` (`launcher.py:1743-1763`).

Lưu ý cổng merge (không chặn `ma/1`): chưa đủ điều kiện bỏ draft/merge (ADR-0060 M6) — còn thiếu A5, A7 (Windows), A8 (`ci-dot-bien-du.yml`), connector và xử lý phần câu chữ đặc tả của F04 (nếu cần miễn/đóng khi kết thúc WP).

## BẢNG LỚP
| `class_slug` | Trạng thái | Mức cao nhất | Finding | Ghi chú |
|---|---|---|---|---|
| `chi-tiet-do-luong-va-co-lap-nho` | sạch (phần mã) | — | — | 4/4 điểm mã của F04 đã vá; phần câu chữ đặc tả tách riêng |
| `co-lap-kho-thu-va-ctx-kho-phong` | sạch | — | — | `chay_suite` tạo `d` và `Ctx` riêng mỗi ca; không gán kho dở |
| `nap-lai-module-m3-va-patch-root` | sạch | — | — | `patch.dict(globals(), ROOT=wt)` khớp `suite.__dict__`, tự khôi phục |
| `tuong-thich-windows-duong-dan-va-worktree` | sạch (tĩnh) | — | — | Đường dẫn ngắn ASCII, `str`, `.git` dạng tệp; chờ đo A7 |
| `dot-bien-chet-dung-chot-va-khong-rong` | sạch | — | — | M4 tách `+`, chết đúng `assert` rc=14 không `void_reason`; `DOI_CHUNG_DOCTRINE` |
| `pham-vi-ca-void-va-run-json-that` | sạch | — | — | Đủ 7 ca `void_*` gọi `run_json_that` (6 cũ + M3) |
| `phan-loai-windows-m9-pham-vi-e` | sạch | — | — | `windows: required`, `sensitive`, M9 bắt buộc, 0 E4/E5 |

## Phần không kiểm được
- Chỉ đọc (không shell/grep/mạng): chưa tự chạy git kiểm parent/SHA-256/`diff --name-only`, chưa tự chạy A1–A4, A6; A5 đang chạy, A7 và A8 chưa chạy.
- Chưa quét toàn văn 21.422 dòng `packet_loop_test.py` (còn các đoạn chưa đọc như `7900–8200`, `17200–20800`) để loại trừ tuyệt đối chuỗi trùng mốc `"--workspace", str(c.kho_phong),`, thêm ca `void_*` hoặc đột biến `void_*` khác ngoài các đoạn đã đọc.
- Chưa đọc `_controls1187`, `_WP1303_LINUX_CASES`, `WINDOWS_ONLY`, thân `_phan_loai_giet` và cách cô lập env git bên trong `launcher.py`. Hành vi dọn `TemporaryDirectory` (`.claude/dev/packet_loop_test.py:12670-12695`) với tệp read-only trong `.git/objects` trên Windows phụ thuộc phiên bản Python máy đích (chờ A7).
- Chưa đọc trực tiếp tệp `ADR-0068`; áp theo `docs/THE_VONG_VA_REVIEW.md` và `docs/PROTOCOL_DA_PHIEN.md`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1919",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "b8bdc43611c87b0477e72273818f2bff722e1b14",
  "luc": "2026-12-26T01:49:41Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt ma/1",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [],
  "doi_chieu": []
}
```
KET_LUAN: approve
