tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-3 r1 — Chỉ tắt tiến trình đã ghi, không rõ thì giữ nguyên

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-3`
- `packet_issue`: 1935
- `revision`: 1
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
- `windows`: `required`
- Nền: master `93ada13`.

Đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`. **Host** = `dkmt-hostd supervise`. **Bản thử** = `ban-thu-r1/ban-thu.patch` trong thư mục hồ sơ của packet này, áp được lên nền. **Packet trước** = `dkmt-hostd-danh-tinh-tien-trinh-2` (#1875).

## 0. Khác packet trước ở đâu

Packet trước dừng cứng ở r3. Phần giữ lại: PID đi cùng giờ khởi động trong một kiểu `Proc`, một hàm trả lời cho cả hệ thống, tắt trên chính handle vừa kiểm. Phần đổi, theo từng finding của lượt 3:

| Finding | Cách đóng |
|---|---|
| S16 (P1) không đọc được giờ bị coi là đã hết | Hàm trả lời có kết quả thứ ba, `Err`, nghĩa là không rõ. Kiểu trả về là `Result`, nên nơi gọi nào cũng phải xử lý. §2.2, §2.5 |
| S17 (P1) hai lệnh `stop` xen kẽ | Tách khỏi packet này (§4). Đường ấy có sẵn trên master và bản thử không đổi nó |
| S11 (P2) 13 đột biến lọt, ca chạy lại dựng sai, đo tay thiếu PID | 13 đột biến ấy nằm trong bộ đột biến, đều có ca bắt; `g24` nay cho tiến trình tự hết trước lần chạy lại; đo tay viết lại (§6) |
| S15 (P2) lời hứa 5 giây | Thời hạn ghi riêng cho từng cách dừng (§2.4), cả trong tài liệu |
| S18 (P2) đảo quyết định của chủ kho | Quyết định ấy được khôi phục (§0.2) |
| S19 (P3) | Số lượt và mô tả PowerShell viết lại (§4, §9) |

### 0.1. Người dùng sẽ thấy gì

Chủ kho duyệt danh sách này cùng với băm.

1. PID cũ đã rơi vào chương trình khác: không lệnh nào tắt chương trình ấy, `start` không bị nó chặn, và `status` báo `TunnelReady: false`.
2. Không rõ PID đã ghi có còn là host hay tunnel của ta: `start`, `stop`, `refresh-token` báo lỗi, tệp giữ nguyên PID, không mở thêm host hay tunnel. `status` báo `TunnelReady: null`. Thông báo nói cách xử lý: chạy lại; vẫn vậy thì tự xem tiến trình và, nếu không phải của mình, đặt PID trong tệp về 0.
3. `stop`, kể cả `--force`: tiến trình chưa hết trong thời hạn ở §2.4 thì lệnh báo lỗi và tệp còn giữ PID. Hiện nay lệnh báo thành công và quên PID.
4. Đổi tên tệp `.exe` trong lúc host đang chạy: vẫn nhận ra host, khi tệp đã có giờ khởi động.
5. Phải `stop`, thay tệp, rồi `start` thì bảo vệ này mới có hiệu lực.

### 0.2. Hai quyết định của chủ kho

- **Giữ:** quyết định ngày 24-12-2026, ghi ở r2 §1 của packet trước: khi không rõ thì giữ nguyên và báo lỗi. Áp cho cả host lẫn tunnel.
- **E3, xin duyệt cùng băm:** r2 còn coi là không rõ khi tệp cũ chưa có giờ và chương trình đúng tên nằm ở nơi cài lạ. Đặc tả này bỏ nhánh ấy: tệp cũ vẫn xét theo tên như master. Hậu quả: cho tới lần mở lại đầu tiên bằng bản mới, vẫn có thể tắt nhầm một `node` hay `devtunnel` khác mang đúng PID ấy, y như hiện nay. Lý do: quy tắc nơi cài là chỗ hai lượt review của r1 và r2 không đóng được ca. Phương án khác: giữ nhánh ấy và soạn lại.

## 1. nguon_cap_viec

Issue #1935, kế nhiệm #1875, gốc là phần A của #1867. Chủ kho giao ngày 26-12-2026: *"Mở Issue kế nhiệm #1875 theo phương án gói nhỏ, đẩy nhánh ops/dkmt-hostd-danh-tinh, đóng #1875, soạn đặc tả và gửi Codex review."* Đặc tả không phải lease.

Hiện trạng trên nền, đọc mã: `is_ours` chỉ so PID còn sống và tên chương trình; host chấp nhận cả `node`; không mở được hay không đọc được tiến trình thì coi là đã hết. Hai trường `mcpStartFileTimeUtc` và `tunnelStartFileTimeUtc` có trong tệp nhưng không nơi nào trong mã Rust gán hay so. Đo 02:19Z 24-12-2026 trên cả hai máy: hai trường ấy mang giờ khác 0 và không khớp tiến trình nào đang chạy, do bản PowerShell cũ để lại.

## 2. Hợp đồng hành vi

### 2.1. Ghi gì

- Tệp trạng thái thêm `mcpStartId` và `tunnelStartId`: chuỗi, bỏ khỏi tệp khi rỗng. Windows: `windows:<giờ tạo tiến trình, FILETIME, số thập phân>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`.
- Hai trường `*StartFileTimeUtc` giữ nguyên trong tệp và không dùng để nhận diện.
- PID và giờ của một vai luôn đổi cùng nhau, trong cùng một lần `update_host_state`. Hai nơi ghi: `supervise` ghi chính nó, luồng tunnel ghi `devtunnel` vừa mở. Hai lệnh xoá: `start` và `stop`, mỗi lệnh cho cả hai vai.
- Lệnh xoá chỉ xoá khi trên đĩa vẫn là đúng cặp PID và giờ mà nó vừa xử lý. Cặp mới do nơi khác ghi, kể cả trùng số PID, thì ở lại.
- Lúc ghi mà không đọc được giờ thì ghi PID với giờ rỗng, tức là như tệp cũ.

### 2.2. Có phải tiến trình đã ghi không

Ba câu trả lời: phải, không phải, không rõ. Xét theo thứ tự:

1. **Không phải:** PID là 0; không có tiến trình (Windows mã 87, Linux `ENOENT` hoặc `ESRCH`); hoặc đã kết thúc theo cách nền đang nhận biết (`WaitForSingleObject` rồi mã thoát, và luật `Z` kèm số luồng).
2. **Windows không cho mở tiến trình:** tra tên trong bảng tiến trình (`CreateToolhelp32Snapshot`). Có tên và tên không thuộc vai ấy thì không phải; đúng tên, hoặc không tra được tên, thì không rõ. Bước này cần vì sau khi máy khởi động lại, một PID nhỏ thường rơi vào tiến trình hệ thống, mà loại ấy không mở được.
3. **Không rõ:** Windows không cho biết tiến trình đã hết chưa; Linux đọc `stat` lỗi vì lý do khác bước 1.
4. Tệp không có giờ: xét tên như nền.
5. Tệp có giờ mà không đọc được giờ thật: không rõ.
6. Tệp có giờ: phải khi và chỉ khi hai giờ bằng nhau. Không xét tên.

Tên hợp lệ như nền: `dkmt-hostd` hoặc `node` cho host, `devtunnel` cho tunnel, bỏ đuôi `.exe`, không phân biệt hoa thường.

Mọi nơi đang hỏi bằng PID và tên nay hỏi qua hàm này: `start` (trước khi làm gì, và sau khi mở thử), `refuse_running`, `stop_bridge` (lúc đầu và trong vòng chờ), `stop_tracked`, vòng chờ chung, `status`, `refresh-token`, luồng tunnel lúc nhận lại tunnel.

### 2.3. Tắt cứng

- Windows: kiểm; mở handle có quyền tắt; kiểm lại trên chính handle ấy; `TerminateProcess`. Khi handle còn mở, Windows không cấp lại PID. Không chạy `taskkill.exe` nữa.
- Linux: kiểm rồi chạy `kill -9` như nền.
- Không bao giờ tắt chính tiến trình đang gọi, như nền.

### 2.4. Chờ hết rồi mới quên

| Việc | Thời hạn | Hết hạn thì |
|---|---|---|
| Host trả lời yêu cầu dừng êm | `SHUTDOWN_ANSWER`, như nền | lỗi, host chạy tiếp, như nền |
| Host thoát sau khi đồng ý dừng | `EXIT_WAIT` = 21 giây, như nền | lỗi có PID, như nền |
| Host thoát sau khi bị tắt cứng (`--force`) | 5 giây: 50 lần cách nhau 100 ms | lỗi có PID |
| Tunnel thoát sau khi bị tắt | 5 giây, cùng vòng chờ | lỗi có PID |

Vòng chờ 5 giây là vòng có sẵn của `start`, nay thành hàm chung và `stop` cũng gọi.

- Host chưa hết: tệp nguyên từng byte, tunnel không bị đụng.
- Tunnel chưa hết, khi `stop`: phần host đã xong vẫn được ghi, cặp của tunnel còn nguyên.
- Chạy lại cùng lệnh sau khi tiến trình đã hết: thành công.

### 2.5. Không rõ thì sao

- `start`: hỏi cả hai vai ngay sau khi đọc tệp. Vai nào không rõ thì báo lỗi khi chưa mở thử, chưa tắt, chưa ghi gì. Điều này áp dụng cả khi host đang khoẻ, vì `start` có thể phải mở tunnel mới.
- `start` và `stop` ở các lần hỏi sau (sau khi mở thử, lúc tắt, lúc chờ, lúc ghi): dừng ngay với lỗi, không sinh host. Cặp chưa xử lý xong ở lại trong tệp.
- `stop` khi tunnel không rõ: host đã dừng và được ghi là đã dừng; cặp của tunnel ở lại.
- `refresh-token`: báo lỗi.
- `supervise`: như nền, không hỏi PID cũ. Nó chỉ ghi mình vào tệp sau khi giữ được cổng, tức là khi không host nào đang phục vụ ở cổng ấy.
- `status`: `TunnelReady: null`, vẫn thành công.
- Luồng tunnel: ghi cảnh báo, không mở tunnel thứ hai, thử lại sau 5 giây.

Mọi trình tự khác của `start`, `stop`, `refresh-token`, `supervise` giữ như nền.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
3. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
4. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bốn tệp `bin/` do `scripts/build-release.sh` sinh, dựng một lần sau cùng.

Kích thước, `git diff --numstat` của bản thử (06:15Z 26-12-2026): tệp 1 thêm 586 dòng, xoá 128 (mã sản xuất 282 dòng thêm, phần còn lại là ca thử); tệp 2 thêm 1. PR #1924 đổi 5 dòng của `SHA256SUMS`.

```yaml
nang_tran:
  ai_nang: chủ kho, có hiệu lực khi duyệt băm của đặc tả này
  can_cu: "Bản thử 586+1+5 dòng thêm. Hơn nửa là ca thử, gồm ca cho 13 đột biến và nhánh không rõ mà lượt review trước đòi. Mã và ca nằm trong cùng một tệp; tách ca sang packet khác thì packet này không có răng."
  tran_cu: "6 tệp / 450 dòng thêm"
  tran_moi: "6 tệp / 620 dòng thêm"
```

## 4. ngoai_pham_vi

- **Hai lệnh chạy xen kẽ** (S17 của packet trước). `stop_bridge` êm kiểm host A rồi gửi `POST /shutdown` tới cổng của A. Nếu đúng giữa hai bước ấy một lệnh khác dừng A và mở B trên cùng cổng, B bị dừng. Có sẵn trên master, bản thử không làm khe rộng thêm; bản ghi của B ở lại trong tệp nên không bị quên. Đóng khe này phải đổi `http_server.rs`, tức thêm tệp thứ bảy. Ghi ở Issue #1935, làm sau.
- **Khe trên Linux** giữa lúc kiểm và `kill -9`. Có từ trước; host của chủ kho chạy trên Windows.
- **Tệp chưa có giờ** xét theo tên: §0.2.
- **Tunnel vừa mở mà chưa kịp ghi PID** khi host bị tắt cứng đúng lúc ấy. Có từ trước.
- Bản PowerShell: không sửa. Khi bị ép chạy, nó ghi tệp bằng đối tượng mới nên không để lại `*StartId` cạnh PID mới (`devtunnel-host.ps1` dòng 1009, 1086). `stop` của nó đặt PID và, nếu có, `*StartFileTimeUtc` về 0; `*StartId` ở lại cạnh PID 0 và vô hại vì PID 0 luôn là không phải.
- Cài bản mới lên hai máy: E4, việc sau merge.
- Phần B của #1867.

## 5. muc_tieu

1. Tệp có giờ: không tắt, không chờ, không bị chặn bởi một tiến trình không phải tiến trình đã ghi (tệp 1).
2. Vẫn dừng được host và tunnel của mình, kể cả từ tệp cũ và sau khi đổi tên `.exe` (tệp 1).
3. Không quên một tiến trình còn chạy (tệp 1).
4. Không rõ thì giữ nguyên, báo lỗi, không mở thêm (tệp 1).
5. Tài liệu đúng hành vi (tệp 2) và bản dựng khớp nguồn (tệp 3 tới 6).

## 6. nghiem_thu

Bốn ca mới nằm trong `mod tests` của supervisor. Đột biến ở `ban-thu-r1/dot-bien.py`, mỗi cái chạy riêng trên bản sao và chỉ tính khi đúng ca ghi ở đây đỏ.

| Ca | Mục tiêu | Phép đo | Đột biến Linux |
|---|---|---|---|
| T1 `g22` | 1, 2, 4 | Tiến trình `node` thật: giờ đọc được đúng giá trị; cùng PID khác giờ thì không tắt, không hỏi cổng; không giờ thì tên quyết định, có giờ thì không; đúng cặp thì tắt được. Không tắt chính tiến trình gọi. Hàm thuần: từng dòng của §2.2 | 21 |
| T2 `g23` | 1, 2 | Máy giả: hai nơi ghi, hai lệnh xoá, có và không `--force`, tệp mới và cũ; cặp mới ghi giữa chừng ở lại; hai trường giờ PowerShell giữ nguyên và không được dùng; `status`, `refresh-token`, luồng tunnel | 31 |
| T3 `g24` | 3 | `stop` có và không `--force`, tệp mới và cũ, host hoặc tunnel không chịu hết: ba gạch đầu dòng của §2.4, tổng thời gian chờ đúng 5 giây, và chạy lại sau khi tiến trình tự hết | 7 |
| T4 `g25` | 4 | Từng gạch đầu dòng của §2.5, cho cả hai vai: không rõ từ đầu, và không rõ từ giữa chừng | 10 |
| T5 `g21`, `g6` (đã có, `g21` thêm một phép) | 2, 3 | Trường 22 của `stat`; host đổi tên trong lúc dừng êm vẫn được chờ; `start` vẫn chờ | 3 |
| T6 | 5 | `dkmt-bin.yml` so `bin/` với nguồn; người review đọc dòng thêm ở `devtunnel.md` | không có |

Bốn chỗ bỏ qua kết quả không rõ không có đột biến trong bảng, vì đột biến ở đó không đổi kết quả: `start` lúc đọc lại host sau khi mở thử, `start` và `stop` lúc tắt tunnel, `refresh-token` lúc hỏi tunnel. Ở mỗi chỗ, bước ngay sau hỏi lại cùng tiến trình và báo đúng lỗi ấy (đo 06:08Z 26-12-2026: cả bốn đều qua hết ca).

**Kết quả trên bản thử, Linux, Rust 1.83 (06:15Z 26-12-2026):** `cargo test` 65/65; 72/72 đột biến bị đúng ca bắt.

**Windows, máy Desktop của chủ kho (06:11Z 26-12-2026):** các ca của supervisor 27/27, ba lượt; 9/9 đột biến riêng của Windows (`dot-bien-windows.py`) đều làm `g22` đỏ. Số đo ở `ban-thu-r1/windows-desktop.txt`.

Cổng chung lúc thi công, đều `rc=0`: `cargo test --locked` của `dkmt-hostd` trên Linux và Windows (job `test` của `dkmt-bin.yml`); mười lượt liền trên một máy Windows của chủ kho; `test_dkmt.py` trên hai nền; `python scripts/tl.py --selftest`; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`.

Đo tay sau khi dựng `bin/`, trên một máy Windows, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host đang phục vụ:

1. `start`; chép tệp trạng thái sang bản lưu; tệp có `mcpStartId`; host thử trả lời `/health`.
2. Sửa `mcpStartId` trong tệp rồi `stop --force`: lệnh thành công, tệp có PID 0, và host thử **vẫn trả lời** `/health`.
3. Chép bản lưu đè lại tệp (cả PID lẫn giờ) rồi `stop`: host thử hết trả lời và PID không còn trong danh sách tiến trình.
4. Xoá thư mục thử.

## 7. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2 tới Q4. Chạm trần của `ADR-0069` thì thu hẹp hoặc tách.
- Cần thêm tệp ngoài §3: soạn revision và lease mới theo PROTOCOL §3.2.
- E3: §0.2, mang theo hậu quả và phương án khác; chủ kho quyết khi duyệt băm.

## 8. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển, và phép đo nào buộc phải dừng host đang phục vụ thì phải kèm lệnh, máy và cách hoàn tác. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 9. hinh_dang_ke_thua

Đếm lúc 06:15Z 26-12-2026 từ `review/verdict_lop/` của packet trước (3 lượt) và số nó mang từ #1867 (4 lượt). Theo `ADR-0069` Q3 mục 2, lớp đã xuất hiện từ hai lần tính là hai.

| `class_slug` | Số ở packet trước, gồm phần mang sang | Mang vào packet này |
|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 2 + 3 = 5 | 2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 2 + 1 = 3 | 2 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 + 1 = 3 | 2 |
| `tat-nham-tien-trinh` | 1 | 1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 1 | 1 |

## 10. chua_do_duoc

- Chưa có báo cáo tắt nhầm trên máy thật; lỗi suy từ đọc mã.
- Kiểm và tắt trên cùng một handle (Windows): ca chỉ chứng minh có kiểm. Cùng handle là do cấu trúc mã (`Process::look` và `Process::end` là hai hàm của một giá trị), người review đọc.
- Tiến trình đúng tên mà Windows không cho mở: ca kiểm hàm quyết định với mã lỗi và tên cho sẵn, và kiểm việc tra tên trên máy thật; chưa dựng một `devtunnel` chạy bằng quyền khác.
- `GetProcessTimes` lỗi trên handle đã mở, và không đọc được giờ của chính mình: không dựng được.
- PID bị cấp lại thật sự: ca dùng giờ của một tiến trình khác để thay.
