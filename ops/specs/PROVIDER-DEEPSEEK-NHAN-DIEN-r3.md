# PROVIDER-DEEPSEEK-NHAN-DIEN r3 — launcher không ghi `anthropic_claude` cho lượt `claude` mà `ANTHROPIC_BASE_URL` không đúng dạng Anthropic
packet_id: PROVIDER-DEEPSEEK-NHAN-DIEN
revision: 3
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Revision 3 thay
`PROVIDER-DEEPSEEK-NHAN-DIEN-r2.md` (sha256 `db6826a838b8f8fd614b7a11cc92f054a0dd4cade6848466fa43525d8fd676e4`, commit
`ac8b3bd`) sau review đặc tả lượt 2 (Google Antigravity, `changes_requested`). Đây là revision thứ ba có review — trần của
`ADR-0069` Q2; revision sau chỉ được đi đường "thu hẹp" của Q3 mục 1. Phạm vi thu hẹp do chủ kho quyết (E3, ghi hộ:
https://github.com/ducthangho/tra-luat/issues/1771#issuecomment-7846419670). Mục sổ `xet_lai_cach_lam`: comment
`7846431399` (lượt 1) và `7847012237` (lượt 2) trên #1771. Mọi giờ là UTC ngày 18-12-2026. Nền đo: `origin/master`
`177f70dbe5e2b56fcf2b66e26e847d88a65403b8`. Đo lại trước mỗi bước công bố — luật L5. Văn bản tự đủ, không trỏ sang r1, r2.

## 0. Thay đổi so với r2

| r2 | r3 | căn cứ (finding lượt 2) |
|---|---|---|
| so `urlsplit(...).hostname` với `api.anthropic.com` | danh sách cho phép NGUYÊN VĂN trên chuỗi thô, chỉ ASCII; không phân tích URL | S10: Python và WHATWG `URL` của Node đọc `\` + `@` khác nhau; userinfo, scheme, cổng, ký tự điều khiển lọt |
| thông báo nêu host đo được | thông báo cố định ASCII, KHÔNG in giá trị biến | S06.1; giá trị có thể chứa userinfo |
| A1/A2 chỉ dùng lệnh tên `claude` | thêm nhánh `--agent claude` với lệnh không tên `claude`, đuôi shim, vỏ shell; đếm lần gọi tệp thực thi | S02.1, S02.3, S02.4 |
| A6 "đo tay" | gỡ biến ở đầu `launcher_test.py`, điều kiện đỏ cụ thể | S02.6 |
| A7 ba từ khoá | năm mệnh đề, đo ngoài giàn, có đột biến vế dương và vế âm | S02.7, S06.2 |
| §9–§10 căn cứ QĐ2, E2, bằng chứng model | sửa | S04 |
| §0, §3.3, §11 mô tả | sửa | S09 |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `PROVIDER-DEEPSEEK-NHAN-DIEN`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1771

## 2. `nguon_cap_viec`

Packet kế nhiệm `PROVIDER-DEEPSEEK-LAUNCHER` (#1770) theo đường tách của `ADR-0069` Q3 mục 2 (chủ kho "Tách và vá",
https://github.com/ducthangho/tra-luat/issues/1770#issuecomment-7844661261), rồi thu hẹp theo quyết định chủ kho (E3) ở
đầu tệp. Không phải packet khắc phục một packet đã land.

## 3. Vấn đề (đo trên nền `177f70d` và trong phiên)

1. **Ghi nhầm danh tính.** `_quyet_dinh_agent` (`.claude/dev/launcher.py`) cho agent `claude` (khai `--agent claude`, hay
   không khai mà tên lệnh chuẩn hoá là `claude`) provider `anthropic_claude`, surface `claude_code`, transport
   `machine/local`, không đọc `ANTHROPIC_BASE_URL`. `run.json` ghi các trường ấy từ cùng quyết định
   (`_dinh_danh_van_chuyen`). Với `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`, lượt do DeepSeek phục vụ vẫn
   mang `provider: anthropic_claude`; cổng biên nhận (`ops/bien_nhan_v2.py`, hằng `HO_MODEL_MAC_DINH`) suy họ model mặc
   định `claude` từ provider ấy khi biên nhận không khai model — lớp lỗi `ADR-0050` chặn.
2. **Tiến trình con thừa kế môi trường của launcher.** Với lượt `claude`, `lenh_run` không truyền `env` riêng cho `_phong`
   (chỉ lượt codex có `env` riêng), nên biến trong `os.environ` của launcher là biến `claude` thấy. Trong `lenh_run`,
   `_quyet_dinh_agent` chạy trước `chay_cac_chot`, `chay_cac_probe` và `_cap_id`.
3. **Đo trên container phiên (claude 2.1.352), trong khoảng 16:22Z–16:25Z** (giữa comment `7846431399` lúc 16:22:21Z và lúc
   tạo tệp r2 16:25:47Z; mốc phút từng phép đo: KHONG_DO_DUOC, không lưu log giờ): môi trường cloud đặt sẵn
   `ANTHROPIC_BASE_URL` với scheme `https`, host `api.anthropic.com`, không cổng, không đường dẫn. Biến tiến trình trỏ
   `http://127.0.0.1:9` ⇒ `claude -p` treo tới hết giờ (rc 124): biến tiến trình có hiệu lực. `env.ANTHROPIC_BASE_URL` qua cờ
   `--settings` trỏ `127.0.0.1:9` ⇒ lượt vẫn thành công, cả khi biến tiến trình có mặt lẫn khi đã gỡ. Không workflow nào
   trong `.github/workflows/` và không tệp `.claude/settings*.json` nào của kho đặt biến ấy.
4. **Đo trên container phiên, trong khoảng 16:44:48Z–16:46:31Z** (sau comment `7847012237`, trước lúc tạo tệp r3; mốc chính xác: KHONG_DO_DUOC; Python 3.13.18): `re.fullmatch` với `re.IGNORECASE` mà KHÔNG `re.ASCII` cho `httpſ://api.anthropic.com`
   (U+017F) khớp mẫu `https://…`; thêm `re.ASCII` thì không khớp. `urlsplit` cho `https://api.deepseek.com\@api.anthropic.com`
   host `api.anthropic.com`, trong khi reviewer lượt 2 đo `new URL` của Node v22.23.5 nối tới `api.deepseek.com`.

## 4. `review_class`

`sensitive` — `.claude/dev/launcher.py` là cổng chạy agent; đo lại bằng `_tinh_lop_tu_write_set` của
`ops/lease_publish.py` trước khi cấp lease.

## 5. `write_set` · trần

```
.claude/dev/launcher.py
.claude/dev/launcher_test.py
docs/GOI_AGENT_DA_NEN.md
```

Ba tệp. Trần `ADR-0053`: 6 tệp / 450 dòng thêm (`git diff --numstat` base..head). Ước 180–300. Không khối `nang_tran`.

## 6. `ngoai_pham_vi`

- Chạy DeepSeek (hay backend nào khác ngoài Anthropic) QUA launcher, `--agent deepseek`, phép kiểm cách ly, dựng/gỡ hạ
  tầng cách ly: cần ADR riêng. DeepSeek vẫn chạy tay ngoài launcher như bộ đo PR #1763.
- Provider mới trong `_TRANSPORT_CONTRACTS`/`_PROVIDER_NGOAI_CLI`, cổng biên nhận `ops/bien_nhan_v2.py`, lease.
- Biến định tuyến khác của Claude Code (`CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, `ANTHROPIC_BEDROCK_BASE_URL`,
  `ANTHROPIC_VERTEX_BASE_URL`, `ANTHROPIC_MODEL`…) và khoá `env` trong tệp settings của Claude Code: chốt không đọc chúng
  (`chua_do_duoc`). Tuyên bố của chốt giới hạn đúng ở "biến `ANTHROPIC_BASE_URL` trong môi trường tiến trình con".
- Agent `codex` và `khong`: không đổi. Lệnh `claude` khai `--agent khong` ghi `local_process` như nền — không nhận danh
  tính Anthropic nên không cần chốt; đó là lối ra tường minh cho người dùng gateway riêng.
- `lenh_run` vật chất hoá `CODEX_AUTH_JSON` trước probe: hành vi có sẵn trên nền cho mọi agent, không đổi.
- Nợ giàn `DOT_BIEN_HOOK` thiếu bước kiểm bản trung tính: không chạm (packet không dùng `DOT_BIEN_HOOK`).

## 7. `muc_tieu`

1. `.claude/dev/launcher.py`, trong `_quyet_dinh_agent` (thêm tham số tuỳ chọn để test truyền ánh xạ môi trường; mặc định
   `os.environ`):
   a. chốt áp khi và chỉ khi agent quyết định (`suy_ra`) là `claude` — từ lời khai `--agent claude` với lệnh bất kỳ (kể cả
      vỏ shell), hay từ tên lệnh chuẩn hoá `claude` (kể cả đuôi shim `.exe/.cmd/.bat/.ps1`, mọi hoa thường); KHÔNG áp khi
      `suy_ra` là `codex` hay `khong`, bất kể tên lệnh;
   b. khoá `ANTHROPIC_BASE_URL` VẮNG trong ánh xạ ⇒ như nền. Khoá CÓ MẶT ⇒ giá trị thô (không `strip`) phải khớp
      `re.fullmatch(r"https://api\.anthropic\.com(?::443)?/?", giá_trị, re.IGNORECASE | re.ASCII)`; không khớp (gồm rỗng,
      toàn khoảng trắng, ký tự điều khiển, ký tự ngoài ASCII, userinfo, `\`, scheme khác `https`, cổng khác 443, đường dẫn
      khác một `/`) ⇒ `Chan(MA_THAM_SO, …)`. Không dùng bộ phân tích URL nào trong quyết định;
   c. thông báo chặn ĐÚNG chuỗi ASCII sau (không in giá trị biến, vì giá trị có thể chứa thông tin xác thực):
      `ANTHROPIC_BASE_URL co mat nhung khong khop dang cho phep https://api.anthropic.com[:443][/] (gia tri khong in ra): luot nay khong chung minh duoc do Anthropic phuc vu; go hoac sua bien, hoac khai --agent khong neu luot khong can danh tinh Anthropic`
   d. chốt nằm trong `_quyet_dinh_agent` nên `lenh_run` (trước mọi chốt khác), `chay_cac_probe` (khi tự gọi) và
      `_dinh_danh_van_chuyen` dùng cùng quyết định; trong `lenh_run` chặn xảy ra trước khi cấp thư mục lượt, trước mọi
      probe (kể cả probe `--version` của tệp thực thi) và trước khi sinh con; `--bo-qua-probe` không ảnh hưởng.
2. `.claude/dev/launcher_test.py`:
   a. ngay cạnh dòng gỡ `CODEX_AUTH_JSON` ở đầu tệp, gỡ `ANTHROPIC_BASE_URL` khỏi `os.environ`, để bộ ca không phụ thuộc
      biến của máy chạy; ca nào cần biến thì đặt bằng `unittest.mock.patch.dict` hay ánh xạ truyền vào;
   b. các ca §8 (tiền tố `r1771_`, đăng ký `@ca`) kèm đột biến trong `DOT_BIEN` (chỉ đột biến bản sao `launcher.py`). Ca hành
      vi gọi `main(["run", …])` trong tiến trình; ca đạt đọc `run.json` thật; ca chặn khẳng định không có thư mục lượt dưới
      `--run-root`. Lần gọi tệp thực thi đếm bằng cách bọc `_probe_spawn` và `_phong` của module launcher (đếm mọi lần gọi);
      con có chạy hay không kiểm bằng tệp đánh dấu do lệnh con ghi. Probe trust của Claude vá bằng đồ giả trả `DAT`.
      Lệnh `claude` giả là `tao_claude_gia`; lệnh không tên `claude` là trình Python đang chạy (`sys.executable`), chạy
      được trên Linux lẫn Windows.
3. `docs/GOI_AGENT_DA_NEN.md` — trong mục `### \`--agent\``: một đoạn nêu đủ năm mệnh đề: (i) lượt agent `claude` bị chặn
   (mã 2) khi `ANTHROPIC_BASE_URL` có mặt mà không đúng dạng cho phép; (ii) dạng cho phép `https://api.anthropic.com`, tuỳ
   chọn `:443` và một `/` cuối; (iii) lối ra: gỡ hay sửa biến, hoặc khai `--agent khong`; (iv) môi trường Claude Code trên
   cloud đặt sẵn giá trị hợp lệ; (v) giới hạn: launcher chỉ đọc biến tiến trình, không đọc tệp settings của Claude Code hay
   các biến định tuyến khác. Không thêm câu nào nói launcher hỗ trợ `--agent deepseek`.

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Mỗi ca hành vi có ÍT NHẤT một đột biến trong `DOT_BIEN` làm ĐÚNG ca ấy đỏ vì chốt đang thử (giàn phân hạng `giet_that`,
không tín dụng giả); executor liệt kê ca và đột biến trong biên nhận. Hai nhánh của A1, A2: (N) lệnh `tao_claude_gia`
không khai; (K) `--agent claude` với lệnh `sys.executable`.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1a,1b,1d | qua `main run`, mỗi nhánh N và K, với `ANTHROPIC_BASE_URL` lần lượt: `https://api.deepseek.com/anthropic`, `https://api.anthropic.com.evil.example`, `https://xapi.anthropic.com`, `https://evil.example/api.anthropic.com`, `api.anthropic.com`, `""`, `"  "`, `http://api.anthropic.com`, `//api.anthropic.com`, `https://api.anthropic.com:8443`, `https://api.anthropic.com:badport`, `https://user:pass@api.anthropic.com`, `https://api.deepseek.com\@api.anthropic.com`, `https://api.anthropic.com\t`, `https://api.anthropic.com\n`, `https://api.anthropic.com/v1`, `httpſ://api.anthropic.com` ⇒ rc=2, 0 lần gọi `_probe_spawn`, 0 lần gọi `_phong`, con không chạy, không có thư mục lượt; giá trị đầu tiên chạy thêm một lần với `--bo-qua-probe` cùng kết quả | bỏ chốt; điều kiện `ten == "claude"` thay `suy_ra == "claude"`; coi rỗng/khoảng trắng là vắng; bỏ `re.ASCII`; nới mẫu cho đường dẫn bất kỳ; cho `http`; cho cổng bất kỳ; quyết định bằng `urlsplit(...).hostname` |
| A2 | 1b | qua `main run`, nhánh N và K: khoá vắng; `https://api.anthropic.com`; `HTTPS://API.ANTHROPIC.COM/`; `https://api.anthropic.com:443`; `https://api.anthropic.com:443/` ⇒ rc=0, con chạy, `run.json` ghi `anthropic_claude` / `claude_code` / `machine/local` | chặn mọi lượt có khoá; so phân biệt hoa thường |
| A3 | 1a | `_quyet_dinh_agent` với ánh xạ chứa `https://api.deepseek.com/anthropic`: tên `CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1` không khai; `["bash","-c","x"]`, `["cmd.exe","/c","x"]`, `["pwsh.exe","-c","x"]` khai `claude` ⇒ `Chan` mã 2 | bỏ chốt khỏi nhánh suy tên; điều kiện `ten == "claude"` |
| A4 | 1c | thông báo của A1 bằng ĐÚNG chuỗi §7.1c, và không chứa chuỗi đánh dấu đặt trong giá trị thử (`https://user:SECRET-1771@api.anthropic.com`) | bỏ `go hoac sua bien`; bỏ `--agent khong`; bỏ `https://api.anthropic.com[:443][/]`; in giá trị biến (mỗi thứ một đột biến) |
| A5 | 1a, §6 | `--agent khong` với `tao_claude_gia` và host DeepSeek qua `main run` ⇒ rc=0, con chạy, `run.json` `local_process`; `_quyet_dinh_agent` với host DeepSeek cho `["codex"]`, `--agent codex`, `["agy"]`, `["llm"]` ⇒ không `Chan` | chốt áp cho `khong` khi tên lệnh là `claude`; chốt áp cho `codex` (mỗi thứ một đột biến) |
| A6 | 1d | `_dinh_danh_van_chuyen(["claude"])` và `chay_cac_probe(ws, ["claude"], None)` (không truyền `qd`) dưới `patch.dict(os.environ, {"ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic"})` ⇒ `Chan` mã 2, 0 lần gọi `_probe_spawn` | chốt đặt ở `lenh_run` thay vì trong `_quyet_dinh_agent` |
| A7 | 2a | bộ ca không phụ thuộc biến của máy: `launcher_test.py` chạy với `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` ở môi trường ngoài ⇒ N/N như khi vắng | gỡ dòng gỡ biến ở đầu tệp ⇒ các ca có sẵn gọi `claude` (vd `r1335_ma_tran_agent_khai_bao`, `r1499_phan_loai_agy_theo_argv0`) đỏ; executor đo cả hai vế một lần và ghi lệnh, kết quả vào biên nhận |
| A8 | 3 | đo NGOÀI giàn bằng một script ghi vào biên nhận: trên văn bản đã nối dòng của mục `### \`--agent\`` có đủ năm mệnh đề §7.3 (mỗi mệnh đề một phép tìm cụm cố định do executor khai trong biên nhận); tệp không chứa `--agent deepseek` | xoá từng mệnh đề trên bản sao chuỗi ⇒ phép tìm tương ứng đỏ; thêm `--agent deepseek` vào bản sao ⇒ vế âm đỏ (cả hai đo và ghi) |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy Windows
của chủ kho (`windows: required`, `ADR-0060` M3); trọn bảng `launcher_test.py --dot-bien` đạt;
`python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0; `python .claude/dev/ci_dang_ky_test.py` theo lệnh CI;
ruff F delta 0 trên `launcher.py` và `launcher_test.py` (đo bằng `python -m ruff`); kích thước theo §5.

## 9. `luat_dung`

- `ADR-0069` (dòng khai ở đầu tệp): bảng trần Q2, luật lớp lặp Q4, kế thừa lớp Q3 (mục 11). Đây là revision thứ ba có
  review; revision thứ tư chỉ theo Q3 mục 1.
- Trần lời gọi Codex: đặc tả KHÔNG khai `ADR-0055`/`ADR-0052`, nên trục ấy dùng trần mặc định fail-closed của `ADR-0055`;
  packet không định dùng Codex. Dùng Codex quá trần ấy cần revision đặc tả.
- Reviewer đặc tả và mã: `provider: google_antigravity`, `model_family: gemini` (khác họ `claude` của executor),
  `execution_surface: antigravity`, `transport: machine/local`; chạy trên bản sao, theo chỉ đạo chủ kho 18-12-2026.
  Bằng chứng model: launcher không đo model phục vụ cho `agy` (chỉ đo cho Codex); bằng chứng máy có được là nhật ký CLI của
  `agy` (`~/.gemini/antigravity-cli/log/cli-*.log`, dòng `Propagating selected model override`), ghi model CLIENT CHỌN,
  không phải model máy chủ xác nhận đã phục vụ. Biên nhận review mã khai đúng mức ấy theo `ops/bien_nhan_v2.py`; nếu cổng
  không nhận mức ấy cho `cross_approved` thì đó là E2 (bên dưới), không hạ khai.
- Push, PR, bỏ draft, Windows, duyệt merge: `ADR-0060` (M1, M3, M5, M6, M7, M9, M12).
- E2 (`ADR-0067`; mang theo: mức đã dùng, còn thiếu bao nhiêu, để làm gì): cấp lease (chủ kho); merge (`uy_quyen_merge:
  false`); máy Windows của chủ kho không chạy được hay có ca đỏ thuộc write set (M3, cổng K6 của `packet_loop.py`);
  không chạy được `full_mutant_audit` (M9, K7); Antigravity không dùng được (kèm đầu ra `launcher.py doctor` và lỗi `agy`);
  biên nhận không đạt `cross_approved` vì mức bằng chứng model.
- E3 (mang theo: quyết định cần, phép đo, hậu quả nếu giữ nguyên): chốt chặn nhầm lượt `claude` hợp lệ trên một nền thật
  (cloud, CI, máy chủ kho) ⇒ quyết định: đổi dạng cho phép hay thêm lối ra; hậu quả nếu giữ: lượt hợp lệ trên nền ấy phải
  khai `--agent khong`.

## 10. `pham_vi_e`

- Không chạm E4: không thao tác ra ngoài kho; packet không gọi API nào ngoài phép đo §3.3 đã làm.
- Không chạm E5: không đổi danh sách cho phép nào của cổng biên nhận; chốt chỉ thu hẹp những gì launcher nhận là
  `anthropic_claude`.
- Đóng băng: chờ chủ kho duyệt băm [E3] — `ADR-0067` QĐ2 không cho tự đóng băng vì packet không thuộc Mission có
  `plan_hash` đã duyệt, và phạm vi đặc tả do quyết định thu hẹp E3 của chủ kho.
- Miễn P3: các lớp mang sang ngoài phạm vi (mục 11) chỉ hết mở khi chủ kho miễn theo `ADR-0060` M1 [E3]; phiên xin cùng
  lúc xin duyệt băm.

## 11. `hinh_dang_ke_thua`

Đếm theo `ADR-0069` Q3, Q4 (bản ghi `verdict_lop` ở `ops/specs/PROVIDER-DEEPSEEK-NHAN-DIEN/review/verdict_lop/`):

| class_slug | số lần xuất hiện | packet này |
|---|---:|---|
| `loi-phep-do-thanh-dat` | 4 (2 kế thừa #1770, `dac_ta` 1, 2) | mất đối tượng; P3, chờ miễn |
| `bang-chung-kiem-trong` | 4 | mất đối tượng; P3, chờ miễn |
| `ca-khong-do-dau-ra-hop-dong` | 4 | §7.2, A1–A7 |
| `huong-dan-goi-agent-khong-dong-bo` | 4 | §7.1c, §7.3, A4, A8 |
| `khai-adr-va-tham-quyen-tu-mau-thuan` | 2 (`dac_ta` 1, 2) | §9, §10 |
| `mo-ta-nen-chua-chinh-xac` | 2 | §0, §3, §11 |
| `chan-chuan-bi-codex-truoc-cach-ly` | 2 | mất đối tượng (§6); P3, chờ miễn |
| `dot-bien-shell-do-vi-thieu-tep` | 2 (một lần ở #1770 lượt 2 không kế thừa theo Q3; `dac_ta` 1, 2) | mất đối tượng (§6); P3, chờ miễn |
| `chot-url-ho-khac-biet-bo-phan-tich` | 1 (`dac_ta` 2) | §7.1b, A1 |
| `tran-kich-thuoc-va-co-che-cat-khong-kha-thi` | 1, đã đóng ở `dac_ta` 2 | §5 |

Bốn lớp đầu: lần xuất hiện thứ năm là dừng cứng (Q4 mục 3).

## 12. `chua_do_duoc`

- Khoá `env` trong `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json` và settings quản trị:
  chưa đo có điều hướng API không (chỉ đo cờ `--settings`, §3.3). Chốt không đọc chúng; giới hạn ghi trong tài liệu.
- Hành vi của Claude Code với các giá trị lệch cấu trúc (§3.4) ngoài phép đo `new URL` của reviewer: chưa đo; chốt không
  phụ thuộc điều đó vì nó chặn mọi giá trị ngoài danh sách cho phép.
- Máy Windows của chủ kho có đặt `ANTHROPIC_BASE_URL` không: chưa đo; A2 không phụ thuộc biến của máy (A7).
