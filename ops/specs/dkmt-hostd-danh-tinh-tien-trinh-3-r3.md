tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-3 r3 — Chỉ tắt tiến trình đã ghi, không rõ thì giữ nguyên

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-3`
- `packet_issue`: 1935
- `revision`: 3
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
- `windows`: `required`
- Nền: master `93ada13`.

Đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`. **Host** = `dkmt-hostd supervise`. **Bản thử** = `ban-thu-r3/ban-thu.patch` trong thư mục hồ sơ của packet này, áp được lên nền. **Packet trước** = `dkmt-hostd-danh-tinh-tien-trinh-2` (#1875).

## 0. Khác r2 ở đâu

Bốn lớp còn mở sau lượt 2 đã ở lần xuất hiện thứ ba hoặc thứ tư; cách làm được xét lại lần nữa, bốn mục sổ `xet_lai_cach_lam` ở Issue #1935. Điểm đổi chính về cách làm: đột biến không chỉ do người chọn nữa. `tu-dong.py` sinh đột biến trên mọi dòng mã sản xuất mới của bản thử (trừ khối riêng Windows), và mỗi cái sống sót phải có ca mới hoặc lý do vì sao nó không đổi hành vi (§6).

| Finding lượt 2 | Cách đóng |
|---|---|
| S16 (P1) `stat` bị cắt giữa trường 22, tên rỗng | §2.2 bước 3 và 4: dòng `stat` chỉ được dùng khi còn nguyên dấu xuống dòng ở cuối; tên rỗng là không đọc được tên. T1 thử mọi độ dài cắt |
| S21 (P1) `start` kiểm host trên một bản ghi, chọn tunnel từ bản ghi khác | §2.4 bước 2: một lần đọc cho cả hai việc. T5 thay host ở từng lần mở khoá tệp |
| S24 (P2) lần hỏi cuối để in kết quả | §2.5 chốt: lần hỏi ấy chỉ để trình bày, không đổi kết quả của lệnh |
| S11 (P2) chín đột biến lọt, T7 không đạt L6 | Chín đột biến vào bộ, có ca; T7 so trọn đoạn văn |
| S23 (P3) | §0.1 mục 1 |

S17 của packet #1875 vẫn tách (§4).

### 0.1. Người dùng sẽ thấy gì

Chủ kho duyệt danh sách này cùng với băm.

1. Bản ghi có giờ khởi động mà PID đã rơi vào chương trình khác: không lệnh nào tắt chương trình ấy và `start` không bị nó chặn. Khi đó là PID của tunnel thì `status` báo `TunnelReady: false`. Bản ghi không có giờ thì chưa được bảo vệ (§0.2).
2. Không rõ PID đã ghi có còn là host hay tunnel của ta: `start`, `stop`, `refresh-token` báo lỗi, tệp giữ nguyên PID, không mở thêm host hay tunnel. `status` báo `TunnelReady: null` khi vai không rõ là tunnel; nó không có trường nào cho danh tính host. Thông báo nói cách xử lý: chạy lại; vẫn vậy thì tự xem tiến trình và, nếu không phải của mình, đặt PID trong tệp về 0.
3. `stop`, kể cả `--force`: tiến trình chưa hết trong thời hạn ở §2.4 thì lệnh báo lỗi và tệp còn giữ PID. Hiện nay lệnh báo thành công và quên PID.
4. Đổi tên tệp `.exe` trong lúc host đang chạy: vẫn nhận ra host, khi tệp đã có giờ khởi động.
5. Trong lúc `stop` hay `start` đang chờ host cũ hết mà một lệnh khác mở host mới: host mới và tunnel của nó được để yên. `stop` coi như xong; `start` báo lỗi và bảo chạy lại.
6. Phải `stop`, thay tệp, rồi `start` thì bảo vệ này mới có hiệu lực.

### 0.2. Ba quyết định của chủ kho

- **Giữ:** quyết định ngày 24-12-2026, ghi ở r2 §1 của packet trước: khi không rõ thì giữ nguyên và báo lỗi. Áp cho cả host lẫn tunnel.
- **E3, xin duyệt cùng băm:** r2 còn coi là không rõ khi tệp cũ chưa có giờ và chương trình đúng tên nằm ở nơi cài lạ. Đặc tả này bỏ nhánh ấy: tệp cũ vẫn xét theo tên như master. Hậu quả: bản ghi nào không có giờ thì vẫn có thể làm tắt nhầm một `node` hay `devtunnel` khác mang đúng PID ấy, y như hiện nay. Đó là mọi tệp do bản cũ ghi, và cả bản ghi của bản mới nếu đúng lúc ghi không đọc được giờ; bản ghi ấy ở lại như vậy tới lần mở host sau. Lý do: quy tắc nơi cài là chỗ hai lượt review của r1 và r2 không đóng được ca. Phương án khác: giữ nhánh ấy và soạn lại.
- **E2, xin duyệt cùng băm:** nâng trần kích thước, khối `nang_tran` ở §3. Bản thử thêm khoảng 835 dòng, vượt trần 450 của `ADR-0053` 385 dòng. Phương án khác: bỏ bớt ca thử, tức là bỏ các đột biến mà các lượt review đòi; hoặc dừng packet. Chủ kho đã cho phép nâng trần ngày 26-12-2026 (*"Cho nâng trần và vá tiếp #1935 theo phân lớp"*); con số cụ thể có hiệu lực khi duyệt băm.

## 1. nguon_cap_viec

Issue #1935, kế nhiệm #1875, gốc là phần A của #1867. Chủ kho giao ngày 26-12-2026: *"Mở Issue kế nhiệm #1875 theo phương án gói nhỏ, đẩy nhánh ops/dkmt-hostd-danh-tinh, đóng #1875, soạn đặc tả và gửi Codex review."* Đặc tả không phải lease.

Hiện trạng trên nền, đọc mã: `is_ours` chỉ so PID còn sống và tên chương trình; host chấp nhận cả `node`; không mở được hay không đọc được tiến trình thì coi là đã hết. Hai trường `mcpStartFileTimeUtc` và `tunnelStartFileTimeUtc` có trong tệp nhưng không nơi nào trong mã Rust gán hay so. Đo 02:19Z 24-12-2026 trên cả hai máy: hai trường ấy mang giờ khác 0 và không khớp tiến trình nào đang chạy, do bản PowerShell cũ để lại.

## 2. Hợp đồng hành vi

### 2.1. Ghi gì

- Tệp trạng thái thêm `mcpStartId` và `tunnelStartId`: chuỗi, bỏ khỏi tệp khi rỗng. Windows: `windows:<giờ tạo tiến trình, FILETIME, số thập phân>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`.
- Hai trường `*StartFileTimeUtc` giữ nguyên trong tệp và không dùng để nhận diện.
- PID và giờ của một vai luôn đổi cùng nhau, trong cùng một lần `update_host_state`. Hai nơi ghi: `supervise` ghi chính nó, luồng tunnel ghi `devtunnel` vừa mở. Hai lệnh xoá: `start` và `stop`, mỗi lệnh cho cả hai vai.
- Lệnh xoá chỉ xoá khi trên đĩa vẫn là đúng cặp PID và giờ mà nó vừa xử lý. Cặp mới do nơi khác ghi, kể cả trùng số PID, thì ở lại.
- Lúc ghi mà không đọc được giờ thì ghi PID với giờ rỗng, tức là như tệp cũ, và không bổ sung về sau.

### 2.2. Có phải tiến trình đã ghi không

Ba câu trả lời: phải, không phải, không rõ. Xét theo thứ tự:

1. **Không phải:** PID là 0; không có tiến trình (Windows mã 87, Linux `ENOENT` hoặc `ESRCH`); hoặc đã kết thúc theo cách nền đang nhận biết (`WaitForSingleObject` rồi mã thoát, và luật `Z` kèm số luồng).
2. **Windows không cho mở tiến trình:** tra tên trong bảng tiến trình (`CreateToolhelp32Snapshot`). Có tên và tên không thuộc vai ấy thì không phải; đúng tên, tên rỗng, hoặc không tra được thì không rõ. Bước này cần vì sau khi máy khởi động lại, một PID nhỏ thường rơi vào tiến trình hệ thống, mà loại ấy không mở được.
3. **Không rõ:** Windows không cho biết tiến trình đã hết chưa; Linux đọc `stat` lỗi vì lý do khác bước 1, hoặc đọc được mà dòng ấy không nguyên vẹn (thiếu dấu xuống dòng ở cuối, thiếu số luồng hay trường 22).
4. Tệp không có giờ: xét tên như nền; không đọc được tên, hay tên rỗng, thì không rõ. Ngoại lệ của Windows, như nền: tiến trình đã có mã thoát mà chưa hết hẳn thì mất tên; nó tính là của mình, nên lệnh chờ nó hết.
5. Tệp có giờ mà giờ thật không đọc được, hoặc thiếu một phần (`boot_id` không đủ 36 ký tự): không rõ.
6. Tệp có giờ: phải khi và chỉ khi hai giờ bằng nhau. Không xét tên.

Tên hợp lệ như nền: `dkmt-hostd` hoặc `node` cho host, `devtunnel` cho tunnel, bỏ đuôi `.exe`, không phân biệt hoa thường.

Mọi nơi đang hỏi bằng PID và tên nay hỏi qua hàm này. `start`, `refresh-token` và phép từ chối lúc ghi tệp (`refuse_running`) hỏi cả hai vai bằng một hàm chung (`both_run`).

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

Vòng chờ 5 giây là vòng có sẵn của `start`, nay chờ từng vai một và `stop` cũng gọi.

`start` (khi phải thay host) và `stop` theo cùng thứ tự:

1. Dừng host, rồi chờ nó hết. Chưa hết hoặc không rõ: lỗi, tệp nguyên từng byte, tunnel không bị đụng.
2. Đọc lại tệp **một lần**; cả việc nhường ở bước này lẫn tunnel ở bước 3 đều lấy từ lần đọc ấy. Trong tệp là một host khác và nó đang chạy: nhường, không đụng tunnel. `stop` thành công, `start` báo lỗi. Host khác ấy đã hết thì đi tiếp như nền.
3. Tắt tunnel ghi trong bản ghi ấy, rồi chờ nó hết. `start` chỉ làm bước này khi nền đang làm: đổi cổng, đổi tunnel hoặc chế độ `direct`. Chưa hết hoặc không rõ: lỗi, cặp của tunnel ở lại; với `stop`, phần host đã xong vẫn được ghi.

Chạy lại cùng lệnh sau khi tiến trình đã hết: thành công.

### 2.5. Không rõ thì sao

- `start` và `refresh-token`: hỏi cả hai vai ngay sau khi đọc tệp, ở mọi chế độ, kể cả khi `/health` tốt. Vai nào không rõ thì báo lỗi khi chưa làm gì khác.
- `start` và `stop` ở mọi lần hỏi sau mà câu trả lời quyết định việc kế tiếp, kể cả lần hỏi host khác ở §2.4 bước 2: dừng ngay với lỗi, không sinh host; cặp chưa xử lý xong ở lại trong tệp. Lỗi chỉ thoáng qua một lần cũng vậy.
- In kết quả (`status`, và dòng cuối của `start`, `stop` sau khi việc đã xong hoặc đã nhường): `TunnelReady: null` khi tunnel không rõ. Lần hỏi này chỉ để trình bày, nên lệnh vẫn thành công và không có gì bị làm lại.
- `supervise`: như nền, không hỏi PID cũ. Nó chỉ ghi mình vào tệp sau khi giữ được cổng, tức là khi không host nào đang phục vụ ở cổng ấy.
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

Kích thước, `git diff --numstat` của bản thử (07:30Z 26-12-2026): tệp 1 thêm 829 dòng, xoá 138 (mã sản xuất 316 dòng thêm, phần còn lại là ca thử); tệp 2 thêm 1. PR #1924 đổi 5 dòng của `SHA256SUMS`.

```yaml
nang_tran:
  ai_nang: "chủ kho (E2, §0.2), có hiệu lực khi duyệt băm của đặc tả này"
  can_cu: "Bản thử 829+1+5 dòng thêm. Khoảng 60% là ca thử, gồm ca cho các đột biến mà ba lượt review gần nhất đòi. Mã và ca nằm trong cùng một tệp; tách ca sang packet khác thì packet này không có răng."
  tran_cu: "6 tệp / 450 dòng thêm"
  tran_moi: "6 tệp / 900 dòng thêm"
```

## 4. ngoai_pham_vi

- **Hai lệnh chạy xen kẽ** (S17 của packet trước). `stop_bridge` êm kiểm host A rồi gửi `POST /shutdown` tới cổng của A. Nếu đúng giữa hai bước ấy một lệnh khác dừng A và mở B trên cùng cổng, B bị dừng. Có sẵn trên master, bản thử không làm khe rộng thêm; bản ghi của B ở lại trong tệp nên không bị quên. Khe tương tự với tunnel, giữa lần đọc tệp ở bước 2 và lúc tắt ở bước 3, cũng có từ trước. Lệnh chỉ tắt đúng tunnel đã đọc: tunnel mà host mới tự mở thì không bị đụng; nếu host mới nhận lại chính tunnel cũ ấy thì tunnel bị tắt và host mới tự mở cái khác. Đóng khe này phải đổi `http_server.rs`, tức thêm tệp thứ bảy. Ghi ở Issue #1935, làm sau.
- **Khe trên Linux** giữa lúc kiểm và `kill -9`. Có từ trước; host của chủ kho chạy trên Windows.
- **Bản ghi không có giờ** xét theo tên: §0.2.
- **Tunnel vừa mở mà chưa kịp ghi PID** khi host bị tắt cứng đúng lúc ấy. Có từ trước.
- Bản PowerShell: không sửa. Khi bị ép chạy, nó ghi tệp bằng đối tượng mới nên không để lại `*StartId` cạnh PID mới (`devtunnel-host.ps1` dòng 1009, 1086). `stop` của nó đặt PID và, nếu có, `*StartFileTimeUtc` về 0; `*StartId` ở lại cạnh PID 0 và vô hại vì PID 0 luôn là không phải.
- Cài bản mới lên hai máy: E4, việc sau merge.
- Phần B của #1867.

## 5. muc_tieu

1. Tệp có giờ: không tắt, không chờ, không bị chặn bởi một tiến trình không phải tiến trình đã ghi (tệp 1).
2. Vẫn dừng được host và tunnel của mình, kể cả từ tệp cũ và sau khi đổi tên `.exe` (tệp 1).
3. Không quên một tiến trình còn chạy (tệp 1).
4. Không rõ thì giữ nguyên, báo lỗi, không mở thêm (tệp 1).
5. Không đụng tunnel khi host của nó chưa hết, và không đụng host hay tunnel của lệnh khác (tệp 1).
6. Tài liệu đúng hành vi (tệp 2).
7. Bản dựng khớp nguồn (tệp 3 tới 6).

## 6. nghiem_thu

Năm ca mới nằm trong `mod tests` của supervisor. Đột biến ở `ban-thu-r3/dot-bien.py`, mỗi cái chạy riêng trên bản sao và chỉ tính khi đúng ca ghi ở đây đỏ.

| Ca | Mục tiêu | Phép đo | Đột biến Linux |
|---|---|---|---|
| T1 `g22` | 1, 2, 4 | Tiến trình `node` thật: giờ đọc được đúng giá trị; cùng PID khác giờ thì không tắt, không hỏi cổng; không giờ thì tên quyết định, có giờ thì không; đúng cặp thì tắt được; không rõ thì `kill` và `stop_bridge` êm hay cứng đều báo lỗi và để yên. Không tắt chính tiến trình gọi. Hàm thuần: từng dòng của §2.2, từng tên hợp lệ, từng dạng dữ liệu cụt | 37 |
| T2 `g23` | 1, 2 | Máy giả: hai nơi ghi, hai lệnh xoá, có và không `--force`, tệp mới và cũ; cặp mới ghi giữa chừng ở lại; hai trường giờ PowerShell giữ nguyên và không được dùng; `status`, `refresh-token`, luồng tunnel; mọi lần hỏi đúng vai | 29 |
| T3 `g24` | 3 | `stop` có và không `--force`, tệp mới và cũ, host hoặc tunnel không chịu hết: §2.4, đúng 50 lần nghỉ và tổng 5 giây, và chạy lại sau khi tiến trình tự hết | 8 |
| T4 `g25` | 4 | Từng gạch đầu dòng của §2.5: cả hai vai, host khoẻ và host treo, cả hai chế độ của `refresh-token`; không rõ từ đầu, từ giữa chừng, và chỉ thoáng qua một lần | 17 |
| T5 `g26` | 5 | `start` với ba cách đổi cấu hình, và `stop`; có và không `--force`; tệp mới và cũ: host không hết, host hết muộn, host bị lệnh khác thay (cả khi trùng PID), host tự đổi tunnel ngay trước khi hết; host khác ghi vào tệp ở từng lần mở khoá; danh tính host khác không rõ thoáng qua | 13 |
| T6 `g21` (đã có, thêm hai phép) | 2, 3 | Trường 22 của `stat`; host đổi tên trong lúc dừng êm vẫn được chờ; không rõ đúng lúc đang chờ host thoát êm thì báo lỗi | 4 |
| T7 | 6 | `kiem-tai-lieu.py <đặc tả> <devtunnel.md>`: trọn đoạn văn dưới bảng này có đúng một lần trong tài liệu, mọi khoảng trắng coi như một dấu cách. Nền: 0, đỏ | đổi hay bỏ bất kỳ chữ nào trong đoạn: đỏ; ngắt dòng lại mà giữ chữ: vẫn đạt |
| T8 | 7 | Ca `bin:matches_its_sums` của `test_dkmt.py`, và `build-release.sh --check` trong `dkmt-bin.yml` | sửa `rust/` mà không dựng lại: đỏ, đo được trên chính bản thử |

Đoạn văn của T7:

```text doan-tai-lieu
- Tệp trạng thái ghi PID kèm giờ khởi động của host và của `devtunnel` (`mcpStartId`, `tunnelStartId`). Lệch giờ nghĩa là Windows đã cấp số PID ấy cho chương trình khác: các lệnh coi host cũ là đã hết và không tắt chương trình kia. Bản ghi không có giờ, tức là do bản cũ ghi hoặc lúc ghi không đọc được giờ, thì chỉ xét tên chương trình; vì vậy khi cập nhật thì `stop`, thay tệp, rồi `start`. Không đọc được giờ của một tiến trình đang chạy, hoặc không mở được một tiến trình mang đúng tên, thì lệnh báo lỗi, giữ nguyên PID và không mở thêm host hay tunnel. `stop` báo lỗi và giữ PID nếu tiến trình chưa hết: 5 giây sau khi tắt cứng, 21 giây sau khi host đồng ý dừng.
```

Đột biến tự động (`tu-dong.py`, cách gọi ở đầu tệp): 194 cái trên bản thử này (07:30Z 26-12-2026). 131 bị ca bắt, 56 không dịch được, 5 làm bộ ca treo quá 90 giây, 2 sống sót và không đổi hành vi trên Linux: bỏ nhánh PID 0 (`/proc/0` không tồn tại nên kết quả vẫn là không có tiến trình), và đổi `cfg!(windows) && tên rỗng` thành `||` (trên Linux tên rỗng đã thành không đọc được tên). Lượt chạy đầu có 200 cái, còn bốn cái sống sót nữa; ba cái thành ca mới (`T2`, `T6`), một cái chỉ ra một điều kiện thừa và điều kiện ấy đã bỏ.

**Kết quả trên bản thử, Linux, Rust 1.83 (07:30Z 26-12-2026):** `cargo test` 66/66; 108/108 đột biến bị đúng ca bắt.

**Windows, máy Desktop của chủ kho (08:12Z 26-12-2026):** các ca của supervisor 28/28, ba lượt; 9/9 đột biến riêng của Windows (`dot-bien-windows.py`) đều làm `g22` đỏ. Số đo ở `ban-thu-r3/windows-desktop.txt`.

Trên ASUS (08:07Z 26-12-2026) `g16` đỏ cả ba lượt, 27/28; ca ấy của nền cũng đỏ y hệt trên ASUS, 3/3 lượt (danh sách quyền có thêm một mục). Đó là việc có sẵn, packet này không sửa; 9/9 đột biến Windows bị bắt trên máy ấy. Số đo ở `ban-thu-r3/windows-asus.txt`. Vì vậy mười lượt liền ở dưới đo trên Desktop.

Cổng chung lúc thi công, đều `rc=0`: `cargo test --locked` của `dkmt-hostd` trên Linux và Windows (job `test` của `dkmt-bin.yml`); mười lượt liền trên máy Desktop của chủ kho; `test_dkmt.py` trên hai nền; `python scripts/tl.py --selftest`; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`.

Đo tay sau khi dựng `bin/`, trên một máy Windows, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host đang phục vụ:

1. `start`; chép tệp trạng thái sang bản lưu; tệp có `mcpStartId`; host thử trả lời `/health`.
2. Sửa `mcpStartId` trong tệp rồi `stop --force`: lệnh thành công, tệp có PID 0, và host thử **vẫn trả lời** `/health`.
3. Chép bản lưu đè lại tệp (cả PID lẫn giờ) rồi `stop`: host thử hết trả lời và PID không còn trong danh sách tiến trình.
4. Xoá thư mục thử.

## 7. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2 tới Q4. Chạm trần của `ADR-0069` thì thu hẹp hoặc tách.
- Cần thêm tệp ngoài §3: soạn revision và lease mới theo PROTOCOL §3.2.
- E2: nâng trần kích thước ở §0.2 và §3, mang theo số đo, phần vượt và phương án khác; chủ kho quyết khi duyệt băm.
- E3: §0.2, mang theo hậu quả và phương án khác; chủ kho quyết khi duyệt băm.

## 8. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển, và phép đo nào buộc phải dừng host đang phục vụ thì phải kèm lệnh, máy và cách hoàn tác. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 9. hinh_dang_ke_thua

Đếm lúc 07:30Z 26-12-2026 từ `review/verdict_lop/` của packet này (2 lượt), của packet trước (3 lượt) và số nó mang từ #1867 (4 lượt). Theo `ADR-0069` Q3 mục 2, lớp đã xuất hiện từ hai lần tính là hai.

| `class_slug` | Số ở packet trước, gồm phần mang sang | Mang vào packet này | Ở packet này | Cộng |
|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 2 + 3 = 5 | 2 | 2 | 4 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 2 + 1 = 3 | 2 | 1 | 3 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 + 1 = 3 | 2 | 2 | 4 |
| `tat-nham-tien-trinh` | 1 | 1 | 2 | 3 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 1 | 1 | 2 | 3 |

Lớp nào tới lần thứ năm là dừng cứng. Đây là revision thứ ba; revision thứ tư chỉ được thu hẹp (`ADR-0069` Q3 mục 1).

## 10. chua_do_duoc

- Chưa có báo cáo tắt nhầm trên máy thật; lỗi suy từ đọc mã.
- Kiểm và tắt trên cùng một handle (Windows): ca chỉ chứng minh có kiểm. Cùng handle là do cấu trúc mã (`Process::look` và `Process::end` là hai hàm của một giá trị), người review đọc.
- Tiến trình đúng tên mà Windows không cho mở: ca kiểm hàm quyết định với mã lỗi và tên cho sẵn, và kiểm việc tra tên trên máy thật; chưa dựng một `devtunnel` chạy bằng quyền khác.
- `GetProcessTimes` lỗi trên handle đã mở, và không đọc được giờ của chính mình: không dựng được.
- PID bị cấp lại thật sự: ca dùng giờ của một tiến trình khác để thay.
- `SHUTDOWN_ANSWER` và `EXIT_WAIT` được truyền đúng vào đường thật: hai thời hạn của nền, packet không sửa hai lời gọi ấy và không thêm ca; đo được thì phải để ca chạy hơn 21 giây.
