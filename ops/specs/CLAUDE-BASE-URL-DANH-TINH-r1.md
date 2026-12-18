# CLAUDE-BASE-URL-DANH-TINH r1 — launcher không ghi `anthropic_claude` cho lượt `claude` mà `ANTHROPIC_BASE_URL` không đúng dạng Anthropic
packet_id: CLAUDE-BASE-URL-DANH-TINH
revision: 1
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Packet kế nhiệm
`PROVIDER-DEEPSEEK-NHAN-DIEN` (#1771) theo đường tách của `ADR-0069` Q3 mục 2: #1771 chạm dừng cứng Q4 mục 3 ở review
đặc tả lượt 3 (mục sổ: https://github.com/ducthangho/tra-luat/issues/1771#issuecomment-7847582079). Phạm vi theo quyết định
thu hẹp E3 của chủ kho (ghi hộ: https://github.com/ducthangho/tra-luat/issues/1771#issuecomment-7846419670). Mọi giờ là UTC
ngày 18-12-2026. Nền đo: `origin/master` `177f70dbe5e2b56fcf2b66e26e847d88a65403b8`. Đo lại trước mỗi bước công bố — luật
L5. Văn bản tự đủ.

## 0. Nguồn của đặc tả này

Thân là đặc tả `PROVIDER-DEEPSEEK-NHAN-DIEN-r3.md` (sha256
`ce546eb84e5c8a052da8e0d0c92baa74beffb96a33a4c958583b6140881fb077`, commit `b4c5960`), cộng ba sửa theo review đặc tả
lượt 3 của #1771 (verdict: `ops/specs/PROVIDER-DEEPSEEK-NHAN-DIEN/review/dac_ta-3-antigravity/VERDICT.md`, commit
`45239b8`): lượt ấy xác nhận ĐÃ VÁ THẬT lớp `chot-url-ho-khac-biet-bo-phan-tich` (danh sách cho phép nguyên văn) và
`huong-dan-goi-agent-khong-dong-bo`, còn mở:

| finding lượt 3 | sửa ở đây |
|---|---|
| S04 (P2): xin miễn P3 sai thời điểm và sai mã E; đường bằng chứng model của `agy` mơ hồ | §9, §10: miễn P3 chỉ ở bước merge, neo exact head, mã E2; nêu tên mức bằng chứng và đường qua cổng biên nhận |
| S02 (P2): A8 nối dòng cả mục, tìm cụm do executor tự chọn | §7.3 chốt NGUYÊN VĂN đoạn tài liệu; A8 so cả đoạn sau khi gộp khoảng trắng trong TỪNG đoạn |
| S09 (P3): §11 sót lớp; tên hạng phân loại sai | §11 đủ lớp; tên hạng `giet` |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `CLAUDE-BASE-URL-DANH-TINH`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1774

## 2. `nguon_cap_viec`

Chuỗi tách của `ADR-0069` Q3 mục 2: #1770 (`PROVIDER-DEEPSEEK-LAUNCHER`, chủ kho "Tách và vá") → #1771
(`PROVIDER-DEEPSEEK-NHAN-DIEN`, chủ kho thu hẹp E3) → packet này. Không phải packet khắc phục một packet đã land.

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
3. **Đo trên container phiên (claude 2.1.352), trong khoảng 16:22Z–16:25Z** (mốc chính xác: KHONG_DO_DUOC): môi trường cloud
   đặt sẵn `ANTHROPIC_BASE_URL` với scheme `https`, host `api.anthropic.com`, không cổng, không đường dẫn. Biến tiến trình
   trỏ `http://127.0.0.1:9` ⇒ `claude -p` treo tới hết giờ (rc 124): biến tiến trình có hiệu lực. `env.ANTHROPIC_BASE_URL`
   qua cờ `--settings` trỏ `127.0.0.1:9` ⇒ lượt vẫn thành công, cả khi biến tiến trình có mặt lẫn khi đã gỡ. Không workflow
   nào trong `.github/workflows/` và không tệp `.claude/settings*.json` nào của kho đặt biến ấy.
4. **Đo trên container phiên, trong khoảng 16:44:48Z–16:46:31Z** (mốc chính xác: KHONG_DO_DUOC; Python 3.13.18):
   `re.fullmatch` với `re.IGNORECASE` mà KHÔNG `re.ASCII` cho `httpſ://api.anthropic.com` (U+017F) khớp mẫu `https://…`;
   thêm `re.ASCII` thì không khớp. `urlsplit` cho `https://api.deepseek.com\@api.anthropic.com` host `api.anthropic.com`,
   trong khi reviewer lượt 2 của #1771 đo `new URL` của Node v22.23.5 nối tới `api.deepseek.com`.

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
   b. các ca §8 (tiền tố `r1774_`, đăng ký `@ca`) kèm đột biến trong `DOT_BIEN` (chỉ đột biến bản sao `launcher.py`). Ca hành
      vi gọi `main(["run", …])` trong tiến trình; ca đạt đọc `run.json` thật; ca chặn khẳng định không có thư mục lượt dưới
      `--run-root`. Lần gọi tệp thực thi đếm bằng cách bọc `_probe_spawn` và `_phong` của module launcher (đếm mọi lần gọi);
      con có chạy hay không kiểm bằng tệp đánh dấu do lệnh con ghi. Probe trust của Claude vá bằng đồ giả trả `DAT`.
      Lệnh `claude` giả là `tao_claude_gia`; lệnh không tên `claude` là trình Python đang chạy (`sys.executable`), chạy
      được trên Linux lẫn Windows.
3. `docs/GOI_AGENT_DA_NEN.md` — trong mục `### \`--agent\``, thêm ĐÚNG một đoạn (ngăn với đoạn khác bằng dòng trống), nội
   dung NGUYÊN VĂN dưới đây (ngắt dòng tuỳ ý trong đoạn):

   > Chốt danh tính `ANTHROPIC_BASE_URL`: lượt agent `claude` (khai `--agent claude` hay suy từ tên lệnh) bị chặn với mã 2
   > khi biến `ANTHROPIC_BASE_URL` có mặt trong môi trường tiến trình mà không đúng dạng cho phép `https://api.anthropic.com`,
   > tuỳ chọn `:443` và một `/` cuối (so nguyên văn, không phân biệt hoa thường, chỉ ký tự ASCII; giá trị rỗng cũng bị
   > chặn). Lối ra: gỡ hoặc sửa biến, hoặc khai `--agent khong` nếu lượt không cần danh tính Anthropic. Môi trường Claude
   > Code trên cloud đặt sẵn giá trị hợp lệ. Giới hạn: launcher chỉ đọc biến tiến trình, không đọc tệp settings của Claude
   > Code hay các biến định tuyến khác như `CLAUDE_CODE_USE_BEDROCK` và `CLAUDE_CODE_USE_VERTEX`.

   (Dấu `>` và khoảng trắng đầu dòng ở trên chỉ là định dạng của đặc tả, không thuộc nội dung.) Không thêm câu nào nói
   launcher hỗ trợ `--agent deepseek`.

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Mỗi ca hành vi có ÍT NHẤT một đột biến trong `DOT_BIEN` làm ĐÚNG ca ấy đỏ vì chốt đang thử (giàn chấm hạng `giet`: chỉ
`TinHieuChotCa` của chính ca đích, không tín dụng giả); executor liệt kê ca và đột biến trong biên nhận. Hai nhánh của A1,
A2: (N) lệnh `tao_claude_gia` không khai; (K) `--agent claude` với lệnh `sys.executable`.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1a,1b,1d | qua `main run`, mỗi nhánh N và K, với `ANTHROPIC_BASE_URL` lần lượt: `https://api.deepseek.com/anthropic`, `https://api.anthropic.com.evil.example`, `https://xapi.anthropic.com`, `https://evil.example/api.anthropic.com`, `api.anthropic.com`, `""`, `"  "`, `http://api.anthropic.com`, `//api.anthropic.com`, `https://api.anthropic.com:8443`, `https://api.anthropic.com:badport`, `https://user:pass@api.anthropic.com`, `https://api.deepseek.com\@api.anthropic.com`, `https://api.anthropic.com\t`, `https://api.anthropic.com\n`, `https://api.anthropic.com/v1`, `httpſ://api.anthropic.com` ⇒ rc=2, 0 lần gọi `_probe_spawn`, 0 lần gọi `_phong`, con không chạy, không có thư mục lượt; giá trị đầu tiên chạy thêm một lần với `--bo-qua-probe` cùng kết quả | bỏ chốt; điều kiện `ten == "claude"` thay `suy_ra == "claude"`; coi rỗng/khoảng trắng là vắng; bỏ `re.ASCII`; nới mẫu cho đường dẫn bất kỳ; cho `http`; cho cổng bất kỳ; quyết định bằng `urlsplit(...).hostname` |
| A2 | 1b | qua `main run`, nhánh N và K: khoá vắng; `https://api.anthropic.com`; `HTTPS://API.ANTHROPIC.COM/`; `https://api.anthropic.com:443`; `https://api.anthropic.com:443/` ⇒ rc=0, con chạy, `run.json` ghi `anthropic_claude` / `claude_code` / `machine/local` | chặn mọi lượt có khoá; so phân biệt hoa thường |
| A3 | 1a | `_quyet_dinh_agent` với ánh xạ chứa `https://api.deepseek.com/anthropic`: tên `CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1` không khai; `["bash","-c","x"]`, `["cmd.exe","/c","x"]`, `["pwsh.exe","-c","x"]` khai `claude` ⇒ `Chan` mã 2 | bỏ chốt khỏi nhánh suy tên; điều kiện `ten == "claude"` |
| A4 | 1c | thông báo của A1 bằng ĐÚNG chuỗi §7.1c, và không chứa chuỗi đánh dấu đặt trong giá trị thử (`https://user:SECRET-1774@api.anthropic.com`) | bỏ `go hoac sua bien`; bỏ `--agent khong`; bỏ `https://api.anthropic.com[:443][/]`; in giá trị biến (mỗi thứ một đột biến) |
| A5 | 1a, §6 | `--agent khong` với `tao_claude_gia` và host DeepSeek qua `main run` ⇒ rc=0, con chạy, `run.json` `local_process`; `_quyet_dinh_agent` với host DeepSeek cho `["codex"]`, `--agent codex`, `["agy"]`, `["llm"]` ⇒ không `Chan` | chốt áp cho `khong` khi tên lệnh là `claude`; chốt áp cho `codex` (mỗi thứ một đột biến) |
| A6 | 1d | `_dinh_danh_van_chuyen(["claude"])` và `chay_cac_probe(ws, ["claude"], None)` (không truyền `qd`) dưới `patch.dict(os.environ, {"ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic"})` ⇒ `Chan` mã 2, 0 lần gọi `_probe_spawn` | chốt đặt ở `lenh_run` thay vì trong `_quyet_dinh_agent` |
| A7 | 2a | bộ ca không phụ thuộc biến của máy: `launcher_test.py` chạy với `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` ở môi trường ngoài ⇒ N/N như khi vắng | gỡ dòng gỡ biến ở đầu tệp ⇒ các ca có sẵn gọi `claude` (vd `r1335_ma_tran_agent_khai_bao`, `r1499_phan_loai_agy_theo_argv0`) đỏ; executor đo cả hai vế một lần và ghi lệnh, kết quả vào biên nhận |
| A8 | 3 | đo NGOÀI giàn bằng một script, ghi lệnh và kết quả vào biên nhận: cắt mục `### \`--agent\`` (từ tiêu đề ấy tới tiêu đề kế tiếp cùng cấp hay cao hơn), tách đoạn theo dòng trống, trong TỪNG đoạn gộp mọi chuỗi khoảng trắng thành một dấu cách và bỏ khoảng trắng hai đầu; đúng MỘT đoạn bằng nguyên văn §7.3 sau cùng phép gộp ấy; tệp không chứa `--agent deepseek` | trên bản sao chuỗi: ngắt dòng lại giữa câu mà giữ chữ ⇒ vẫn XANH; đổi, thêm hay bỏ bất kỳ một từ nào ⇒ ĐỎ; tách đoạn làm hai bằng một dòng trống ⇒ ĐỎ; thêm `--agent deepseek` ⇒ ĐỎ (đo đủ bốn và ghi) |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy Windows
của chủ kho (`windows: required`, `ADR-0060` M3); trọn bảng `launcher_test.py --dot-bien` đạt;
`python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0; `python .claude/dev/ci_dang_ky_test.py` theo lệnh CI;
ruff F delta 0 trên `launcher.py` và `launcher_test.py` (đo bằng `python -m ruff`); kích thước theo §5.

## 9. `luat_dung`

- `ADR-0069` (dòng khai ở đầu tệp): bảng trần Q2 (đếm theo `packet_id` này, từ đầu), luật lớp lặp Q4, kế thừa lớp Q3
  (mục 11).
- Trần lời gọi Codex: đặc tả KHÔNG khai `ADR-0055`/`ADR-0052`, nên trục ấy dùng trần mặc định fail-closed của `ADR-0055`;
  packet không định dùng Codex.
- Reviewer đặc tả và mã: `provider: google_antigravity`, `model_family: gemini` (khác họ `claude` của executor),
  `execution_surface: antigravity`, `transport: machine/local`; chạy trên bản sao, theo chỉ đạo chủ kho 18-12-2026.
- Bằng chứng model của reviewer cho biên nhận (`ops/bien_nhan_v2.py`, tập mức `MUC_BANG_CHUNG_MODEL` = `do_may`,
  `khai_co_audit`, `khong_do_duoc`): launcher không đo model phục vụ cho `agy`; nhật ký CLI của `agy`
  (`~/.gemini/antigravity-cli/log/cli-*.log`, dòng `Propagating selected model override`) chỉ ghi model CLIENT CHỌN, nên
  KHÔNG được khai `do_may` từ nó (protocol §8.1: cấu hình yêu cầu không phải bằng chứng thời gian chạy; `ADR-0050`). Không
  có người audit thì mức đúng là `khong_do_duoc`, và cổng bác `cross_approved` với mức ấy. Vì vậy biên nhận review mã đi
  một trong hai đường, cả hai cần chủ kho [E2]: (i) `cross_approved` với `model_evidence: khai_co_audit`, có
  `nguoi_audit`/`audit_actor` là chủ kho; (ii) `human_audited` neo exact head (`ADR-0063` K4). Chủ kho cũng có thể chọn đổi
  reviewer mã sang một provider có đường `do_may` (vd Codex) — việc ấy cần revision đặc tả vì đổi trần lời gọi Codex.
- Push, PR, bỏ draft, Windows, duyệt merge: `ADR-0060` (M1, M3, M5, M6, M7, M9, M12).
- E2 (`ADR-0067`; mang theo: mức đã dùng, còn thiếu bao nhiêu, để làm gì): cấp lease (chủ kho); merge (`uy_quyen_merge:
  false`); máy Windows của chủ kho không chạy được hay có ca đỏ thuộc write set (M3, cổng K6 của `packet_loop.py`);
  không chạy được `full_mutant_audit` (M9, K7); finding P3 còn mở trên exact head lúc merge cần chủ kho miễn bằng dòng
  `mien_p3: <H> <slug>` neo đúng head ấy (M1, K5); đường bằng chứng model ở gạch trên; Antigravity không dùng được (kèm
  đầu ra `launcher.py doctor` và lỗi `agy`).
- E3 (mang theo: quyết định cần, phép đo, hậu quả nếu giữ nguyên): chốt chặn nhầm lượt `claude` hợp lệ trên một nền thật
  (cloud, CI, máy chủ kho) ⇒ quyết định: đổi dạng cho phép hay thêm lối ra; hậu quả nếu giữ: lượt hợp lệ trên nền ấy phải
  khai `--agent khong`.

## 10. `pham_vi_e`

- Không chạm E4: không thao tác ra ngoài kho; packet không gọi API nào ngoài phép đo §3.3 đã làm.
- Không chạm E5: không đổi danh sách cho phép nào của cổng biên nhận; chốt chỉ thu hẹp những gì launcher nhận là
  `anthropic_claude`.
- Đóng băng: chờ chủ kho duyệt băm [E3] — `ADR-0067` QĐ2 không cho tự đóng băng vì packet không thuộc Mission có
  `plan_hash` đã duyệt, và phạm vi do quyết định thu hẹp E3 của chủ kho.
- Finding P3 của review đặc tả không chặn `approve` của lượt ấy (`ADR-0069` Q5 mục 4). Miễn P3 chỉ xét ở bước merge, cho
  finding còn mở trên exact head (§9, E2).

## 11. `hinh_dang_ke_thua`

Theo `ADR-0069` Q3, mỗi lớp có từ hai lần xuất hiện ở #1771 (bản ghi `verdict_lop` ở
`ops/specs/PROVIDER-DEEPSEEK-NHAN-DIEN/review/verdict_lop/`, commit `45239b8`; cộng hai lần kế thừa từ #1770 cho các lớp
gốc #1770) tính ĐÚNG hai lần ở đây. Lần xuất hiện tới của mỗi lớp là lần thứ ba (cần mục sổ `xet_lai_cach_lam` mới neo
lượt ấy); lần thứ năm là dừng cứng.

| class_slug | số lần ở #1771 | ở packet này |
|---|---:|---|
| `loi-phep-do-thanh-dat` | 5 | mất đối tượng (không còn phép đo cách ly) |
| `bang-chung-kiem-trong` | 5 | mất đối tượng (không còn `kiem-trong`) |
| `ca-khong-do-dau-ra-hop-dong` | 5 | §7.2, A1–A8 |
| `huong-dan-goi-agent-khong-dong-bo` | 4 (đóng ở lượt 3) | §7.1c, §7.3, A4, A8 |
| `khai-adr-va-tham-quyen-tu-mau-thuan` | 3 | §9, §10 |
| `mo-ta-nen-chua-chinh-xac` | 3 | §0, §3, §11 |
| `chan-chuan-bi-codex-truoc-cach-ly` | 3 | mất đối tượng (§6) |
| `dot-bien-shell-do-vi-thieu-tep` | 3 | mất đối tượng (§6) |
| `hoan-tac-cach-ly-thieu-trang-thai` | 2 (kế thừa từ #1770, không xuất hiện ở #1771) | mất đối tượng (không còn `mo`/`dong`) |

Không kế thừa (một lần, đã đóng): `chot-url-ho-khac-biet-bo-phan-tich` (đóng ở lượt 3 của #1771; khoá ở §7.1b, A1),
`tran-kich-thuoc-va-co-che-cat-khong-kha-thi` (đóng ở lượt 2).

## 12. `chua_do_duoc`

- Khoá `env` trong `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json` và settings quản trị:
  chưa đo có điều hướng API không (chỉ đo cờ `--settings`, §3.3). Chốt không đọc chúng; giới hạn ghi trong tài liệu.
- Hành vi của Claude Code với các giá trị lệch cấu trúc (§3.4) ngoài phép đo `new URL` của reviewer: chưa đo; chốt không
  phụ thuộc điều đó vì nó chặn mọi giá trị ngoài danh sách cho phép.
- Máy Windows của chủ kho có đặt `ANTHROPIC_BASE_URL` không: chưa đo; A2 không phụ thuộc biến của máy (A7).
