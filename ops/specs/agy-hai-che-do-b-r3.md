tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
kieu: dac_ta_packet
packet: AGY-HAI-CHE-DO-B
packet_id: agy-hai-che-do-b
ban: r3
thay_the_ban: r2   # sha256 61895e576bbf724bc8b453709b589544f521daac05c73d27bbc69fab392eceff
packet_issue: 1807
trang_thai: nhap   # Chờ review độc lập và chủ kho duyệt băm r3.
---

# `agy-hai-che-do-b` — `launcher.py doctor` in đường subscription, đường API key và thứ tự của agy (packet **B** trong chuỗi A → B → C) — bản **r3**

> Bản gốc do Claude soạn trong phiên Claude Code trên web ngày 20-12-2026 theo yêu cầu chủ kho ("Làm B"). Mọi quyết định ở mục 2 do chủ
> kho trả lời trong cùng phiên. Tệp này **không** cấp quyền gì cho tới khi có lease còn hiệu lực
> (`docs/PROTOCOL_DA_PHIEN.md` §3.2, §4).

- `executor`: `codex` · `environment`: `cloud`
- `reviewer_provider`: `google_antigravity` (theo yêu cầu chủ kho 18-12-2026, khác họ model với executor)
- `nguon_cap_viec`: `ops/specs/agy-hai-che-do-a-r8.md` mục 2 dòng D8 ("B: `launcher.py doctor` in `antigravity-sub` /
  `antigravity-api` + dòng thứ tự"); packet cha #1802, land ở merge `119bb69` (PR #1801).
- `review_class`: **`sensitive`** — chạm ranh giới credential (gỡ biến khoá khỏi env con, phát hiện khoá).
- `continuation_base` dự kiến: `119bb69` (`origin/master`, đo 05:40Z 20-12-2026). Đo lại lúc cấp lease (L5).
- `depends_on`: `[#1802]` (đã land).

## 1. Phép đo nền (đo 05:30–05:50Z 20-12-2026, `origin/master` `119bb69`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| dòng agy trong `doctor` | `.claude/dev/launcher.py`: `KHA_NANG` (dòng 5911), mục `"ten": "antigravity"` (dòng 5935) gọi `_do_antigravity(_MOI_TRUONG_DA_DOC)` | **1** dòng. `_do_antigravity` chạy `agy models` với env phiên, KHÔNG gỡ `GEMINI_API_KEY` ⇒ env có khoá thì báo `DUNG_DUOC` cho đường khoá chứ không phải đăng nhập Google |
| ca test khoá TÊN `antigravity` | `.claude/dev/launcher_test.py` dòng 6177, 6357 (`t145`/`t147`: đúng 1 mục tên `antigravity`), 6210–6278 (`t146` gọi `_do_antigravity({})`), 18888 (bảng đột biến trích nguyên văn dòng `KHA_NANG`) | đổi tên mục ⇒ các ca này đỏ ⇒ phải sửa `launcher_test.py` |
| `_env_da_chuan(mt)` | `launcher.py` dòng 5201 | trả đúng `mt` khi khác `None` ⇒ `t146` chạy với env `{}`, gỡ khoá trên `{}` không đổi gì |
| hàm dùng chung của A | `.claude/dev/agy_route.py`: `thu_tu_hieu_luc(cli, env)` → `(thu_tu, nguon)`; `dung_env(env, duong)`; `kiem_sub(agy, env, model)` → dict `dung/ly_do/nhom/han_muc` | có sẵn trên master |
| lease đang giữ `launcher.py` | `ops/lease_publish.py ai-dang-giu .claude/dev/launcher.py` (05:35Z) | **2** lease còn hạn: `k4-verdict-co-bam-r4-g1-claude` (tới 2026-12-20T17:35:15Z), `wp1803-r2-g1-claude` (tới 2026-12-21T05:10:57Z) |
| thử nguyên mẫu (06:20Z, clone tạm của `119bb69`, KHÔNG ghi tệp canonical) | chèn MỘT dòng gỡ khoá ngay sau `mt = _env_da_chuan(moi_truong)` trong `_do_antigravity`, chạy `launcher_test.py --lap-ca` từng ca | `t145` `t146` `t147` `t148`: **4/4** `1/1 qua`. Mọi chuỗi mà bảng đột biến trích (dòng `KHA_NANG` 18888, `_xac_thuc_kem_dau_ra(... ["models"] ...)`, `da_do = _XAC_THUC_DA_DO.get(...)`, `so_dong = ...`, hai nhánh `loi_cuoi`) giữ nguyên từng ký tự |
| bộ đệm `_XAC_THUC_DA_DO` | `launcher.py`: khoá `(duong_agy, ("models",))`, ghi từ bảng `CONG_CU` chạy với env phiên (CÓ khoá) | đọc lại bộ đệm khi đã gỡ khoá ⇒ đường `sub` lĩnh kết quả của đường khoá. Phải bỏ qua bộ đệm khi bước gỡ khoá thật sự gỡ được ít nhất một biến |
| kích thước | ước lượng, chưa có diff | ~120–200 dòng thêm, 3–4 tệp; dưới cặp trần `ADR-0053` |

## 2. Quyết định đã chốt (chủ kho, 20-12-2026, trong phiên)

| mã | quyết định |
|---|---|
| Q1+Q7(a) | Giữ tên mục `antigravity` trong `KHA_NANG`, đổi nghĩa thành **đường subscription**: `_do_antigravity` gỡ biến khoá (theo `agy_route.dung_env(env, "sub")`) trước mọi probe; mô tả ghi rõ `sub (dang nhap Google)`. Thêm ba mục mới: `antigravity-api`, `agy-thu-tu`, `agy-han-muc` (r2). Dòng `KHA_NANG` của `antigravity` và mọi dòng mà bảng đột biến của `launcher_test.py` trích phải giữ NGUYÊN từng ký tự; gỡ khoá là dòng CHÈN THÊM. Gỡ được ≥1 biến ⇒ không đọc `_XAC_THUC_DA_DO`, chạy lại `agy models` trên env đã gỡ. Không đổi tên mục cũ (tránh sửa `launcher_test.py`, tệp đang bị lease khác giữ). |
| Q2 | `launcher.py` **import** `agy_route.py` (một nguồn duy nhất). Import lỗi ⇒ hai mục mới báo `KHONG_DO_DUOC` kèm lý do, `doctor` không chết; mục `antigravity` khi import lỗi tự gỡ đúng bộ khoá `GEMINI_API_KEY`/`GOOGLE_API_KEY`/`TL_GEMINI_API_KEY` không phân biệt hoa thường. |
| Q3 | `antigravity` chỉ đo `agy models` (đã gỡ khoá), mọi chế độ. **r2:** hạn mức (`/usage`) KHÔNG đặt vào `antigravity` vì muốn nhận `--kiem-song` thì phải sửa dòng `KHA_NANG` `antigravity`, dòng bảng đột biến `agy_kha_nang_xoa_muc` trích nguyên văn (finding spec lượt 1). Thay bằng mục mới `agy-han-muc`: không `--kiem-song` ⇒ `CO_MAT · chua do, them --kiem-song`; có `--kiem-song` ⇒ gọi `agy_route.kiem_sub`: `dung` ⇒ `DUNG_DUOC` kèm nhóm + hạn mức; không ⇒ `CO_MAT` kèm `ly_do`. |
| Q4 | `antigravity-api`: `TL_GEMINI_API_KEY` khác rỗng ⇒ `CO_CREDENTIAL (TL_GEMINI_API_KEY)`; không có biến nhưng **có tệp** `tl_agent_creds.enc` (chỉ kiểm tồn tại, không đọc) ⇒ `CO_CREDENTIAL (qua agent-creds-exec --gemini)`; không có cả hai ⇒ `CHUA_XAC_THUC`; không có agy ⇒ `THIEU`. `DUNG_DUOC` chỉ khi `--kiem-song` và `agy models` trên env đường `api` rc=0 (đường agent-creds: qua `tl agent-creds-exec --gemini -- agy models`). Không in giá trị khoá. |
| Q5 | Ca test ở tệp riêng `.claude/dev/launcher_agy_test.py`, đăng ký vào `MOI` của `.claude/dev/ci_dang_ky_test.py`. |
| Q6 | Soạn + review đặc tả ngay; lease và code chờ hai lease trên `launcher.py` hết hạn hoặc được nhả. |
| — | `agy-thu-tu`: luôn `DUNG_DUOC` khi đọc được, mô tả `<thu_tu> (<nguon>)` từ `agy_route.thu_tu_hieu_luc(None, env)`; cấu hình hỏng (`LoiCauHinh`) ⇒ `KHONG_DO_DUOC` kèm lý do. Không gọi agy. |

## 3. `write_set`

- `.claude/dev/launcher.py`
- `.claude/dev/launcher_agy_test.py` (mới)
- `.claude/dev/ci_dang_ky_test.py` (thêm một mục vào `MOI`)
- `docs/GOI_AGENT_DA_NEN.md` (mục "agy: subscription hay API key": thêm đoạn về ba dòng `doctor`)
- `ops/specs/agy-hai-che-do-b-r3.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `.claude/dev/launcher_test.py` — bị lease `wp1803` giữ; Q7(a) chọn để không phải chạm.
- `.claude/dev/agy_route.py` — A đã land; B chỉ đọc. Cần sửa A thì mở packet riêng.
- `ops/cloud_agent_creds.py` (`cai-agy` ép `modelProvider`) — packet C. Hệ quả: trên cloud trước khi C land,
  `settings.json` có `modelProvider: gemini` nên `antigravity` (sub) báo `CO_MAT`/rc≠0; đó là trạng thái đúng.
- Đổi `LAM_DUOC_VIEC`, mã thoát của `doctor`, hay cờ `--doi-kha-dung` — không đổi.

## 5. `muc_tieu`

1. `.claude/dev/launcher.py` — `_do_antigravity` gỡ biến khoá trước mọi probe; mô tả có `sub`.
2. `.claude/dev/launcher.py` — hàm `_do_antigravity_api` + mục `KHA_NANG` `antigravity-api` theo Q4.
3. `.claude/dev/launcher.py` — hàm `_do_agy_thu_tu` + mục `KHA_NANG` `agy-thu-tu`.
4. `.claude/dev/launcher.py` — hàm `_do_agy_han_muc` + mục `KHA_NANG` `agy-han-muc` (Q3 r2); bỏ qua bộ đệm `_XAC_THUC_DA_DO` khi đã gỡ khoá.
5. `.claude/dev/launcher.py` — nạp `agy_route` an toàn (Q2): lỗi nạp không làm `doctor` chết.
6. `.claude/dev/launcher_agy_test.py` — ca `rlagy_*` + bảng đột biến + dòng tổng `launcher_agy tests: N/N ca QUA · M/M dot bien GIET`.
7. `.claude/dev/ci_dang_ky_test.py` — một dòng `MOI` cho tệp test mới, regex đòi hai cặp số bằng nhau và khác 0.
8. `docs/GOI_AGENT_DA_NEN.md` — đoạn mô tả ba dòng `doctor`.

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ)

| # | tiêu chí | đỏ khi |
|---|---|---|
| N1 | env có `GEMINI_API_KEY` (và biến thể hoa thường), agy giả trả rc=0 cho `--version`, còn `models` trả rc≠0 khi env không có khoá và rc=0 kèm đầu ra khi có khoá ⇒ `antigravity` = `CO_MAT`; agy giả ghi env nhận được, không có biến khoá nào | đột biến bỏ bước gỡ khoá |
| N2 | agy giả `models` rc=0 trên env đã gỡ ⇒ `antigravity` = `DUNG_DUOC`, mô tả chứa `sub` | đột biến bỏ chữ `sub` / đảo nhãn |
| N3 | `antigravity-api`: ba ca — có `TL_GEMINI_API_KEY` ⇒ `CO_CREDENTIAL`; không biến, có tệp `.enc` giả (rỗng) ⇒ `CO_CREDENTIAL` + `agent-creds`; không cả hai ⇒ `CHUA_XAC_THUC`. Mô tả không chứa giá trị khoá | đột biến bỏ nhánh tệp / in giá trị |
| N4 | `antigravity-api` mặc định KHÔNG gọi agy (nhật ký agy giả rỗng); `--kiem-song` gọi đúng một `agy models` với `GEMINI_API_KEY` = giá trị `TL_GEMINI_API_KEY` ⇒ `DUNG_DUOC` | đột biến gọi agy khi không `--kiem-song` |
| N5 | `agy-thu-tu`: không cấu hình ⇒ `sub,api (mac dinh)`; `TL_AGY_ORDER=api,sub` ⇒ `api,sub`; tệp thứ tự hỏng ⇒ `KHONG_DO_DUOC` | đột biến bỏ đọc tệp / nuốt `LoiCauHinh` thành `DUNG_DUOC` |
| N6 | `agy-han-muc`: không `--kiem-song` ⇒ `CO_MAT`, agy giả KHÔNG được gọi; `--kiem-song` + `/usage` giả hạn mức 0 ⇒ `CO_MAT` kèm `het han muc`; hạn mức > sàn ⇒ `DUNG_DUOC` kèm tên nhóm | đột biến bỏ gọi `kiem_sub` / gọi agy khi không `--kiem-song` |
| N6b | `doctor` đầy đủ, env có `GEMINI_API_KEY`, agy giả trả rc=0 cho `models` CHỈ khi env có khoá ⇒ bảng `CONG_CU` ghi `xac_thuc_ok`, còn `antigravity` = `CO_MAT` (không lĩnh bộ đệm) | đột biến đọc `_XAC_THUC_DA_DO` cả khi đã gỡ khoá |
| N7 | `agy_route` nạp lỗi (giả lập bằng đường dẫn hỏng) ⇒ hai mục mới `KHONG_DO_DUOC`, `doctor` vẫn chạy hết; `antigravity` vẫn gỡ khoá | đột biến bỏ `try` quanh nạp |
| N8 | Không hồi quy (đã thử trên nguyên mẫu, mục 1): `python3 .claude/dev/launcher_test.py --lap-ca <ten> --lan 1` cho từng ca `t145`, `t146`, `t147` (tên đầy đủ tra trong tệp) đạt trên ứng viên; cả bộ `launcher_test.py` delta đỏ so nền = 0 | đổi tên mục `antigravity` |
| N9 | `ci_dang_ky_test.py` xanh với dòng `MOI` mới; dòng tổng của tệp test mới khớp regex | regex sai / tệp không in dòng tổng |
| N10 | `doctor --json` có đúng 1 mục mỗi tên `antigravity`, `antigravity-api`, `agy-thu-tu`, `agy-han-muc` | trùng/thiếu mục |
| N11 | Bảng đột biến của `launcher_agy_test.py` giết hết đột biến của nó (bộ phân hạng `TinHieuChotCa` như A) | đột biến sống |
| N12 | Đo sống trên Windows (ASUS, qua Desktop Commander, khoá `KHOA.txt` theo ADR-0057): `python .claude/dev/launcher.py doctor --json` trên ứng viên, có `TL_GEMINI_API_KEY` trong env | ĐỎ khi: thiếu một trong bốn mục; `antigravity` khác `DUNG_DUOC` hoặc mô tả thiếu `sub` (ASUS đã có đăng nhập Google, đo ở A: `agy models` rc=0); `antigravity-api` khác `CO_CREDENTIAL`; JSON có giá trị khoá (so chuỗi với độ dài khoá, không in khoá). Máy offline ⇒ ghi `KHÔNG ĐO ĐƯỢC`, không tính đạt |

## 7. `nang_tran`

RỖNG — dự kiến dưới trần `ADR-0053` và dưới trần lời gọi của `ADR-0055`; vượt thì dừng trước review theo `ADR-0053`.

## 8. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` (dẫn, không chép).
- E2: chạm trần kích thước `ADR-0053` hay trần lời gọi review ⇒ hỏi chủ kho nâng trần, mang số đo.
- E3: lease trên `launcher.py` vẫn bị giữ khi đã sẵn sàng code ⇒ báo chủ kho tên lease và hạn.

## 9. `pham_vi_e`

Không chạm E4, E5.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục. Ghi chú từ A để tránh lặp: (i) prompt reviewer KHÔNG được chứa
chuỗi khớp tên tiến trình giả (lượt 10 của A tự giết vì `pkill -f`); (ii) bộ test phải giết mọi tiến trình giả
còn treo khi dọn (CI `gate-registry` của A đỏ vì con cháu còn sống).

## 11. `chua_do_duoc`

- Finding spec lượt 1 `l5_so_do_lease_da_troi` (P2) bị BÁC có đo: reviewer đo trong clone tạm không có ref `origin/ops/*`, nên `ai-dang-giu` thấy 0 lease — đúng bẫy *"`for-each-ref` đọc bộ đệm cục bộ"* của `CLAUDE.md`. Đo lại 06:15Z 20-12 sau khi fetch đủ `refs/heads/*`: `NGƯỜI_GIỮ 2: k4-verdict-co-bam-r4-g1-claude, wp1803-r2-g1-claude`.

- `t145`–`t148` đã chạy trên nguyên mẫu (mục 1); bảng đột biến đầy đủ của `launcher_test.py` chưa chạy — đo ở N8 lúc thi công.
- Trên Windows, đường `antigravity-api` qua `agent-creds-exec` cần `TL_MASTER_KEY`; ASUS có, DESKTOP chưa có.

## 12. Review đặc tả lượt 1 (Antigravity, r1 `bba21fd`) — REQUEST_CHANGES, xử lý ở r2

| class_slug | mức | xử lý |
|---|---|---|
| `l2_thieu_tep_trong_write_set` | P1 | BÁC có đo: dòng `KHA_NANG` và mọi dòng mà bảng đột biến trích giữ nguyên; nguyên mẫu chèn một dòng ⇒ `t145`–`t148` 4/4 qua (mục 1). r2 chốt thành ràng buộc (Q1 dòng cuối) và bỏ hẳn nhu cầu sửa dòng `KHA_NANG` bằng mục `agy-han-muc`. |
| `quyet_dinh_q7a_khong_kha_thi` | P1 | BÁC, cùng bằng chứng; lý do lease đo lại vẫn đúng (mục 11). |
| `l3_n12_thieu_phep_do_do` | P1 | NHẬN: N12 viết lại kèm điều kiện ĐỎ. |
| `l5_so_do_lease_da_troi` | P2 | BÁC có đo (mục 11). |
| (phát hiện khi vá) `bo_dem_xac_thuc_lech_duong` | — | Thêm N6b và ràng buộc bỏ qua `_XAC_THUC_DA_DO` khi đã gỡ khoá. |

## 13. Thay đổi từ r2 sang r3

- Theo §3.2 của giao thức đa phiên, đổi executor từ Claude sang Codex cần revision mới. Giữ nguyên r2 và các tệp sản phẩm trong phạm vi ghi. Reviewer Antigravity phải dùng họ model khác OpenAI.
- Làm rõ N1 theo hành vi của `_do_antigravity` trên `119bb69`. Để nhận `CO_MAT`, phép thử phiên chưa đăng nhập cần `models` thất bại sau khi gỡ khoá và `--version` thành công. N2 kiểm tra riêng phiên đã đăng nhập.
- Lần đo ngày 20-12-2026 lúc 06:32 UTC sau khi tải toàn bộ nhánh cho thấy một lease giữ `launcher.py`, là `wp1803-r2-g1-claude` đến 2026-12-21T05:10:57Z. Đo lại theo Q6 trước khi xin lease. Kết quả APPROVE của lượt 2 chỉ áp dụng cho r2.
