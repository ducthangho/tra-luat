tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-gio-khoi-dong r1 — Ghi giờ khởi động kèm PID, lệch giờ thì không tắt

- `packet_id`: `dkmt-hostd-gio-khoi-dong`
- `packet_issue`: 1940
- `revision`: 1
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
- `windows`: `required`
- Nền: master `6ec7a66`. Thư mục skill ở nền giống hệt ở `93ada13`.

Đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`. **Bản thử** = `ban-thu-r1/ban-thu.patch` trong thư mục hồ sơ của packet này, áp được lên nền. **Packet trước** = `dkmt-hostd-danh-tinh-tien-trinh-3` (#1935).

## 0. Người dùng sẽ thấy gì

Chủ kho duyệt mục này cùng với băm.

1. Tệp trạng thái có giờ khởi động, và PID ấy nay thuộc về chương trình khác: `start`, `stop`, `refresh-token` không tắt chương trình ấy và không bị nó chặn; `status` ghi PID 0.
2. Mọi trường hợp khác: như `master`.
3. Phải `stop` rồi `start` bằng bản mới thì tệp mới có giờ khởi động.

**Đảo quyết định cũ (E3, đã có lời chủ kho).** Ngày 24-12-2026 chủ kho chọn "không rõ thì giữ nguyên và báo lỗi". Ngày 26-12-2026 chủ kho bỏ quyết định ấy cho gói này (§1). Hậu quả: khi thiếu một trong hai giờ thì xét tên chương trình như `master`, nên một `node` hay `devtunnel` khác mang đúng PID cũ vẫn có thể bị tắt nhầm.

## 1. nguon_cap_viec

Issue #1940, kế nhiệm #1935 (dừng cứng theo `ADR-0069` Q4, tách theo Q3 mục 2). Lời chủ kho ngày 26-12-2026: *"Mở các Issue kế nhiệm #1935 theo phương án rất hẹp: chỉ thêm giờ khởi động và không tắt khi lệch giờ, trình tự start/stop giữ như master. Bỏ quyết định 24-12 cho gói này. Đóng #1935, soạn đặc tả và gửi Codex review."* Đặc tả không phải lease.

Khác packet trước ở cách làm: ba bản của nó đổi trình tự `start` và `stop`, và mỗi lần đổi lại sinh lỗi mới. Bản này chỉ thêm một bước lọc lúc đọc tệp.

## 2. Hợp đồng hành vi

### 2.1. Ghi

- Tệp trạng thái thêm hai chuỗi `mcpStartId` và `tunnelStartId`, bỏ khỏi tệp khi rỗng. Windows: `windows:<giờ tạo tiến trình, FILETIME, số thập phân>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`.
- Hai nơi đang ghi PID (`claim_host` ghi chính nó, `tunnel_round` ghi `devtunnel` vừa mở) nay ghi cả giờ của đúng PID ấy, trong cùng một lần `update_host_state`. Không đọc được giờ thì ghi giờ rỗng.
- Các nơi xoá PID giữ nguyên. Giờ cũ có thể ở lại cạnh PID 0; nó vô hại vì hai nơi ghi luôn thay cả cặp.

### 2.2. Lọc lúc đọc

`load_host_state` và `read_host_state` là hai chỗ duy nhất trong `dkmt-hostd` đọc tệp này. Mỗi lần đọc, với từng vai: nếu giờ ghi trong tệp khác rỗng, giờ của tiến trình đang mang PID ấy đọc được, và hai giờ khác nhau, thì kết quả đọc có PID 0 và giờ rỗng. Ngoài trường hợp ấy, kết quả đọc giữ nguyên.

Giờ của một PID là "không đọc được" khi: PID 0; không có tiến trình; Windows không cho mở hoặc `GetProcessTimes` lỗi; Linux đọc lỗi, hoặc dòng `stat` hay `boot_id` không còn dấu xuống dòng ở cuối.

### 2.3. Không đổi gì khác

Thân các hàm `start`, `stop`, `refresh_token`, `stop_bridge`, `stop_tracked`, `is_ours`, `process_image`, `refuse_running`, `update_host_state` và những hàm khác trong danh sách của `kiem-giu-nguyen.py` giống nền từng byte. PID 0 vốn là "không có tiến trình" trong mọi hàm ấy. Vì vậy bước lọc chỉ có một tác dụng: sau khi PID bị cấp lại, lệnh chạy như trên nền khi tiến trình cũ đã hết và không ai dùng lại PID.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
3. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
4. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bốn tệp `bin/` do `scripts/build-release.sh` sinh, dựng một lần sau cùng.

Kích thước, `git diff --numstat` của bản thử (09:30Z 26-12-2026): tệp 1 thêm 155 dòng, xoá 14 (57 dòng thêm là mã sản xuất, còn lại là ca thử); tệp 2 thêm 1. PR #1924 đổi 5 dòng của `SHA256SUMS`. Cộng khoảng 160 dòng thêm và 6 tệp, trong trần của `ADR-0053`; không có khối `nang_tran`.

## 4. ngoai_pham_vi

Đều có sẵn trên nền và bản thử không làm xấu hơn. Hai mục đầu ở Issue #1941.

- **Hai lệnh `start`, `stop` chạy xen kẽ.**
- **Không rõ tiến trình đã ghi còn chạy không**, và `stop --force` xoá PID mà không chờ tiến trình hết.
- **Khe giữa lúc đọc tệp và lúc tắt hay chờ.** PID bị cấp lại đúng trong khe ấy thì xét theo tên như nền. Mỗi lần tắt đều dùng bản ghi vừa đọc lại ngay trước đó; khe dài nhất là lúc chờ host tự thoát, tối đa `EXIT_WAIT`.
- **Bản ghi không có giờ:** do bản cũ ghi, do lúc ghi không đọc được giờ, hoặc do một lệnh của bản Rust cũ ghi lại tệp (bản cũ bỏ các trường nó không biết). Xét theo tên như nền.
- **Bản PowerShell:** không sửa. Khi mở host nó ghi tệp bằng đối tượng mới, không có hai trường mới (`devtunnel-host.ps1` dòng 1009, 1086); khi dừng nó đặt PID về 0. Vì vậy nó không để lại giờ cũ cạnh PID mới.
- `mcpStartFileTimeUtc` và `tunnelStartFileTimeUtc` giữ trong tệp và không dùng: đo 02:19Z 24-12-2026 trên cả hai máy, chúng mang giờ khác 0 không khớp tiến trình nào, do bản PowerShell cũ để lại.
- Cài bản mới lên hai máy: E4, việc sau merge.

## 5. muc_tieu

1. Hai nơi ghi PID ghi kèm giờ khởi động đúng (tệp 1).
2. Tệp có giờ mà PID đã thuộc chương trình khác: không lệnh nào tắt hay chờ chương trình ấy (tệp 1).
3. Ngoài trường hợp ấy, hành vi như nền (tệp 1).
4. Tài liệu đúng hành vi (tệp 2).
5. Bản dựng khớp nguồn (tệp 3 tới 6).

## 6. nghiem_thu

Đột biến Linux ở `ban-thu-r1/dot-bien.py`: mỗi cái chạy riêng trên bản sao và chỉ tính khi đúng ca ghi ở đây đỏ.

| Phép đo | Mục tiêu | Nội dung | Thứ làm nó đỏ |
|---|---|---|---|
| T1 ca mới `g22` | 1, 2, 3 | Tiến trình `node` thật. Giờ của nó đọc hai lần bằng nhau, khác giờ của tiến trình khác; Windows: lệch đồng hồ không quá 60 giây; Linux: trường 22, tên có dấu ngoặc, dữ liệu cụt ở mọi độ dài. Lọc: bốn loại bản ghi, hai vai, cả hai hàm đọc. `stop` và `start` đổi cổng, có và không `--force`: lệch giờ thì tiến trình còn sống và tệp hết PID, đúng giờ hoặc không giờ thì bị tắt như nền. `stop --force` thật với `node` thật. Hai nơi ghi, đè lên giờ cũ | 26 đột biến |
| T2 | 3 | `kiem-giu-nguyen.py <nền> <mới>`: 22/22 hàm giống nền từng byte | sửa một byte trong bất kỳ hàm nào ở danh sách |
| T3 | 3 | Mọi ca có sẵn của `dkmt-hostd` vẫn đạt. Chỉ hai ca phải sửa: `g8_other_commands_keep_the_rest` (so nguyên tệp, nay có thêm giờ) và `g10_supervise_holds_the_port_before_it_writes` (tự đổi PID trong tệp, nay phải đổi cả cặp). `g21` chỉ dời một kiểu phụ trợ ra ngoài để dùng chung | ca có sẵn đỏ |
| T4 | 4 | `kiem-tai-lieu.py <đặc tả> <devtunnel.md>`: trọn đoạn văn dưới bảng có đúng một lần trong tài liệu, mọi khoảng trắng coi như một dấu cách. Nền: 0, đỏ | đổi hay bỏ chữ nào trong đoạn, hoặc chèn dòng trống |
| T5 | 5 | Ca `bin:matches_its_sums` của `test_dkmt.py`, và `build-release.sh --check` trong `dkmt-bin.yml` | sửa `rust/` mà không dựng lại; đo được trên chính bản thử |

Đoạn văn của T4:

```text doan-tai-lieu
- Tệp trạng thái ghi PID kèm giờ khởi động của host và của `devtunnel` (`mcpStartId`, `tunnelStartId`). Khi cả hai giờ đều đọc được mà lệch nhau, số PID ấy đã thuộc về chương trình khác: mọi lệnh coi như tệp không ghi PID và không tắt chương trình ấy. Thiếu một trong hai giờ thì chỉ xét tên chương trình như trước, nên sau khi cập nhật phải `stop` rồi `start` thì bảo vệ này mới có hiệu lực.
```

**Kết quả trên bản thử:**

- Linux, Rust 1.83 (09:29Z 26-12-2026): `cargo test` 62/62. Đột biến chọn tay 26/26 bị `g22` bắt. Đột biến tự động (`tu-dong.py`, chỉ thay toán tử và bỏ câu lệnh trên các dòng nó nhận ra): 12 cái, 9 bị bắt, 3 không dịch được, 0 sống sót (kết quả ở `tu-dong.txt`). T2: 22/22. T4: 1. `test_dkmt.py --only hostd:` 12/12, `--only docs:` 4/4.
- Windows, Desktop của chủ kho (09:29Z 26-12-2026): các ca của supervisor 24/24, ba lượt; 7/7 đột biến riêng của Windows (`dot-bien-windows.py`) làm `g22` đỏ.
- Windows, ASUS của chủ kho (09:29Z 26-12-2026): 23/24, ba lượt; 7/7 đột biến. Ca đỏ là `g16_windows_permissions_and_busy_file`; ca ấy của nền cũng đỏ y hệt trên ASUS, 3/3 lượt lúc 08:10Z (danh sách quyền của tệp thừa một mục). Việc có sẵn, packet này không sửa.

Cổng chung lúc thi công, đều `rc=0`: `cargo test --locked` của `dkmt-hostd` trên Linux và Windows (job `test` của `dkmt-bin.yml`); mười lượt liền trên máy Desktop của chủ kho; `test_dkmt.py` trên hai nền; `python scripts/tl.py --selftest`; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`.

Đo tay sau khi dựng `bin/`, trên một máy Windows, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host đang phục vụ:

1. `start`; chép tệp trạng thái sang bản lưu; tệp có `mcpStartId`; host thử trả lời `/health`.
2. Sửa `mcpStartId` trong tệp rồi `stop --force`: lệnh thành công, tệp có PID 0, và host thử **vẫn trả lời** `/health`.
3. Chép bản lưu đè lại tệp rồi `stop`: host thử hết trả lời và PID không còn trong danh sách tiến trình.
4. Xoá thư mục thử.

## 7. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2 tới Q4. Chạm trần của `ADR-0069` thì thu hẹp hoặc tách.
- Cần thêm tệp ngoài §3: soạn revision và lease mới theo PROTOCOL §3.2.
- E3: §0, đã có lời chủ kho; hậu quả ghi ở đó để chủ kho duyệt cùng băm.

## 8. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển, và phép đo nào buộc phải dừng host đang phục vụ thì phải kèm lệnh, máy và cách hoàn tác. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 9. hinh_dang_ke_thua

Đếm lúc 09:30Z 26-12-2026 từ ba tệp `review/verdict_lop/` của packet trước và số nó mang sang. Theo `ADR-0069` Q3, lớp đã xuất hiện từ hai lần tính là hai.

| `class_slug` | Số ở packet trước, gồm phần mang sang | Mang vào packet này |
|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 2 + 3 = 5 | 2 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 + 3 = 5 | 2 |
| `tat-nham-tien-trinh` | 1 + 3 = 4 | 2 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 1 + 3 = 4 | 2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 2 + 1 = 3 | 2 |

## 10. chua_do_duoc

- Chưa có báo cáo tắt nhầm trên máy thật; lỗi suy từ đọc mã.
- PID bị cấp lại thật sự: ca dùng giờ sai cho một tiến trình thật để thay.
- `GetProcessTimes` lỗi trên handle đã mở: không dựng được; đột biến `khong_doc_gio` cho kết quả rỗng thay cho nó.
- Giờ tạo tiến trình của Windows sau khi đồng hồ máy bị chỉnh: chưa đo. Nếu Windows đổi giá trị ấy thì host còn chạy sẽ bị coi là đã hết.
