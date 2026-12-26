tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-2 r3 — Chỉ tắt tiến trình khi nó đúng là tiến trình đã ghi

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-2`
- `packet_issue`: 1875
- `revision`: 3
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
- `windows`: `required`
- Nền: master `93ada13`. Skill này không đổi từ `c404dd5c` tới đó (đo 05:09Z 26-12-2026).

Đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`. **Host** = `dkmt-hostd supervise`. **Bản thử** = `ban-thu.patch` đi cùng đặc tả này, áp được lên nền.

## 0. Khác r2 ở đâu

r1 và r2 chia mọi tiến trình thành ba kết luận, xét theo nơi cài, tên và giờ; mỗi quy tắc phải nghiệm thu ở từng nơi dùng, nên bảng ca luôn sót một ô. Bốn lượt review của hai packet đều dừng ở cùng lớp S11. r3 đổi thiết kế chứ không vá bảng ca:

- Một câu hỏi, hai câu trả lời: tiến trình đang mang PID ấy có đúng là tiến trình đã ghi không.
- Một hàm trả lời cho cả hệ thống. PID và giờ khởi động đi cùng nhau trong một kiểu `Proc`, nên nơi nào quên truyền giờ thì không dịch được.
- Bỏ: danh sách nơi cài, kết luận "không rõ" cùng thông báo xử lý tay, bước giữ cổng riêng của `start`, việc thay host từ tệp cũ. Phần lớn các việc ấy đã có cách khác trên master: `stop_bridge` hỏi host bằng mã bí mật và chỉ tắt cứng khi có `--force`; `start` mở thử bản mới trước; `supervise` tự giữ cổng (#1902, #1907).

| Finding | Cách đóng |
|---|---|
| S11 (P2), nhánh tên đúng ở nơi lạ | Không còn: nơi cài không tham gia quyết định |
| S11, nhánh cổng bận rồi trống | Không còn: packet này không thêm bước giữ cổng |
| S11, lời khai sai về `status` và `refresh-token` | Hai nơi ấy nay dùng cùng một hàm và có ca trực tiếp (T2, g23) |

Bảy điểm của bản bàn giao 24-12: điểm 1, 5, 6 theo nền mới (§3, §6); điểm 2 (`Z` chỉ nói về luồng chính) và điểm 3 (dừng êm trước) đã có trên master và giữ nguyên; điểm 4 (`start` có tắt tunnel) là hành vi đang có, nay kèm giờ khởi động; điểm 7 là §2.4 và, cho tệp có giờ, §2.2.

### 0.1. Người dùng sẽ thấy gì

Chủ kho duyệt danh sách này cùng với băm.

1. PID cũ đã rơi vào chương trình khác: không lệnh nào tắt chương trình ấy, `start` không bị nó chặn, và `status` báo `TunnelReady: false` thay vì báo nhầm là có tunnel.
2. `stop`, kể cả `--force`: tiến trình chưa hết sau 5 giây thì lệnh báo lỗi và tệp còn giữ PID. Hiện nay lệnh báo thành công và quên PID.
3. Đổi tên tệp `.exe` trong lúc host đang chạy: `stop` và `start` vẫn nhận ra host, khi tệp trạng thái đã có giờ khởi động.
4. Phải `stop`, thay tệp, rồi `start` thì bảo vệ này mới có hiệu lực. Trước đó, tệp trạng thái cũ hoạt động như hiện nay.

## 1. nguon_cap_viec

Issue #1875, gốc là phần A của #1867. Chủ kho giao ngày 26-12-2026: *"Đóng #1871, viết lại đặc tả #1875 rồi gửi Codex review."* Đặc tả không phải lease.

Hiện trạng trên nền, đọc mã: `is_ours` chỉ so PID còn sống và tên chương trình; host chấp nhận cả `node`. Hai trường `mcpStartFileTimeUtc` và `tunnelStartFileTimeUtc` có trong tệp nhưng không nơi nào trong mã Rust gán hay so. Đo 02:19Z 24-12-2026 trên cả hai máy: hai trường ấy mang giờ khác 0 và **không khớp** tiến trình nào đang chạy, do bản PowerShell cũ để lại.

Nơi có thể tắt nhầm trên nền: `stop_tracked`, được gọi khi `--force` cho host và ở mọi lần tắt tunnel. Đường dừng êm không tắt ai, nhưng một PID bị cấp lại cho `node` làm `stop` và `start` báo lỗi vì tưởng host còn chạy.

## 2. Hợp đồng hành vi

### 2.1. Ghi gì

- Tệp trạng thái thêm `mcpStartId` và `tunnelStartId`: chuỗi, bỏ khỏi tệp khi rỗng. Windows: `windows:<giờ tạo tiến trình, FILETIME, số thập phân>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`.
- Không dùng lại hai trường `*StartFileTimeUtc`: chúng đang chứa giờ sai (§1). Hai trường ấy giữ nguyên, không đọc, không ghi.
- PID và giờ của một vai luôn đổi cùng nhau, trong cùng một lần `update_host_state`. Có hai nơi ghi: `supervise` ghi chính nó, luồng tunnel ghi `devtunnel` vừa mở. Có hai lệnh xoá: `start` và `stop`, mỗi lệnh cho cả hai vai.
- Lệnh xoá chỉ xoá khi trên đĩa vẫn là **đúng cặp** PID và giờ mà nó vừa xử lý. Nơi khác vừa ghi cặp mới, kể cả trùng số PID, thì cặp ấy ở lại.
- Không đọc được giờ thì ghi PID với giờ rỗng, tức là như tệp cũ.

### 2.2. Đúng tiến trình đã ghi hay không

`is_ours` trả lời, theo thứ tự:

1. PID là 0, không có tiến trình, không mở được, hoặc đã kết thúc theo đúng cách nền đang nhận biết: không.
2. Có giờ đã ghi: đúng khi và chỉ khi giờ thật bằng giờ ấy. **Không xét tên.**
3. Không có giờ (tệp cũ): xét tên như nền.

Cách nhận biết "đã kết thúc" của nền giữ nguyên trên cả hai nền tảng (`image_unless_ended`, và luật `Z` kèm số luồng).

Mọi nơi đang hỏi bằng PID và tên nay hỏi bằng PID, giờ và tên, qua cùng hàm ấy: `bridge_runs`, `refuse_running`, `stop_bridge`, `stop_tracked`, `status`, `refresh-token`, luồng tunnel lúc nhận lại tunnel. Không nơi nào có quy tắc riêng.

### 2.3. Tắt

- Windows: mở một handle có thêm quyền tắt, trả lời câu hỏi ở §2.2 **trên chính handle ấy**, rồi `TerminateProcess`. Khi handle còn mở, Windows không cấp lại PID, nên không còn khe giữa lúc kiểm và lúc tắt. Không chạy `taskkill.exe` nữa.
- Linux: kiểm rồi chạy `kill -9` như nền. Khe giữa hai bước còn lại (§4).
- Không bao giờ tắt chính tiến trình đang gọi, như nền.

### 2.4. Chờ hết rồi mới quên

Vòng chờ có sẵn của `start` (50 lần, cách nhau 100 ms) thành hàm dùng chung. `stop` gọi nó sau khi dừng host và gọi lại sau khi tắt tunnel, có `--force` hay không.

- Host chưa hết: lỗi có PID; tệp nguyên từng byte, tunnel không bị đụng.
- Tunnel chưa hết: lỗi có PID; phần host đã xong vẫn được ghi, cặp của tunnel còn nguyên.
- Chạy lại cùng lệnh sau khi tiến trình đã hết: thành công.

Mọi trình tự khác của `start`, `stop`, `refresh-token`, `supervise` giữ như nền.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
3. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
4. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bốn tệp `bin/` do `scripts/build-release.sh` sinh, dựng một lần sau cùng.

Kích thước, `git diff --numstat` của bản thử (05:16Z 26-12-2026): tệp 1 thêm 343 dòng, xoá 111; tệp 2 thêm 1. PR #1924 đổi 5 dòng của `SHA256SUMS`. Tổng khoảng 349 dòng thêm và 6 tệp, trong trần của `ADR-0053`; không cần `nang_tran`.

## 4. ngoai_pham_vi

- **Khe trên Linux** giữa lúc kiểm và lúc `kill -9`. Có từ trước; host của chủ kho chạy trên Windows.
- **Tệp cũ chưa có giờ** vẫn xét theo tên, tức vẫn có thể tắt nhầm một `node` hay `devtunnel` khác, tới khi host và tunnel được mở lại bằng bản mới. Chọn vậy để bản mới dừng được host cũ lúc cập nhật; §0.1 mục 4 nêu cho người dùng.
- **Tunnel vừa mở mà chưa kịp ghi PID** khi host bị tắt cứng đúng lúc ấy: không lệnh nào thấy nó. Có từ trước.
- **Tiến trình của ta mà không mở được**, ví dụ host chạy bằng quyền quản trị còn lệnh thì không: coi là không chạy, như nền.
- Bản PowerShell: không sửa. Khi bị ép chạy, nó ghi tệp bằng đối tượng mới nên không để lại giờ khởi động cạnh PID mới (`devtunnel-host.ps1` dòng 1009, 1086); `stop` của nó chỉ đặt PID về 0.
- Cài bản mới lên hai máy: E4, việc sau merge.
- Phần B của #1867.

## 5. muc_tieu

1. Tệp có giờ khởi động: không tắt, không chờ, không bị chặn bởi một tiến trình không phải tiến trình đã ghi (tệp 1).
2. Vẫn dừng được host và tunnel của mình, kể cả từ tệp cũ và sau khi đổi tên `.exe` (tệp 1).
3. Không quên một tiến trình còn chạy (tệp 1).
4. Tài liệu đúng hành vi (tệp 2) và bản dựng khớp nguồn (tệp 3 tới 6).

## 6. nghiem_thu

Ba ca mới đã viết trong bản thử, nằm trong `mod tests` của supervisor. Đột biến ở `dot-bien.py`, mỗi cái chạy riêng trên bản sao, và chỉ tính khi đúng ca ghi ở đây đỏ.

| Ca | Mục tiêu | Phép đo | Đột biến làm nó đỏ |
|---|---|---|---|
| T1 `g22` | 1, 2 | Tiến trình `node` thật, lặp cho `kill` và cho `stop_bridge --force`. Giờ đọc được đúng dạng và đúng giá trị. Cùng PID với giờ của một tiến trình khác: không chạy, `stop_bridge` êm trả thành công mà không hỏi cổng, lệnh tắt không làm nó chết. Không có giờ: tên quyết định. Có giờ: tên không quyết định. Đúng cặp: tắt được, và nhận ra là đã hết khi cha chưa thu hồi | 9 cái Linux, 7 cái Windows |
| T2 `g23` | 1, 2 | Máy giả. Hai nơi ghi cho đúng cặp; đúng hai tên trường; giờ rỗng thì không có trường. `stop`, và `start` khi đổi cổng, mỗi lệnh với tệp mới và tệp cũ: tắt được và xoá cả cặp; cặp khác trùng PID ghi trong lúc tắt thì ở lại. Hai PID sang chương trình khác: không tắt gì, không mở thử, `start` vẫn sinh một host. `status`, `refresh-token`, luồng tunnel: đúng với cặp khớp và tệp cũ, sai với cặp lệch | 25 cái |
| T3 `g24` | 3 | `stop` có và không có `--force`, tệp mới và tệp cũ, host hoặc tunnel không chịu hết: đúng ba gạch đầu dòng của §2.4 | 4 cái |
| T4 `g21`, `g6` (đã có) | 2, 3 | Dữ liệu `stat` có trường 22 riêng; `start` vẫn chờ | 2 cái |
| T5 | 4 | `dkmt-bin.yml` so `bin/` với nguồn; người review đọc dòng thêm ở `devtunnel.md` | sửa `rust/` mà không dựng lại |

Đếm: 40 đột biến Linux (9 + 25 + 4 + 2), 7 đột biến Windows. Đơn vị là đột biến, không phải phép so.

**Kết quả trên bản thử, Linux, Rust 1.83 (26-12-2026):** `cargo test` 64/64; riêng các ca của supervisor 25/25, mười lượt liền; 40/40 đột biến bị đúng ca bắt (05:12Z tới 05:19Z); `test_dkmt.py` 2071/2072, ca đỏ là `bin:matches_its_sums` vì bản thử chưa dựng lại `bin/`. Bản Windows dịch được, không cảnh báo (05:13Z).

**Windows:** chưa đo hành vi lúc gửi review (05:20Z): một máy tắt, một máy đang bận việc khác. Ba ca mới và bảy đột biến Windows phải đạt trên máy thật trước khi gửi review mã; CI Windows chạy cùng các ca.

Cổng chung, đều `rc=0`: `cargo test --locked` của `dkmt-hostd` trên Linux và Windows (job `test` của `dkmt-bin.yml`); mười lượt liền trên một máy Windows của chủ kho; `test_dkmt.py` trên hai nền; `python scripts/tl.py --selftest`; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`.

Đo tay sau khi dựng `bin/`, trên một máy Windows, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host đang phục vụ: `start`, tệp có `mcpStartId`; sửa giờ trong tệp rồi `stop --force`: host thử còn sống; trả lại giờ đúng rồi `stop`: host thử hết.

## 7. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2 tới Q4. Chạm trần của `ADR-0069` thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: soạn revision và lease mới theo PROTOCOL §3.2.
- E4: phép đo buộc phải dừng host đang phục vụ; kèm lệnh, máy và cách hoàn tác.

## 8. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 9. hinh_dang_ke_thua

Theo `ADR-0069` Q3 mục 2, mỗi lớp từ packet #1867 tính là hai lần. Đếm ở `review/verdict_lop/` của packet này.

| `class_slug` | Mang theo | Ở packet này | Cộng |
|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 2 | 2 (r1 lượt 1, r2 lượt 2) | 4 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 2 | 0 | 2 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 | 0 | 2 |

Lớp đầu xuất hiện thêm một lần là dừng cứng: tách, không soạn bản vá tiếp.

## 10. chua_do_duoc

- Chưa có báo cáo tắt nhầm trên máy thật; lỗi suy từ đọc mã.
- Kiểm và tắt trên cùng một handle (Windows): ca chỉ chứng minh có kiểm. Việc cùng handle do cấu trúc mã bảo đảm (`Process::look` và `Process::end` là hai hàm của một giá trị), người review đọc.
- Trường hợp không đọc được giờ khởi động của chính mình: không dựng được, chỉ đọc mã.
- PID bị cấp lại thật sự: ca dùng giờ của một tiến trình khác để thay.
