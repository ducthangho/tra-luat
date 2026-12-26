tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
kieu: dac_ta_packet
packet: AGY-HAI-CHE-DO-C
packet_id: agy-hai-che-do-c
ban: r1
packet_issue: 1856
trang_thai: nhap              # NHÁP — đóng băng khi review độc lập APPROVE (chủ kho uỷ quyền "approve thì duyệt băm").
---

# `agy-hai-che-do-c` — `cai-agy` thôi ép `modelProvider: "gemini"` (packet **C** trong chuỗi A → B → C) — bản **r1**

> Soạn trong phiên Claude Code trên web ngày 23-12-2026 theo yêu cầu chủ kho ("Làm C. Executor Opus 5.6, qua sub;
> Reviewer là agy Helium trở lên. Vá, review theo phân lớp tới khi approve"). Quyết định ở mục 2 do chủ kho trả lời
> trong phiên. Tệp này không cấp quyền gì cho tới khi có lease còn hiệu lực (`docs/PROTOCOL_DA_PHIEN.md` §3.2, §4).

- `executor`: `claude` — model `claude-opus-5-6`, xác thực subscription (`authMethod: oauth_token`), gọi qua
  `.claude/dev/launcher.py run`.
- `reviewer_provider`: `google_antigravity` — model `gemini-4-neon-xhigh`, gọi qua `.claude/dev/launcher.py run`
  bọc `python3 scripts/tl.py agent-creds-exec --gemini -- agy …`.
- `nguon_cap_viec`: `ops/specs/agy-hai-che-do-a-r8.md` mục 2 dòng D8 ("C: `cai-agy` thôi ghi `modelProvider` (gỡ khoá
  cũ), sửa ca `c13_gop_model_provider_khong_ghi_khoa`"). Packet cha #1802 (land `119bb69`), #1807 đã đóng.
- `review_class`: **`sensitive`** — chạm hook phiên/thiết lập credential của agy.
- `continuation_base` dự kiến: `57c9873` (`origin/master`, đo 17:15Z 23-12-2026). Đo lại lúc cấp lease (L5).
- `depends_on`: `[#1802, #1807]` (đều đã land/đóng).

## 1. Phép đo nền (đo 17:05–17:20Z 23-12-2026, `origin/master` `57c9873`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| chỗ ép | `ops/cloud_agent_creds.py` hàm `gop_settings` dòng 166–178 | dòng 176 `d = {**d, "modelProvider": "gemini"}`, ghi nguyên tử, in `agy: settings.json modelProvider = gemini`; tệp hỏng hoặc không phải object ⇒ cảnh báo `agy: ⚠`, không đụng tệp |
| ai gọi | `.claude/hooks/session-start.sh` dòng 515 `cai-agy` | mỗi phiên cloud; hook phiên 17:04Z in `agy: settings.json modelProvider = gemini` |
| ca test khoá hành vi cũ | `ops/cloud_agent_creds_test.py` dòng 282–288 `c13_gop_model_provider_khong_ghi_khoa`; bảng đột biến dòng 1223 `C1_ghi_de_ca_tep`, dòng 1225 `C3_ghi_api_key` trích nguyên văn dòng 176 | đổi dòng 176 ⇒ hai đột biến này không còn chỗ khớp, phải viết lại |
| hệ quả hiện nay | `launcher.py doctor` 17:04Z | `antigravity sub (dang nhap Google) · CO_MAT · chua dang nhap`; `agy-thu-tu sub,api (mac dinh)` |
| đường `api` không phụ thuộc settings | `.claude/dev/agy_route.py:38` `SETTINGS_API = '{"modelProvider":"gemini"}'` truyền qua `--settings` cho riêng lượt `api` | gỡ khoá khỏi `settings.json` không làm hỏng đường `api` |
| lease | `ops/lease_publish.py ai-dang-giu` cho `ops/cloud_agent_creds.py`, `ops/cloud_agent_creds_test.py` (17:15Z, đã fetch đủ `refs/heads/*`) | `NGƯỜI_GIỮ 0` cả hai |
| executor chạy được | `env -u ANTHROPIC_API_KEY -u TL_ANTHROPIC_API_KEY claude -p … --model claude-opus-5-6` (17:12Z) | `OK`, `modelUsage` = `claude-opus-5-6`; `claude auth status` = `oauth_token` |
| reviewer có mặt | `agent-creds-exec --gemini -- agy models` (17:10Z) | có `gemini-4-neon-xhigh`; KHÔNG có model nào tên Helium |
| kích thước | ước lượng | ~30–80 dòng đổi, 3 tệp; dưới cặp trần `ADR-0053` |

## 2. Quyết định đã chốt (chủ kho, 23-12-2026, trong phiên)

| mã | quyết định |
|---|---|
| Q1 | Reviewer `gemini-4-neon-xhigh` (agy không có Helium). |
| Q2 | `gop_settings` KHÔNG ghi `modelProvider` nữa. `settings.json` có `modelProvider` đúng bằng chuỗi `"gemini"` ⇒ gỡ đúng khoá ấy, giữ nguyên mọi khoá khác, ghi nguyên tử, in `agy: đã gỡ modelProvider=gemini cũ`. Giá trị khác `"gemini"` ⇒ không đụng tệp. Tệp hỏng / không phải object ⇒ như cũ (cảnh báo, không đụng). Không có tệp ⇒ không tạo tệp. Không có khoá ⇒ không ghi tệp. |
| Q3 | `.claude/dev/agy_route.py` giữ nguyên (đường `api` vẫn tự truyền `--settings`). |
| Q4 | Executor chạy `claude -p --model claude-opus-5-6 --permission-mode acceptEdits` trên clone riêng ở đúng base, các biến khoá Anthropic đã gỡ. Phiên điều phối chạy gate, review, commit. |
| Q5 | Review theo lớp (ADR-0068) tới khi approve; chạm trần lời gọi ⇒ dừng, hỏi chủ kho nâng trần (E2). |
| Q6 | Mọi lượt executor và reviewer đi qua `.claude/dev/launcher.py run` (có `run.json`). |

## 3. `write_set`

- `ops/cloud_agent_creds.py`
- `ops/cloud_agent_creds_test.py`
- `docs/GOI_AGENT_DA_NEN.md` (câu "tới khi packet C sửa `cai-agy`" ở mục "agy: subscription hay API key")
- `ops/specs/agy-hai-che-do-c-r1.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `.claude/hooks/session-start.sh` — dòng gọi `cai-agy` giữ nguyên; chỉ đổi thứ hàm in ra.
- `.claude/dev/agy_route.py`, `.claude/dev/launcher.py` — không đổi (Q3).
- Mang phiên đăng nhập Google của agy lên cloud — packet riêng, chưa mở. Sau C, trên cloud `antigravity` (sub)
  vẫn `CO_MAT` vì container không có đăng nhập; C chỉ gỡ cái chặn do settings.
- Phần tải/ghim agy (`cai_dat_agy`, `NEN`, `ghim-agy`) — không đổi.

## 5. `muc_tieu`

1. `ops/cloud_agent_creds.py` — `gop_settings` theo Q2; mọi dòng in bắt đầu `agy:`.
2. `ops/cloud_agent_creds_test.py` — thay `c13_gop_model_provider_khong_ghi_khoa` bằng ca theo Q2; viết lại hai đột biến `C1`/`C3` cho hành vi mới, thêm đột biến cho từng nhánh mới; bộ đột biến của tệp giết hết.
3. `docs/GOI_AGENT_DA_NEN.md` — bỏ vế "tới khi packet C sửa `cai-agy`", mô tả hành vi mới (gỡ khoá cũ, không ghi).

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ)

| # | tiêu chí | đỏ khi |
|---|---|---|
| N1 | `settings.json` = `{"a": 1, "modelProvider": "gemini"}` ⇒ sau `cai-agy`: `{"a": 1}`, ra có `đã gỡ modelProvider=gemini cũ` | đột biến không gỡ / gỡ cả `a` |
| N2 | `{"a": 1, "modelProvider": "x"}` ⇒ tệp giữ nguyên byte | đột biến gỡ mọi giá trị |
| N3 | không có tệp ⇒ sau `cai-agy` vẫn không có tệp | đột biến tạo tệp |
| N4 | `{"a": 1}` (không có khoá) ⇒ tệp giữ nguyên byte (không ghi lại) | đột biến luôn ghi lại |
| N5 | tệp hỏng / `[1,2]` ⇒ giữ nguyên byte, ra có `agy: ⚠` (ca `c2_…` hiện có vẫn đạt) | đột biến ghi đè khi parse lỗi |
| N6 | env có `GEMINI_API_KEY`/`GOOGLE_API_KEY` = sentinel ⇒ sentinel không xuất hiện trong `settings.json` ở mọi ca N1–N4 | đột biến ghi khoá vào tệp (thay cho `C3`) |
| N7 | không còn chuỗi `"modelProvider": "gemini"` được GHI bởi `ops/cloud_agent_creds.py`: `rg -n 'modelProvider' ops/cloud_agent_creds.py` chỉ còn dòng ĐỌC/so sánh và dòng in gỡ (vế dương: có dòng so `== "gemini"`; vế âm: không có phép gán `"modelProvider":` vào dict) | phép gán còn |
| N8 | `python3 ops/cloud_agent_creds_test.py` xanh trọn bộ, bộ đột biến của tệp giết hết (không đột biến sống, không tín dụng giả); delta so nền = 0 ở các ca không thuộc C | ca đỏ / đột biến sống |
| N9 | `CLAUDE_PROJECT_DIR=$PWD bash .claude/hooks/session-start.sh` trên ứng viên: dòng `agy-ghim: rc=0` và không còn dòng `modelProvider = gemini` | hook đổi rc / còn dòng cũ |
| N10 | `docs/GOI_AGENT_DA_NEN.md`: vế âm — đoạn đã nối dòng không còn cụm `tới khi packet C sửa`; vế dương — có cụm `không ghi modelProvider` (đo sau khi nối dòng trong đoạn, L6b) | thiếu một vế |

## 7. `nang_tran`

RỖNG — dự kiến dưới trần `ADR-0053` và dưới trần lời gọi `ADR-0055`; vượt thì dừng trước review.

## 8. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` (dẫn, không chép).
- E2: chạm trần kích thước `ADR-0053` hay trần lời gọi review ⇒ hỏi chủ kho nâng trần, mang số đo.

## 9. `pham_vi_e`

Không chạm E4, E5.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục. Ghi chú từ A và B: prompt reviewer không chứa chuỗi khớp tên tiến trình
giả; lệnh dừng tiến trình không lọc theo mẫu chuỗi có trong chính dòng lệnh của nó; clone của reviewer phải có đủ ref
`origin/ops/*` trước khi đo lease.

## 11. `chua_do_duoc`

- Executor `claude` chạy bằng root trong container: `--dangerously-skip-permissions` bị từ chối (đo 20-12, ghi trong
  ghi chú memory của kho); `acceptEdits` đủ vì write set không có tệp dưới `.claude/`. Chưa đo qua `launcher.py run`.
- Reviewer `gemini-4-neon-xhigh` chưa từng chạy một lượt review trong kho này; chạy qua khoá API (agent-creds), không qua
  subscription Google (container không có đăng nhập).
