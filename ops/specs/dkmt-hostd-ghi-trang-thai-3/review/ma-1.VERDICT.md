VERDICT: approve

- **Commit đã review:** `468b1f109f5841c35e5dbe56c24ad94e76f9dbb3` (nền: `5dd65cfa94d408c0cee009ff0f5de0e26fd385e0`), packet `dkmt-hostd-ghi-trang-thai-3` r3 (Issue #1902), lượt review mã `1`.
- **Đối tượng đã đọc (chỉ đọc):** `IN/r3.md`, `IN/verdict-dac-ta-3.md`, `IN/ma-diff.patch`, `IN/dot-bien.py`, `IN/dot-bien.json`, `IN/quet-tinh.py`, `IN/dung-dot-bien-windows.py`, `IN/chay.py`, `IN/kq-dot-bien.txt`, và trong clone kho: `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`, `http_server.rs`, `main.rs`, `bridge.rs`, `rust/common/osutil.rs`, `bin/SHA256SUMS`, `scripts/build-release.sh`, `.github/workflows/dkmt-bin.yml`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`, `docs/adr/0069-dung-som-vong-va.md`.
- **Lý do `approve`:** Không có finding P0, P1, P2 mở. Hai finding `F01` và `F02` đều ở mức P3 gia cố/cạnh biên.

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi lệnh chỉ ghi, tắt hay mở khi danh tính đủ 4 phần (`on_disk`, `direct`, `tunnel_id`, `port`) trên đĩa vẫn khớp mốc cuối cùng và chỉ đổi đúng trường của nó | 12 lời gọi `.check(` ở `supervisor.rs` + `prepare_state`, `refuse_running`, `prepare_write`, `put_token`, `store_url`, `store_token`, `kept_mode`, `start`, `stop`, `refresh_token`, `claim_host`, `tunnel_round`, `token_round` | — | `dong` | `null` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi lần ghi giữ `FileLock` (20s > 15s bỏ quên), đọc lại dưới khoá, ghi tệp tạm rỗng đã đặt quyền (0600 Unix / `icacls` Windows), `sync_all`, kiểm `locks_intact` ngay trước mỗi `fs::rename` (thử lại 15×30ms trên Windows), dọn tệp tạm khi lỗi | `osutil.rs:21,99-116`, `supervisor.rs:33,107-209,346-396` (8 nơi gọi `update_host_state`, `read_state`, `load_host_state`, `write_state`, `user_sid`, `grant_only_us`) | `F02` | `mo` | `P3` |
| `dung-host-truoc-khi-doi` | Dừng cầu nối trước khi đổi/tắt tunnel; host từ chối thì tệp nguyên byte và kênh cũ còn chạy; hạn chờ thoát 21s; nhận diện tiến trình đang thoát (Windows) và zombie (Linux) | `supervisor.rs:37-42,687-822,1238-1275,1385-1409`, `http_server.rs:25,30,695-715`, `bridge.rs:1024` | — | `dong` | `null` |
| `goi-ngoai-va-loi-bi-nuot` | Gọi `devtunnel`, `whoami`, `icacls`, mạng không giữ khoá trái §2.1, có hạn chờ, lỗi tới người dùng, không lộ token/secret/`url` | `supervisor.rs:119,153,244,347-396,647,769-780,828,920-940,1212-1220,1607-1637`, `osutil.rs:251-257` | — | `dong` | `null` |
| `tuong-thich-nguoc` | Tệp trạng thái bản cũ, thiếu trường, hỏng, UTF-8 BOM, `port: 0`; lệnh/cờ cũ giữ chữ ký và đầu ra; host cũ trả 404 vẫn giữ nguyên tệp | `supervisor.rs:47-81,100-122,791-822,1238-1244,1385-1470`, `main.rs:1-242`, `http_server.rs:695-709` | — | `dong` | `null` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Ca G1–G21 cô lập, đỏ đúng lý do, không chập chờn/rò tiến trình; công cụ đột biến, quét tĩnh và `chay.py` không báo đạt oan | Toàn bộ `g1`–`g21` trong `supervisor.rs`, `IN/chay.py` (114 dòng), `IN/dot-bien.py` (97 dòng), `IN/dot-bien.json` (257 đột biến), `IN/quet-tinh.py` (55 dòng), `IN/dung-dot-bien-windows.py` (25 dòng), `IN/kq-dot-bien.txt` (258 dòng) | `F01` | `mo` | `P3` |
| `pham-vi-va-trinh-bay` | Đúng 7 tệp của `write_set` (§3), giữ nguyên #1913, chú thích và thông báo khớp mã | `IN/ma-diff.patch` (3 tệp nguồn Rust), `supervisor.rs:33-42,74,345,722-724,747-748,783-788,813-817,1071-1073,1170-1174,1412`, `bin/SHA256SUMS`, `docs/adr/0069-dung-som-vong-va.md` | — | `dong` | `null` |

## Chi tiết finding

### F01 — P3 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Tệp:dòng:** `IN/chay.py:19-20,25,33-35,40,45-46,105,113-114`; `IN/dot-bien.py:51`; `IN/quet-tinh.py:17,21`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs` (hàm `g21_waits_for_the_end_of_the_host`).
- **Cơ chế hỏng (mức gia cố — không sinh đạt oan khi chạy `cargo test` / `chay.py` bình thường theo đúng §6.7):**
  1. `IN/chay.py` giữ đủ các khoảng hở P3 đã ghi nhận ở `IN/verdict-dac-ta-3.md` F01: (a) `luot <= 0` không bị từ chối (`IN/chay.py:35,114`: chạy 0 lượt vẫn ghi `ĐẠT`, thoát `0`); (b) kiểm băm `sha256` bằng `assert` (`IN/chay.py:113`, bị bỏ qua dưới `python -O`); (c) không đếm số dòng `test result:` đúng bằng 1 (`IN/chay.py:40,45-46` chỉ giữ dòng không rỗng cuối cùng); (d) chỉ so số lượng ca đạt với `so_ca[ten]`, chưa đối chiếu tập tên ca `ok` với `<crate>.list`; (e) `kq.write_text(...)` (`IN/chay.py:19-20`) chưa ghi nguyên tử, `hong()` (`IN/chay.py:25`) thiếu `flush=True`, `--list` lỗi (`IN/chay.py:33-34`) vẫn chạy hết `luot` vòng, và `tu_kiem()` (`IN/chay.py:105`) giết `chay.py` mà chưa dọn tiến trình con `GIA` (`time.sleep(60)`).
  2. `IN/dot-bien.py:51` chỉ kiểm `ma.count(cu) != 1` cho phần tử đầu (`i == 0`) của `m["thay"]`; với đột biến nhiều bước (`i >= 1`), mẫu khớp nhiều hơn 1 chỗ sẽ âm thầm thay vị trí đầu tiên.
  3. `IN/quet-tinh.py:17,21` đếm số dòng khớp (`sum(bool(re.search(m, d)) for d in dong)`) thay vì tổng số lần xuất hiện (hai lời gọi cùng một dòng chỉ đếm 1), và phép kiểm `locks_intact(` trong cửa sổ 3 dòng trước `fs::rename(` không loại trừ chú thích. (Chú thích thêm: bản thật hiện tại vẫn khớp đúng, không có dòng gộp.)
  4. `g21_waits_for_the_end_of_the_host` mở tiến trình `node` thật với `linger = 60_000` mà không có guard `Drop` gọi `kill`: khi ca đạt thì không sót tiến trình nào (đúng §6.1), nhưng nếu assertion hoảng loạn trước `stop_bridge(..., true)` thì tiến trình `node` có thể sống tới 60 giây.
- **Bằng chứng:** `IN/chay.py:19-20,25,33-35,40,45-46,105,113-114`, `IN/dot-bien.py:51`, `IN/quet-tinh.py:17,21`, `IN/verdict-dac-ta-3.md` F01, và mã `g21_waits_for_the_end_of_the_host` trong `supervisor.rs`.
- **Đề xuất vá cả lớp:** Siết toàn bộ bộ công cụ nghiệm thu trong một chỗ:
  - `IN/chay.py`: chặn `luot < 1`, thay `assert` kiểm băm bằng `if ...: sys.exit(...)`, dừng sớm khi `--list` lỗi, đòi đúng 1 dòng `test result:` và `set(passed) == set(listed)` (không trùng tên), ghi `KET-QUA.txt` nguyên tử qua tệp tạm + `os.replace`, thêm `flush=True`, dọn tiến trình con trong `tu_kiem()`.
  - `IN/dot-bien.py`: kiểm `ma.count(cu) != 1` cho mọi `i` trong `m["thay"]`.
  - `IN/quet-tinh.py`: đếm bằng `re.findall` (bỏ chú thích hoặc chỉ kiểm dòng mã).
  - `g21`: bọc `Child` trong struct có `Drop` gọi `kill()` + `wait()`.
  - **Ca + đột biến khoá cả lớp:** thêm vào `chay.py --tu-kiem` ba chương trình giả (`luot = 0`, hai dòng `test result:`, trùng tên ca `ok` bỏ ca khác), và đột biến bỏ kiểm `so_tong == 1` / tập tên ca.

### F02 — P3 — `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Tệp:dòng:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:130-131,144-151`
- **Cơ chế hỏng:** Trong Rust `std::path::Path`, một đường dẫn tương đối chỉ có tên tệp (ví dụ `state.json`, không có dấu `/`/`\`) có `path.parent()` trả về `Some(Path::new(""))`, và `Path::new("").is_dir()` trả về `false` (còn `fs::create_dir_all("")` trả lỗi `NotFound`). Khi người dùng đứng ngay trong thư mục chứa `state.json` và gọi `dkmt-hostd stop --state-path state.json`:
  - Trạng thái đầu: `./state.json` tồn tại và ghi host đang chạy (`mcpPid: 100`, `tunnelPid: 200`, `port: 18765`).
  - Ở nền, `read_host_state("state.json")` gọi thẳng `fs::read_to_string` nên đọc được tệp và dừng cầu nối/tunnel trước khi chạm `create_dir_all("")`.
  - Ở ứng viên, `read_state` (`supervisor.rs:130-131`) thấy `!path.parent().is_some_and(|p| p.is_dir())` là `true` nên trả `Ok(None)` mà không mở tệp; `stop` trả thoát `0` với `McpPid: 0` trong khi host vẫn chạy. `update_host_state` (`supervisor.rs:144-151`) gặp cùng lỗi với `create = false` (báo missing) và `create = true` (`create_dir_all("")` lỗi).
  - Xếp P3 (không phải P2) vì đường dẫn mặc định và các script đều truyền đường dẫn đầy đủ, và ở nền `start` vốn đã lỗi ở `create_dir_all("")` với tên tệp trần nên không phải đường chạy thông thường.
- **Bằng chứng:** `supervisor.rs:130-131` (`read_state`), `supervisor.rs:144-151` (`update_host_state`), so với `read_host_state` tại `supervisor.rs:100-103`.
- **Đề xuất vá cả lớp:** Thêm một hàm dùng chung `fn state_parent(path: &Path) -> Option<&Path>` quy `Some("")` về `Some(Path::new("."))`, dùng ở cả `read_state` lẫn `update_host_state` (nhánh `create` và `!create`).
  - **Ca + đột biến khoá cả lớp:** thêm một nhánh vào `g4` đổi tạm sang đường dẫn chỉ gồm tên tệp trong thư mục riêng (hoặc gọi trực tiếp `read_state`/`update_host_state` với đường dẫn không có thành phần cha), kèm đột biến bỏ phép quy `""` về `"."`.

## Đã kiểm và sạch

- **`#1913` còn nguyên:** `spawn_supervise_detached` trên Windows (`supervisor.rs:1071-1073`) giữ đúng cờ `0x0800_0000 | 0x0000_0200` (`CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`) và chú thích cấm thêm `DETACHED_PROCESS`.
- **`dieu-kien-ghi-truong-va-chuyen-trang-thai`:** Đủ 12 nơi `.check(` khớp bảng §2.3 (`supervisor.rs:1199,1212,1238,1245,1259,1285,1305,1325,1443,1566,1594,1679`); `start` dùng `known` từ `refresh-token`, so `Setup` trọn vẹn đủ 4 phần; `prepare_state` xoá `connect_token` khi và chỉ khi `tunnel_id` đổi, xoá `url` khi danh tính đổi trừ `direct -> direct`, đặt `--public-url` sau khi xoá `url`; `refuse_running` xét cả cầu nối lẫn tunnel, cả lúc `tunnel_id` trống trước `create_tunnel` lẫn khi ghi dưới khoá; `put_token` so token thô sau `prepare_state`; `refresh_token` gọi `kept_mode` trước `/health` và không bao giờ chuyển tiếp `--force`; `claim_host` dùng `kept_mode` khi đã có tệp và cấm mọi đổi danh tính; `tunnel_round` và `token_round` đọc không khoá mỗi vòng và khoá/so lại khi ghi.
- **`dung-host-truoc-khi-doi`:** `start` và `stop` dừng cầu nối trước khi tắt tunnel/ghi; bị từ chối thì lỗi ngay, tệp nguyên byte; `stop_bridge` chờ `EXIT_WAIT = 3 * (CLOSE_GRACE + LEAVE_LIMIT) = 21s` (`supervisor.rs:39,42`, khớp `bridge.rs:1024` và `http_server.rs:30`), `SHUTDOWN_ANSWER = 45s` (`supervisor.rs:37`, khớp `DRAIN_LIMIT = 30s` ở `http_server.rs:25`); câu báo từ chối (`host_stays`) nêu đúng chạy tách rời và hậu quả `--force`; câu báo quá hạn nói đúng "agreed to stop... runs no command any more"; `process_image` trên Windows hỏi đúng thứ tự `QueryFullProcessImageNameW` -> `GetExitCodeProcess` -> `WaitForSingleObject` (`supervisor.rs:711-714`) và dùng hàm thuần `image_unless_ended`; trên Linux `image_from_stat` kiểm `Z` kèm `threads > 1` tại trường 20 (chỉ số 17 sau `") "`).
- **`khoa-va-ghi-nguyen-tu-tep-trang-thai` (phần còn lại):** `osutil.rs:113` chỉ thêm `pub` cho `locks_intact`; `LOCK_WAIT = 20s > LOCK_STALE_AFTER = 15s` (`supervisor.rs:33`, `osutil.rs:21`); `lock_state` giữ nguyên thông báo lỗi của `FileLock` (kể cả `.lock.gd`); `write_state` (`supervisor.rs:167-209`) canonicalize để giữ nguyên symlink, tạo tệp tạm rỗng (`0o600` trên Unix), đặt quyền trước khi ghi nội dung và `sync_all`, kiểm `locks_intact(path)` ngay trước mỗi `fs::rename` (15 lần × 30ms trên Windows), dọn tệp tạm khi lỗi; không có `save_host_state` hay `fs::write` trong mã chính.
- **`goi-ngoai-va-loi-bi-nuot`:** `user_sid` (`whoami`, 5s) chạy trước khoá và cache qua `OnceLock`; `grant_only_us` (`icacls`, 5s) chạy trong khoá với tổng hạn ~9.4s < 15s; 5 lời gọi `run_with_timeout`, 0 `.output()`, 0 `.status()`; `load_host_state` không chép thông báo `serde_json` (chỉ báo đường dẫn, dòng, cột) và lỗi I/O chỉ báo `e.kind()`; `tunnel_round` và `token_round` đều cảnh báo ra stderr khi lỗi ghi; `push_cloud_bundle` chỉ chạy khi chính lệnh ghi token.
- **`tuong-thich-nguoc`:** `#[serde(default)]` trên `HostState`, `on_disk` có `#[serde(skip)]`, strip UTF-8 BOM, fallback `port == 0` ở `start`/`stop`/`refresh-token`, xử lý HTTP 404 từ host bản cũ, giữ nguyên chữ ký `main.rs`, `read_host_state`, `run_bridge_http_server`.
- **`pham-vi-va-trinh-bay`:** `IN/ma-diff.patch` chỉ chạm 3 tệp nguồn (`osutil.rs`, `http_server.rs`, `supervisor.rs`), chú thích và thông báo lỗi khớp mã. Đếm mẫu G18 đối chiếu tay trên `supervisor.rs` khớp `IN/quet-tinh.py` (`save_host_state`: 0, `atomic_write_private(`: 1, `read_host_state(`: 2, `\bwrite_state(`: 2, `fs::rename(`: 1, `locks_intact(`: 1, `fs::write(`: 0, `\.output()`: 0, `\.status()`: 0, `run_with_timeout(`: 5, `\bstop_tracked(`: 3, `\bstop_bridge(`: 5, `\.check(`: 12, `\bEXIT_WAIT\b`: 2).

## Không đo được

- Không chạy lệnh terminal nên không tự xác minh: băm `sha256` của `IN/r3.md`; `git diff --numstat` và trần 2200 dòng thêm; danh sách đủ 7 tệp của commit `468b1f109f5841c35e5dbe56c24ad94e76f9dbb3` và 4 tệp trong `bin/` so với `scripts/build-release.sh --check`; số cảnh báo biên dịch; chạy `cargo +1.83.0 test --locked`, `test_dkmt.py`, `IN/dot-bien.py`, `IN/quet-tinh.py`, `IN/chay.py --tu-kiem`, `dkmt-bin.yml`.
- Toàn bộ kết quả trong `IN/kq-dot-bien.txt` (`257/257`) và các số đo Linux/ASUS/DESKTOP trong `IN/r3.md` là lời khai của người viết mã, không tự kiểm chứng lại. Lưu ý: số dòng hoảng loạn trong `IN/kq-dot-bien.txt` lệch khoảng ~50–60 dòng so với `supervisor.rs` hiện tại (ví dụ `g1` dòng `2062`), do `IN/kq-dot-bien.txt` được ghi trên bản trước #1913; chưa có kết quả chạy đột biến tươi trên chính `468b1f109f5841c35e5dbe56c24ad94e76f9dbb3`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-3",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "468b1f109f5841c35e5dbe56c24ad94e76f9dbb3",
  "luc": "2026-12-25T08:05:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P3"
    },
    {
      "id": "F02",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "dung-host-truoc-khi-doi",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "goi-ngoai-va-loi-bi-nuot",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tuong-thich-nguoc",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "pham-vi-va-trinh-bay",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: approve
