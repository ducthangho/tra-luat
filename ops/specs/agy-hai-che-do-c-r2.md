tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
kieu: dac_ta_packet
packet: AGY-HAI-CHE-DO-C
packet_id: agy-hai-che-do-c
ban: r2
thay_the_ban: r1   # sha256 68b3590063b91ffc2770aaebeea0c9f9269ed916f746d76524b99ec8811bd33b (Antigravity spec lượt 1 REQUEST_CHANGES, 7 lớp), giữ trên đĩa
packet_issue: 1856
trang_thai: nhap              # NHÁP — đóng băng khi review độc lập APPROVE (chủ kho uỷ quyền "approve thì duyệt băm").
---

# `agy-hai-che-do-c` — `cai-agy` thôi ép `modelProvider: "gemini"` (packet **C** trong chuỗi A → B → C) — bản **r2**

> Soạn trong phiên Claude Code trên web ngày 23-12-2026 theo yêu cầu chủ kho ("Làm C. Executor Opus 5.6, qua sub;
> Reviewer là agy Helium trở lên. Vá, review theo phân lớp tới khi approve"). Quyết định ở mục 2 do chủ kho trả lời
> trong phiên. Tệp này không cấp quyền gì cho tới khi có lease còn hiệu lực (`docs/PROTOCOL_DA_PHIEN.md` §3.2, §4).

- `executor`: `claude` — model `claude-opus-5-6`, xác thực subscription (`authMethod: oauth_token`). Lệnh (Q4, Q6):
  `launcher.py run --agent claude … -- env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY
  -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u TL_GEMINI_API_KEY claude -p <prompt> --model claude-opus-5-6
  --permission-mode acceptEdits`, trên clone riêng ở đúng base; `claude auth status` trong đúng env ấy phải ra `oauth_token`.
- `reviewer_provider`: `google_antigravity` — model `gemini-4-neon-xhigh`. Lệnh (Q6, r2): `launcher.py run --agent khong …
  -- python3 .claude/dev/agy_route.py exec --thu-tu api -- -p <prompt> --model gemini-4-neon-xhigh
  --dangerously-skip-permissions --output-format json`. Đường `api` của `agy_route` tự truyền
  `--settings '{"modelProvider":"gemini"}'`, nên lượt review vẫn đúng chế độ khoá SAU khi C gỡ khoá khỏi `settings.json`
  (finding `ranh_gioi_credential_thieu_bao_phu` F-04a của lượt 1: gọi thẳng `agent-creds-exec --gemini -- agy` không
  truyền `--settings`).
- `nguon_cap_viec`: `ops/specs/agy-hai-che-do-a-r8.md` mục 2 dòng D8 (`ops/specs/agy-hai-che-do-a-r8.md:54`, "C: `cai-agy` thôi ghi `modelProvider` (gỡ khoá
  cũ), sửa ca `c13_gop_model_provider_khong_ghi_khoa`"). Packet cha #1802 (land `119bb69`), #1807 đã đóng.
- `review_class`: **`sensitive`** — chạm hook phiên/thiết lập credential của agy.
- `continuation_base` dự kiến: `57c9873` (`origin/master`, đo 17:15Z 23-12-2026). Đo lại lúc cấp lease (L5).
- `depends_on`: `[#1802, #1807]` (đều đã land/đóng).

## 1. Phép đo nền (đo 17:05–17:25Z 23-12-2026, `origin/master` `57c9873`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| chỗ ép | `ops/cloud_agent_creds.py` hàm `gop_settings` dòng 167–178 | dòng 176 `d = {**d, "modelProvider": "gemini"}`, ghi nguyên tử, dòng 178 in `agy: settings.json modelProvider = gemini`; tệp hỏng hoặc không phải object ⇒ `agy: ⚠`, không đụng tệp; không có tệp ⇒ TẠO tệp |
| ai gọi | `.claude/hooks/session-start.sh` dòng 515 `cai-agy` (chỉ khi `CLAUDE_CODE_REMOTE=true`) | hook phiên 17:04Z in `agy: settings.json modelProvider = gemini` |
| ca test khoá hành vi cũ | `ops/cloud_agent_creds_test.py`: `c13_gop_model_provider_khong_ghi_khoa` (282–288); `d2_khong_env_file_khong_tao_tep` (249–252) và `b6_tarball_doc_tu_choi` (253–258) đòi `s.tep() == [settings.json]` vì cũ luôn tạo tệp; bảng đột biến `C1_ghi_de_ca_tep` (1223), `C2_ghi_de_khi_parse_loi` (1224), `C3_ghi_api_key` (1225) | lượt 1 đo trên bản Q2 ngoài kho: `d2`, `b6` đỏ; `B6_extractall`, `D2_ghi_cwd_khi_khong_dat_bien` thành HONG; `C2` không còn ghi đè thật |
| tài liệu sống mô tả hành vi cũ | `docs/GOI_AGENT_DA_NEN.md` mục `- **Trên phiên cloud**` (483–484); `references/RUNBOOK.md:227` ("đặt `modelProvider = \"gemini\"`") | RUNBOOK nằm trong `RELEASE_MANIFEST.json` (xem §4) |
| đường `api` không phụ thuộc settings | `.claude/dev/agy_route.py:38` `SETTINGS_API` truyền `--settings` cho riêng lượt `api` | gỡ khoá khỏi `settings.json` không làm hỏng đường `api` |
| lease | `ops/lease_publish.py ai-dang-giu --root .` cho 4 đường dẫn của write set r1 (lượt 1 đo lại, đủ ref) | `NGƯỜI_GIỮ 0` cả bốn |
| lớp review | `ops/lease_publish.py::_tinh_lop_tu_write_set` (lượt 1 đo) | `sensitive` |
| executor chạy được | `env -u … claude -p … --model claude-opus-5-6` (17:12Z) | `OK`, `modelUsage` = `claude-opus-5-6`; `claude auth status` = `oauth_token` |
| reviewer chạy được | lượt 1 review đặc tả qua `launcher.py run` + `agent-creds-exec --gemini -- agy --model gemini-4-neon-xhigh` (17:13–17:22Z, `run.json` `trang_thai: xong`, `ma_thoat: 0`) | chạy trọn; agy KHÔNG có model Helium |
| kích thước | ước lượng | ~60–120 dòng thêm trên 3 tệp mã/tài liệu (4 tệp nếu tính tệp spec ~150 dòng thêm); dưới cặp trần `ADR-0053` |

## 2. Quyết định đã chốt (chủ kho, 23-12-2026, trong phiên)

| mã | quyết định |
|---|---|
| Q1 | Reviewer `gemini-4-neon-xhigh` (agy không có Helium). |
| Q2 | `gop_settings` KHÔNG ghi `modelProvider` nữa. `settings.json` có khoá `modelProvider` với giá trị đúng bằng chuỗi `"gemini"` (so kiểu và giá trị, phân biệt hoa thường) ⇒ gỡ đúng khoá ấy, giữ nguyên mọi khoá khác, ghi nguyên tử, in đúng dòng `agy: đã gỡ modelProvider=gemini cũ`. Giá trị khác (`"GEMINI"`, `"x"`, `null`, `true`, `1`…) ⇒ không ghi tệp. Tệp hỏng / không phải object ⇒ như cũ (cảnh báo `agy: ⚠`, không ghi). Không có tệp ⇒ không tạo tệp, không tạo thư mục. Không có khoá ⇒ không ghi tệp. Mọi dòng `gop_settings` in ra bắt đầu `agy:`. |
| Q3 | `.claude/dev/agy_route.py` giữ nguyên (đường `api` vẫn tự truyền `--settings`). |
| Q4 | Executor chạy `claude -p --model claude-opus-5-6 --permission-mode acceptEdits` trên clone riêng ở đúng base, env đã gỡ các biến ở dòng `executor` phía trên. Phiên điều phối chạy gate, review, commit. |
| Q5 | Review theo lớp (ADR-0068) tới khi approve. Trần theo dòng khai `tran_dung_som: ADR-0069` (Q2 của ADR ấy, không chép số). Chạm trần hay dừng cứng của `ADR-0069` Q4 ⇒ đi đường thu hẹp/tách của `ADR-0069` Q3, KHÔNG nâng trần và KHÔNG hỏi chủ kho (r2 sửa lớp `mau_thuan_adr_0069_luat_dung`). |
| Q6 | Mọi lượt executor và reviewer đi qua `.claude/dev/launcher.py run` (có `run.json`), lệnh đúng như dòng `executor` / `reviewer_provider` ở đầu tệp. |

## 3. `write_set`

- `ops/cloud_agent_creds.py`
- `ops/cloud_agent_creds_test.py`
- `docs/GOI_AGENT_DA_NEN.md` (chỉ mục `- **Trên phiên cloud**` dưới tiêu đề `## agy: subscription hay API key`)
- `ops/specs/agy-hai-che-do-c-r2.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `references/RUNBOOK.md:227` — cũng mô tả hành vi cũ, nhưng tệp nằm trong `RELEASE_MANIFEST.json`; sửa nó kéo theo tái
  sinh manifest và cổng gói. Để lại làm nợ `RUNBOOK-AGY-MODELPROVIDER` cho packet tài liệu/đóng gói kế tiếp; ghi nợ lên
  Issue #1856 khi land.
- `.claude/hooks/session-start.sh` — dòng gọi `cai-agy` giữ nguyên; chỉ đổi thứ hàm in ra.
- `.claude/dev/agy_route.py`, `.claude/dev/launcher.py` — không đổi (Q3).
- Mang phiên đăng nhập Google của agy lên cloud — packet riêng, chưa mở. Sau C, trên cloud `antigravity` (sub) vẫn
  `CO_MAT` vì container không có đăng nhập; C chỉ gỡ cái chặn do settings.
- Phần tải/ghim agy (`cai_dat_agy`, `NEN`, `ghim-agy`) — không đổi.

## 5. `muc_tieu`

1. `ops/cloud_agent_creds.py` — `gop_settings` theo Q2.
2. `ops/cloud_agent_creds_test.py` — (a) thay `c13_gop_model_provider_khong_ghi_khoa` bằng các ca N1–N6; (b) sửa
   `d2_khong_env_file_khong_tao_tep` và `b6_tarball_doc_tu_choi` sang `s.tep() == []`, giữ mọi `bang()` khác (vd
   `not s.agy.exists()` của `b6`); (c) viết lại đột biến `C1`/`C2`/`C3` cho hành vi mới và thêm đột biến cho từng nhánh mới
   (bảng ở N8); bộ đột biến của tệp giết hết.
3. `docs/GOI_AGENT_DA_NEN.md` — viết lại mục `- **Trên phiên cloud**`: bỏ vế "tới khi packet C sửa" và mệnh đề "hook phiên
   ghi `modelProvider: gemini`"; nói `cai-agy` không ghi `modelProvider` và gỡ khoá `modelProvider` cũ có giá trị `gemini`.

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ)

Mọi ca chạy qua fixture `san_agy` hiện có (HOME tạm, agy giả, không mạng, không đụng `$HOME` thật). "Không ghi" đo bằng HAI
vế: byte giữ nguyên trên một fixture JSON KHÔNG chuẩn hoá (`{"a":1}` — khác đầu ra `json.dumps(indent=2)`) VÀ `st_ino` +
`st_mtime_ns` giữ nguyên (POSIX); trên Windows chỉ vế byte, ca ghi rõ.

| # | tiêu chí | đỏ khi |
|---|---|---|
| N1 | `{"a":1,"modelProvider":"gemini"}` ⇒ `{"a": 1}`; `{"modelProvider":"gemini"}` ⇒ `{}`; stdout có đúng một dòng `agy: đã gỡ modelProvider=gemini cũ`; mọi dòng không rỗng của stdout bắt đầu `agy:` | đột biến không gỡ / gỡ cả `a` / bỏ dòng in / đổi tiền tố |
| N2 | giá trị `"x"`, `"GEMINI"`, `null`, `true`, `1` ⇒ không ghi tệp (hai vế ở trên), không có dòng `đã gỡ` | đột biến gỡ mọi giá trị / so không phân biệt hoa thường / so bằng `==` lỏng kiểu |
| N3 | không có `settings.json` (và không có thư mục cha) ⇒ sau `cai-agy` không có tệp, không có thư mục `antigravity-cli` mới; `d2`, `b6` đòi `s.tep() == []` | đột biến tạo tệp/thư mục |
| N4 | `{"a":1}` (không khoá) ⇒ không ghi tệp (hai vế) | đột biến luôn ghi lại |
| N5 | tệp `{không phải json` và `[1,2]` ⇒ không ghi tệp (hai vế), stdout có `agy: ⚠` | `C2` viết lại: nhánh parse lỗi vẫn in `agy: ⚠` nhưng ghi `{}` · đột biến mới cùng kiểu cho nhánh không phải object |
| N6 | env có `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` = sentinel ⇒ ở mọi ca N1–N5: sentinel không có trong `settings.json` (nếu tệp tồn tại), stdout, stderr, hay tệp nào dưới HOME/cwd tạm | `C3` viết lại: ghi `apiKey` từ env vào tệp ở nhánh N1 · đột biến in sentinel ra stdout |
| N7 | thân hàm `gop_settings` (trích bằng `ast` từ `ops/cloud_agent_creds.py`): vế dương — có phép so sánh (`==` hoặc `!=`) giữa giá trị khoá `modelProvider` và hằng `"gemini"`, có `del`/`pop` khoá `"modelProvider"`, có hằng chuỗi `agy: đã gỡ modelProvider=gemini cũ`; vế âm — không có dict-literal khoá `"modelProvider"`, không có gán subscript `["modelProvider"] =`, không có `setdefault`/`update` với `modelProvider`, không có hằng `settings.json modelProvider = gemini` ở bất cứ đâu trong tệp. L6(b): đo trên AST nên không phụ thuộc ngắt dòng; (c): đo một hàm, một tệp; (d): không đếm số; (e): không khai "không cổng nào". | đột biến `d["modelProvider"] = "gemini"` · `d.setdefault(...)` · giữ dòng in cũ |
| N8 | `python3 ops/cloud_agent_creds_test.py` xanh trọn bộ trên ứng viên; bảng đột biến (`C1` không gỡ, `C1b` gỡ cả khoá khác, `C2` ghi đè khi parse lỗi, `C2b` ghi đè khi không phải object, `C3` ghi khoá env, `C4` gỡ mọi giá trị, `C5` so không phân biệt hoa thường, `C6` tạo tệp khi không có, `C7` luôn ghi khi không khoá, `C8` đổi tiền tố `agy:`, `C9` `gop_settings` ném ngoại lệ) giết hết đúng ca đích, không HONG, không tín dụng giả; mọi ca khác ngoài `c13`/`d2`/`b6` không đổi kết quả so nền `57c9873` | ca đỏ / đột biến sống / HONG |
| N9 | ca chạy `cai_agy()` trọn (cả `cai_dat_agy` lẫn `gop_settings`) qua `san_agy` với `{"a":1,"modelProvider":"gemini"}`: rc 0, stdout có `agy: đã gỡ modelProvider=gemini cũ`, KHÔNG có `agy: ✗`, KHÔNG có `modelProvider = gemini`; tệp còn `{"a": 1}` | `C9` (ngoại lệ bị `cai_agy` nuốt thành `agy: ✗`, rc vẫn 0) phải làm ca ĐỎ |
| N10 | trong `docs/GOI_AGENT_DA_NEN.md`, lấy đúng mục gạch đầu dòng bắt đầu `- **Trên phiên cloud**` dưới tiêu đề `## agy: subscription hay API key` (tới dòng bắt đầu `- ` kế tiếp), nối dòng, bỏ dấu backtick: vế âm — không còn `tới khi packet C sửa` và không còn `hook phiên ghi modelProvider`; vế dương — chứa `không ghi modelProvider` VÀ chứa `gỡ khoá modelProvider` (chuỗi con, không phân biệt dấu cách thừa). L6(b): nối dòng trong đúng mục, đột biến ngắt dòng lại vẫn xanh, bỏ vế "gỡ" thì đỏ; (c) một vị trí; (d) không có số; (e) không áp. | thiếu một vế / mục không tồn tại |

**Chạy thử trên nền `57c9873` trước đóng băng** (L6, đoạn cuối): N1–N4, N6, N9 là ca MỚI, chưa có trên nền ⇒ "chưa làm";
N5 (`c2_…` hiện có) xanh sẵn — răng của nó đến từ `C2`/`C2b` viết lại; N7 trên nền: vế âm ĐỎ (dòng 176 là dict-literal khoá
`"modelProvider"`, dòng 178 có hằng cũ); N8 trên nền: `c13`, `d2`, `b6` xanh theo hành vi CŨ, sẽ đổi; N10 trên nền: vế âm ĐỎ
(mục còn "tới khi packet C sửa").

## 7. `nang_tran`

RỖNG. Với dòng khai `tran_dung_som: ADR-0069`, trục vòng/lời gọi/revision không có đường nâng trần (Q5). Trần kích thước
`ADR-0053`: dự kiến dưới trần; vượt thì dừng trước review và chia packet.

## 8. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` Q2–Q4 (dẫn, không chép); chạm trần ⇒ thu hẹp/tách theo
  `ADR-0069` Q3, ghi sổ `uy_quyen_quyet_dinh.v1`, không hỏi chủ kho.
- E2: thiếu quyền mở Issue cho packet kế nhiệm khi phải tách (`ADR-0069` Q3).

## 9. `pham_vi_e`

Không chạm E4, E5.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục. Ghi chú từ A và B: prompt reviewer không chứa chuỗi khớp tên tiến trình
giả; lệnh dừng tiến trình không lọc theo mẫu chuỗi có trong chính dòng lệnh của nó; clone của reviewer phải có đủ ref
`origin/ops/*` và remote `origin` trỏ GitHub (`launcher.py run` đòi `--expected-repo`).

## 11. `chua_do_duoc`

- Executor `claude` bằng root trong container: `--dangerously-skip-permissions` bị từ chối (đo 20-12); `acceptEdits` đủ
  vì write set không có tệp dưới `.claude/`. Chưa đo executor qua `launcher.py run --agent claude`.
- Reviewer qua `agy_route.py exec --thu-tu api` bằng `gemini-4-neon-xhigh`: lượt 1 đi đường `agent-creds-exec` trực tiếp;
  từ lượt 2 đi `agy_route` (Q6 r2).

## 12. Review đặc tả lượt 1 (Antigravity `gemini-4-neon-xhigh`, r1 `bf40eb6`) — REQUEST_CHANGES, xử lý ở r2

| class_slug | mức | xử lý ở r2 |
|---|---|---|
| `ca_test_khoa_hanh_vi_cu_bo_sot` | P1 | NHẬN: `d2`, `b6` vào §1, mục tiêu 2(b), N3, N8 |
| `tieu_chi_l3_khong_co_rang_hoac_hong` | P1 | NHẬN: N1, N2, N4, N5, N9 viết lại; đo "không ghi" hai vế; N9 đổi sang ca `cai_agy()` trọn với `C9` |
| `tieu_chi_khop_chuoi_thieu_ve_l6` | P1 | NHẬN: N7 đo trên AST, N10 neo đúng mục, có vế âm/dương và L6(b)–(e); thêm đoạn chạy thử nền |
| `ranh_gioi_credential_thieu_bao_phu` | P1 | NHẬN: lệnh executor/reviewer tường minh (gỡ `ANTHROPIC_AUTH_TOKEN`…, reviewer qua `agy_route exec --thu-tu api`); N6 đủ ba biến, mọi kênh; N9 không chạy hook thật |
| `mau_thuan_adr_0069_luat_dung` | P1 | NHẬN: Q5, §7, §8 theo `ADR-0069` Q3 |
| `so_do_nen_l5_khong_chinh_xac_hoac_thieu` | P2 | NHẬN: dòng 167–178, `:54`, đơn vị `dòng thêm`, 4 tệp, classifier |
| `l2_tai_lieu_song_mo_ta_hanh_vi_cu_chua_xep_pham_vi` | P2 | NHẬN: `references/RUNBOOK.md:227` vào §4 kèm nợ |
