# PROVIDER-DEEPSEEK-NHAN-DIEN r2 — launcher không ghi `anthropic_claude` cho lượt `claude` mà `ANTHROPIC_BASE_URL` trỏ host khác
packet_id: PROVIDER-DEEPSEEK-NHAN-DIEN
revision: 2
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Revision 2 thay
`PROVIDER-DEEPSEEK-NHAN-DIEN-r1.md` (sha256 `de37ac72dd8bce10a3b86198faf416f98cd68deddad59feeec94ba5bc2632365`, commit
`2dd49cb`) sau review đặc tả lượt 1 (Google Antigravity, `changes_requested`, 9 lớp). Chủ kho THU HẸP packet (E3, ghi
hộ: https://github.com/ducthangho/tra-luat/issues/1771#issuecomment-7846419670; mục sổ `xet_lai_cach_lam`: comment
`7846431399`). Mọi giờ là UTC ngày 18-12-2026. Nền đo: `origin/master` `177f70dbe5e2b56fcf2b66e26e847d88a65403b8`.
Đo lại trước mỗi bước công bố — luật L5. Phần giữ nguyên so với r1 được ghi đầy đủ ở dưới, không trỏ sang r1.

## 0. Thay đổi so với r1

| r1 | r2 | căn cứ |
|---|---|---|
| `--agent deepseek`, bảng `_PROVIDER_CHI_LAUNCHER`, chạy DeepSeek qua launcher | bỏ hẳn | quyết định chủ kho; chạy DeepSeek qua launcher cần ADR riêng về cách ly |
| `cach_ly.sh kiem-trong` chín mã, cổng cách ly | bỏ hẳn; không tệp `.sh` nào | S01: sáu cách phép đo cách ly đạt mà không đo gì; lớp `loi-phep-do-thanh-dat`, `bang-chung-kiem-trong` đã lần ba |
| kiểm host hai chiều (`claude` và `deepseek`) | một chiều: chỉ agent `claude` | không còn agent `deepseek` |
| 5 tệp, ước 380–440 (S08: thực tế ~500–600) | 2 tệp, ước 120–200 | S08 |
| `ops/bien_nhan_v2_test.py` ca `c102` | bỏ | không thêm provider nào; cổng biên nhận không đổi |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `PROVIDER-DEEPSEEK-NHAN-DIEN`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1771

## 2. `nguon_cap_viec`

Packet kế nhiệm `PROVIDER-DEEPSEEK-LAUNCHER` (#1770) theo đường tách của `ADR-0069` Q3 mục 2 (chủ kho "Tách và vá",
https://github.com/ducthangho/tra-luat/issues/1770#issuecomment-7844661261), rồi thu hẹp theo quyết định chủ kho ở mục
đầu. Không phải packet khắc phục một packet đã land.

## 3. Vấn đề (đo trên nền `177f70d` và trong phiên)

1. **Ghi nhầm danh tính.** `_quyet_dinh_agent` (`.claude/dev/launcher.py`) suy agent từ TÊN LỆNH: tên chuẩn hoá `claude`,
   hay lời khai `--agent claude`, cho provider `anthropic_claude` (cùng `claude_code`, `machine/local` từ
   `_TRANSPORT_CONTRACTS`) mà không đọc `ANTHROPIC_BASE_URL`. `run.json` ghi các trường ấy từ cùng quyết định
   (`_dinh_danh_van_chuyen`). Với `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`, lượt do DeepSeek phục vụ vẫn
   mang `provider: anthropic_claude` — cổng biên nhận (`ops/bien_nhan_v2.py`) suy họ model mặc định `claude` từ
   provider khi biên nhận không khai model, tức lớp lỗi `ADR-0050` chặn.
2. **Tiến trình con thừa kế môi trường của launcher.** Với lượt `claude`, `lenh_run` không truyền `env` riêng cho
   `_phong` (chỉ lượt codex có `env` riêng), nên biến trong `os.environ` của launcher là biến `claude` thấy.
3. **Đo 16:3xZ trên container phiên (claude 2.1.352):** môi trường cloud đặt sẵn `ANTHROPIC_BASE_URL` với host
   `api.anthropic.com` (scheme `https`, không cổng, không đường dẫn). Biến tiến trình trỏ `http://127.0.0.1:9` ⇒ `claude -p`
   treo tới hết giờ (rc 124): biến tiến trình có hiệu lực. `env.ANTHROPIC_BASE_URL` truyền qua cờ `--settings` trỏ
   `127.0.0.1:9` ⇒ lượt vẫn thành công, cả khi biến tiến trình có mặt lẫn khi đã gỡ: cờ ấy không điều hướng API trong phép
   đo này. Không workflow nào trong `.github/workflows/` và không tệp `.claude/settings*.json` nào của kho đặt biến ấy.

## 4. `review_class`

`sensitive` — `.claude/dev/launcher.py` là cổng chạy agent; đo lại bằng `_tinh_lop_tu_write_set` của
`ops/lease_publish.py` trước khi cấp lease.

## 5. `write_set` · trần

```
.claude/dev/launcher.py
.claude/dev/launcher_test.py
docs/GOI_AGENT_DA_NEN.md
```

Ba tệp. Trần `ADR-0053`: 6 tệp / 450 dòng thêm (`git diff --numstat` base..head). Ước 120–200. Không khối `nang_tran`.

## 6. `ngoai_pham_vi`

- Chạy DeepSeek (hay backend nào khác ngoài Anthropic) QUA launcher, `--agent deepseek`, phép kiểm cách ly, dựng/gỡ hạ
  tầng cách ly: cần ADR riêng. DeepSeek vẫn chạy tay ngoài launcher như bộ đo PR #1763.
- Provider mới trong `_TRANSPORT_CONTRACTS`/`_PROVIDER_NGOAI_CLI`, cổng biên nhận `ops/bien_nhan_v2.py`, lease.
- Biến định tuyến khác của Claude Code (`CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, `ANTHROPIC_BEDROCK_BASE_URL`,
  `ANTHROPIC_VERTEX_BASE_URL`, `ANTHROPIC_MODEL`…) và khoá `env` trong tệp settings của Claude Code: chốt không đọc chúng
  (xem `chua_do_duoc`). Câu tuyên bố của chốt giới hạn đúng ở "biến `ANTHROPIC_BASE_URL` trong môi trường tiến trình".
- Agent `codex` và `khong`: không đổi. Lượt lệnh `claude` khai `--agent khong` ghi `local_process` như nền — không nhận
  danh tính Anthropic nên không cần chốt; đó là lối ra tường minh cho ai dùng gateway riêng.
- Việc `lenh_run` vật chất hoá `CODEX_AUTH_JSON` trước probe (S03 của lượt 1) là hành vi có sẵn trên nền cho mọi agent;
  packet này không đổi nó. S03 nêu nó vì agent `deepseek`, nay không còn.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` — trong `_quyet_dinh_agent`, khi agent quyết định là `claude` (khai `--agent claude`, hay
   không khai mà tên lệnh chuẩn hoá là `claude`), đọc `ANTHROPIC_BASE_URL` từ môi trường tiến trình (`os.environ`, hoặc
   ánh xạ truyền vào cho test):
   a. khoá VẮNG ⇒ như nền;
   b. khoá CÓ MẶT (kể cả giá trị rỗng hay toàn khoảng trắng) ⇒ lấy host bằng `urllib.parse.urlsplit(...).hostname`
      (đã hạ chữ thường); host đúng bằng `api.anthropic.com` ⇒ như nền; mọi trường hợp khác (host khác, host `None`, giá trị
      rỗng, `urlsplit` ném lỗi) ⇒ `Chan(MA_THAM_SO, …)`;
   c. thông báo chặn nêu host đo được (hay "không đọc được host"), host đòi hỏi, và hai lối ra: gỡ/sửa biến, hoặc khai
      `--agent khong` nếu lượt không cần danh tính Anthropic;
   d. chốt chạy trong `_quyet_dinh_agent` nên mọi nơi gọi nó (`lenh_run` trước mọi chốt khác, `chay_cac_probe`,
      `_dinh_danh_van_chuyen`) dùng cùng quyết định; trong `lenh_run` chặn xảy ra trước khi cấp thư mục lượt, trước mọi
      probe và trước khi sinh con.
2. `.claude/dev/launcher_test.py` — các ca §8 (tiền tố `r1771_`, đăng ký bằng `@ca`) kèm đột biến trong `DOT_BIEN`. Ca hành
   vi đi qua `main` trong tiến trình, đọc `run.json` thật (ca đạt) hoặc khẳng định không có thư mục lượt (ca chặn), và
   kiểm con có chạy hay không bằng tệp đánh dấu. Ca nào cần probe trust của Claude thì vá probe ấy bằng đồ giả trả `DAT`,
   không dùng `--bo-qua-probe`. Bộ ca không phụ thuộc biến `ANTHROPIC_BASE_URL` của máy chạy (gỡ hay đặt tường minh).
3. `docs/GOI_AGENT_DA_NEN.md` — trong mục `--agent`: một đoạn về chốt (điều kiện chặn, host đòi hỏi, lối ra `--agent khong`,
   môi trường cloud đặt sẵn host hợp lệ, giới hạn: chỉ đọc biến tiến trình, không đọc settings hay biến định tuyến
   khác); không đổi câu `--agent` nhận đúng ba giá trị (vẫn đúng).

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Mỗi ca hành vi có ÍT NHẤT một đột biến trong `DOT_BIEN` làm ĐÚNG ca ấy đỏ vì chốt đang thử (không vì lỗi dựng); executor
liệt kê ca và đột biến trong biên nhận.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1b,1d | qua `main run`, lệnh `claude` (đồ giả) cả không khai lẫn `--agent claude`, `ANTHROPIC_BASE_URL` lần lượt là `https://api.deepseek.com/anthropic`, `https://api.anthropic.com.evil.example`, `https://xapi.anthropic.com`, `https://evil.example/api.anthropic.com`, `api.anthropic.com` (không scheme), `""`, `"  "` ⇒ rc=2 (`MA_THAM_SO`), con không chạy, không có thư mục lượt dưới `--run-root` | bỏ chốt; so bằng `in`/`endswith`/`startswith`; coi rỗng là vắng; chỉ chốt nhánh suy tên (bỏ nhánh khai) và ngược lại |
| A2 | 1a,1b | qua `main run`, cùng hai cách chọn `claude`: khoá vắng; `https://api.anthropic.com`; `https://API.ANTHROPIC.COM/`; `https://api.anthropic.com:443` ⇒ rc=0, con chạy, `run.json` ghi `anthropic_claude` / `claude_code` / `machine/local` | chặn mọi lượt có khoá; so host phân biệt hoa thường |
| A3 | 1c | thông báo chặn ở A1 chứa host đo được (hoặc cụm "khong doc duoc host"), chuỗi `api.anthropic.com` và `--agent khong` | bỏ host đo được hay `--agent khong` khỏi thông báo |
| A4 | §6 | `--agent khong` với lệnh `claude` và host DeepSeek ⇒ rc=0, `run.json` ghi `local_process`; lệnh `codex`/`--agent codex` không bị chốt này chặn (kiểm bằng `_quyet_dinh_agent` với ánh xạ truyền vào) | chốt áp cho mọi agent |
| A5 | 1d | `_dinh_danh_van_chuyen` và `chay_cac_probe` (khi tự gọi `_quyet_dinh_agent`) cũng chặn với host sai | chốt đặt ngoài `_quyet_dinh_agent` (chỉ ở `lenh_run`) |
| A6 | 2 | bộ ca không phụ thuộc biến của máy: chạy `launcher_test.py` với `ANTHROPIC_BASE_URL` đặt host DeepSeek ở môi trường ngoài ⇒ cùng kết quả N/N như khi vắng | (bất biến; đo tay một lần, ghi vào biên nhận) |
| A7 | 3 | vế dương: đoạn tài liệu có `ANTHROPIC_BASE_URL`, `api.anthropic.com`, `--agent khong` và câu giới hạn (không đọc settings), đo trên văn bản đã nối dòng trong mục `--agent`. Vế âm: tệp không có câu nói launcher hỗ trợ `--agent deepseek` | xoá câu giới hạn |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy Windows
của chủ kho (`windows: required`, `ADR-0060` M3); trọn bảng `launcher_test.py --dot-bien` đạt;
`python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0; `python .claude/dev/ci_dang_ky_test.py` theo lệnh CI;
ruff F delta 0 trên `launcher.py` và `launcher_test.py`; kích thước theo §5.

## 9. `luat_dung`

- `ADR-0069` (dòng khai ở đầu tệp): bảng trần Q2 và luật lớp lặp Q4 áp cho packet này; lớp kế thừa ở mục 11.
- Trần lời gọi Codex: đặc tả KHÔNG khai `ADR-0055`/`ADR-0052` nên trần trục ấy là trần mặc định fail-closed của
  `ADR-0055`; packet không định dùng Codex (reviewer ở dưới). Muốn dùng Codex quá trần ấy thì phải revision đặc tả.
- Reviewer đặc tả và mã: `provider: google_antigravity`, `model_family: gemini` (khác họ `claude` của executor),
  `execution_surface: antigravity`, `transport: machine/local`; chạy trên bản sao, theo chỉ đạo chủ kho 18-12-2026. Họ
  model đo từ model phục vụ ghi trong đầu ra của lượt, không suy từ tên công cụ (`ADR-0050`).
- Push, PR, bỏ draft, Windows, duyệt merge: `ADR-0060` (M1, M3, M5, M6, M7, M9, M12); merge do chủ kho (`uy_quyen_merge:
  false` trong lease).
- E2: Antigravity không dùng được (xác thực, quota) ⇒ mang đầu ra `launcher.py doctor` và lỗi của `agy`.
- E3: bằng chứng chốt chặn nhầm lượt `claude` hợp lệ trên một nền thật (cloud, CI, máy chủ kho) ⇒ quyết định cần: đổi
  điều kiện chặn hay thêm lối ra; mang theo phép đo; hậu quả nếu giữ nguyên: lượt hợp lệ trên nền ấy phải khai `--agent khong`.

## 10. `pham_vi_e`

- Không chạm E4: không thao tác ra ngoài kho; packet không gọi API nào ngoài phép đo §3.3 đã làm.
- Không chạm E5: không đổi danh sách cho phép nào của cổng; chốt mới chỉ thu hẹp những gì launcher nhận là `anthropic_claude`.
- Đặc tả chờ chủ kho duyệt băm (`ADR-0067`: packet sensitive kế nhiệm một packet dừng vì E3; không tự đóng băng).

## 11. `hinh_dang_ke_thua`

Theo `ADR-0069` Q3 và sổ trên #1771, bốn lớp dưới đã có BA lần xuất hiện (hai ở #1770, một ở review đặc tả lượt 1 của
packet này). Lần tới là lần thứ tư (cần mục sổ `xet_lai_cach_lam` mới); lần thứ năm là dừng cứng.

| class_slug | packet này |
|---|---|
| `loi-phep-do-thanh-dat` | mất đối tượng: không còn phép đo cách ly |
| `bang-chung-kiem-trong` | mất đối tượng: không còn `kiem-trong` |
| `ca-khong-do-dau-ra-hop-dong` | §7.2: ca qua `main`, đọc `run.json`, kiểm con chạy; A1–A6 |
| `huong-dan-goi-agent-khong-dong-bo` | §7.1c, §7.3, A3, A7 |

`hoan-tac-cach-ly-thieu-trang-thai` (hai lần ở #1770): mất đối tượng. Lớp mới của lượt 1 (mỗi lớp một lần):
`chan-chuan-bi-codex-truoc-cach-ly` (mất đối tượng, xem §6), `khai-adr-va-tham-quyen-tu-mau-thuan` (§9, §10),
`tran-kich-thuoc-va-co-che-cat-khong-kha-thi` (§5), `mo-ta-nen-chua-chinh-xac` (§3), `dot-bien-shell-do-vi-thieu-tep`
(mất đối tượng: không còn tệp shell).

## 12. `chua_do_duoc`

- Khoá `env` trong `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json` và settings quản trị:
  chưa đo có điều hướng API không (chỉ đo cờ `--settings`, §3.3). Chốt không đọc chúng; giới hạn này ghi trong tài liệu.
- Máy Windows của chủ kho có đặt `ANTHROPIC_BASE_URL` không: chưa đo; lượt Windows bắt buộc sẽ cho biết (A2 không phụ
  thuộc biến của máy theo A6).
