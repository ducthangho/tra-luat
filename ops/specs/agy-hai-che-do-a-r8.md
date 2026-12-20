tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
---
kieu: dac_ta_packet
packet: AGY-HAI-CHE-DO-A
packet_id: agy-hai-che-do-a
ban: r8
thay_the_ban: r7   # sha256 3e8739a0a6842ff4a7fee56d51b063688490a4639f9cf8c80e2efe7177efce63 (Antigravity lượt 8 REQUEST_CHANGES, 1 P2), giữ trên đĩa làm hồ sơ
ly_do_revision: write set r2 giao lease còn hiệu lực k4-verdict-co-bam-r4-g1-claude (#1695) ở .claude/dev/launcher_test.py; chủ kho chọn tách ca test ra tệp riêng (cách 2, 19-12-2026) — xem mục 13.
packet_issue_ghi_chu: 1802
trang_thai: nhap              # NHÁP — chưa đóng băng. Chủ kho đo sha256 từ blob, mở Issue, rồi mới có lease.
packet_issue: 1802
---

# `agy-hai-che-do-a` — agy chạy hai chế độ: subscription trước, API key sau (packet **A** trong chuỗi A → B → C) — bản **r8**

> **BẢN NHÁP — CHƯA ĐÓNG BĂNG.** Soạn trong phiên Claude Code trên web ngày 19-12-2026 theo yêu cầu chủ kho
> (*"agy cũng chạy 02 chế độ, mặc định là subscription trước, nếu hết thì mới gọi sang API key … tương tự như với
> Claude"*). Mọi quyết định ở mục 2 do chủ kho trả lời trong cùng phiên; chi tiết kỹ thuật executor tự chọn nằm ở mục 13–15. Tệp này **không** cấp quyền gì cho tới
> khi có Packet Issue và lease còn hiệu lực (`docs/PROTOCOL_DA_PHIEN.md` §3.2, §4).

- `executor`: `claude` · `environment`: `cloud` (+ phép đo sống trên máy Windows của chủ kho, mục 6)
- `reviewer_provider`: `openai_codex` · `assurance_target`: `cross_approved`
- `risk` / `review_class`: **`sensitive`** — chạm ranh giới credential (chọn khoá API, gỡ biến khoá khỏi env con).
- `continuation_base` dự kiến: `a47f405` (`origin/master` lúc soạn, đo ~18:20Z 19-12-2026). Đo lại lúc đóng băng (L5).
- `depends_on`: `[]`. Packet **B** (`launcher.py doctor`) và **C** (`cai-agy`) phụ thuộc A, có đặc tả riêng.

## 1. Phép đo nền (đo 19-12-2026)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| bản agy trên cloud | `agy --version`, container phiên | **1.5.16** lúc 18:01Z (bản ghim `AGY_VER`, `ops/cloud_agent_creds.py:13`, là SÀN); agy **tự cập nhật lên 1.6.1** lúc 18:19Z (mtime `~/.local/bin/agy`) ⇒ bản chạy thật trôi theo giờ, đặc tả không neo vào số bản |
| `cai-agy` ép chế độ khoá | `ops/cloud_agent_creds.py:176` | ghi `"modelProvider": "gemini"` vào `~/.gemini/antigravity-cli/settings.json` mỗi phiên |
| khoá API nằm đâu | `scripts/tl_gws.py:1505-1507` | `antigravity_api_key` trong `tl_agent_creds.enc`; `tl agent-creds-exec --gemini` đặt `GEMINI_API_KEY` **chỉ cho con** |
| agy cloud đã đăng nhập Google chưa | `launcher.py doctor` (hook phiên ~18:01Z); đo lại `env -u GEMINI_API_KEY agy models` (~18:45Z, 1.6.1) | `antigravity CO_MAT · chua dang nhap`; đo lại **rc=1**. Chú ý: `doctor` chạy khi env CÓ `GEMINI_API_KEY` sẽ báo `DUNG_DUOC` — đó là đường khoá, không phải đăng nhập Google |
| máy thử Windows | Desktop Commander, `DESKTOP-T9R33P2` (~18:05Z) | agy **1.6.0** tại `C:\Users\ThangHD\AppData\Local\agy\bin\agy.EXE`; `GEMINI_API_KEY` chưa đặt; `agy models` **rc=0** ⇒ có phiên đăng nhập Google lưu sẵn; clone kho nằm dưới `C:\tl-win\` |
| phép kiểm hạn mức trước lượt chạy | `agy -p /usage --output-format json`, DESKTOP-T9R33P2 (~18:10Z) | rc=0, `num_turns: 0`, `usage.total_tokens: 0`; `command.data.groups[]` gồm **2** nhóm (`Gemini Models`, `Claude and GPT models`), mỗi nhóm **2** bucket (`window`: `weekly`, `5h`) có `remaining_fraction` + `reset_time`. Lúc đo: Gemini weekly **0.0166**, Gemini 5h **1** |
| agy nhận settings một phiên | `agy --help` (1.5.16) | có `--settings` (*"Settings for this session only, never saved"*) |
| chi phí thêm một lệnh `tl` | `rg -l "llm-order"` / `"agent-creds-exec"` ngoài `ops/` | **≥ 15** tệp (registry, 2 golden, COMMANDS, KERNEL_APPENDIX, VERSION ×3, manifest…) ⇒ lý do đặt lệnh ở `.claude/dev/` (Q12) |
| tiền lệ kích thước | `git diff --shortstat 5dc92e2^1 5dc92e2` (packet `llm-order`, #1503) | **56** tệp / **10318** dòng thêm, gồm **11** lượt review Codex; phần mã: `llm_route.py` 769, `llm_route_test.py` 1072 |

## 2. Quyết định đã chốt (chủ kho, 19-12-2026, trong phiên)

| # | quyết định |
|---|---|
| D1 | Thứ tự mặc định `sub,api`; đổi được. Ưu tiên: cờ `--thu-tu` của lần chạy > tệp RIÊNG `~/.tra_luat_agy.json` khoá `thu_tu` (đổi chỗ bằng `TL_AGY_ORDER_FILE`; r6 — không dùng chung tệp của `llm-order`, xem mục 16) > biến `TL_AGY_ORDER` > mặc định. Tệp hỏng hoặc khoá `thu_tu` sai dạng ⇒ **rc=2**, không lùi im lặng. |
| D2 | Chỉ CHUYỂN đường **trước** khi agy chạy. Lượt agy đã khởi chạy: con rc=0 ⇒ `exec` rc=0; con rc≠0 vì BẤT KỲ lý do gì (sai cú pháp, hết hạn mức, mất mạng…) ⇒ **DỪNG rc=4**, không chuyển đường, in lệnh chạy lại bằng `--thu-tu api`. Cố ý KHÔNG đọc chữ trong đầu ra để đoán "hết hạn mức" (bài học #1503, mục 10). |
| D3 | (r7) Thứ tự dò: gọi `agy models` (không khoá, không `--settings`, stdin đóng, trần thời gian) TRƯỚC; rc≠0 ⇒ chưa đăng nhập / phiên hỏng / `settings.json` ép khoá ⇒ bỏ `sub` trước khi chạy. Chỉ khi `models` rc=0 mới gọi `/usage` (stdin đóng, trần thời gian `TL_AGY_USAGE_TIMEOUT` mặc định 30 s). Đường `sub` bị bỏ qua trước khi chạy khi bucket bất kỳ của nhóm áp dụng có `remaining_fraction <= san`. `san` mặc định **0**; chỉnh bằng `TL_AGY_SUB_SAN` hoặc khoá `agy_sub_san` trong tệp `~/.tra_luat_agy.json`. Lý do đổi thứ tự: mục 17. Đầu ra của `models` dùng luôn cho ánh xạ `--model` (D4), không gọi lần hai. |
| D4 | Nhóm áp dụng: có `--model` ⇒ nhóm có `description` chứa tên hiển thị của model (lấy từ `agy models`); không có `--model` hoặc không khớp ⇒ nhóm `Gemini Models`. Tên nhóm + cách khớp ghi vào dòng trạng thái. |
| D5 | `/usage` hỏng (rc≠0, quá trần thời gian, không JSON, thiếu trường) sau khi `models` đã rc=0 ⇒ `han_muc: KHONG_DO_DUOC` và **vẫn chạy `sub`**; không tự sang `api`. |
| D6 | Cả hai đường bắt đầu bằng gỡ `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` khỏi env của con. Đường `sub`: không truyền `--settings`, không đặt khoá nào. Đường `api`: truyền `--settings '{"modelProvider":"gemini"}'`; đặt ĐÚNG MỘT biến khoá `GEMINI_API_KEY` = giá trị của `TL_GEMINI_API_KEY` của cha, không có thì chạy qua `tl agent-creds-exec --gemini -- agy …`. Không ghi khoá ra tệp, không export, không in giá trị. |
| D7 | Lệnh đặt ở `.claude/dev/agy_route.py` (dev-side, ngoài gói phát hành): `order [sub,api\|api,sub\|--reset] [--json]` và `exec [--thu-tu …] -- <đối số agy>`. `launcher.py` KHÔNG thành script spawn agent; dùng `launcher.py run -- python .claude/dev/agy_route.py exec …` khi cần chốt. Ca test ở tệp riêng (D10). |
| D10 | Chủ kho chọn "cách 2" (19-12-2026): ca test KHÔNG viết vào `.claude/dev/launcher_test.py` mà ở tệp riêng `.claude/dev/agy_route_test.py`. Cách đăng ký tệp ấy vào CI là chi tiết do executor chọn, ghi ở mục 14 (không phải quyết định của chủ kho). |
| D8 | Cắt chuỗi A → B → C. A trong đặc tả này. B: `launcher.py doctor` in `antigravity-sub` / `antigravity-api` + dòng thứ tự. C: `cai-agy` thôi ghi `modelProvider` (gỡ khoá cũ), sửa ca `c13_gop_model_provider_khong_ghi_khoa`. |
| D9 | Thử đường subscription thật trên `DESKTOP-T9R33P2` qua Desktop Commander. |

## 3. `write_set`

- `.claude/dev/agy_route.py` (mới)
- `.claude/dev/agy_route_test.py` (mới; ca `ragy_*` + bảng đột biến)
- `.claude/dev/ci_dang_ky_test.py` (thêm một mục vào `MOI`)
- `docs/GOI_AGENT_DA_NEN.md` (mục mới "agy: subscription hay API key")
- `ops/specs/agy-hai-che-do-a-r8.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `launcher.py doctor` — packet B.
- `ops/cloud_agent_creds.py` (`cai-agy` ép `modelProvider`) và test — packet C. **Hệ quả cần biết:** trước khi C land, trên cloud `settings.json` vẫn có `modelProvider: gemini`. Đường `sub` của A phải tự xử: truyền `--settings '{"modelProvider":""}'`? — KHÔNG đoán: xem `chua_do_duoc` #3; nếu phép đo cho thấy không vô hiệu được thì A ghi rõ trên cloud đường `sub` báo `KHONG_DUNG_DUOC` (lý do: settings ép khoá) và rơi về `api` trước khi chạy.
- Mang phiên đăng nhập Google của agy lên cloud (`agent_creds` chưa có khoá chứa) — packet riêng, chưa mở.
- Lệnh `tl agy-*` trong gói phát hành — bỏ theo Q12.
- `.github/workflows/ci.yml`, `ops/ci_duong_nhanh_test.py` — r4 không chạm (mục 14).
- `.claude/dev/launcher_test.py` — bị lease `k4-verdict-co-bam-r4-g1-claude` (#1695) giữ tới 2026-12-20T17:35Z; r3 không chạm.

## 5. `muc_tieu` (mỗi dòng → một đường dẫn)

1. `.claude/dev/agy_route.py` — hàm `doc_thu_tu()` trả `(thu_tu, nguon)` theo D1.
2. `.claude/dev/agy_route.py` — lệnh `order`: xem / đặt / `--reset`; ghi tệp riêng `~/.tra_luat_agy.json` nguyên tử; `--reset` chỉ xoá tệp ấy; KHÔNG đọc, ghi hay xoá `~/.tra_luat_llm.json`.
3. `.claude/dev/agy_route.py` — `kiem_sub()` theo D3–D5, trả trạng thái + lý do; không gọi model.
4. `.claude/dev/agy_route.py` — `dung_env()` theo D6 cho từng đường.
5. `.claude/dev/agy_route.py` — lệnh `exec`: đi qua thứ tự; chuyển chỉ ở D3; lượt đã chạy ⇒ trả rc của con nếu 0, ngược lại rc=4 + lệnh chạy lại (D2); in MỘT dòng trạng thái `agy_route: duong=<sub|api> nhom=… han_muc=… nguon_thu_tu=…` ra stderr.
6. `.claude/dev/agy_route_test.py` — ca `ragy_*` với agy GIẢ giữ trạng thái (bài học "đồ giả mô phỏng TRẠNG THÁI"), cộng bảng đột biến chạy trên BẢN SAO TẠM của `agy_route.py` (cột "đột biến" của mục 6); in đúng một dòng tổng `agy_route tests: N/N ca QUA · M/M dot bien GIET`.
7. `docs/GOI_AGENT_DA_NEN.md` — mục hướng dẫn: lệnh, thứ tự, ngưỡng, cách dùng trên Windows, giới hạn cloud trước C. Tệp bị `doc-claims-check` canh: chỉ viết `python .claude/dev/agy_route.py …` và các lệnh `tl` đã có thật; không viết lệnh `tl agy…`.
8. `.claude/dev/ci_dang_ky_test.py` — mục `".claude/dev/agy_route_test.py": r'^agy_route tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$'` trong `MOI` (cùng dạng mục `doc_receipt_thu_hoi_test.py`).

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ)

| # | tiêu chí | đột biến làm ĐỎ |
|---|---|---|
| N1 | `ragy_thu_tu_uu_tien`: cờ > tệp > biến > mặc định, trả đúng `nguon` từng tầng (4 vế) | đảo thứ tự tệp/biến trong `doc_thu_tu` |
| N2 | `ragy_tep_hong_rc2`: tệp không JSON / khoá `thu_tu` = `"sub,sub"` / `"x"` ⇒ rc=2, agy giả **0** lời gọi | thay `return 2` bằng lùi mặc định |
| N3 | `ragy_order_tach_tep_llm`: đặt sẵn tệp `llm-order` (qua `TL_LLM_ORDER_FILE`) với nội dung canh gác; chạy `order api,sub`, `order --reset`, `exec` ⇒ tệp `llm-order` giữ nguyên từng byte và mtime; tệp agy (qua `TL_AGY_ORDER_FILE`) có đúng `{"thu_tu": "api,sub"}` sau `order` và biến mất sau `--reset` (vế dương + vế âm) | cho `agy_route` mặc định dùng `~/.tra_luat_llm.json` / `TL_LLM_ORDER_FILE` |
| N4 | `ragy_chua_dang_nhap_sang_api`: agy giả `models` rc=1 ⇒ chạy `api`, nhật ký agy giả có **đúng 1** lượt chạy prompt, mang `--settings` gemini | bỏ nhánh D3(a) |
| N5 | `ragy_het_han_muc_truoc`: `/usage` bucket `weekly` = 0 ⇒ `api`; = 0.0166 với `san=0` ⇒ `sub`; = 0.0166 với `TL_AGY_SUB_SAN=0.05` ⇒ `api` (3 vế) | đổi `<=` thành `<`; bỏ đọc `TL_AGY_SUB_SAN` |
| N6 | `ragy_chon_nhom`: `--model` thuộc nhóm Claude/GPT (Gemini = 0, Claude = 0.65) ⇒ `sub`; không `--model` ⇒ xét Gemini ⇒ `api` | luôn xét nhóm đầu tiên |
| N7 | `ragy_usage_hong_van_sub`: `/usage` rc=2 / không JSON / thiếu `groups` (3 vế) ⇒ `sub`, dòng trạng thái có `han_muc=KHONG_DO_DUOC` | đổi D5 thành chuyển `api` |
| N8 | `ragy_loi_sau_khi_chay_dung`: `sub` đã chạy, agy giả trả rc=1 kèm chữ "quota exceeded" ⇒ rc=4, **0** lượt `api`, stderr có `--thu-tu api` | thêm chuyển đường khi stdout chứa "quota" |
| N9 | `ragy_env_khoa`: cha có cả ba biến (ba giá trị canh gác khác nhau). Env con đường `sub` **không** có biến nào trong ba; env con đường `api` có **đúng** `GEMINI_API_KEY` = canh gác của `TL_GEMINI_API_KEY`, **không** có `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY`; một biến thường (`TL_CANH_THUONG`) vẫn có mặt ở cả hai đường | bỏ một tên khỏi danh sách gỡ; chỉ gỡ ở đường `sub` |
| N10 | `ragy_khong_in_khoa`: ở mọi ca N4–N9, stderr của `agy_route` **có** đúng một dòng `agy_route: duong=…` (vế dương) và **không** chứa giá trị canh gác nào (vế âm) | in env để gỡ lỗi; bỏ dòng trạng thái |
| N11 | `ragy_api_qua_agent_creds`: không có `TL_GEMINI_API_KEY` ⇒ lệnh con là `tl agent-creds-exec --gemini -- <agy> …` (đọc argv trong nhật ký giả) | gọi agy trần không khoá |
| N14 | `ragy_it_lan_do`: đã đăng nhập, `/usage` hợp lệ, có hoặc không `--model` ⇒ nhật ký agy giả có **đúng 1** lời gọi `models`, **1** `/usage`, **1** lượt chạy (2 vế) | gọi `models` lần hai để ánh xạ `--model`; gọi `/usage` trước `models` |
| N18 | `ragy_chua_dang_nhap_khong_treo`: agy giả có `models` rc=1 và `/usage` TREO (ngủ lâu hơn trần); `exec` chọn `api`, nhật ký có **0** lời gọi `/usage`, và `exec` kết thúc trong < trần `/usage` | gọi `/usage` trước `models` |
| N19 | `ragy_usage_treo_sau_dang_nhap`: `models` rc=0, `/usage` treo quá `TL_AGY_USAGE_TIMEOUT` (đặt 2 s trong ca) ⇒ `han_muc=KHONG_DO_DUOC`, vẫn `sub`, `exec` không treo | bỏ trần thời gian của `/usage` |
| N12 | Sống, Windows `DESKTOP-T9R33P2`: `exec -- -p "trả lời đúng một chữ: OK"` ⇒ dòng trạng thái `duong=sub`; rồi đặt `TL_AGY_SUB_SAN=1` ⇒ `duong=api` (có khoá) — ghi lệnh, rc, dòng trạng thái vào biên nhận | ĐỎ khi dòng trạng thái thiếu hoặc `duong` sai; **chỉ đo được** trên máy ấy, trạng thái `chưa đo được` cho tới khi chạy thật |
| N13 | `python .claude/dev/agy_route_test.py` in dòng tổng khớp biểu thức ở mục tiêu 8, hai cặp số bằng nhau; ruff F trên tệp mới = 0 | đột biến bất kỳ ở cột trên sống sót ⇒ `M/M` lệch ⇒ ĐỎ |
| N15 | `python .claude/dev/ci_dang_ky_test.py` ĐẠT trên head (sổ khớp phép tìm `*_test.py` trên cây) | xoá mục `MOI` của `agy_route_test.py` ⇒ tệp test mồ côi ⇒ ĐỎ |
| N16 | `python .claude/dev/ci_dang_ky_test.py --chay` trên head in dòng bằng chứng dương của `agy_route_test.py` và ĐẠT trong trần thời gian của một bộ | làm dòng tổng lệch biểu thức (ví dụ in `dot bien` thành `dotbien`) ⇒ ĐỎ |

Chạy thử trên nền trước đóng băng: N1–N11, N13, N14, N16, N18, N19 phải **ĐỎ** (`agy_route.py` và `agy_route_test.py` chưa tồn tại, chưa có mục `MOI`); N15 xanh sẵn trên nền (canh bất biến, răng đến từ đột biến).

## 7. `nang_tran` (chủ kho duyệt trong phiên 19-12-2026, mã E2)

```yaml
nang_tran:
  ai_nang: chủ kho (trả lời Q12 trong phiên Claude Code 19-12-2026: "Đồng ý, riêng nâng trần 900")
  can_cu: lõi agy_route.py ~300 dòng + 11 ca test với agy giả giữ trạng thái ~400 + docs ~60; tiền lệ llm-order 769 + 1072 dòng
  tran_cu: ADR-0053 sensitive ≤ 6 tệp / ≤ 450 dòng thêm
  tran_moi: ≤ 6 tệp / ≤ 900 dòng thêm (git diff --numstat, đo trên toàn diff của packet)
```

## 8. `luat_dung`

- Trần lời gọi Codex theo bảng mục *Hiệu lực* của `ADR-0055` (dòng khai ở đầu tệp). Chạm trần ⇒ Review Rescue Checkpoint theo `ADR-0037`/`ADR-0055`.
- Vượt `tran_moi` mục 7 ⇒ dừng trước review (`INV-28`); nâng tiếp là **E2**.
- Phép đo N12 cần chủ kho đăng nhập / mở máy: **E1** nếu máy offline hoặc phiên đăng nhập hết (mang theo: tên máy, lệnh `agy` cần chạy).

## 9. `pham_vi_e`

Không chạm E4, E5: không đổi quyền ghi registry/Drive/NLM, không đổi gói phát hành, không đổi workflow. Chạm ranh giới credential nhưng chỉ dùng lại đường `agent-creds-exec` đã land.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục. Ghi để reviewer đối chiếu: #1503 (`llm-order`) cần 11 lượt Codex, mỗi lượt tìm một cửa mới trong phép **đoán "model đã chạy chưa" từ đầu ra CLI**. D2 cắt hẳn lớp ấy: chuyển đường chỉ dựa trên phép đo TRƯỚC khi chạy (`agy models`, `/usage` với `num_turns: 0`).

## 11. `chua_do_duoc`

1. Mã thoát và thông báo của agy khi subscription hết hạn mức **giữa** lượt — chưa có ca thật. D2 làm điều này không cần thiết cho tính đúng (mọi lỗi sau khi chạy đều dừng).
2. Dạng `/usage` trên agy **1.5.16** (mới đo trên 1.6.0). Đo lại trong lượt thi hành trên cloud; lệch dạng ⇒ D5 (`KHONG_DO_DUOC`, vẫn `sub`).
3. `--settings '{"modelProvider": …}'` có ghi đè được `modelProvider: gemini` đã lưu trong `settings.json` (trạng thái cloud trước C) để quay về đăng nhập Google không. Đo trong lượt thi hành; kết quả quyết định nhánh ở mục 4.
4. Hành vi `agy models` khi đăng nhập Google nhưng gói hết hạn hoàn toàn (không phải hết hạn mức) — chưa có tài khoản ở trạng thái ấy.
5. Thời gian `/usage` + `agy models` thêm vào mỗi lượt (đo trên DESKTOP: `agy models` ~8 s) — ghi vào biên nhận N12, không phải tiêu chí.

## 12. Review lượt 1 (Antigravity, agy 1.6.1 qua `agent-creds-exec --gemini`, commit `f32bbeb`, 19-12-2026 ~18:40Z) — REQUEST_CHANGES

| finding | kết luận | xử lý ở r2 |
|---|---|---|
| P0 đường `api` không gỡ `TL_GEMINI_API_KEY`/`GOOGLE_API_KEY` | đúng | D6, N9 |
| P1 N10 chỉ có vế âm | đúng | N10 thêm vế dương |
| P1 agy cloud là 1.6.1, không phải 1.5.16 | đúng một phần: 1.5.16 lúc 18:01Z, tự cập nhật 1.6.1 lúc 18:19Z | mục 1 |
| P1 cloud đã đăng nhập (`doctor` DUNG_DUOC) | sai: reviewer đo khi env có `GEMINI_API_KEY`; không khoá ⇒ `agy models` rc=1 | mục 1 ghi chú |
| P1 D2 mâu thuẫn N8 | sai: dừng mọi lỗi sau khi chạy là chủ ý của chủ kho (Q2) | D2 viết rõ |
| P2 thêm ~8 s mỗi lượt | đúng | D3 thứ tự dò, N14 |
| P0 `doc-claims-check` canh docs | lưu ý, không phải lỗi | mục tiêu 7 |
| P3 N13 | lưu ý | không đổi |

## 13. Thay đổi r2 → r3

- Lý do: `python ops/lease_publish.py ai-dang-giu .claude/dev/launcher_test.py` (đo ~18:35Z 19-12-2026, sau fetch đủ `refs/heads/*`) ⇒ `CÒN_HẠN k4-verdict-co-bam-r4-g1-claude` (#1695, hết hạn 2026-12-20T17:35:15Z). Lease r2 chưa đăng.
- Chủ kho chọn cách 2 (19-12-2026): tách ca test ra `.claude/dev/agy_route_test.py`.
- Đo ~18:50Z: `ai-dang-giu` cho `.github/workflows/ci.yml`, `.claude/dev/ci_dang_ky_test.py`, `.claude/dev/agy_route_test.py` ⇒ `NGƯỜI_GIỮ 0` cả ba.
- Write set mã (r3): 5 tệp. r4 rút còn 4, xem mục 14.
- D1–D9, N1–N12, N14 giữ nguyên nghĩa; chỉ đổi nơi đặt ca test.

## 14. Review lượt 3 (Antigravity, commit `aa8f46c`, ~19:10Z 19-12-2026) và thay đổi r3 → r4

Reviewer trả REQUEST_CHANGES, rồi tự sửa + commit trên bản sao (`0d616ed`, ngoài vai chỉ đọc) và tự ghi APPROVE. Phần approve sau khi tự vá **không tính**; kết luận dùng là REQUEST_CHANGES. Bản vá của reviewer không được dùng.

| class_slug | mức | kết luận (phiên executor tự đo) | xử lý r4 |
|---|---|---|---|
| `co_che_dang_ky_test_loi` | P0 | đúng: `MOI` = bộ do `ci_dang_ky_test.py --chay` chạy (`chay_moi`), `DA_NOI` = bộ có bước riêng trong `ci.yml` (`kiem()` dòng ~719); r3 đăng ký kép | chỉ `MOI`, bỏ bước `ci.yml` (D10) |
| `write_set_thieu_tep` | P0 | đúng: `ops/ci_duong_nhanh_test.py` ghim cứng tên bước (`RUN_BUOC_PACKET` ~2902, bảng ~2293/2633/2734) | không còn chạm `ci.yml` ⇒ không cần sửa tệp ấy |
| `phep_do_do_gia` | P1 | đúng với r3 | N15 viết lại theo cơ chế `MOI` + phép tìm tệp mồ côi |

Đo kèm: `rg --hidden` tên các bộ `MOI` sẵn có (`gh_readback_test`, `doc_receipt_thu_hoi_test`) ngoài `ops/` hồ sơ ⇒ chỉ xuất hiện ở chính tệp test và `ci_dang_ky_test.py` ⇒ đăng ký `MOI` không kéo theo bảng nào khác. Write set mã: **4** tệp. `.github/workflows/ci.yml` và `ops/ci_duong_nhanh_test.py` vào `ngoai_pham_vi`.

### Chi tiết executor chọn cho D10 (chuyển từ bảng D10 xuống đây ở r5)

`.claude/dev/agy_route_test.py` CHỈ đăng ký vào bảng `MOI` của `.claude/dev/ci_dang_ky_test.py` kèm biểu thức bằng chứng dương (mục tiêu 8); CI chạy nó qua bước sẵn có `python .claude/dev/ci_dang_ky_test.py --chay` (`ci.yml:1126` lúc đo). Không thêm bước riêng vào `ci.yml`, không vào `DA_NOI`: tránh đăng ký kép và tránh phải sửa bảng ghim cứng `RUN_BUOC_PACKET` của `ops/ci_duong_nhanh_test.py`.

## 15. Review lượt 4–5 (Antigravity, commit `e57ea8a`)

- Lượt 4 (~19:13Z): agent tự mở 3 tác vụ nền rồi chờ tới hết hạn 3000 s ⇒ `status: ERROR, interrupted`, không verdict. Tính là một lời gọi.
- Lượt 5 (~20:05Z, 331 s, cấm tác vụ nền và `--chay`): REQUEST_CHANGES. Đối chiếu lượt 3: `co_che_dang_ky_test_loi`, `write_set_thieu_tep`, `phep_do_do_gia` đều **ĐÃ VÁ THẬT** (reviewer tự đo trên bản sao tạm: thiếu mục `MOI` ⇒ `test sống chưa đăng ký: .claude/dev/agy_route_test.py`).

| class_slug | mức | kết luận (executor tự đo) | xử lý r5 |
|---|---|---|---|
| `mau_thuan_trang_thai_truoc_dong_bang` | P1 | đúng: dòng "chạy thử trên nền" bị ba lần thay chữ chồng nhau, vừa đòi N13 ĐỎ vừa ghi "N13 xanh sẵn" | viết lại dòng ấy |
| `d10_lan_vao_quyet_dinh_chu_kho` | P2 | đúng: D10 lẫn quyết định chủ kho với chi tiết executor | D10 chỉ giữ quyết định; chi tiết chuyển xuống mục 14 |

## 16. Thay đổi r5 → r6 (phát hiện lúc bắt đầu thi công, trước dòng mã đầu tiên)

Đọc `scripts/tl_core/llm_route.py` (đo 19-12-2026 ~20:30Z trên `a47f405`): `luu_thu_tu` ghi đè TOÀN tệp thành `{"thu_tu": …}` (dòng ~2124); `xoa_thu_tu` xoá cả tệp (~2133); `thu_tu_hieu_luc` ném `ValueError` khi tệp thiếu khoá chuỗi `thu_tu` (~2108). D1 của r5 (khoá `agy` trong chung tệp) vì thế: `tl llm-order …` xoá mất thứ tự agy, `--reset` của Claude reset luôn agy, và tệp chỉ có khoá `agy` làm `llm-order` rc=2. `llm_route.py` ngoài write set.
Chủ kho duyệt 20-12-2026 (~00:32Z, trong phiên): dùng tệp riêng `~/.tra_luat_agy.json` (`TL_AGY_ORDER_FILE`). D1, mục tiêu 2, N3 đổi theo; các mục khác giữ nguyên.

## 17. Thay đổi r6 → r7 (phép đo đầu lượt thi hành, 20-12-2026 ~00:50Z, agy 1.6.1)

| phép đo | kết quả |
|---|---|
| cloud, `env -u GEMINI_API_KEY agy -p /usage --output-format json` (settings ép `modelProvider: gemini`) | rc=1 ngay: *"modelProvider is set to \"gemini\" … GEMINI_API_KEY … not set"* |
| cloud, cùng lệnh + `--settings {"modelProvider":""}` | `--settings` GHI ĐÈ được; chưa đăng nhập ⇒ in URL OAuth *"Authentication required…"* rồi **TREO** (cắt ở 60 s, rc=124) |
| HOME sạch (không settings, không đăng nhập), `agy models` | **rc=1 ngay**: *"Please sign in to view available models…"* |
| HOME sạch, `agy -p /usage --output-format json` | **TREO** (cắt ở 40 s, rc=124) với URL OAuth |
| `agy models --settings {…}` | `models` KHÔNG nhận `--settings`: in trang trợ giúp, **rc=1** (r8 sửa: r7 ghi rc=0 do đọc mã thoát của `head` qua pipe, không phải của `agy`) ⇒ đừng truyền `--settings` cho `models` |

Hệ quả: D3 của r6 (`/usage` trước) làm mọi máy chưa đăng nhập treo tới hết trần rồi theo D5 vẫn chạy `sub` và treo tiếp. r7 đổi thứ tự (D3), thêm trần thời gian cho `/usage`, sửa N14, thêm N18–N19. Chấp nhận ~8 s/lượt cho `models` (đo trên DESKTOP-T9R33P2). Quyết định kỹ thuật của executor (không thuộc E1–E5, `ADR-0067`); không đổi quyết định nào của chủ kho.
Mục 4 (đường `sub` trên cloud trước packet C): đo được ⇒ `models` không khoá trả rc=1 vì `settings.json` ép khoá ⇒ D3 chọn `api` trước khi chạy; đường `sub` không truyền `--settings` (D6 giữ nguyên).

## 18. Review lượt 8 (Antigravity, r7 `d0ab16b`) — REQUEST_CHANGES

| class_slug | mức | kết luận (executor tự đo) | xử lý r8 |
|---|---|---|---|
| `phep_do_agy_models_settings_sai_rc` | P2 | đúng: đo lại `env -u GEMINI_API_KEY timeout 40 agy models --settings '{"modelProvider":""}' </dev/null >tệp 2>&1; echo $?` ⇒ **rc=1**; r7 đọc nhầm rc của `head` | sửa dòng 5 bảng mục 17 |

Bốn dòng còn lại của bảng mục 17 reviewer tự đo lại và XÁC NHẬN; D3/D5/N14/N18/N19 nhất quán.
