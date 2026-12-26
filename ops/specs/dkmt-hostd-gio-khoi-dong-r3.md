tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-gio-khoi-dong r3 — Ghi giờ khởi động kèm PID, lệch giờ thì không tắt

- `packet_id`: `dkmt-hostd-gio-khoi-dong`
- `packet_issue`: 1940
- `revision`: 3
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
- `windows`: `required`
- Nền: master `6ec7a66`. Thư mục skill ở nền giống hệt ở `93ada13`.

Đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`. **Bản thử** = `ban-thu-r3/ban-thu.patch` trong thư mục hồ sơ của packet này, áp được lên nền. **Packet trước** = `dkmt-hostd-danh-tinh-tien-trinh-3` (#1935).

## 0. Người dùng sẽ thấy gì

Chủ kho duyệt mục này cùng với băm (E3 vì đảo một quyết định cũ, E4 vì bản dựng sẽ lên máy thật).

1. Tệp trạng thái có giờ khởi động, hệ điều hành đọc được giờ của tiến trình đang mang PID ấy, và hai giờ khác nhau: mọi lệnh chạy như khi tiến trình đã ghi không còn chạy. `start`, `stop`, `refresh-token` không tắt chương trình lạ và không bị nó chặn; `status` báo `TunnelReady: false` nếu PID ấy là của `devtunnel`.
2. Một chương trình mới của `dkmt` nhận lại đúng số PID cũ trong lúc `start` đang chạy, và đã được ghi vào tệp: `start` báo lỗi và giữ nguyên bản ghi mới, như `master`; chỉ khác là báo ngay, không chờ 5 giây.
3. Mọi trường hợp khác: như `master`, trừ hai chỗ, đều cần một `devtunnel` mới tình cờ mang đúng PID cũ trong tệp mà giờ khác. Một: khi một lệnh khác đổi cấu hình đúng lúc `devtunnel` mới đang mở, thì nó bị tắt như mọi `devtunnel` không được ghi. Hai: khi host chết ngay sau khi mở `devtunnel` mới mà chưa kịp ghi, thì `devtunnel` ấy bị bỏ lại như mọi `devtunnel` chưa được ghi. `master` giữ lại (chỗ một) hay dừng được (chỗ hai) nó chỉ vì trùng số.
4. Phải `stop` rồi `start` bằng bản mới thì tệp mới có giờ khởi động.

**Đảo quyết định cũ (E3, đã có lời chủ kho).** Ngày 24-12-2026 chủ kho chọn "không rõ thì giữ nguyên và báo lỗi". Ngày 26-12-2026 chủ kho bỏ quyết định ấy cho gói này (§1). Hậu quả: khi thiếu một trong hai giờ thì xét tên chương trình như `master`, nên một `node` hay `devtunnel` khác mang đúng PID cũ vẫn có thể bị tắt nhầm.

## 1. nguon_cap_viec

Issue #1940, kế nhiệm #1935 (dừng cứng theo `ADR-0069` Q4, tách theo Q3 mục 2). Lời chủ kho ngày 26-12-2026: *"Mở các Issue kế nhiệm #1935 theo phương án rất hẹp: chỉ thêm giờ khởi động và không tắt khi lệch giờ, trình tự start/stop giữ như master. Bỏ quyết định 24-12 cho gói này. Đóng #1935, soạn đặc tả và gửi Codex review."* Đặc tả không phải lease.

Khác packet trước ở cách làm: ba bản của nó đổi trình tự `start` và `stop`, và mỗi lần đổi lại sinh lỗi mới. Bản này giữ nguyên trình tự và chỉ thêm một câu hỏi ở những chỗ đang hỏi hay tắt tiến trình.

**Khác r1:** r1 sửa PID ngay trong kết quả đọc tệp, nên phép so "tệp có bị lệnh khác ghi lại không" sai khi chương trình lạ thoát giữa hai lần đọc (G01, G02 của lượt 1). Từ r2, kết quả đọc giữ nguyên như trong tệp.

**Khác r2:** r2 chưa tính tới lúc tiến trình mới của `dkmt` nhận lại đúng PID cũ khi một lệnh đang chạy: `start` xoá mất bản ghi mới (G01 của lượt 2), và một `devtunnel` không được ghi vẫn bị coi là đã ghi khi tạm không đọc được giờ (G02 của lượt 2). r3 sửa ở hai chỗ ấy.

**r3 đã sửa một lần trước khi có verdict.** Bản r3 đầu (sha256 `d021bdaa…adba`, commit `1cf0889`) được gửi Codex lúc 10:52Z 26-12-2026. Lượt ấy bị bộ lọc nội dung của nhà cung cấp ngắt sau 378 giây, không có verdict; nó vẫn tính là một lời gọi của r3. Các phép đo reviewer đã chạy cho thấy hai điểm, nên bản này sửa cả hai: `start` từ chối cả khi bản ghi không đổi mà chỉ là chương trình lạ nhận PID cũ (nền không từ chối), và bộ ca bỏ sót các chỗ xoá nhầm giờ khỏi tệp.

## 2. Hợp đồng hành vi

### 2.1. Ghi

- Tệp trạng thái thêm hai chuỗi `mcpStartId` và `tunnelStartId`, bỏ khỏi tệp khi rỗng. Windows: `windows:<giờ tạo tiến trình, FILETIME, số thập phân>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`.
- Hai nơi đang ghi PID (`claim_host` ghi chính nó, `tunnel_round` ghi `devtunnel` vừa mở) nay ghi cả giờ của đúng PID ấy, trong cùng một lần `update_host_state`. Không đọc được giờ thì ghi giờ rỗng, kể cả khi tệp đang có giờ cũ.
- Các nơi xoá PID giữ nguyên. Giờ cũ có thể ở lại cạnh PID 0; nó vô hại vì hai nơi ghi luôn thay cả cặp.

### 2.2. Hỏi và tắt

- **Khi nào PID là của chương trình khác:** giờ ghi trong tệp khác rỗng, giờ của tiến trình đang mang PID ấy đọc được, và hai chuỗi khác nhau. Mọi trường hợp còn lại dùng PID như trong tệp.
- **Áp ở đâu:** mọi chỗ của `status_json`, `refuse_running`, `start`, `stop`, `refresh_token`, `tunnel_round` hỏi một PID trong tệp còn chạy không, tắt nó, hoặc nhờ host dừng. Ở đó, PID của chương trình khác được thay bằng 0. Giờ được đọc lại ở từng chỗ, trước khi hỏi hay tắt.
- **Không áp ở đâu:** kết quả đọc tệp, mọi phép so PID để biết tệp có bị ghi lại không, và PID in trong thông báo hay `status`. Các chỗ ấy dùng PID trong tệp như nền.
- **`start` hỏi lại trước khi xoá PID.** Trong khoá, trên bản ghi vừa đọc lại: nếu PID vẫn là số của tiến trình vừa dừng, giờ ghi trong tệp đã khác giờ ghi lúc `start` dừng nó, và tiến trình của bản ghi mới còn chạy, thì `start` báo "Another command has just started a host; run this command again", không ghi gì và không mở host. Áp cho cả host và tunnel, kể cả khi bản ghi mới không có giờ. Bản ghi không đổi thì `start` xoá PID như nền.
- **Tunnel vừa mở:** giờ của `devtunnel` mới được đọc một lần khi nó mở. Nó được coi là đã ghi khi tệp ghi đúng PID của nó và giờ trong tệp rỗng hoặc bằng giờ ấy; nếu không thì tắt nó, như nền làm khi tệp ghi PID khác. Giờ rỗng nghĩa là bản ghi kiểu cũ, xử lý như nền.
- **Giờ "không đọc được"** khi: PID 0; không có tiến trình; Windows không cho mở hoặc `GetProcessTimes` lỗi; Linux đọc lỗi, hoặc dòng `stat` hay `boot_id` không còn dấu xuống dòng ở cuối.

### 2.3. Không đổi gì khác

Trong mã có sẵn chỉ đổi 20 chỗ liệt kê ở `thay.py` của bản thử; mọi dòng khác của nền còn nguyên từng byte. Thứ tự đọc, dừng, chờ, ghi, mở của các lệnh không đổi. Hai bất biến dưới đây được đo ở T1:

1. **Chương trình lạ mang PID cũ:** một lượt chạy giống lượt chạy khi tiến trình đã ghi đã hết, dù chương trình lạ thoát lúc nào.
2. **Thiếu một trong hai giờ, hoặc hai giờ bằng nhau:** một lượt chạy giống lượt chạy với bản ghi không có giờ.

Khi một tiến trình mới của `dkmt` nhận lại PID cũ giữa chừng thì theo hai luật cuối của §2.2 và giới hạn ở §4.
## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
3. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
4. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bốn tệp `bin/` do `scripts/build-release.sh` sinh, dựng một lần sau cùng.

Kích thước, `git diff --numstat` của bản thử (11:12Z 26-12-2026): tệp 1 thêm 399 dòng, xoá 28 (91 dòng thêm và 20 dòng xoá là mã sản xuất, còn lại là ca thử); tệp 2 thêm 1. PR #1924 đổi 5 dòng của `SHA256SUMS`. Cộng khoảng 405 dòng thêm và 6 tệp, trong trần của `ADR-0053`; không có khối `nang_tran`.

## 4. ngoai_pham_vi

Đều có sẵn trên nền và bản thử không làm xấu hơn. Hai mục đầu ở Issue #1941.

- **Hai lệnh `start`, `stop` chạy xen kẽ.** Gồm cả lúc tiến trình mới của `dkmt` nhận lại đúng PID cũ: `stop` vẫn xoá bản ghi mới ấy, và `tunnel_round` vẫn ghi đè nó. Hai chỗ này so PID như nền và cho cùng kết quả với nền. `start` cũng vậy khi cả bản ghi cũ lẫn bản ghi mới đều không có giờ.
- **`devtunnel` mở xong mà host chết trước khi ghi:** bị bỏ lại, như nền; phần khác nền khai ở §0 điểm 3.
- **Không rõ tiến trình đã ghi còn chạy không**, và `stop --force` xoá PID mà không chờ tiến trình hết.
- **Khe giữa lúc xét và lúc tắt.** Giờ được đọc trước mỗi lần hỏi hay tắt, nhưng vẫn có một khe. PID bị cấp lại đúng trong khe thì như nền:
  - trước khi xét tên: chương trình mới cùng tên bị coi là của `dkmt`;
  - giữa lúc xét tên và lúc hệ điều hành nhận lệnh tắt: chương trình mới bị tắt, tên gì cũng vậy;
  - sau khi đã nhờ host tự dừng (chờ trả lời tối đa `SHUTDOWN_ANSWER`, rồi chờ thoát tối đa `EXIT_WAIT`): chương trình mới cùng tên làm lệnh chờ hết `EXIT_WAIT` rồi báo lỗi; khác tên thì lệnh coi host đã thoát và chạy tiếp. Cả hai đều không tắt nó.
- **Bản ghi không có giờ:** do bản cũ ghi, do lúc ghi không đọc được giờ, hoặc do một lệnh của bản Rust cũ ghi lại tệp (bản cũ bỏ các trường nó không biết). Xét theo tên như nền.
- **Bản PowerShell:** không sửa. Khi mở host nó ghi tệp bằng đối tượng mới, không có hai trường mới (`devtunnel-host.ps1` dòng 1009, 1086); khi dừng nó đặt PID về 0. Vì vậy nó không để lại giờ cũ cạnh PID mới.
- `mcpStartFileTimeUtc` và `tunnelStartFileTimeUtc` giữ trong tệp và không dùng: đo 02:19Z 24-12-2026 trên cả hai máy, chúng mang giờ khác 0 không khớp tiến trình nào, do bản PowerShell cũ để lại.
- Cài bản mới lên hai máy: E4, việc sau merge.
- **Ca `g16_windows_permissions_and_busy_file` đỏ trên ASUS:** đỏ sẵn trên nền (danh sách quyền của tệp thừa một mục). Số đo trên ASUS chỉ để tham khảo, không dùng làm chứng cứ cổng Windows. Muốn dùng khi ca ấy còn đỏ thì phải hỏi chủ kho theo E2.

## 5. muc_tieu

1. Hai nơi ghi PID ghi kèm giờ khởi động đúng (tệp 1).
2. Khi hai giờ đều đọc được và khác nhau: không lệnh nào tắt hay chờ chương trình đang mang PID ấy, trừ khe khai ở §4 (tệp 1).
3. Ngoài trường hợp ấy, hành vi như nền (tệp 1).
4. Tài liệu đúng hành vi (tệp 2).
5. Bản dựng khớp nguồn (tệp 3 tới 6).

## 6. nghiem_thu

Đột biến Linux ở `ban-thu-r3/dot-bien.py`: mỗi cái chạy riêng trên bản sao và chỉ tính khi một trong các ca `g22` tới `g25` đỏ; bản nguyên trạng xanh trong cùng điều kiện.

L6 chỉ áp cho T4, vì các phép khác không khớp chuỗi trong tài liệu. (a) Có vế dương trên bản mới và vế âm trên nền. (b) Nối dòng trong từng đoạn rồi khớp trọn đoạn. (c) Đòi đúng một lần trong đúng một tệp. (d) Không áp: khớp trọn đoạn nên không có biến thể chữ và số. (e) Không áp: đoạn văn không khai về cổng.

| Phép đo | Mục tiêu | Nội dung | Thứ làm nó đỏ |
|---|---|---|---|
| T1a ca `g22` | 2, 3 | Mười hai lượt (`stop`, `stop --force`, `start`, `start` khi tệp chưa có URL, `start` đổi cổng có và không `--force`, `start` sang `direct`, `refresh-token` có và không `--force`, một vòng giữ tunnel, một vòng thay token, `status`), host trả lời hay không. Hai vai luôn mang hai giờ khác nhau. So nguyên câu trả lời (kể cả bản ghi `start` trả về khi thành công), mọi lời gọi ra ngoài theo thứ tự, cảnh báo, tiến trình của `dkmt` còn sống và tệp cuối. Bản ghi giữ nguyên PID thì phải giữ nguyên giờ. Bất biến 1: chương trình lạ ở host, ở tunnel, ở cả hai; bốn kiểu giờ khác (khác lần khởi động máy, khác nhịp, thêm chữ số, khác hệ điều hành); chương trình lạ thoát sau lần đọc giờ thứ 1 tới 11 (mỗi lệnh đọc nhiều nhất 8 lần). Bất biến 2: đủ 16 tổ hợp có và thiếu của bốn giờ | 74 đột biến chung cho bốn ca |
| T1b ca `g23` | 1, 2 | Hai nơi ghi, đọc JSON thô: ghi cả cặp, mỗi vai một giờ riêng; không đọc được giờ thì giờ cũ biến mất; mỗi nơi ghi không đụng cặp của vai kia. `devtunnel` mới nhận đúng PID trong tệp, đủ 8 tổ hợp (cấu hình bị đổi hay không, tệp có giờ cũ hay không, đọc được giờ mới hay không): nó hoặc được ghi hoặc bị tắt, và `stop --force` sau đó không bỏ sót nó. `stop --force` chen vào lúc đang mở tunnel: tệp vẫn PID 0, tunnel mới bị tắt | như trên |
| T1c ca `g24` | 1, 2 | Tiến trình thật qua đúng các hàm của bản chạy thật: chính tiến trình đang chạy, một `node`, và một `node` mang tên `devtunnel`. Giờ được đối chiếu bằng cách đọc khác (Windows: đồng hồ; Linux: hai tệp `/proc`); hai tiến trình mở khác lúc có giờ khác nhau; Linux: dữ liệu cụt ở mọi độ dài. Với từng tên: lệch chữ số cuối thì `stop --force` để yên, đúng giờ và thiếu giờ thì bị tắt; `TunnelReady` theo đúng ba trường hợp. Tệp chỉ ghi PID do ca mở, vai kia là 0 | như trên |
| T1d ca `g25` | 2, 3 | Trong lúc `start` dừng tiến trình cũ, hoặc ngay sau khi nó chờ xong, một tiến trình mới nhận PID. Đủ tổ hợp: host hay tunnel, cùng PID hay PID khác, có hay không `--force`, hai thời điểm; và sáu kiểu: được ghi kèm giờ, được ghi không có giờ, được ghi mà đã hết, được ghi mà đã hết và PID vào tay chương trình lạ, chương trình lạ không được ghi mà giờ đọc được, chương trình lạ không được ghi mà giờ không đọc được. Được ghi, cùng PID và còn chạy: `start` báo lỗi, không mở host, bản ghi mới còn nguyên và `stop --force` sau đó dừng được nó. Chương trình lạ không đọc được giờ mà chạy trước khi chờ xong: `start` báo lỗi như nền. Các trường hợp khác: `start` thành công và không đụng chương trình lạ | như trên |
| T2 | 3 | `kiem-giu-nguyen.py <nền> <mới>`: đổi nền theo bảng 20 chỗ của `thay.py`, rồi mọi dòng sản xuất của nền phải còn nguyên từng byte và đúng thứ tự; in ra mọi dòng thêm | sửa một dấu cách, hoặc đổi kiểu xuống dòng |
| T3 | 3 | Mọi ca có sẵn của `dkmt-hostd` vẫn đạt, không ca nào phải sửa nội dung. `g21` chỉ dời một kiểu phụ trợ ra ngoài để dùng chung; đồ giả thêm bảng giờ khởi động và kiểm đúng tên chương trình cho PID 100, 200 | ca có sẵn đỏ |
| T4 | 4 | `kiem-tai-lieu.py <đặc tả> <devtunnel.md>`: trọn đoạn văn dưới bảng có đúng một lần trong tài liệu, mọi khoảng trắng coi như một dấu cách. Nền: 0, đỏ | đổi hay bỏ chữ nào trong đoạn, hoặc chèn dòng trống |
| T5 | 5 | Ca `bin:matches_its_sums` của `test_dkmt.py`, và `build-release.sh --check` trong `dkmt-bin.yml` | sửa `rust/` mà không dựng lại; đo được trên chính bản thử |

Đoạn văn của T4:

```text doan-tai-lieu
- Tệp trạng thái ghi PID kèm giờ khởi động của host và của `devtunnel` (`mcpStartId`, `tunnelStartId`). Khi cả hai giờ đều đọc được mà khác nhau, số PID ấy đã thuộc về chương trình khác: mọi lệnh coi như tiến trình đã ghi không còn chạy và không tắt chương trình ấy. Thiếu một trong hai giờ thì chỉ xét tên chương trình như trước, nên sau khi cập nhật phải `stop` rồi `start` thì bảo vệ này mới có hiệu lực.
```

**Kết quả trên bản thử:**

- Linux, Rust 1.83 (11:14Z 26-12-2026): `cargo test` 65/65; sáu ca `g2x` chạy lặp 20/20 lượt. Đột biến chọn tay 74/74 bị bắt: mỗi chỗ trong 20 chỗ đổi được gỡ riêng, so tệp bằng PID đã xét giờ ở từng nơi, bỏ hoặc làm sai từng vế của hai luật mới ở §2.2, chỉ xét giờ một lần rồi nhớ, xoá nhầm giờ ở từng nơi ghi tệp, và các đột biến của reviewer ở lượt 1, lượt 2 còn áp dụng được. Đột biến tự động (`tu-dong.txt`): 58 cái, 44 bị bắt, 14 không dịch được, 0 sống sót. T2: 20 chỗ đổi, 1757/1757 dòng còn nguyên. T4: 1. `test_dkmt.py --only hostd:` 12/12, `--only docs:` 4/4.
- Phản chứng của reviewer chạy lại trên bản này (`phan-chung.py`): lượt 1 ở `phan-chung-r1.txt`, 5/5; lượt 2 ở `phan-chung-r2.txt`, kèm nguyên các câu kiểm của reviewer, 6/6. So với nền, các lịch lượt 2 chỉ khác ở hai điểm khai tại §0: `start` báo lỗi ngay thay vì sau 50 lần chờ, và `devtunnel` mở lúc cấu hình bị đổi thì bị tắt.
- Phản chứng của lượt bị ngắt (`phan-chung-luot-3.rs`, kết quả ở `phan-chung-r3.txt`), 5/5: trong 40 lịch `LATE`, `GAP`, `LOST` so với nền (`phan-chung-r3-nen.txt`), 34 giống hệt và 6 khác, đều là hai chỗ khai ở §0 điểm 3 (`GAP` hai lịch, `LOST` bốn lịch). Ca `rv_reread_after_exit` reviewer viết mà chưa kịp chạy, đòi 0 lần chờ; lượt không có chương trình lạ cũng chờ 8 lần, nên con số ấy được sửa thành 8.
- Windows, Desktop của chủ kho (11:19Z 26-12-2026): các ca của supervisor 27/27, ba lượt; 7/7 đột biến riêng của Windows (`dot-bien-windows.py`) bị bắt.
- Windows, ASUS của chủ kho (11:11Z 26-12-2026), chỉ để tham khảo (§4): 26/27, ba lượt, ca đỏ là `g16`; ca ấy của nền cũng đỏ trên ASUS, 3/3 lượt lúc 08:10Z. 7/7 đột biến bị bắt.

Cổng chung lúc thi công, đều `rc=0`: `cargo test --locked` của `dkmt-hostd` trên Linux và Windows (job `test` của `dkmt-bin.yml`); mười lượt liền trên máy Desktop của chủ kho; `test_dkmt.py` trên hai nền; `python scripts/tl.py --selftest`; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`.

Đo tay sau khi dựng `bin/`, trên một máy Windows, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host đang phục vụ:

1. `start`; chép tệp trạng thái sang bản lưu; tệp có `mcpStartId`; host thử trả lời `/health`.
2. Sửa `mcpStartId` trong tệp rồi `stop --force`: lệnh thành công, tệp có PID 0, và host thử **vẫn trả lời** `/health`.
3. Chép bản lưu đè lại tệp rồi `stop`: host thử hết trả lời và PID không còn trong danh sách tiến trình.
4. Xoá thư mục thử.

## 7. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2 tới Q4. Chạm trần của `ADR-0069` thì thu hẹp hoặc tách.
- Cần thêm tệp ngoài §3: soạn revision và lease mới theo PROTOCOL §3.2.
- E3: §0, đã có lời chủ kho. Chủ kho duyệt băm của đặc tả này theo cùng mã, vì §0 đảo một quyết định của chủ kho.

## 8. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển, và phép đo nào buộc phải dừng host đang phục vụ thì phải kèm lệnh, máy và cách hoàn tác. Không chạm E5. Vì chạm E4 nên chủ kho duyệt băm và duyệt merge theo mã E4.

## 9. hinh_dang_ke_thua

Đếm lúc 11:25Z 26-12-2026 từ `review/verdict_lop/dac_ta-1.json` và `dac_ta-2.json` của packet này và ba tệp cùng loại của packet trước. Lượt bị ngắt không có verdict nên không tính là một lần xuất hiện. Theo `ADR-0069` Q3, lớp đã xuất hiện từ hai lần ở packet trước được mang sang là hai.

| `class_slug` | Mang sang | Lượt 1 | Lượt 2 | Tổng |
|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 2 | G04, G05, G06 | G04 | 4 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 | G02 | G02 | 4 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 2 | G07 | G07 | 4 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 2 | G01 | G01 | 4 |
| `tat-nham-tien-trinh` | 2 | G03 | đã đóng | 3 |

Mục sổ `xet_lai_cach_lam`: lượt 1 https://github.com/ducthangho/tra-luat/issues/1940#issuecomment-8090577656, lượt 2 https://github.com/ducthangho/tra-luat/issues/1940#issuecomment-8091080349

## 10. chua_do_duoc

- Chưa có báo cáo tắt nhầm trên máy thật; lỗi suy từ đọc mã.
- PID bị cấp lại thật sự: ca dùng giờ sai cho một tiến trình thật để thay.
- `GetProcessTimes` lỗi trên handle đã mở: không dựng được; đột biến `khong_doc_gio` cho kết quả rỗng thay cho nó.
- Giờ tạo tiến trình của Windows sau khi đồng hồ máy bị chỉnh: chưa đo. Nếu Windows đổi giá trị ấy thì host còn chạy sẽ bị coi là đã hết.
