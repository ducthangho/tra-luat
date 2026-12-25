VERDICT: approve

- **Commit đã review:** `627a0cf4f753986bfb34d50c23719df287f52853` (nền: `5dd65cfa94d408c0cee009ff0f5de0e26fd385e0`), packet `dkmt-hostd-ghi-trang-thai-3` r3 (Issue #1902), lượt review mã `2`.
- **Đối tượng đã đọc (chỉ đọc):** `IN/verdict-ma-1.md`, `IN/va-luot-2.patch`, `IN/r3.md`, `IN/verdict-dac-ta-3.md`, `IN/ma-diff.patch`, `IN/chay.py`, `IN/dot-bien.py`, `IN/dot-bien.json`, `IN/quet-tinh.py`, `IN/dung-dot-bien-windows.py`; trong clone kho: `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`, `http_server.rs`, `main.rs`, `bridge.rs`, `rust/common/osutil.rs`, `bin/SHA256SUMS`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`, `docs/adr/0069-dung-som-vong-va.md`.
- **Lý do `approve`:** Không có finding P0, P1, P2 mở. `F02` đã đóng. `F01` được mang sang ở mức `P3` (`VÁ HỜ`) do còn sót hai chi tiết gia cố nhỏ trong `IN/chay.py` không gây đạt oan trên luồng chạy thật.

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi lệnh chỉ ghi, tắt hay mở khi danh tính đủ 4 phần (`on_disk`, `direct`, `tunnel_id`, `port`) trên đĩa vẫn khớp mốc cuối cùng và chỉ đổi đúng trường của nó | 12 lời gọi `.check(` (`supervisor.rs:1199,1213,1250,1258,1272,1301,1323,1344,1445,1572,1599,1685`) cùng `prepare_state`, `refuse_running`, `prepare_write`, `put_token`, `store_url`, `store_token`, `kept_mode`, `start`, `stop`, `refresh_token`, `claim_host`, `tunnel_round`, `token_round` | — | `dong` | `null` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi lần ghi giữ `FileLock` (20s > 15s bỏ quên), xử lý đúng đường dẫn tương đối trần, đọc lại dưới khoá, ghi tệp tạm rỗng đã đặt quyền (0600 Unix / `icacls` Windows), `sync_all`, kiểm `locks_intact` ngay trước mỗi `fs::rename` (thử lại 15×30ms trên Windows), dọn tệp tạm khi lỗi | `osutil.rs:21,28-33,100-116`, `supervisor.rs:33,108-213,350-405` (`load_host_state`, `lock_state`, `state_dir`, `read_state`, `update_host_state`, `write_state`, `user_sid`, `grant_only_us`) và `g4_who_may_create_the_file` (`supervisor.rs:2169-2191`) | — | `dong` | `null` |
| `dung-host-truoc-khi-doi` | Dừng cầu nối trước khi đổi/tắt tunnel; host từ chối thì tệp nguyên byte và kênh cũ còn chạy; hạn chờ thoát 21s; nhận diện tiến trình đang thoát (Windows) và zombie (Linux) | `supervisor.rs:37-42,690-825,1245-1285,1380-1415`, `http_server.rs:25,30,695-720`, `bridge.rs:1024` | — | `dong` | `null` |
| `goi-ngoai-va-loi-bi-nuot` | Gọi `devtunnel`, `whoami`, `icacls`, mạng không giữ khoá trái §2.1, có hạn chờ, lỗi tới người dùng, không lộ token/secret/`url` | `supervisor.rs:119,158,255,350-405,772-786,833-865,920-933,1210-1230,1595-1648`, `osutil.rs:113-116` | — | `dong` | `null` |
| `tuong-thich-nguoc` | Tệp trạng thái bản cũ, thiếu trường, hỏng, UTF-8 BOM, `port: 0`; lệnh/cờ cũ giữ chữ ký và đầu ra; host cũ trả 404 vẫn giữ nguyên tệp | `supervisor.rs:71-88,102-122,800-822,1240-1255,1378-1470`, `main.rs:1-242`, `http_server.rs:695-710` | — | `dong` | `null` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Ca G1–G21 cô lập, đỏ đúng lý do, không chập chờn/rò tiến trình; công cụ đột biến, quét tĩnh và `chay.py` không báo đạt oan | `g1`–`g21` (đặc biệt `g4` `supervisor.rs:2169-2191`, `g21` `supervisor.rs:3017-3097`), `IN/chay.py` (123 dòng), `IN/dot-bien.py` (97 dòng), `IN/dot-bien.json` (2860 dòng, 258 đột biến), `IN/quet-tinh.py` (57 dòng), `IN/dung-dot-bien-windows.py` (25 dòng) | `F01` | `mo` | `P3` |
| `pham-vi-va-trinh-bay` | Đúng 7 tệp của `write_set` (§3), giữ nguyên #1913, chú thích và thông báo khớp mã | `IN/ma-diff.patch` (3 tệp nguồn Rust), `IN/va-luot-2.patch` (1 tệp nguồn Rust), `supervisor.rs:1066-1068`, `bin/SHA256SUMS` | — | `dong` | `null` |

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | VÁ HỜ | Đã vá các lỗ hổng chính ở cả 4 tệp: `IN/chay.py` chặn `luot < 1` (`IN/chay.py:29-30,38-39`, ca `khong_luot` dòng 94,110), thay `assert` kiểm `sha256` bằng `if ...: sys.exit(...)` (`IN/chay.py:120-121`), dừng sớm khi `--list` lỗi (`IN/chay.py:38-39`), đòi đúng 1 dòng `test result:` (`IN/chay.py:45,51,57`, ca `hai_tong`), đối chiếu tập tên ca `sorted(xanh) != so_ca[ten]` (`IN/chay.py:34,45,52,57`, ca `trung_ten`), thêm `flush=True` ở `hong()` (`IN/chay.py:26`); `IN/dot-bien.py:49` kiểm `ma.count(cu) != 1 or cu == moi` cho mọi bước `i`; `IN/quet-tinh.py:17-18` bỏ chú thích `//` và đếm bằng `re.findall`; `supervisor.rs:3019-3026,3039,3048,3067,3083` bọc tiến trình `node` trong `struct Node` có `Drop` gọi `kill()` + `wait()`. Tuy nhiên còn sót hai ý gia cố đã nêu trong `F01` lượt 1: `kq.write_text(...)` tại `IN/chay.py:20-21` vẫn chưa ghi nguyên tử qua tệp tạm + `os.replace`, và `tu_kiem()` tại `IN/chay.py:103-107` chỉ giết tiến trình `chay.py` mà chưa dọn tiến trình con `GIA` (`time.sleep(60)`). |
| `F02` | `khoa-va-ghi-nguyen-tu-tep-trang-thai` | ĐÃ VÁ THẬT | `supervisor.rs:130-132` thêm `fn state_dir(path: &Path) -> Option<&Path>` quy `Some("")` về `Some(Path::new("."))`, và dùng ở cả 3 chỗ (`read_state` `supervisor.rs:136`, `update_host_state` `supervisor.rs:151,155`). Với tên tệp trần `state.json`, `fs::create_dir_all(".")` và `Path::new(".").is_dir()` hoạt động đúng; `osutil.rs:113-116` (`locks_intact`) so `l.parent() == path.parent()` (`Some("") == Some("")` khi khoá dùng `sibling(path, ".lock")` ở `osutil.rs:28-33`). Đã khoá bằng kiểm tra trong `g4_who_may_create_the_file` (`supervisor.rs:2172-2173`), đột biến `state_dir: ten tep tran khong co thu muc` ở cuối `IN/dot-bien.json` và ràng buộc tĩnh `r"\.parent\(\)": 1` cùng đột biến tương ứng tại `IN/quet-tinh.py:11,53`. |

## Chi tiết finding

### F01 — P3 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Tệp:dòng:** `IN/chay.py:20-21,103-107` (kèm lưu ý nhỏ không phải lỗi ở hiện tại: `IN/quet-tinh.py:17`).
- **Cơ chế hỏng (mức gia cố — không sinh đạt oan khi chạy bình thường):**
  1. `IN/chay.py:20-21` ghi `KET-QUA.txt` bằng `kq.write_text(...)`, tức cắt tệp về 0 byte trước khi ghi nội dung mới. Nếu tiến trình bị tắt đúng khoảnh khắc đó (mất điện / `kill` giữa hai lượt hoặc lúc chuyển trạng thái), `KET-QUA.txt` có thể bị rỗng/cắt cụt thay vì giữ nguyên câu trạng thái trước (`CHƯA ĐO` hoặc `KHÔNG ĐẠT`).
  2. `IN/chay.py:103-107` trong `tu_kiem()` giết thẳng `p` (`chay.py`) sau 4 giây với ca `treo` / `do_roi_treo` mà không giết tiến trình con `GIA` đang `time.sleep(60)`, nên có thể để lại tiến trình con sống thêm tới 60 giây sau khi `--tu-kiem` kết thúc.
  3. (Ghi chú phụ về độ bền công cụ: `IN/quet-tinh.py:17` dùng `re.sub(r"\s*//.*", "", d)` để bỏ chú thích — không xử lý `/* ... */` và sẽ cắt nhầm nếu một dòng mã vừa có `"https://..."` vừa có mẫu ở sau; hiện tại trước `mod tests {` của `supervisor.rs` không có dòng nào như vậy.)
- **Bằng chứng:** `IN/chay.py:20-21,103-107`, `IN/quet-tinh.py:17`, đối chiếu `IN/verdict-ma-1.md` F01.
- **Đề xuất vá cả lớp:** Hoàn tất hai điểm còn lại của `IN/chay.py`:
  - trong `ghi(cau)` (`IN/chay.py:20-21`), ghi vào tệp tạm cùng thư mục rồi `os.replace(tmp, kq)` (kèm `try/except` dọn tệp tạm nếu lỗi);
  - trong `tu_kiem()` (`IN/chay.py:103-107`), khởi chạy `chay.py` trong nhóm tiến trình riêng (`start_new_session=True` trên POSIX, `CREATE_NEW_PROCESS_GROUP` + job/terminate trên Windows hoặc dùng cờ dừng/thư mục tạm mà `GIA` theo dõi) để dọn luôn tiến trình con `GIA`;
  - **Ca + đột biến khoá cả lớp:** ở `tu_kiem()`, kiểm thêm `KET-QUA.txt` không rỗng và không sót PID `GIA` sau khi nhánh `treo` / `do_roi_treo` bị dừng.

## Đã kiểm và sạch

- **`#1913` còn nguyên:** `spawn_supervise_detached` trên Windows (`supervisor.rs:1066-1068`) giữ đúng cờ `0x0800_0000 | 0x0000_0200` (`CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`) kèm chú thích cấm thêm `DETACHED_PROCESS`.
- **`dieu-kien-ghi-truong-va-chuyen-trang-thai`:** Đủ 12 lời gọi `.check(` khớp bảng §2.3 (`supervisor.rs:1199,1213,1250,1258,1272,1301,1323,1344,1445,1572,1599,1685`); `known.check` đứng trước `pick_mode`; `prepare_state`, `refuse_running`, `prepare_write`, `put_token`, `store_url`, `store_token`, `kept_mode`, `start`, `stop`, `refresh_token`, `claim_host`, `tunnel_round`, `token_round` không đổi so với bản đã duyệt ở lượt 1.
- **`khoa-va-ghi-nguyen-tu-tep-trang-thai`:** Đã kiểm toàn bộ `state_dir` (`supervisor.rs:130-132`) và mọi nơi gọi (`supervisor.rs:136,151,155`), không còn `.parent()` trần nào khác trước `mod tests {`. Với tên tệp trần `state.json`, `locks_intact(path)` (`osutil.rs:113-116`) vẫn khớp `Some("") == Some("")` vì `FileLock::acquire` (`osutil.rs:60`) dùng `sibling(target, ".lock")` (`osutil.rs:28-33`). `write_state` (`supervisor.rs:173-213`) tạo tệp tạm rỗng (`0o600` trên Unix), đặt quyền trước khi ghi và `sync_all`, kiểm `locks_intact` ngay trước mỗi `fs::rename` (15×30ms trên Windows), dọn tệp tạm khi lỗi; `LOCK_WAIT = 20s > LOCK_STALE_AFTER = 15s` (`supervisor.rs:33`, `osutil.rs:21`).
- **`dung-host-truoc-khi-doi`:** `EXIT_WAIT = 3 * (CLOSE_GRACE + LEAVE_LIMIT) = 21s` (`supervisor.rs:39-42`, khớp `bridge.rs:1024` và `http_server.rs:30`), `SHUTDOWN_ANSWER = 45s` (`supervisor.rs:37`, khớp `DRAIN_LIMIT = 30s` ở `http_server.rs:25`); `process_image` Windows hỏi đúng thứ tự `QueryFullProcessImageNameW` → `GetExitCodeProcess` → `WaitForSingleObject` (`supervisor.rs:716,718,719`); Linux `image_from_stat` kiểm `Z` kèm `threads > 1` (`supervisor.rs:755-759`).
- **`goi-ngoai-va-loi-bi-nuot`:** `user_sid` chạy trước khoá và cache `OnceLock`; 5 lời gọi `run_with_timeout` (`supervisor.rs:255,359,397,785,930`), 0 `.output()`, 0 `.status()`; `load_host_state` (`supervisor.rs:108-122`) không chép chuỗi lỗi `serde_json` và chỉ báo `e.kind()` cho lỗi I/O.
- **`tuong-thich-nguoc`:** Giữ nguyên `#[serde(default)]`, `#[serde(skip)]` trên `on_disk`, strip UTF-8 BOM, fallback `port == 0`, xử lý HTTP 404 từ host cũ, giữ nguyên chữ ký `main.rs`, `read_host_state`, `run_bridge_http_server`.
- **`g21_waits_for_the_end_of_the_host` (`Node` guard):** `struct Node(std::process::Child)` (`supervisor.rs:3019-3026`) dọn sạch tiến trình con nếu bất kỳ assertion nào hoảng loạn; an toàn khi đã `try_wait()` hoặc `wait()` trước lúc `Drop` (không gây treo hay giết nhầm PID).
- **`pham-vi-va-trinh-bay`:** `IN/va-luot-2.patch` chỉ sửa `supervisor.rs`; `IN/ma-diff.patch` chỉ chạm 3 tệp nguồn (`osutil.rs`, `http_server.rs`, `supervisor.rs`); đối chiếu tay tất cả 15 mẫu của `IN/quet-tinh.py` trên `supervisor.rs` trước `mod tests {` đều khớp (`save_host_state`: 0, `atomic_write_private(`: 1, `read_host_state(`: 2, `\bwrite_state(`: 2, `fs::rename(`: 1, `locks_intact(`: 1, `fs::write(`: 0, `\.output()`: 0, `\.status()`: 0, `run_with_timeout(`: 5, `\bstop_tracked(`: 3, `\bstop_bridge(`: 5, `\.check(`: 12, `\bEXIT_WAIT\b`: 2, `\.parent\(\)`: 1).

## Không đo được

- Không chạy lệnh terminal nên không tự xác minh: băm `sha256` của `IN/r3.md`; `git diff --numstat` và trần 2200 dòng thêm; đủ 7 tệp của commit `627a0cf4f753986bfb34d50c23719df287f52853` và khớp `bin/SHA256SUMS` qua `scripts/build-release.sh --check`; số cảnh báo biên dịch; chạy `cargo +1.83.0 test --locked`, `test_dkmt.py`, `IN/dot-bien.py`, `IN/quet-tinh.py`, `IN/chay.py --tu-kiem`, `IN/dung-dot-bien-windows.py`, `dkmt-bin.yml`.
- Chưa có kết quả chạy đột biến trên chính commit ứng viên `627a0cf4f753986bfb34d50c23719df287f52853` trong `IN` (ghi nhận đính chính từ đề bài về số dòng `kq-dot-bien.txt` ở lượt 1). Các số đo trên Linux/ASUS/DESKTOP trong `IN/r3.md` là lời khai của người viết mã, không tự kiểm chứng lại.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-3",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "627a0cf4f753986bfb34d50c23719df287f52853",
  "luc": "2026-12-25T08:15:00Z",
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
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ HỜ",
      "bang_chung": "Da va chan luot<1 (IN/chay.py:29-30,38-39), bo assert kiem bam (IN/chay.py:120-121), dung som khi --list loi (IN/chay.py:38-39), dem tong==1 (IN/chay.py:45,51,57), so sorted(xanh)==so_ca[ten] (IN/chay.py:34,45,52,57), flush=True o hong() (IN/chay.py:26), kiem count(cu)!=1 cho moi i o IN/dot-bien.py:49, dem bang re.findall va bo chu thich // o IN/quet-tinh.py:17-18, va boc Child trong struct Node co Drop o supervisor.rs:3019-3026,3039. Con sot 2 y P3: kq.write_text chua nguyen tu (IN/chay.py:20-21) va tu_kiem() chua don tien trinh con GIA (IN/chay.py:103-107)."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Them state_dir (supervisor.rs:130-132) quy Some(\"\") ve Some(Path::new(\".\")), ap dung tai ca 3 noi o read_state (supervisor.rs:136) va update_host_state (supervisor.rs:151,155); locks_intact (osutil.rs:113-116) khop Some(\"\")==Some(\"\") cho ten tep tran. Khoa bang phep so trong g4_who_may_create_the_file (supervisor.rs:2172-2173), dot bien state_dir cuoi IN/dot-bien.json, va rang buoc tinh \\.parent\\(\\): 1 kem dot bien o IN/quet-tinh.py:11,53."
    }
  ]
}
```

KET_LUAN: approve
