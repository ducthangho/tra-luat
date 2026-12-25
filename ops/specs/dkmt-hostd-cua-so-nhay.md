tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required
---
kieu: dac_ta_packet
packet_id: dkmt-hostd-cua-so-nhay
revision: 1
packet_issue: 1913
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm
---

# dkmt-hostd-cua-so-nhay r1 — host và daemon không còn bật cửa sổ terminal trên Windows

- `executor`: `claude`, chính phiên Claude Code đang soạn đặc tả này.
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local`; model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: lời chủ kho trong phiên Claude Code ngày 25-12-2026 (UTC): "Làm #1913 trước #1902, soạn đặc tả và gửi review". Không thuộc Mission nào.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên bảy đường dẫn ở mục 6, đo 04:28Z 25-12-2026).
- `immutable_baseline`: `4646da79b9d5c237b530b7775c81a7268c7a5f09`, head của PR #1914 (#1912). Base thật là `master` sau khi PR ấy merge: ca mới dùng
  `closed_port` và `wait_until` mà #1912 thêm.

Đường dẫn trong đặc tả tính từ `.agents/skills/dieu-khien-may-tinh/`, trừ `ops/`. Số dòng tính theo nền.

## 1. Lỗi

Trên Windows, mỗi lần host mở lại hay bộ test chạy, nhiều cửa sổ terminal bật lên rồi tự đóng, có lúc vài chục cái.

## 2. Nguyên nhân

`spawn_supervise_detached` mở tiến trình `dkmt-hostd supervise` với cờ `0x0800_0000 | 0x0000_0008 | 0x0000_0200`
(`rust/dkmt-hostd/src/supervisor.rs:799`), tức `CREATE_NO_WINDOW | DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`. Có `DETACHED_PROCESS` thì Windows
bỏ qua `CREATE_NO_WINDOW`: tiến trình không có console nào. Khi nó gọi một chương trình console mà không kèm cờ ẩn, Windows cấp một console mới,
tức một cửa sổ. Hai lời gọi như thế là `whoami` (dòng 149) và `icacls.exe` (dòng 163), chạy khi ghi tệp trạng thái.

`spawn_detached` của daemon router ghép cùng ba cờ (`rust/dkmt-router/src/daemon.rs:308`). Daemon hiện gọi chương trình ngoài qua đường có cờ ẩn,
nên chưa thấy nó mở cửa sổ khi dùng thật; nó chỉ cần thêm một lời gọi thiếu cờ là mắc đúng lỗi này.

Đo trên ASUS (Windows Terminal là terminal mặc định), 25-12-2026:

| phép đo | cờ cũ | bỏ `DETACHED_PROCESS` |
|---|---|---|
| tiến trình cha mở bằng cờ ấy gọi `whoami` ba lần, lặp hai lượt | 3 cửa sổ mỗi lượt | 0 |
| `dem-cua-so.py` với 13 ca `hostd:` (04:26Z tới 04:29Z) | 28 cửa sổ | 0 |
| đóng cửa sổ đã mở host, `song-sau-khi-dong.py` (04:34Z tới 04:35Z) | host sống, `stop` rc 0 | host sống, `stop` rc 0, hai lượt |

## 3. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Tiến trình giám sát của host có một console ẩn của riêng nó; mọi chương trình console nó gọi dùng chung console ấy | `rust/dkmt-hostd/src/supervisor.rs` |
| M2 | Daemon router cũng vậy | `rust/dkmt-router/src/daemon.rs` |
| M3 | Có ca đỏ khi một trong hai mất console ẩn | `scripts/test_dkmt.py` |
| M4 | Bản dựng trong kho khớp nguồn | bốn tệp `bin/` |

Bất biến: host và daemon vẫn sống khi cửa sổ hay phiên lệnh đã mở chúng đóng lại; không kế thừa ống xuất của tiến trình cha; Linux không đổi.

## 4. Cách sửa

Bản vá thử `ops/specs/dkmt-hostd-cua-so-nhay/ban-thu.patch` (sha256
`e9c03e6aee64e3d9faaf5a4d99c12b729952f192a512d3ab00f512edfa6d7e06`), không gồm `bin/`, đã chạy được; mã của packet dựng từ nó.

| mã | sửa |
|---|---|
| S1 | Bỏ `DETACHED_PROCESS` ở hai chỗ, giữ `CREATE_NO_WINDOW` và `CREATE_NEW_PROCESS_GROUP`. Chú thích tại chỗ nói vì sao không được thêm lại. |
| S2 | Ca `daemon:far:hidden_console` và `hostd:hidden_console`, chỉ có trên Windows: hỏi Windows console của tiến trình đang chạy (`AttachConsole`), đòi có và không hiện. |
| S3 | Dựng lại `bin/` bằng `scripts/build-release.sh`, một lần, sau cùng. |

Vì sao vẫn sống khi cửa sổ cha đóng: Windows chỉ tắt những tiến trình gắn với console bị đóng. `CREATE_NO_WINDOW` cho tiến trình một console **mới**, nên nó
không gắn với console của cha, giống như trước.

Hành vi đổi: mỗi host và mỗi daemon có thêm một tiến trình `conhost.exe` ẩn đi kèm. Chương trình có cửa sổ mà người dùng tự mở qua Desktop Commander
vẫn mở như trước, vì `node` của Desktop Commander đã được mở với `CREATE_NO_WINDOW` từ trước (`rust/dkmt-hostd/src/bridge.rs:668`) và không đổi.

Không chọn: chỉ thêm cờ ẩn cho `whoami` và `icacls` (chỗ gọi thêm sau này lại mắc; #1902 đang thêm và dời chính các lời gọi ấy); chạy host qua
`conhost.exe --headless` (mất mã thoát, đã đo ở #1907).

## 5. `nghiem_thu`

"Ứng viên" là head của PR mã. Công cụ ở `ops/specs/dkmt-hostd-cua-so-nhay/`. A1 tới A3 chạy trên Windows, trong phiên đang đăng nhập.

| mã | mục tiêu | phép đo | thứ làm nó đỏ |
|---|---|---|---|
| A1 | M1 M2 | `dem-cua-so.py <scripts> hostd:` rồi `… hidden_console` với `bin/` của ứng viên: đối chứng ≥ 1, `cua so moi: 0` | `bin/` của nền: 28 và 2 |
| A2 | M3 | cùng hai lệnh: `13/13` và `2/2` | `bin/` của nền: `12/13` và `0/2`, câu `none, error 6` |
| A3 | bất biến | `song-sau-khi-dong.py` với `bin/` của ứng viên: `ĐẠT` | host mở bằng cờ `0x0000_0200`, tức gắn với console của cha: `KHÔNG ĐẠT`, `con_song: False`, hai lượt. Một lệnh `ping` gắn với cửa sổ ấy phải tắt theo, nếu không thì phép đo tự hỏng |
| A4 | M4 | job `bin` của `dkmt-bin.yml` xanh (`build-release.sh --check`) | sửa `rust/` mà không dựng lại |
| A5 | tất cả | trọn bộ `test_dkmt.py` ba lượt trên Linux và ba lượt trên Windows, mọi lượt `N/N`; CI của PR xanh cả hai nền, không chạy lại | một ca đỏ |

Không có luật miễn: một lượt đỏ là chưa đạt; tìm nguyên nhân, vá, đo lại trên head mới.

Đã đo trên bản vá thử, ASUS, 25-12-2026: A1 0 và 0 (đối chứng 1), A2 13/13 và 2/2 (04:28Z tới 04:29Z); A3 đạt hai lượt, đột biến đỏ hai lượt (04:35Z). Linux:
`bin:matches_its_sums` 1/1 và 21 ca `daemon:far:` xanh (04:31Z). A5 trọn bộ chưa đo.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs`
3. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`
4. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
5. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
7. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bản vá thử (`git diff --numstat`, 04:26Z 25-12-2026): 40 dòng thêm, 8 dòng bớt, trong đó `bin/SHA256SUMS` 5 và 5. `ai-dang-giu` lúc 04:28Z: chỉ
`scripts/test_dkmt.py` có người giữ, là lease của #1912; sáu tệp kia không ai giữ. Lease của packet này chỉ cấp sau khi #1912 merge và nhả lease.

**Thứ tự.** Sau #1912, trước #1902 rồi #1907. Hai packet ấy cùng chạm `supervisor.rs` hoặc `bin/` và đều phải dựng lại `bin/` trên kết quả của packet này.

## 7. `nang_tran`

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bốn trong bảy tệp là `bin/`, do máy sinh. Số bản dựng tính từ toàn bộ nguồn, nên sửa một dòng ở `rust/` cũng đổi cả bốn; tách ra thì CI đỏ.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 7 tệp; dòng thêm giữ 450.

## 8. `ngoai_pham_vi`

- **Cài bản mới lên hai máy:** việc riêng, hỏi chủ kho sau khi merge. Tới lúc cài, host đang chạy trên máy vẫn nháy như cũ.
- **Tác vụ theo lịch của Windows** (tác vụ canh của dkmt, tác vụ làm mới NotebookLM): mở bởi Task Scheduler, không qua đường này.
- **Cách ghi tệp trạng thái, số lần gọi `icacls`:** thuộc #1902.

## 9. `luat_dung`

- Trần và luật lớp lặp: `ADR-0069` Q2, Q3, Q4.
- Vượt `tran_moi`: dừng, E2.

## 10. `pham_vi_e` và `hinh_dang_ke_thua`

Không chạm E4: không đọc hay ghi bí mật, không đổi quyền tệp, không cài lên máy nào. Không chạm E5. Packet không thuộc Mission đã được duyệt hướng nên không
tự đóng băng: chủ kho duyệt băm theo luật L7 của skill `soan-spec`. `hinh_dang_ke_thua`: `khong_ap_dung`, không phải packet khắc phục.

## 11. `chua_do_duoc`

- **A3 cho daemon:** công cụ chỉ đo host. Daemon dùng đúng tổ hợp cờ ấy qua cùng hàm `CreateProcessW`.
- **Đăng xuất Windows:** host là tiến trình của phiên đăng nhập nên tắt theo phiên, trước và sau packet; không đo.
- **CI Windows** không đếm cửa sổ (không chắc runner có màn hình đăng nhập); ở đó chỉ có hai ca `hidden_console`.
