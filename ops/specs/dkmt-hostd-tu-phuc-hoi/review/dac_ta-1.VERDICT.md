VERDICT: changes_requested

- **Đối tượng:** `IN/r1.md` (`dkmt-hostd-tu-phuc-hoi`, Issue #1907, revision 1)
- **Băm đặc tả như được giao:** `badefd7367a68a24e1dbe057ec14ce27a18c9d767ca61f9bdaa818edd1d9e0c9` (tôi **không** tự tính lại băm vì phiên chỉ đọc tệp, không chạy lệnh terminal)
- **Nền đối chiếu:** clone kho tại `9e72107b9b027d2e367b0bed6ae0238a442b4428`; đặc tả đi trước `IN/r3-1902.md` (#1902), `IN/r2-1900.md` (#1900); sự cố gốc `IN/issue-1907.md`.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc; không chạy terminal, không sửa tệp).

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dung-ban-cu-truoc-khi-co-ban-moi` | `start` và `refresh-token` không dừng host đang chạy khi chưa mở thử và bắt tay được một DC mới đúng gói `supervise` sẽ dùng; trình tự khớp bước 3–7 của #1902; DC thử không làm hại host đang chạy | 7 | F01, F02, F03 | `mo` | P2 |
| `bao-khoe-gia` | `mcpReady` chỉ `true` khi DC còn trả lời gần đây; khi im, lệnh mới bị từ chối trước khi gửi (`executed: false`, `stage: "bridge_init"`) và không giết DC sớm; khi hỏng thì tự thay DC; không đua giữa luồng nhịp, luồng đọc, `retire`, `close`, `drain` và `FileGuard` | 11 | F04 | `mo` | P3 |
| `canh-qua-thua` | Tác vụ canh chạy 30 phút một lần, báo `IntervalMin: 30`, tài liệu khớp, không còn `HOURLY`/`IntervalH`/`mỗi 6 giờ` ở chỗ đổi | 5 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mọi quy tắc ở §2 có ca kiểm thử cô lập và đột biến thật sự làm đỏ đúng ca vì đúng phép so; không ca nào mơ hồ tới mức không đo được | 17 | F05 | `mo` | P2 |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai trần, đủ mục bắt buộc `soan-spec` §4, `write_set`/L2, `nang_tran`, `pham_vi_e`, `luat_dung`/L7, thứ tự và số liệu nhất quán | 12 | F06 | `mo` | P3 |

Không cần mở lớp mới vì mọi lỗi tìm thấy đều nằm đúng cơ chế của năm lớp đã giao.

---

## Chi tiết finding

### F01 — P2 — `dung-ban-cu-truoc-khi-co-ban-moi`
- **Chỗ trong đặc tả:** `IN/r1.md:19` (§0), `IN/r1.md:79-83` (§2.1 mục 2).
- **Cơ chế hỏng:** Đặc tả hứa `start` **và** `refresh-token` không dừng host đang chạy khi chưa mở thử được DC mới, và mở thử tìm gói đúng như `supervise` sẽ tìm (`--dc-entry`, `DKMT_DC_ENTRY`, rồi các chỗ mặc định). Nhưng trên mã nền (và `IN/r3-1902.md:187` cũng không đổi trường này), `cmd_refresh_token` dựng `HostOptions` bằng `..Default::default()` nên **đánh rơi `opts.dc_entry`** (nơi `main.rs:137-139` đã nạp `DKMT_DC_ENTRY`). Trong khi đó, `cmd_start` chỉ gọi `env::set_var("DKMT_DC_ENTRY", &opts.dc_entry)` khi `!opts.dc_entry.is_empty()`, nên `supervise` vẫn kế thừa `DKMT_DC_ENTRY` từ môi trường tiến trình cha. Hệ quả: bước mở thử ở §2.1 tìm gói theo danh sách mặc định, còn `supervise` lại mở theo `DKMT_DC_ENTRY`.
- **Kịch bản hỏng cụ thể:**
  - *Trạng thái đầu:* Host cũ (PID 100) đang chạy. Biến môi trường của phiên chạy `refresh-token` có `DKMT_DC_ENTRY` trỏ tới một gói đã bị xoá/hỏng; trên máy vẫn còn một gói DC hợp lệ ở vị trí mặc định (`~/.dkmt/dc-pkg/...` hoặc cache npx). `tunnelPid` chết (hoặc host không khoẻ) để `refresh-token` đi vào nhánh gọi `cmd_start`.
  - *Thứ tự việc:* (1) `main.rs:137-139` nạp `DKMT_DC_ENTRY` hỏng vào `o.host.dc_entry`. (2) `cmd_refresh_token` tạo `restart` với `restart.dc_entry = ""`. (3) `cmd_start` chạy §2.1, gọi `find_desktop_commander_entry("")` -> bỏ qua `DKMT_DC_ENTRY`, chọn gói mặc định hợp lệ -> bắt tay thành công. (4) `cmd_start` gọi `stop_bridge` dừng host PID 100. (5) `cmd_start` sinh `supervise` -> `supervise` kế thừa `DKMT_DC_ENTRY` hỏng từ môi trường -> `find_desktop_commander_entry` lỗi trong `run_supervise_daemon` -> `supervise` thoát.
  - *Kết quả sai:* Host đang chạy bị dừng mà bản mới không lên được (trực tiếp vỡ bất biến của lớp). Chiều ngược lại (`DKMT_DC_ENTRY` đúng, vị trí mặc định trống) làm `refresh-token` từ chối khởi động lại sai.
- **Bằng chứng `tệp:dòng`:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs:137-139`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:1017-1025`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:924-929`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:1242`
  - `IN/r3-1902.md:187`
- **Đề xuất vá cả lớp:** Chuyển tiếp `dc_entry: opts.dc_entry.clone()` trong `cmd_refresh_token` khi gọi `cmd_start`; đồng thời nêu rõ trong §2.1 rằng hàm mở thử nhận chính `dc_entry` đã giải (không tự đoán lại) và truyền đúng đường dẫn đó cho `supervise` (qua `DKMT_DC_ENTRY`). (Xem thêm phần vá chung lớp phía dưới.)

### F02 — P2 — `dung-ban-cu-truoc-khi-co-ban-moi`
- **Chỗ trong đặc tả:** `IN/r1.md:79` (§2.1: *"ngay trước lời gọi `stop_bridge` (bước 4 ở §2.5 của #1902)"*), `IN/r1.md:152` (§4 `Thứ tự`).
- **Cơ chế hỏng:** Trong `IN/r3-1902.md:196`, bước 4 thực hiện `đọc lại tệp, so (nơi 2), rồi gọi stop_bridge với PID, cổng và localSecret của bản vừa đọc lại`. Đặt bước mở thử DC (tốn 10,6–20,7 giây thực đo, tối đa 60 giây) **giữa** lần đọc lại/so danh tính nơi 2 và `stop_bridge` mâu thuẫn với #1902 §2.3 (*"đọc lại tệp, ngay trước khi dừng cầu nối cũ"* và *"Lệch thì không ghi, không tắt, không sinh"*), kéo dài khe dùng bản đọc cũ từ vài mili giây lên tới 60 giây. Ngược lại, nếu người thi công đặt mở thử **trước** nơi 2 thì sẽ sinh lời gọi mở DC khi đĩa đã đổi từ lúc hỏi `/health`, trái yêu cầu G7 của #1902; còn nếu thêm một lần `.check(` thứ hai sau khi mở thử thì đụng phép quét tĩnh G18 của #1902 (`\.check\(` = 12).
- **Kịch bản hỏng cụ thể:**
  - *Trạng thái đầu:* Host A (PID 100, cổng 18765, secret S1, danh tính `I1`).
  - *Thứ tự việc:* (1) `start --transport-mode direct --port 18765` vào bước 4, đọc lại tệp và qua phép so nơi 2 (`I1`). (2) Mở DC thử theo §2.1 (chờ 20,7 s trên ASUS, tối đa 60 s). (3) Ở `t = +2 s`, một lệnh khác đổi danh tính trên đĩa sang `I3` (chẳng hạn đổi `tunnelId`/cổng/chế độ) trong khi PID 100 vẫn còn sống. (4) Ở `t = +21 s`, DC thử xong và đóng lại; `cmd_start` gọi `stop_bridge(100, 18765, S1)` theo bản đọc cũ từ `t = 0`.
  - *Kết quả sai:* Host bị gọi dừng trên một bản đọc đã lệch danh tính 20–60 giây trước đó; làm đúng chữ `IN/r1.md:79` thì nới khe trái #1902 §2.3, còn tự chèn thêm `.check(` thì lệch G18 của #1902.
- **Bằng chứng `tệp:dòng`:**
  - `IN/r1.md:79`, `IN/r1.md:152`
  - `IN/r3-1902.md:139`, `IN/r3-1902.md:196`, `IN/r3-1902.md:562`
- **Đề xuất vá cả lớp:** Chốt trình tự rõ trong §2.1: ở bước 4 của #1902, sau khi đọc lại và qua phép so nơi 2 (tránh mở DC thừa khi đĩa đã lệch lúc hỏi `/health`, giữ G7), nếu `is_ours(mcp_pid)` thì mở thử và đóng DC; **rồi đọc lại tệp và kiểm lại đúng hàm so danh tính trước khi gọi `stop_bridge`** bằng PID, cổng và secret của bản đọc mới nhất (dùng cùng closure/hàm kiểm của nơi 2 hoặc ghi rõ trong §4 rằng số dòng `.check(` tăng từ 12 thành 13 nếu tách dòng mới).

### F03 — P3 — `dung-ban-cu-truoc-khi-co-ban-moi`
- **Chỗ trong đặc tả:** `IN/r1.md:82-83` (§2.1 mục 2–3).
- **Cơ chế hỏng:** `wait_for_ready_with_timeout(60_000)` chỉ trả `bool`, và `handshake` dùng `INIT_TIMEOUT_MS = 60_000` cho **từng** bước `initialize` và `tools/list`. Khi DC treo lúc `initialize`, `recv_timeout(60_000)` có thể hết hạn trước khi `handshake` kịp ghi `last_error`, khiến `status_snapshot().3` rỗng và thông báo lỗi thiếu "lý do thật" theo §2.1 mục 3.
- **Bằng chứng `tệp:dòng`:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:527-538`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:782-795`
- **Đề xuất vá cả lớp:** Trong §2.1 ghi rõ khi hết hạn 60 giây mà `last_error` rỗng thì điền lý do hết hạn bắt tay (`Desktop Commander handshake timed out after 60s`), đồng thời vẫn chờ `close()` xong trước khi trả lỗi.

**Đề xuất vá chung cả lớp `dung-ban-cu-truoc-khi-co-ban-moi`:** gom ở đúng một đường trong `supervisor.rs`: `cmd_refresh_token` chuyển tiếp `dc_entry`, còn `cmd_start` bước 4 gọi một hàm mở thử duy nhất (kèm thông báo hết hạn rõ ràng, đóng DC thử trên mọi nhánh) và đọc lại/kiểm lại danh tính ngay trước `stop_bridge`. Ca và đột biến khoá cả lớp: bổ sung ca `refresh-token` khi host không khoẻ với `DKMT_DC_ENTRY` khác đường mặc định (đột biến bỏ `dc_entry` ở `cmd_refresh_token`) và ca đĩa đổi danh tính trong lúc mở thử (đột biến bỏ kiểm lại trước `stop_bridge`).

---

### F04 — P3 — `bao-khoe-gia`
- **Chỗ trong đặc tả:** `IN/r1.md:91-96` (§2.2), `IN/r1.md:107-111` (§2.3).
- **Cơ chế hỏng:** Ba chi tiết triển khai chưa được chốt gọn (không phải lỗi bắt buộc ở P2 vì mã `bridge.rs` vốn dùng `Mutex` và `Weak` theo quy ước sẵn có, nhưng nêu để tránh trượt khi viết mã):
  1. Nếu hai biến "đang chờ" và "số nhịp hụt" đặt ở hai `Atomic` rời thay vì cùng một `Mutex` theo đời `gen_id`, luồng nhịp đọc `missed = 39` rồi bị chen bởi luồng đọc đặt `(waiting = false, missed = 0)`, sau đó luồng nhịp ghi đè `40` sẽ `retire` nhầm DC vừa trả lời.
  2. Nếu ghi đè `self.last_error` khi `missed >= 3` mà quên xoá khi DC trả lời lại, thông báo `lastError` cũ có thể còn sót; tính trực tiếp câu `lastError` từ số nhịp hụt trong `status_snapshot()` sạch hơn.
  3. Luồng nhịp nên giữ `Weak<DesktopCommanderBridge>` (giống `ReaderEnd` ở `bridge.rs:400`) thay vì `Arc` để không giữ sống cầu nối thêm tối đa 15 s sau khi đóng. Ghi chú thêm: khi DC im, `FileGuard::write` vẫn tạo bản sao dự phòng trong `backup.save` trước khi `call_tool` từ chối với `executed: false` (an toàn cho tệp đích nhưng tốn I/O thừa khi DC treo lâu).
- **Bằng chứng `tệp:dòng`:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:400`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:449-476`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:409-428`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/fileguard.rs:885-935`
- **Đề xuất vá cả lớp:** Ghi một câu ở §2.2 yêu cầu gộp `(waiting, missed)` dưới một `Mutex` gắn với `gen_id`, luồng nhịp giữ `Weak`, và `status_snapshot()` tính `lastError` của trạng thái im từ chính bộ đếm đó. (Kiểm khoá: không thêm ca bắt buộc vì không nâng lên P2.)

---

### F05 — P2 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`
- **Chỗ trong đặc tả:** `IN/r1.md:175-195` (§6, bảng T1–T17 và đoạn hướng dẫn chạy).
- **Cơ chế hỏng:** Một số quy tắc của §2 chưa có ca/đột biến tương ứng, và vài ca thiếu vế kiểm hoặc thiếu điều kiện thời gian khiến đột biến không làm đỏ ca hoặc ca không chạy được:
  1. **Thiếu ca cho `DKMT_DC_ENTRY` qua `refresh-token` (§2.1):** T1–T5 chỉ truyền `--dc-entry` cho `start`, không có ca nào đi qua `cmd_refresh_token` khi có `DKMT_DC_ENTRY`. Chính lỗ hổng này để lọt F01 (`supervisor.rs:1017-1025`).
  2. **T10 thiếu vế kiểm trước ngưỡng 40 và thiếu kiểm `settled` của `FileGuard` (§2.3 mục 4):** Khác với T6 (*"trước ngưỡng thì `true`"*), cột Phép đo của T10 (`IN/r1.md:184`) chỉ nêu *"tới mức hỏng: `gen_id` mới, lệnh chạy được, lệnh đang chờ nhận 'không rõ'"* — không đòi *"ở nhịp 39 `gen_id` vẫn cũ"*, nên đột biến `đổi 40 thành 39` có thể không làm T10 đỏ. T10 cũng không kiểm token của lần ghi tệp treo được báo về kênh `settled`.
  3. **T13 thiếu điều kiện rút ngắn nhịp (§2.2, §2.5):** `IN/r1.md:187` yêu cầu *"không có nhịp nào trong lúc đồng hồ trôi quá mức hỏng; vẫn không im"*, nhưng `IN/r1.md:193` chỉ cho **T12 và T15** chạy với nhịp thu ngắn. Nếu giữ nhịp mặc định 15 s thì mức hỏng là 10 phút (không chạy được trong unit test); nếu dùng nhịp thu ngắn mà đột biến đổi sang `Instant::elapsed` với hằng `45 s`/`600 s` cố định thay vì `3 * tick`/`40 * tick` thì T13 vẫn xanh giả.
  4. **T4 thiếu nhánh lỗi/hết hạn (§2.1 mục 2):** T4 chỉ kiểm đóng DC thử khi thành công, không kiểm nhánh *"cả khi lỗi"*, và chưa có ca/đột biến cho DC thử treo quá 60 s.
  5. **Lỗ hở nhỏ ở T1, T6/T7, T9, T15, T16 và cổng chung:**
     - T1 chưa kiểm không sinh `supervise` và thông báo lỗi đã qua `sanitize` (§2.1 mục 3).
     - T6/T7 chưa kiểm `ok: true`, `/health` trả ngay `< 1,5 s`, `lastError` có số giây, và `list_devices` trả `Degraded` (§2.3 mục 1).
     - Đột biến T9 (*"không đưa số nhịp hụt về 0"*) không đỏ nếu mã kiểm `waiting && missed >= 3` thay vì `missed >= 3`.
     - T15 chưa kiểm luồng nhịp thoát khi `bridge.close()` (`shutting_down`, §2.2).
     - T16 (`soan-spec` L6): chưa ghi yêu cầu nối dòng đoạn văn khi khớp `devtunnel.md` (L6b; `test_dkmt.py:926-937` đã có helper `sections`) và mẫu âm mới bắt `mỗi 6 giờ`, chưa phủ `6 giờ` / `sáu giờ` (L6d).
     - Chưa nhắc tường minh rằng T1–T5 phải dùng đồ giả/seam cô lập và cổng 0 theo `IN/r3-1902.md` §6.1, và cổng chung `test_dkmt.py` trên Linux cần dựng `dkmt-hostd` trước (như `.github/workflows/dkmt-bin.yml:50`).
- **Kịch bản hỏng cụ thể:**
  - *Trạng thái đầu:* Bản cài ứng viên giữ nguyên F01 (`cmd_refresh_token` rơi `dc_entry`) và đặt `hỏng = 39` thay cho `40`, và cài kiểm `waiting && missed >= 3` thay vì `missed >= 3`.
  - *Thứ tự việc:* Chạy đúng bộ ca T1–T17 theo cột "Phép đo" của `IN/r1.md:175-191`.
  - *Kết quả sai:* T1–T5 xanh (không ca nào chạy `refresh-token` với `DKMT_DC_ENTRY`); T10 xanh (không có phép so `gen_id` ở nhịp 39); T9 xanh ngay cả khi đột biến bỏ dòng `missed = 0` ở bước 3; còn T13 không xác định rõ cách chờ quá "mức hỏng".
- **Bằng chứng `tệp:dòng`:**
  - `IN/r1.md:82-83`, `IN/r1.md:91-96`, `IN/r1.md:107-111`, `IN/r1.md:175-195`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:1017-1025`
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:926-937`
  - `.github/workflows/dkmt-bin.yml:50`
- **Đề xuất vá cả lớp:** Rà lại §6 một lượt theo đúng §2: bổ sung ca `refresh-token` + `DKMT_DC_ENTRY` (và ca đĩa đổi trong lúc mở thử của F02), thêm vế kiểm `gen_id` chưa đổi ở nhịp 39 + `settled` của `FileGuard` vào T10, quy định rõ T13 dùng `tick` thu ngắn (và đột biến `Instant::elapsed` so với `3 * tick`/`40 * tick`), mở rộng T4 cho nhánh lỗi/hết hạn, bổ sung các vế khẳng định còn thiếu ở T1/T6/T7/T9/T15/T16 (nối dòng theo L6b, phủ số và chữ theo L6d), và viện dẫn quy tắc cô lập của #1902 §6.1 cùng bước dựng `dkmt-hostd` trên Linux.

---

### F06 — P3 — `tuan-thu-trinh-bay-dac-ta`
- **Chỗ trong đặc tả:** `IN/r1.md:10`, `IN/r1.md:152`, `IN/r1.md:195`, `IN/r1.md:211`.
- **Cơ chế hỏng:** Ba thiếu sót trình bày nhỏ theo `soan-spec` L5/L7 và `ADR-0067`:
  1. `IN/r1.md:211` (§8 `luat_dung`) chỉ viết `E2: vượt mức ở §7.`, thiếu phần `ADR-0067` bắt mang theo khi hỏi E2 (*"mức đã dùng, còn thiếu bao nhiêu, để làm gì"*) như `soan-spec` L7 yêu cầu (đối chiếu `IN/r3-1902.md:607`).
  2. `IN/r1.md:10` ghi `đo 25-12-2026` thiếu giờ UTC `HH:MMZ` (khác với §1.2 đã ghi giờ đầy đủ); `IN/r1.md:195` viết tắt `doctrine-scan` thay vì lệnh đầy đủ `python .claude/dev/packet_loop.py doctrine-scan --root .`.
  3. `IN/r1.md:152` (§4 `Thứ tự`) có nêu trùng `supervisor.rs` với #1875 nhưng chưa nhắc trùng tệp `references/devtunnel.md` với packet tài liệu kế nhiệm `dkmt-hostd-ghi-trang-thai-tai-lieu` nêu ở `IN/r3-1902.md` §4 (hai packet không thể giữ lease cùng lúc).
- **Bằng chứng `tệp:dòng`:**
  - `IN/r1.md:10`, `IN/r1.md:152`, `IN/r1.md:195`, `IN/r1.md:211`
  - `.claude/skills/soan-spec/SKILL.md` (L5, L7)
  - `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:30`
- **Đề xuất vá cả lớp:** Bổ sung cụm bắt buộc của E2 ở §8, giờ UTC ở dòng `review_class`, lệnh `doctrine-scan` đầy đủ ở §6 và một câu về thứ tự với `dkmt-hostd-ghi-trang-thai-lieu` ở §4.

---

## Đã kiểm và sạch

- **`canh-qua-thua` (cả lớp):**
  - `scripts/devtunnel-host.ps1:887` hiện dùng `/SC HOURLY /MO 6`, `scripts/devtunnel-host.ps1:906` hiện dùng `IntervalH = 6`; không tệp Rust/Python/JS/PS1 nào khác đọc `IntervalH`.
  - `scripts/devtunnel-host.ps1:893-899` giữ nguyên thiết lập pin (`-AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable`), phù hợp §2.4.
  - `references/devtunnel.md:155` đúng câu `mỗi 6 giờ`; `references/setup.md` và `SKILL.md` không còn con số 6 giờ hay `IntervalH`.
  - Loại bỏ `conhost.exe --headless` vì đổi mã thoát 7 thành 0 là đúng §1.2.
- **Tương thích router và `fileguard.rs` với §2.3:**
  - `dkmt-router/src/router.rs:463-474`, `dc-router.py:2106-2116` đọc `mcpReady === true` và trả `Degraded (MCP not ready)` khi `false`.
  - `dkmt-router/src/router.rs:1165`, `dc-router.py:2462`, `dkmt-router/src/mcp_stdio.rs:335` đều nhận `executed: false` với `stage: "bridge_init"` và chuyển dự phòng hợp lệ mà không phải sửa router.
  - `http_server.rs:409-415` (`health_payload`), `http_server.rs:367-370` (`list_devices`), `http_server.rs:312-322` (`initialize`/`tools/list`) đều tương thích khi tách hai câu hỏi ở `ensure_ready` và `wait_for_ready_with_timeout`.
  - `http_server.rs:506` (`shut_down`) và `fileguard.rs:677-695` (`free_stuck_files`) đều dừng an toàn khi `list_sessions` lỗi lúc DC im; `retire` gửi `settled` sau `st.child.wait()` (`bridge.rs:535-537` trong phần `retire`) nên không mở khoá tệp sớm.
  - Câu trả lời `ping` có `id` không nằm trong `pending.waiting` hay `pending.late` được `handle_child_line` bỏ qua đúng như §2.2.
  - Số học ngưỡng nhịp §2.2: `im = 3` tương ứng 45–60 s (lớn hơn 4,079 s đo trên Windows hơn 10 lần); `hỏng = 40` tương ứng ~10 phút.
  - `--force` ở §2.1 giữ nguyên nghĩa ngắt lệnh khi có DC mới, không mâu thuẫn `IN/r3-1902.md` §0.2 mục 3.
  - Không có mâu thuẫn hành vi với `IN/r2-1900.md` (nhịp 15 s / 45 s không chạm các ca 2 s hay `SLOW_MS = 60 s` khi `cfg(test)` không rút ngắn nhịp).
- **Trình bày chuẩn ở `tuan-thu-trinh-bay-dac-ta`:**
  - Ba dòng khai đầu tệp (`IN/r1.md:1-3`) khớp chính xác `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, và `tran_dung_som: ADR-0069` (không thêm dòng `ADR-0052`).
  - Đủ mọi mục bắt buộc của `soan-spec` §4; `write_set` có đúng 10 đường dẫn tường minh, không wildcard, khớp M1–M4 (L2); `nang_tran` đủ 4 trường với `tran_cu: 6 tệp, 450 dòng thêm` đúng `ADR-0053`; `pham_vi_e` khai đúng E4 và không E5; `hinh_dang_ke_thua` đúng `khong_ap_dung` (L4); không có ngân sách mềm (L7).

## Không đo được

- Băm SHA-256 thực tế của `IN/r1.md` (phiên chỉ đọc tệp, không chạy `sha256sum`).
- Mọi số đo trên máy thật trong §1.2 (DC 0.3.9 trên Linux; thời gian khởi động và `ping` trên ASUS/Desktop; thời gian `devtunnel-host.ps1 -Action status`; thử nghiệm `conhost.exe --headless`).
- Hậu quả thực tế trên `cmd_refresh_token` khi có `DKMT_DC_ENTRY`, chưa dựng ca chạy thật (chỉ đọc mã).
- Khối `nang_tran` (§7) đang chờ chủ kho duyệt và chưa có bản thử (theo đúng đề bài, không tính là lỗi).
- Nguyên nhân gốc DC treo lúc 21:28Z 24-12-2026 và việc tác vụ canh có phải bên dừng host lúc 23:32Z hay không.
- Có tác vụ hợp lệ nào của DC giữ luồng chính quá 45 giây không; cửa sổ loé khi tác vụ canh chạy trên Windows.
- Kết quả CI `dkmt-bin.yml`, `test_dkmt.py`, `cargo test --locked`, `tl.py --selftest`, `doctrine-scan` và phép đo tay (a)/(b) trên bản ứng viên (chưa có mã).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-tu-phuc-hoi",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "badefd7367a68a24e1dbe057ec14ce27a18c9d767ca61f9bdaa818edd1d9e0c9",
  "luc": "2026-12-25T01:05:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "bao-khoe-gia",
      "muc": "P3"
    },
    {
      "id": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P2"
    },
    {
      "id": "F06",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "finding_ids": ["F01", "F02", "F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "bao-khoe-gia",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "canh-qua-thua",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": ["F05"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F06"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```
